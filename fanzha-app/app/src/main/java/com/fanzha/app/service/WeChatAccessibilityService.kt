package com.fanzha.app.service

import android.accessibilityservice.AccessibilityService
import android.app.Notification
import android.util.Log
import android.view.accessibility.AccessibilityEvent
import android.view.accessibility.AccessibilityNodeInfo
import com.fanzha.app.util.Prefs
import java.util.regex.Pattern

/**
 * 微信消息监听（无障碍服务）
 * 双通道采集：
 * 1) 通知路径（主要）：微信后台收到消息 → 系统通知 → 读取通知文本。
 *    不依赖 view 树，不受微信对无障碍的屏蔽影响。
 * 2) 会话路径（辅助）：聊天界面内容变化 → 遍历节点找消息文本。
 *    注意：微信 8.0.5x+ 对无障碍返回空 view 树（实测 8.0.69 rootInActiveWindow
 *    仅返回单个空节点），此路径在新版微信上大概率拿不到内容，保留用于兼容旧版本。
 *
 * 设计要点：
 * - config 限定 packageNames=com.tencent.mm；代码再判一次包名，
 *   防止 APP 自身高危预警通知被当成微信消息（避免自循环）。
 * - 通知文案「发信人：内容」兼容全角/半角冒号。
 * - 会话抓取按 800ms 节流；过滤时间戳/按钮/过短文本；
 *   相同内容不重复上报（DetectManager 还有 5 分钟窗口去重兜底）。
 */
class WeChatAccessibilityService : AccessibilityService() {

    companion object {
        private const val TAG = "WeChatA11y"
        private const val PKG_WECHAT = "com.tencent.mm"

        private val SENDER_SPLIT = Pattern.compile("[:：]")

        // 输入框提示 / 功能按钮 / 系统提示 / 长按菜单等非消息文本。
        // 说明：新版微信会话页只能抓到 UI 控件文本，曾抓取到「正在加载」「删除该聊天」
        // 这类噪声并入库，故此处黑名单需覆盖常见聊天页控件文案。
        private val SKIP_TEXTS = listOf(
            // 输入区与功能按钮
            "发送", "语音", "视频通话", "位置", "收藏", "文件", "表情",
            "按住 说话", "按住说话", "请输入", "微信安全提醒", "返回", "更多",
            "拍摄", "红包", "转账", "通话", "正在输入", "语音输入",
            // 长按菜单 / 弹窗操作项
            "删除该聊天", "清空聊天记录", "置顶聊天", "消息免打扰", "投诉",
            "复制", "转发", "引用", "撤回", "收藏到", "添加到通讯录", "发消息",
            "查看更多", "查看聊天记录", "聊天信息", "拍一拍", "添加到桌面",
            // 状态与系统提示
            "正在加载", "加载中", "查看更多消息", "以下为新消息", "对方正在输入",
            "消息已发出，但被对方拒收", "开启了朋友验证", "不是对方的朋友",
            "扫一扫", "微信支付", "朋友圈", "该公众号", "已添加", "已撤回",
            "对方已用过", "领取红包", "等待对方接听", "通话时长"
        )

        // 时间戳行："14:03" / "昨天" / "星期三" / "9月18日" 等
        private val TIME_LINE = Pattern.compile("^\\d{1,2}:\\d{2}$")
        private val DATE_LINE = Pattern.compile(
            "^(昨天|前天|今天|星期[一二三四五六日天]|周[一二三四五六日天]|\\d{1,2}月\\d{1,2}日|\\d{4}-\\d{1,2}-\\d{1,2})"
        )

        private const val MIN_LEN = 4          // 过短的（称呼/单字）不像消息正文
        private const val SCAN_INTERVAL_MS = 800L
    }

    @Volatile
    private var lastCapturedKey = ""

    @Volatile
    private var lastScanAt = 0L

    override fun onAccessibilityEvent(event: AccessibilityEvent?) {
        if (event == null) return
        // 诊断日志：先无条件记录，便于确认服务是否真的在收事件
        Log.d(
            TAG,
            "onEvent type=${event.eventType} pkg=${event.packageName} " +
                "master=${Prefs.master(this)} wx=${Prefs.wechat(this)}"
        )
        if (!Prefs.master(this) || !Prefs.wechat(this)) return

        when (event.eventType) {
            AccessibilityEvent.TYPE_NOTIFICATION_STATE_CHANGED -> handleNotification(event)

            AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED,
            AccessibilityEvent.TYPE_WINDOW_CONTENT_CHANGED -> handleWindow(event)
        }
    }

    // ---------------- 通知路径（主要通道） ----------------

