package com.fanzha.app.service

import android.content.Context
import android.util.Log
import com.fanzha.app.FanzhaApp
import com.fanzha.app.data.ApiClient
import com.fanzha.app.data.CheckRequest
import com.fanzha.app.data.CheckResponse
import com.fanzha.app.data.Record
import com.fanzha.app.data.RecordRepository
import com.fanzha.app.util.NotificationHelper
import com.fanzha.app.util.Prefs
import com.google.gson.Gson
import com.google.gson.reflect.TypeToken
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import java.util.Collections
import java.util.concurrent.ConcurrentHashMap

/**
 * 核心识别逻辑：接收消息 → 过滤去重 → 上传后端识别 → 高危落库+预警
 *
 * 网络/后端异常时，消息进入本地重试队列（SharedPreferences 持久化），
 * 按 10s / 30s / 60s / 2min / 5min 退避重试，最多 5 次后丢弃，
 * 避免「静默失败即永久丢失」。
 */
object DetectManager {

    private const val TAG = "DetectManager"
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.IO)
    private val gson = Gson()
    private val queueLock = Any()

    // 简易去重：hash -> timestamp（5 分钟内同内容去重）
    private val recentHashes: MutableSet<String> =
        Collections.newSetFromMap(ConcurrentHashMap())
    private val RECENT_WINDOW_MS = 5 * 60 * 1000L
    private val MAX_CONTENT = 2000

    // ---- 重试队列 ----
    private const val MAX_QUEUE = 50
    private const val MAX_ATTEMPTS = 5
    private val RETRY_DELAYS_MS = longArrayOf(10_000L, 30_000L, 60_000L, 120_000L, 300_000L)
    private var retryJob: Job? = null

    /** 待补传的消息（Gson 序列化落 SharedPreferences） */
    data class PendingItem(
        var source: String = "",
        var content: String = "",
        var sender: String = "",
        var timestamp: Long = 0L,
        var attempts: Int = 0
    )

    fun ingest(context: Context, source: String, content: String, sender: String, timestamp: Long) {
        val ctx = context.applicationContext
        if (!Prefs.master(ctx)) return
        when (source) {
            "sms" -> if (!Prefs.sms(ctx)) return
            "wechat" -> if (!Prefs.wechat(ctx)) return
        }

        // 官方渠道短信号直接跳过（106 开头）
        if (source == "sms" && (sender.startsWith("106") || sender.startsWith("100"))) {
            Log.d(TAG, "skip official short msg: $sender")
            return
        }

        val text = content.take(MAX_CONTENT)
        if (text.isBlank()) return

        val now = System.currentTimeMillis()
        val hash = (sender + "|" + text).hashCode().toString() + "_" + (now / RECENT_WINDOW_MS)
        if (recentHashes.contains(hash)) return
        recentHashes.add(hash)
        if (recentHashes.size > 2000) recentHashes.clear()

        scope.launch {
            val item = PendingItem(source, text, sender, timestamp)
            try {
                onSuccess(ctx, item, upload(ctx, item))
                // 刚成功说明链路恢复，顺带把积压的补传掉
                if (pendingCount(ctx) > 0) drainQueue(ctx)
            } catch (e: Exception) {
                Log.w(TAG, "detect failed: ${e.message}")
                enqueue(ctx, item)
                scheduleRetry(ctx)
            }
        }
    }

    /** 供外部（服务启动、开关打开）主动触发补传 */
    fun retryPending(context: Context) {
        val ctx = context.applicationContext
        if (pendingCount(ctx) == 0) return
        scope.launch { drainQueue(ctx) }
    }

    private suspend fun upload(ctx: Context, item: PendingItem): CheckResponse =
        ApiClient.get(ctx).checkMessage(
            CheckRequest(item.content, item.source, item.sender, item.timestamp)
        )

    private suspend fun onSuccess(ctx: Context, item: PendingItem, resp: CheckResponse) {
        Log.i(
            TAG,
            "[${item.source}] level=${resp.risk_level} score=${resp.risk_score} reason=${resp.reason}"
        )
        val record = Record(
            source = item.source,
            content = item.content,
            sender = item.sender,
            riskLevel = resp.risk_level,
            riskScore = resp.risk_score,
            reason = resp.reason,
            timestamp = System.currentTimeMillis()
        )
        val app = ctx as FanzhaApp
        RecordRepository.get(app.database.recordDao()).save(record)

        if (resp.risk_level == "high" && Prefs.alert(ctx)) {
            NotificationHelper.sendAlert(ctx, record)
        }
    }

    // ---------------- 重试队列实现 ----------------

    private fun enqueue(ctx: Context, item: PendingItem) {
        synchronized(queueLock) {
            val q = loadQueueLocked(ctx)
            while (q.size >= MAX_QUEUE) q.removeAt(0) // 队列满则丢弃最旧
            q.add(item)
            saveQueueLocked(ctx, q)
        }
        Log.i(TAG, "queued for retry, pending=${pendingCount(ctx)}")
    }

    private fun scheduleRetry(ctx: Context) {
        synchronized(queueLock) {
            if (retryJob?.isActive == true) return
            retryJob = scope.launch {
                delay(RETRY_DELAYS_MS[0])
                drainQueue(ctx)
            }
        }
    }

    /** 逐条补传；失败的递增 attempts，超过上限丢弃 */
    private suspend fun drainQueue(ctx: Context) {
        val snapshot: List<PendingItem>
        synchronized(queueLock) { snapshot = loadQueueLocked(ctx).toList() }
        if (snapshot.isEmpty()) return

        val remain = mutableListOf<PendingItem>()
        for (item in snapshot) {
            try {
                onSuccess(ctx, item, upload(ctx, item))
            } catch (e: Exception) {
                item.attempts += 1
                if (item.attempts <= MAX_ATTEMPTS) {
                    remain.add(item)
                } else {
                    Log.w(TAG, "drop pending item after ${item.attempts} attempts: ${e.message}")
                }
            }
        }
        synchronized(queueLock) { saveQueueLocked(ctx, remain) }

        if (remain.isNotEmpty()) {
            val maxAttempt = remain.maxOf { it.attempts }
            val next = RETRY_DELAYS_MS[minOf(maxAttempt - 1, RETRY_DELAYS_MS.size - 1)]
            Log.i(TAG, "retry pending=${remain.size}, next in ${next}ms")
            delay(next)
            drainQueue(ctx)
        }
    }

    private fun pendingCount(ctx: Context): Int {
        synchronized(queueLock) { return loadQueueLocked(ctx).size }
    }

    private fun loadQueueLocked(ctx: Context): MutableList<PendingItem> {
        val json = Prefs.retryQueue(ctx)
        if (json.isBlank()) return mutableListOf()
        return try {
            val type = object : TypeToken<MutableList<PendingItem>>() {}.type
            gson.fromJson(json, type) ?: mutableListOf()
        } catch (e: Exception) {
            Log.w(TAG, "bad retry queue json, reset")
            mutableListOf()
        }
    }

    private fun saveQueueLocked(ctx: Context, queue: List<PendingItem>) {
        Prefs.set(ctx, Prefs.KEY_RETRY_QUEUE, gson.toJson(queue.take(MAX_QUEUE)))
    }
}
