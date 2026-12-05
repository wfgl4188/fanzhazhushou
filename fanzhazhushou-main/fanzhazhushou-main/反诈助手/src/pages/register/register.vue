<template>
  <view class="register-page page safe-area-bottom">

    <view class="hero-card card">
      <view class="shield-wrap">
        <view class="shield-core">+</view>
      </view>
      <text class="brand-title">完善资料</text>
      <text class="brand-subtitle">加入AI智能反诈助手</text>
      <text class="brand-desc">填写基本信息后自动创建账号。已注册过？去登录即可找回。</text>
    </view>

    <view class="form-card card">
      <view class="form-group">
        <text class="form-label">昵称</text>
        <input
          class="form-input"
          v-model="form.nickname"
          placeholder="怎么称呼你？"
          placeholder-style="color:#bcc4d2"
          maxlength="20"
        />
      </view>

      <view class="form-group">
        <text class="form-label">邮箱（可选）</text>
        <input
          class="form-input"
          v-model="form.email"
          placeholder="用于找回账号"
          placeholder-style="color:#bcc4d2"
          type="text"
          maxlength="40"
        />
      </view>

      <view class="form-group">
        <text class="form-label">手机号（可选）</text>
        <input
          class="form-input"
          v-model="form.phone"
          placeholder="用于安全提醒"
          placeholder-style="color:#bcc4d2"
          type="text"
          maxlength="11"
        />
      </view>

      <view class="agreement-row">
        <view class="checkbox-dot" :class="{ checked: agreed }" @tap="agreed = !agreed"></view>
        <text class="agreement-text">
          注册即表示同意
          <text class="agreement-link">《用户服务协议》</text>
          和
          <text class="agreement-link">《隐私政策》</text>
        </text>
      </view>

      <button class="primary-btn register-btn" :class="{ disabled: !canRegister || registering }" @tap="handleRegister">
        {{ registering ? '注册中…' : '微信一键注册' }}
      </button>

      <view class="dev-section">
        <view class="dev-divider"><text class="dev-divider-text">开发环境</text></view>
        <button class="ghost-btn dev-register-btn" :class="{ disabled: !canRegister || registering }" @tap="handleDevRegister">
          {{ registering ? '注册中…' : '开发测试注册（不调用微信）' }}
        </button>
      </view>

      <view class="form-footer">
        <text class="footer-text">已有账号？</text>
        <text class="footer-link" @tap="goLogin">去登录</text>
      </view>
    </view>

    <view class="notice-row">
      <text class="notice-dot">●</text>
      <text class="notice-text">信息将安全存储在后端服务器。身份模式可在后续选择。</text>
    </view>

  </view>
</template>

<script>
import { doLogin, doDevLogin, getStoredRole, setStoredUser } from '../../utils/auth.js'

export default {
  name: 'RegisterPage',
  data() {
    return {
      form: {
        nickname: '',
        email: '',
        phone: ''
      },
      agreed: false,
      registering: false
    }
  },
  computed: {
    canRegister() {
      return Boolean(this.form.nickname.trim()) && this.agreed
    }
  },
  methods: {
    /** 微信一键注册 — wx.login → 后端自动创建用户 */
    async handleRegister() {
      if (!this.canRegister || this.registering) return
      this.registering = true
      uni.showLoading({ title: '注册中', mask: true })

      try {
        const userInfo = this.buildUserInfo()
        const { user } = await doLogin(userInfo)
        this.finishRegister(user)
      } catch (err) {
        uni.hideLoading()
        uni.showToast({ title: err.message || '注册失败', icon: 'none' })
      } finally {
        this.registering = false
      }
    },

    /** 开发测试注册 — 使用邮箱/手机号作为固定标识 */
    async handleDevRegister() {
      if (!this.canRegister || this.registering) return
      this.registering = true
      uni.showLoading({ title: '注册中', mask: true })

      // 使用邮箱或手机号作为 code 标识；都没有则用昵称
      const code = this.form.email || this.form.phone || this.form.nickname

      try {
        const userInfo = this.buildUserInfo()
        const { user } = await doDevLogin(code, userInfo)
        this.finishRegister(user)
      } catch (err) {
        uni.hideLoading()
        uni.showToast({ title: err.message || '注册失败', icon: 'none' })
      } finally {
        this.registering = false
      }
    },

    buildUserInfo() {
      const info = {}
      if (this.form.nickname.trim()) info.nickname = this.form.nickname.trim()
      if (this.form.email.trim()) info.email = this.form.email.trim()
      if (this.form.phone.trim()) info.phone = this.form.phone.trim()
      return info
    },

    finishRegister(user) {
      uni.hideLoading()
      if (user) {
        setStoredUser(user)
      }
      uni.showToast({ title: '注册成功', icon: 'success' })
      setTimeout(() => {
        const nextUrl = getStoredRole() ? '/pages/index/index' : '/pages/role/role'
        uni.reLaunch({ url: nextUrl })
      }, 600)
    },

    goLogin() {
      uni.navigateBack()
    }
  }
}
</script>