    private fun handleNotification(event: AccessibilityEvent) {
        // config 已限定包名，这里再防一次：APP 自身预警、其他 App 通知一律不收
        val pkg = event.packageName?.toString()
        Log.d(TAG, "notification from pkg=$pkg")
        if (pkg != PKG_WECHAT) {
            Log.d(TAG, "ignore non-wechat notification: $pkg")
            return
        }

        val raw = notificationText(event)
        Log.d(TAG, "notification raw text=$raw")
        if (raw == null) return
        val cleaned = extractMessage(raw)
        if (cleaned.length < MIN_LEN) {
            Log.d(TAG, "drop too short: $cleaned")
            return
        }

        Log.d(TAG, "notify capture: $cleaned")
        DetectManager.ingest(this, "wechat", cleaned, "微信通知", event.eventTime)
    }

    private fun notificationText(event: AccessibilityEvent): String? {
        // 优先 Notification extras（比 event.text 更完整）
        val n = event.parcelableData as? Notification
        val extra = n?.extras?.getCharSequence(Notification.EXTRA_TEXT)
        if (!extra.isNullOrBlank()) return extra.toString()

        val joined = event.text?.joinToString(" ") ?: ""
        return joined.ifBlank { null }
    }

    /** 从通知文案中抠出消息正文（兼容「张三：你好」全角/半角冒号） */
    private fun extractMessage(text: String): String {
        val m = SENDER_SPLIT.matcher(text)
        if (m.find()) {
            val idx = m.end()
            if (idx in 1 until text.length) {
                val body = text.substring(idx).trim()
                // 冒号后还有实质内容才算分割成功（避免 "https://..." 被切断）
                if (body.length >= MIN_LEN) return body
            }
        }
        return text.trim()
    }

    // ---------------- 会话界面路径（辅助通道，新版微信可能被屏蔽） ----------------

    private fun handleWindow(event: AccessibilityEvent) {
        // 默认关闭：新版微信 view 树被屏蔽，该通道只会产生 UI 噪声（见 Prefs 注释）
        if (!Prefs.wechatChatScan(this)) return

        val now = System.currentTimeMillis()
        if (now - lastScanAt < SCAN_INTERVAL_MS) return
        lastScanAt = now

        // 窗口切换事件：只关心微信主界面/聊天页
        val cls = event.className?.toString() ?: ""
        if (event.eventType == AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED &&
            !cls.contains("LauncherUI") && !cls.contains("ChattingUI")
        ) return

        val texts = ArrayList<String>()

        // 优先：事件源节点子树（内容变化的最小范围，屏蔽概率最低）
        val src = event.source
        if (src != null) {
            collectChatNodeTexts(src, texts)
        }
        // 后备：活动窗口根节点 / 系统窗口列表
        if (texts.isEmpty()) {
            val root = rootInActiveWindow
            if (root != null && root.packageName?.toString() == PKG_WECHAT) {
                collectChatNodeTexts(root, texts)
            }
            if (texts.isEmpty()) {
                for (w in windows) {
                    val wr = w.root ?: continue
                    if (wr.packageName?.toString() == PKG_WECHAT) {
                        collectChatNodeTexts(wr, texts)
                        if (texts.isNotEmpty()) break
                    }
                }
            }
        }

        val latest = texts.lastOrNull() ?: return

        val key = latest.hashCode().toString()
        if (key == lastCapturedKey) return
        lastCapturedKey = key

        Log.d(TAG, "chat capture: $latest")
        DetectManager.ingest(this, "wechat", latest, "微信会话", event.eventTime)
    }

    private fun collectChatNodeTexts(node: AccessibilityNodeInfo?, out: MutableList<String>) {
        if (node == null) return
        if (node.className?.toString()?.contains("TextView") == true) {
            val t = node.text?.toString()?.trim()
            if (!t.isNullOrBlank() && isMessageLike(t)) out.add(t)
        }
        for (i in 0 until node.childCount) {
            collectChatNodeTexts(node.getChild(i), out)
        }
    }

    private fun isMessageLike(t: String): Boolean {
        if (t.length < MIN_LEN) return false
        if (SKIP_TEXTS.any { t.contains(it) }) return false
        if (TIME_LINE.matcher(t).matches()) return false
        if (DATE_LINE.matcher(t).find()) return false
        return true
    }

    override fun onServiceConnected() {
        super.onServiceConnected()
        Log.i("WeChatAccessibility", "onServiceConnected")
        val info = serviceInfo
        Log.i(
            "WeChatAccessibility",
            "serviceInfo: eventTypes=${info?.eventTypes} " +
                "pkgNames=${info?.packageNames?.joinToString()} " +
                "flags=${info?.flags}"
        )
    }

    override fun onInterrupt() {
        Log.d(TAG, "interrupted")
    }
}
