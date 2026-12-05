package com.fanzha.app.service

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.provider.Telephony
import android.telephony.SmsMessage

/**
 * 短信接收广播：在总开关+短信通道开启时采集新短信
 */
class SmsReceiver : BroadcastReceiver() {

    override fun onReceive(context: Context, intent: Intent) {
        if (intent.action != Telephony.Sms.Intents.SMS_RECEIVED_ACTION) return

        val messages = Telephony.Sms.Intents.getMessagesFromIntent(intent) ?: return
        if (messages.isEmpty()) return

        val sb = StringBuilder()
        var sender = ""
        for (m in messages) {
            if (sender.isEmpty()) sender = m.originatingAddress ?: ""
            sb.append(m.messageBody ?: "")
        }
        DetectManager.ingest(
            context = context,
            source = "sms",
            content = sb.toString(),
            sender = sender,
            timestamp = System.currentTimeMillis()
        )
    }
}