<style scoped>
.register-page {
  display: flex;
  flex-direction: column;
  gap: 28rpx;
  background: linear-gradient(180deg, #eef6ff 0%, #f6f8fc 48%, #ffffff 100%);
}

.hero-card {
  margin-top: 24rpx;
  padding: 44rpx 36rpx;
  text-align: center;
}

.shield-wrap {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 168rpx;
  height: 168rpx;
  margin: 4rpx auto 30rpx;
  border-radius: 54rpx;
  background: linear-gradient(180deg, #e9f2ff, #ffffff);
  box-shadow: inset 0 -10rpx 24rpx rgba(22, 119, 255, 0.08);
}

.shield-core {
  width: 112rpx;
  height: 112rpx;
  border-radius: 36rpx;
  background: linear-gradient(135deg, #22a56f, #4cd98b);
  color: #ffffff;
  font-size: 58rpx;
  line-height: 112rpx;
  text-align: center;
  font-weight: 900;
}

.brand-title,
.brand-subtitle,
.brand-desc {
  display: block;
}

.brand-title {
  color: #172033;
  font-size: 46rpx;
  font-weight: 900;
}

.brand-subtitle {
  margin-top: 12rpx;
  color: #22a56f;
  font-size: 30rpx;
  font-weight: 700;
}

.brand-desc {
  margin-top: 22rpx;
  color: #647089;
  font-size: 27rpx;
  line-height: 1.7;
}

/* ---------- form card ---------- */
.form-card {
  padding: 40rpx 36rpx;
}

.form-group {
  position: relative;
  margin-bottom: 28rpx;
}

.form-label {
  display: block;
  margin-bottom: 12rpx;
  color: #172033;
  font-size: 28rpx;
  font-weight: 700;
}

.form-input {
  width: 100%;
  height: 96rpx;
  padding: 0 28rpx;
  border-radius: 22rpx;
  background: #f4f7fc;
  color: #172033;
  font-size: 28rpx;
  line-height: 96rpx;
}

/* ---------- agreement ---------- */
.agreement-row {
  display: flex;
  align-items: flex-start;
  gap: 14rpx;
  margin-bottom: 30rpx;
}

.checkbox-dot {
  width: 36rpx;
  height: 36rpx;
  flex: 0 0 36rpx;
  margin-top: 2rpx;
  border-radius: 10rpx;
  background: #e3e9f2;
  transition: background 0.2s;
}

.checkbox-dot.checked {
  background: #22a56f;
  position: relative;
}

.checkbox-dot.checked::after {
  content: '';
  position: absolute;
  left: 12rpx;
  top: 6rpx;
  width: 10rpx;
  height: 18rpx;
  border-right: 3rpx solid #ffffff;
  border-bottom: 3rpx solid #ffffff;
  transform: rotate(45deg);
}

.agreement-text {
  flex: 1;
  color: #7a8499;
  font-size: 24rpx;
  line-height: 1.6;
}

.agreement-link {
  color: #1677ff;
}

/* ---------- buttons ---------- */
.register-btn {
  width: 100%;
}

.register-btn.disabled {
  opacity: 0.45;
  box-shadow: none;
}

.dev-section {
  margin-top: 18rpx;
}

.dev-divider {
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 18rpx;
}

.dev-divider::before,
.dev-divider::after {
  content: '';
  flex: 1;
  height: 2rpx;
  background: #e5ebf3;
}

.dev-divider-text {
  padding: 0 20rpx;
  color: #a0aec0;
  font-size: 22rpx;
}

.dev-register-btn {
  width: 100%;
}

.dev-register-btn.disabled {
  opacity: 0.45;
}

/* ---------- footer ---------- */
.form-footer {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6rpx;
  margin-top: 28rpx;
}

.footer-text {
  color: #7a8499;
  font-size: 26rpx;
}

.footer-link {
  color: #1677ff;
  font-size: 26rpx;
  font-weight: 700;
}

/* ---------- notice ---------- */
.notice-row {
  display: flex;
  align-items: flex-start;
  gap: 12rpx;
  padding: 0 10rpx;
}

.notice-dot {
  color: #22a56f;
  font-size: 20rpx;
  line-height: 42rpx;
}

.notice-text {
  flex: 1;
  color: #8a94a8;
  font-size: 24rpx;
  line-height: 1.7;
}
</style>
