package com.fanzha.app.util

import android.content.Context
import android.content.SharedPreferences

/**
 * 开关与配置存储（SharedPreferences 简化实现）
 */
object Prefs {
    private const val NAME = "fanzha_prefs"
    private fun sp(ctx: Context): SharedPreferences =
        ctx.getSharedPreferences(NAME, Context.MODE_PRIVATE)

    // ---- 开关 ----
    const val KEY_MASTER = "master_enabled"
    const val KEY_SMS = "sms_enabled"
    const val KEY_WECHAT = "wechat_enabled"
    /**
     * 微信「会话界面」抓取开关，默认关闭。
     * 微信 8.0.5x+ 对无障碍返回空 view 树（实测 8.0.69 拿不到消息正文），
     * 该通道只能抓到「正在加载」「删除该聊天」等 UI 噪声，默认关闭避免脏数据入库。
     * 旧版微信用户可在设置页手动打开。
     */
    const val KEY_WECHAT_CHAT_SCAN = "wechat_chat_scan"
    const val KEY_ALERT = "alert_enabled"
    const val KEY_CONSENTED = "consented"

    // ---- 网络 ----
    const val KEY_SERVER = "server_url"
    const val KEY_TOKEN = "token"
    // 首次配置引导（未配置后端地址时提示用户去设置页）
    const val KEY_ONBOARDED = "onboarded"

    /**
     * 默认后端地址。
     * 10.0.2.2 是 Android 模拟器访问宿主机的固定地址，换网/换 Wi-Fi 都不会变，
     * 因此作为出厂默认值可让模拟器开箱即用；真机上该地址无效，需到设置页改为主机局域网 IP。
     */
    const val DEFAULT_SERVER = "http://10.0.2.2:8001"

    /** 老版本遗留的出厂占位地址，遇到等同未配置 */
    private const val LEGACY_PLACEHOLDER = "http://192.168.1.100:8001"

    // 上传失败重试队列（JSON，见 DetectManager）
    const val KEY_RETRY_QUEUE = "retry_queue"

    // ---- 过滤 ----
    const val KEY_WHITELIST = "target_whitelist"      // 联系人/会话白名单（逗号分隔）
    const val KEY_NIGHT_START = "night_start"         // "22:00"
    const val KEY_NIGHT_END = "night_end"             // "07:00"

    fun master(ctx: Context) = sp(ctx).getBoolean(KEY_MASTER, false)
    fun sms(ctx: Context) = sp(ctx).getBoolean(KEY_SMS, false)
    fun wechat(ctx: Context) = sp(ctx).getBoolean(KEY_WECHAT, false)
    /** 会话界面抓取，默认关闭（详见常量注释） */
    fun wechatChatScan(ctx: Context) = sp(ctx).getBoolean(KEY_WECHAT_CHAT_SCAN, false)
    fun alert(ctx: Context) = sp(ctx).getBoolean(KEY_ALERT, true)
    fun consented(ctx: Context) = sp(ctx).getBoolean(KEY_CONSENTED, false)

    fun serverUrl(ctx: Context) =
        sp(ctx).getString(KEY_SERVER, DEFAULT_SERVER)!!

    fun token(ctx: Context) = sp(ctx).getString(KEY_TOKEN, "")!!
    fun whitelist(ctx: Context) = sp(ctx).getString(KEY_WHITELIST, "")!!
    fun onboarded(ctx: Context) = sp(ctx).getBoolean(KEY_ONBOARDED, false)

    /**
     * 后端地址仍为出厂默认值（或空白）=> 需要引导用户确认/配置。
     * 模拟器上 10.0.2.2 可直接用；真机必须改成局域网 IP，所以一律提示一次。
     */
    fun needsServerSetup(ctx: Context): Boolean {
        val url = serverUrl(ctx).trim()
        return url.isBlank() || url == DEFAULT_SERVER || url == LEGACY_PLACEHOLDER
    }

    /**
     * 地址是「真正不可用」的占位值（空白/旧出厂占位）=> 首页持续警告。
     * 注意与 needsServerSetup 区分：10.0.2.2 在模拟器上完全可用，
     * 首页不应持续显示"后端地址未配置"造成误报。
     */
    fun isPlaceholderServer(ctx: Context): Boolean {
        val url = serverUrl(ctx).trim()
        return url.isBlank() || url == LEGACY_PLACEHOLDER
    }

    fun retryQueue(ctx: Context) = sp(ctx).getString(KEY_RETRY_QUEUE, "")!!

    fun set(ctx: Context, key: String, value: Boolean) =
        sp(ctx).edit().putBoolean(key, value).apply()

    fun set(ctx: Context, key: String, value: String) =
        sp(ctx).edit().putString(key, value).apply()

    /** 任一采集通道在总开关打开时是否处于激活 */
    fun anyChannelActive(ctx: Context): Boolean {
        val master = master(ctx)
        return if (!master) false else (sms(ctx) || wechat(ctx))
    }
}
