package com.fanzha.app.ui

import android.Manifest
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.provider.Settings
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.CompoundButton
import androidx.activity.result.contract.ActivityResultContracts
import androidx.appcompat.app.AlertDialog
import androidx.core.content.ContextCompat
import androidx.fragment.app.Fragment
import com.fanzha.app.MainActivity
import com.fanzha.app.R
import com.fanzha.app.databinding.FragmentHomeBinding
import com.fanzha.app.service.UploadService
import com.fanzha.app.service.WeChatAccessibilityService
import com.fanzha.app.util.NotificationHelper
import com.fanzha.app.util.Prefs

class HomeFragment : Fragment() {

    private var _binding: FragmentHomeBinding? = null
    private val binding get() = _binding!!

    private val smsPermLauncher =
        registerForActivityResult(ActivityResultContracts.RequestPermission()) {
            refreshViews()
        }
    private val notifPermLauncher =
        registerForActivityResult(ActivityResultContracts.RequestPermission()) {
            refreshViews()
        }

    override fun onCreateView(
        inflater: LayoutInflater, container: ViewGroup?, savedInstanceState: Bundle?
    ): View {
        _binding = FragmentHomeBinding.inflate(inflater, container, false)
        return binding.root
    }

    override fun onViewCreated(view: View, savedInstanceState: Bundle?) {
        super.onViewCreated(view, savedInstanceState)

        binding.switchMaster.setOnCheckedChangeListener { _: CompoundButton, checked: Boolean ->
            if (checked) {
                if (!Prefs.consented(requireContext())) {
                    showConsentDialog()
                    binding.switchMaster.isChecked = false
                    return@setOnCheckedChangeListener
                }
            }
            Prefs.set(requireContext(), Prefs.KEY_MASTER, checked)
            (requireActivity() as MainActivity).applyServiceState()
            refreshViews()
        }

        binding.btnConsent.setOnClickListener { showConsentDialog() }
        binding.btnSmsPerm.setOnClickListener {
            smsPermLauncher?.launch(Manifest.permission.READ_SMS)
        }
        binding.btnNotifyPerm.setOnClickListener {
            if (Build.VERSION.SDK_INT >= 33) {
                notifPermLauncher?.launch(Manifest.permission.POST_NOTIFICATIONS)
            } else {
                NotificationHelper.toasts(listOf(requireActivity()), "当前系统版本无需单独授权通知")
            }
        }
        binding.btnA11y.setOnClickListener {
            startActivity(Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS))
        }
        binding.btnOverlay.setOnClickListener {
            if (Build.VERSION.SDK_INT >= 23 && !Settings.canDrawOverlays(requireContext())) {
                startActivity(
                    Intent(
                        Settings.ACTION_MANAGE_OVERLAY_PERMISSION,
                        Uri.parse("package:" + requireContext().packageName)
                    )
                )
            } else {
                NotificationHelper.toasts(listOf(requireActivity()), "悬浮窗权限已开启")
            }
        }
    }

    private fun showConsentDialog() {
        AlertDialog.Builder(requireContext())
            .setTitle(R.string.consent_dialog_title)
            .setMessage(R.string.consent_dialog_message)
            .setPositiveButton(R.string.consent_agree) { _, _ ->
                Prefs.set(requireContext(), Prefs.KEY_CONSENTED, true)
                Prefs.set(requireContext(), Prefs.KEY_MASTER, true)
                (requireActivity() as MainActivity).applyServiceState()
                refreshViews()
            }
            .setNegativeButton(R.string.consent_refuse, null)
            .show()
    }

    fun refreshViews() {
        if (_binding == null) return
        val ctx = requireContext()
        val master = Prefs.master(ctx)
        val sms = Prefs.sms(ctx)
        val wechat = Prefs.wechat(ctx)
        val alert = Prefs.alert(ctx)

        binding.switchMaster.isChecked = master
        binding.tvStatusTitle.text = getString(
            if (master) R.string.status_service_running else R.string.status_service_stopped
        )
        binding.tvStatusDesc.text = if (master) {
            "监听已开启：高危消息将实时预警"
        } else {
            "当前未监听短信与微信消息"
        }
        val channelDetail = "短信:${if (sms) "开" else "关"}  微信:${if (wechat) "开" else "关"}  预警:${if (alert) "开" else "关"}"
        binding.tvStatusDetail.text = when {
            Prefs.isPlaceholderServer(ctx) ->
                "$channelDetail\n⚠ 后端地址未配置，请到「设置」页填写"
            Prefs.needsServerSetup(ctx) ->
                "$channelDetail\n后端地址为模拟器默认值（10.0.2.2 可用），真机使用请到「设置」页修改"
            else -> channelDetail
        }

        val dotColor = if (master) R.color.risk_low else R.color.bg
        binding.viewStatusDot.setBackgroundResource(
            if (master) R.drawable.bg_dot_green else R.drawable.bg_dot_gray
        )

        // 权限状态显示
        binding.btnSmsPerm.text = if (NotificationHelper.hasSms(ctx))
            "短信权限:已授权" else getString(R.string.btn_grant_sms)
        binding.btnNotifyPerm.text = if (NotificationHelper.hasNotification(ctx))
            "通知权限:已授权" else getString(R.string.btn_grant_notify)
        binding.btnA11y.text = if (NotificationHelper.isAccessibilityEnabled(ctx, WeChatAccessibilityService::class.java))
            "无障碍服务:已开启" else getString(R.string.btn_open_accessibility)
        binding.btnOverlay.text = if (NotificationHelper.hasOverlay(ctx))
            "悬浮窗权限:已开启" else getString(R.string.btn_open_overlay)
    }

    override fun onResume() {
        super.onResume()
        refreshViews()
    }

    override fun onDestroyView() {
        super.onDestroyView()
        _binding = null
    }
}
