package com.fanzha.app.data

import androidx.room.Entity
import androidx.room.PrimaryKey

/**
 * 高危预警记录
 */
@Entity(tableName = "records")
data class Record(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val source: String,          // "sms" | "wechat"
    val content: String,
    val sender: String,
    val riskLevel: String,       // high / medium / low
    val riskScore: Double,
    val reason: String,
    val timestamp: Long
)
