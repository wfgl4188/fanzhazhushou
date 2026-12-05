package com.fanzha.app

import android.content.Intent
import android.os.Bundle
import android.widget.Toast
import androidx.appcompat.app.AlertDialog
import androidx.appcompat.app.AppCompatActivity
import androidx.fragment.app.Fragment
import com.fanzha.app.service.UploadService
import com.fanzha.app.ui.HomeFragment
import com.fanzha.app.ui.RecordsFragment
import com.fanzha.app.ui.SettingsFragment
import com.fanzha.app.util.Prefs
import com.google.android.material.bottomnavigation.BottomNavigationView

class MainActivity : AppCompatActivity() {

    private val home = HomeFragment()
    private val records = RecordsFragment()
    private val settings = SettingsFragment()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        val nav = findViewById<BottomNavigationView>(R.id.bottom_nav)
        nav.setOnItemSelectedListener { item ->
            when (item.itemId) {
                R.id.nav_home -> switchTo(home)
                R.id.nav_records -> {
                    records.refreshFromDb()
                    switchTo(records)
                }
                R.id.nav_settings -> switchTo(settings)
            }
            true
        }
        // 默认首页
        if (savedInstanceState == null) {
            switchTo(home)
        } else {
            val current = supportFragmentManager.findFragmentById(R.id.container)
            if (current is HomeFragment || current == null) switchTo(home)
        }
        applyServiceState()
        maybeShowSetupGuide()
    }

    /**
     * 后端地址仍是出厂默认值时引导用户确认/配置。
     * 只提示一次（onboarded），避免每次启动打扰。
     */
    private fun maybeShowSetupGuide() {
        if (!Prefs.needsServerSetup(this) || Prefs.onboarded(this)) return
        Prefs.set(this, Prefs.KEY_ONBOARDED, true)
        AlertDialog.Builder(this)
            .setTitle("请确认后端地址")
            .setMessage(
                "当前后端地址：\n${Prefs.serverUrl(this)}\n\n" +
                    "• 模拟器上测试：10.0.2.2 即宿主机，可直接用。\n" +
                    "• 真机上使用：必须改为电脑的局域网 IP，例如 http://192.168.1.20:8001\n\n" +
                    "地址不通时消息会进入失败重试队列，无法上传检测。"
            )
            .setPositiveButton("去设置") { _, _ ->
                findViewById<BottomNavigationView>(R.id.bottom_nav).selectedItemId = R.id.nav_settings
            }
            .setNegativeButton("保持当前") { _, _ ->
                Toast.makeText(this, "可在「设置」页随时修改后端地址", Toast.LENGTH_LONG).show()
            }
            .setCancelable(false)
            .show()
    }

    private fun switchTo(fragment: Fragment) {
        supportFragmentManager.beginTransaction()
            .replace(R.id.container, fragment)
            .commit()
    }

    /** 任一采集通道激活时启动前台监听服务；全关时停止 */
    fun applyServiceState() {
        val active = Prefs.anyChannelActive(this)
        if (active) {
            startService(Intent(this, UploadService::class.java))
        } else {
            stopService(Intent(this, UploadService::class.java))
        }
    }

    override fun onResume() {
        super.onResume()
        home.refreshViews()
        applyServiceState()
    }
}
