package com.fanzha.app.service

import android.app.Service
import android.content.Intent
import android.os.IBinder
import com.fanzha.app.service.DetectManager
import com.fanzha.app.util.NotificationHelper

/**
 * 前台监听服务：在总开关开启时显示"监听中"常驻通知，保持采集前台存活
 */
class UploadService : Service() {

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        startForeground(
            NotificationHelper.NOTIFICATION_ID_LISTENING,
            NotificationHelper.createListeningNotification(this, true)
        )
        // 服务拉起时把上次失败积压的消息补传一次
        DetectManager.retryPending(this)
        return START_STICKY
    }

    override fun onDestroy() {
        super.onDestroy()
    }
}
