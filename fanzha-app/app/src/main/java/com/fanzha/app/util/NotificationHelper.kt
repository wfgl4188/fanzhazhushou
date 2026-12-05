package com.fanzha.app.util

import android.Manifest
import android.app.Activity
import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.provider.Settings
import android.widget.Toast

import androidx.core.app.NotificationCompat
import androidx.core.content.ContextCompat

import com.fanzha.app.MainActivity
import com.fanzha.app.R
import com.fanzha.app.data.Record

/**
 * 通知与权限辅助
 */
object NotificationHelper {

    const val CHANNEL_ALERT = "alert"
    const val CHANNEL_LISTENING = "listening"
    const val NOTIFICATION_ID_ALERT = 1001
    const val NOTIFICATION_ID_LISTENING = 1002

    private fun ensureChannels(context: Context) {
        val nm = context.getSystemService(NotificationManager::class.java)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            nm.createNotificationChannel(
                NotificationChannel(
                    CHANNEL_ALERT,
                    context.getString(R.string.notification_channel_alert),
                    NotificationManager.IMPORTANCE_HIGH
                ).apply { description = context.getString(R.string.notification_channel_alert) }
            )
            nm.createNotificationChannel(
                NotificationChannel(
                    CHANNEL_LISTENING,
                    "监听状态",
                    NotificationManager.IMPORTANCE_LOW
                )
            )
        }
    }

    fun sendAlert(context: Context, record: Record) {
        ensureChannels(context)
        val pi = PendingIntent.getActivity(
            context, 0,
            Intent(context, MainActivity::class.java),
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )
        val title = context.getString(R.string.notification_alert_title) +
                " - " + record.sender.ifBlank { context.getString(R.string.notification_unknown_sender) }
        val content = "${record.content.take(60)}（${record.reason.ifBlank { "风险评分 ${(record.riskScore * 100).toInt()}" }}）"
        val n = NotificationCompat.Builder(context, CHANNEL_ALERT)
            .setSmallIcon(R.drawable.ic_launcher_foreground)
            .setContentTitle(title)
            .setContentText(content)
            .setStyle(NotificationCompat.BigTextStyle().bigText(content))
            .setPriority(NotificationCompat.PRIORITY_MAX)
            .setAutoCancel(true)
            .setContentIntent(pi)
            .build()
        android.util.Log.i("FanzhaAlert", "高危: ${record.sender} / ${record.reason}")
        context.getSystemService(NotificationManager::class.java)
            .notify(NOTIFICATION_ID_ALERT + record.id.toInt(), n)
    }

    fun createListeningNotification(context: Context, running: Boolean): Notification {
        ensureChannels(context)
        val n = NotificationCompat.Builder(context, CHANNEL_LISTENING)
            .setSmallIcon(R.drawable.ic_launcher_foreground)
            .setContentTitle(context.getString(R.string.notification_listening_title))
            .setContentText(context.getString(R.string.notification_listening_text))
            .setOngoing(true)
            .build()
        return n
    }

    fun showListening(context: Context, running: Boolean) {
        ensureChannels(context)
        if (!running) {
            context.getSystemService(NotificationManager::class.java)
                .cancel(NOTIFICATION_ID_LISTENING)
            return
        }
        context.getSystemService(NotificationManager::class.java)
            .notify(NOTIFICATION_ID_LISTENING, createListeningNotification(context, true))
    }

    // ---------- 权限 ----------

    fun hasSms(context: Context) =
        ContextCompat.checkSelfPermission(context, Manifest.permission.READ_SMS) ==
                PackageManager.PERMISSION_GRANTED

    fun hasNotification(context: Context): Boolean =
        Build.VERSION.SDK_INT < 33 ||
                ContextCompat.checkSelfPermission(context, Manifest.permission.POST_NOTIFICATIONS) ==
                PackageManager.PERMISSION_GRANTED

    fun hasOverlay(context: Context): Boolean =
        Build.VERSION.SDK_INT < Build.VERSION_CODES.M || Settings.canDrawOverlays(context)

    fun isAccessibilityEnabled(context: Context, service: Class<*>): Boolean {
        val expected = context.packageName + "/" + service.name
        val enabled = Settings.Secure.getString(
            context.contentResolver,
            Settings.Secure.ENABLED_ACCESSIBILITY_SERVICES
        ) ?: return false
        val splitter = android.text.TextUtils.SimpleStringSplitter(':')
        splitter.setString(enabled)
        while (splitter.hasNext()) {
            if (splitter.next().equals(expected, ignoreCase = true)) return true
        }
        return false
    }

    fun toasts(activities: List<Activity>, message: String) {
        activities.firstOrNull()?.let {
            Toast.makeText(it, message, Toast.LENGTH_SHORT).show()
        }
    }
}
