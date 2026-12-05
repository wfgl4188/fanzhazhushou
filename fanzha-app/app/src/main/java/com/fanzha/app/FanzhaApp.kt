package com.fanzha.app

import android.app.Application
import com.fanzha.app.data.AppDatabase

/**
 * 反诈守护 App 入口
 */
class FanzhaApp : Application() {
    val database: AppDatabase by lazy { AppDatabase.get(this) }
}
