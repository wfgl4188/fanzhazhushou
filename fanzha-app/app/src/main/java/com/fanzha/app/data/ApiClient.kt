package com.fanzha.app.data

import android.content.Context
import com.fanzha.app.util.Prefs
import okhttp3.OkHttpClient
import okhttp3.logging.HttpLoggingInterceptor
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import java.util.concurrent.TimeUnit

/**
 * Retrofit 客户端（baseUrl 来自设置）
 */
object ApiClient {

    @Volatile
    private var api: ApiService? = null

    fun get(context: Context): ApiService {
        val cached = api
        if (cached != null) return cached
        synchronized(this) {
            api?.let { return it }
            val base = Prefs.serverUrl(context).trimEnd('/') + "/"
            val logging = HttpLoggingInterceptor().apply {
                level = HttpLoggingInterceptor.Level.BASIC
            }
            val client = OkHttpClient.Builder()
                .connectTimeout(10, TimeUnit.SECONDS)
                .readTimeout(20, TimeUnit.SECONDS)
                .addInterceptor(logging)
                .build()
            val service = Retrofit.Builder()
                .baseUrl(base)
                .client(client)
                .addConverterFactory(GsonConverterFactory.create())
                .build()
                .create(ApiService::class.java)
            api = service
            return service
        }
    }

    fun reset() {
        api = null
    }
}
