package com.fanzha.app.ui

import android.graphics.Color
import android.os.Bundle
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.CompoundButton
import androidx.fragment.app.Fragment
import com.fanzha.app.MainActivity
import com.fanzha.app.R
import com.fanzha.app.data.ApiClient
import com.fanzha.app.databinding.FragmentSettingsBinding
import com.fanzha.app.service.DetectManager
import com.fanzha.app.util.NotificationHelper
import com.fanzha.app.util.Prefs
import okhttp3.Call
import okhttp3.Callback
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.Response
import java.io.IOException
import java.util.concurrent.TimeUnit

class SettingsFragment : Fragment() {

    private var _binding: FragmentSettingsBinding? = null
    private val binding get() = _binding!!

    override fun onCreateView(
        inflater: LayoutInflater, container: ViewGroup?, savedInstanceState: Bundle?
    ): View {
        _binding = FragmentSettingsBinding.inflate(inflater, container, false)
        return binding.root
    }

    override fun onViewCreated(view: View, savedInstanceState: Bundle?) {
        super.onViewCreated(view, savedInstanceState)

        binding.etServer.setText(Prefs.serverUrl(requireContext()))
        binding.etToken.setText(Prefs.token(requireContext()))
        binding.etWhitelist.setText(Prefs.whitelist(requireContext()))

        binding.switchSms.isChecked = Prefs.sms(requireContext())
        binding.switchWechat.isChecked = Prefs.wechat(requireContext())
        binding.switchChatScan.isChecked = Prefs.wechatChatScan(requireContext())
        binding.switchAlert.isChecked = Prefs.alert(requireContext())

        val listener = { _: CompoundButton, checked: Boolean ->
            Prefs.set(requireContext(), Prefs.KEY_SMS, checked)
            (requireActivity() as MainActivity).applyServiceState()
        }
        binding.switchSms.setOnCheckedChangeListener(listener)
        binding.switchWechat.setOnCheckedChangeListener { _, checked ->
            Prefs.set(requireContext(), Prefs.KEY_WECHAT, checked)
            (requireActivity() as MainActivity).applyServiceState()
        }
        binding.switchChatScan.setOnCheckedChangeListener { _, checked ->
            Prefs.set(requireContext(), Prefs.KEY_WECHAT_CHAT_SCAN, checked)
        }
        binding.switchAlert.setOnCheckedChangeListener { _, checked ->
            Prefs.set(requireContext(), Prefs.KEY_ALERT, checked)
        }

        binding.btnSave.setOnClickListener {
            val server = binding.etServer.text?.toString()?.trim().orEmpty()
            val token = binding.etToken.text?.toString()?.trim().orEmpty()
            val wl = binding.etWhitelist.text?.toString()?.trim().orEmpty()
            if (server.isEmpty()) {
                NotificationHelper.toasts(
                    listOf(requireActivity()), "请填写后端地址"
                )
                return@setOnClickListener
            }
            if (!server.startsWith("http")) {
                NotificationHelper.toasts(
                    listOf(requireActivity()), "地址需以 http:// 或 https:// 开头"
                )
                return@setOnClickListener
            }
            Prefs.set(requireContext(), Prefs.KEY_SERVER, server)
            Prefs.set(requireContext(), Prefs.KEY_TOKEN, token)
            Prefs.set(requireContext(), Prefs.KEY_WHITELIST, wl)
            Prefs.set(requireContext(), Prefs.KEY_ONBOARDED, true)
            ApiClient.reset()
            NotificationHelper.toasts(listOf(requireActivity()), "已保存并刷新连接")
        }

        binding.btnTestConn.setOnClickListener {
            val server = binding.etServer.text?.toString()?.trim().orEmpty().trimEnd('/')
            if (server.isEmpty()) {
                NotificationHelper.toasts(listOf(requireActivity()), "请先填写后端地址")
                return@setOnClickListener
            }
            if (!server.startsWith("http")) {
                NotificationHelper.toasts(
                    listOf(requireActivity()), "地址需以 http:// 或 https:// 开头"
                )
                return@setOnClickListener
            }
            testConnection(server)
        }

        // 设备端自测：注入一条模拟微信消息，走与真实采集完全相同的
        // DetectManager.ingest -> 上传 -> 后端检测 -> 落库 链路。
        // 用于没有真实微信消息时的端到端验证。
        binding.btnSelfTest.setOnClickListener {
            val content = "【自测】您的银行账户涉嫌洗钱，请立即点击 http://t.cn/selftest " +
                "完成身份验证，否则账户将在2小时内被冻结"
            NotificationHelper.toasts(listOf(requireActivity()), "已注入模拟微信消息，正在上传…")
            DetectManager.ingest(
                requireContext(), "wechat", content, "自测-张三",
                System.currentTimeMillis()
            )
        }
    }

    /** 连通性自检：请求后端 /api/v1/health，结果直接显示在页面上 */
    private fun testConnection(server: String) {
        val url = "$server/api/v1/health"
        binding.btnTestConn.isEnabled = false
        binding.tvConnResult.visibility = View.VISIBLE
        binding.tvConnResult.setTextColor(Color.parseColor("#666666"))
        binding.tvConnResult.text = "正在测试：\n$url"

        val client = OkHttpClient.Builder()
            .connectTimeout(5, TimeUnit.SECONDS)
            .readTimeout(8, TimeUnit.SECONDS)
            .build()
        client.newCall(Request.Builder().url(url).get().build())
            .enqueue(object : Callback {
                override fun onFailure(call: Call, e: IOException) {
                    showConnResult(
                        false,
                        "连接失败\n${e.javaClass.simpleName}: ${e.message}\n\n" +
                            "排查：后端是否已启动 / 地址是否正确 / " +
                            "真机需填电脑局域网 IP 且与电脑同网"
                    )
                }

                override fun onResponse(call: Call, response: Response) {
                    val code = response.code
                    val body = response.body?.string()?.take(300).orEmpty()
                    response.close()
                    if (code in 200..299) {
                        showConnResult(true, "连接成功（HTTP $code）\n$body")
                    } else {
                        showConnResult(false, "服务返回 HTTP $code\n$body")
                    }
                }
            })
    }

    private fun showConnResult(ok: Boolean, msg: String) {
        activity?.runOnUiThread {
            if (_binding == null) return@runOnUiThread
            binding.tvConnResult.text = msg
            binding.tvConnResult.setTextColor(
                Color.parseColor(if (ok) "#2E7D32" else "#C62828")
            )
            binding.tvConnResult.visibility = View.VISIBLE
            binding.btnTestConn.isEnabled = true
        }
    }

    override fun onResume() {
        super.onResume()
        if (_binding != null) {
            binding.switchSms.isChecked = Prefs.sms(requireContext())
            binding.switchWechat.isChecked = Prefs.wechat(requireContext())
            binding.switchChatScan.isChecked = Prefs.wechatChatScan(requireContext())
            binding.switchAlert.isChecked = Prefs.alert(requireContext())
        }
    }

    override fun onDestroyView() {
        super.onDestroyView()
        _binding = null
    }
}
