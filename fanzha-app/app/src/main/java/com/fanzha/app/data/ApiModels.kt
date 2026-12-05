package com.fanzha.app.data

/**
 * 与后端 8001 端口约定的请求/响应模型
 */
data class CheckRequest(
    val content: String,
    val source: String,
    val sender: String,
    val timestamp: Long
)

data class CheckResponse(
    val risk_level: String = "low",   // high / medium / low
    val risk_score: Double = 0.0,
    val reason: String = "",
    val hit_rules: List<String> = emptyList()
)
