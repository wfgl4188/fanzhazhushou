package com.fanzha.app.data

import retrofit2.http.Body
import retrofit2.http.POST

interface ApiService {
    @POST("api/fraud/message/check")
    suspend fun checkMessage(@Body request: CheckRequest): CheckResponse
}
