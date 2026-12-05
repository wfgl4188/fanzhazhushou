<template>
  <view class="login-page page safe-area-bottom" :class="uiModeClass">
    <view class="hero-card card">
      <view class="shield-wrap">
        <view class="shield-core">✓</view>
      </view>
      <text class="brand-title">AI智能反诈助手</text>
      <text class="brand-subtitle">识别风险 · 守护安全</text>
      <text class="brand-desc">登录后可使用图片、音频、视频、文本风险识别，以及 AI 反诈咨询。</text>
    </view>

    <view class="login-card card">
      <text class="card-title">登录</text>
      <text class="card-desc">首次登录将自动创建账号。已在其他设备登录过？用同一微信扫码即可找回。</text>

      <!-- 微信一键登录 -->
      <button class="primary-btn wechat-btn" :disabled="loggingIn" @tap="handleWechatLogin">
        {{ loggingIn ? '登录中…' : '微信一键登录' }}
      </button>

      <!-- 模拟体验 -->
      <button class="ghost-btn skip-btn" @tap="handleDevLogin">开发测试登录（不调用微信）</button>

      <view class="dev-section">
        <view class="dev-divider"><text class="dev-divider-text">开发环境 — 固定账号测试</text></view>
        <view class="form-group">
          <text class="form-label">邮箱 / 手机号（作为账号标识）</text>
          <input
            class="form-input"
            v-model="devAccount"
            placeholder="同一标识每次登录为同一账号"
            placeholder-style="color:#bcc4d2"
            type="text"
            maxlength="40"
          />
        </view>
        <view class="form-group">
          <text class="form-label">昵称（可选）</text>
          <input
            class="form-input"
            v-model="devNickname"
            placeholder="设置或更新你的昵称"
            placeholder-style="color:#bcc4d2"
            type="text"
            maxlength="20"
          />
        </view>
        <button class="primary-btn dev-login-btn" :class="{ disabled: !devAccount.trim() || loggingIn }" @tap="handleDevAccountLogin">
          {{ loggingIn ? '登录中…' : '固定账号登录' }}
        </button>
      </view>

      <view class="login-links">
        <text class="link-item" @tap="goRegister">完善资料</text>
      </view>
    </view>

    <view class="notice-row">
      <text class="notice-dot">●</text>
      <text class="notice-text">登录即表示同意《用户服务协议》和《隐私政策》。身份模式可在"我的"中切换。</text>
    </view>
  </view>
</template>

<script>
import { doLogin, doDevLogin, getStoredRole, setStoredUser } from '../../utils/auth.js'
import { TOKEN_STORAGE_KEY } from '../../common/config.js'

export default {
  name: 'LoginPage',
  data() {
    return {
      devAccount: '',
      devNickname: '',
      loggingIn: false
    }
  },
  methods: {
    /** 微信一键登录 — 调用 wx.login 获取 code → 后端自动创建/匹配用户 */
    async handleWechatLogin() {
      if (this.loggingIn) return
      this.loggingIn = true
      uni.showLoading({ title: '登录中', mask: true })

      try {
        const { user } = await doLogin()
        this.finishLogin(user)
      } catch (err) {
        uni.hideLoading()
        uni.showToast({ title: err.message || '登录失败', icon: 'none' })
      } finally {
        this.loggingIn = false
      }
    },

    /** 开发测试登录 — 不调用微信，使用固定标识模拟 */
    async handleDevLogin() {
      if (this.loggingIn) return
      this.loggingIn = true
      uni.showLoading({ title: '登录中', mask: true })

      try {
        const { user } = await doDevLogin('dev_test_user', { nickname: '体验用户' })
        this.finishLogin(user)
      } catch (err) {
        uni.hideLoading()
        uni.showToast({ title: err.message || '登录失败', icon: 'none' })
      } finally {
        this.loggingIn = false
      }
    },

    /** 固定账号登录 — 使用邮箱/手机号作为唯一标识，相同值即同一用户 */
    async handleDevAccountLogin() {
      if (this.loggingIn || !this.devAccount.trim()) return
      this.loggingIn = true
      uni.showLoading({ title: '登录中', mask: true })

      const userInfo = {}
      if (this.devNickname.trim()) {
        userInfo.nickname = this.devNickname.trim()
      }
      // 根据输入判断是邮箱还是手机号，传递给后端
      const account = this.devAccount.trim()
      if (account.includes('@')) {
        userInfo.email = account
      } else if (/^1[3-9]\d{9}$/.test(account)) {
        userInfo.phone = account
      }

      try {
        const { user } = await doDevLogin(account, userInfo)
        this.finishLogin(user)
      } catch (err) {
        uni.hideLoading()
        uni.showToast({ title: err.message || '登录失败', icon: 'none' })
      } finally {
        this.loggingIn = false
      }
    },

    /** 登录成功后统一处理 */
    finishLogin(user) {
      uni.hideLoading()
      // setStoredUser 已在 authApi.login 中由 api.js 自动完成；
      // 这里再确认一次确保缓存写入
      if (user) {
        setStoredUser(user)
      }
      uni.showToast({ title: '登录成功', icon: 'success' })
      const nextUrl = getStoredRole() ? '/pages/index/index' : '/pages/role/role'
      setTimeout(() => {
        uni.reLaunch({ url: nextUrl })
      }, 500)
    },

    goRegister() {
      uni.navigateTo({ url: '/pages/register/register' })
    }
  }
}
</script>

<style scoped>
.login-page {
  display: flex;
  flex-direction: column;
  gap: 28rpx;
  background: linear-gradient(180deg, #eef6ff 0%, #f6f8fc 48%, #ffffff 100%);
}

.hero-card,
.login-card {
  padding: 44rpx 36rpx;
}

.hero-card {
  margin-top: 24rpx;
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
  background: linear-gradient(135deg, #1677ff, #6b8cff);
  color: #ffffff;
  font-size: 58rpx;
  line-height: 112rpx;
  text-align: center;
  font-weight: 900;
}

.brand-title,
.brand-subtitle,
.brand-desc,
.card-title,
.card-desc,
.notice-text {
  display: block;
}

.brand-title {
  color: #172033;
  font-size: 46rpx;
  font-weight: 900;
}

.brand-subtitle {
  margin-top: 12rpx;
  color: #1677ff;
  font-size: 30rpx;
  font-weight: 700;
}

.brand-desc {
  margin-top: 22rpx;
  color: #647089;
  font-size: 27rpx;
  line-height: 1.7;
}

.card-title {
  color: #172033;
  font-size: 34rpx;
  font-weight: 900;
}

.card-desc {
  margin-top: 12rpx;
  margin-bottom: 28rpx;
  color: #7a8499;
  font-size: 26rpx;
  line-height: 1.6;
}

/* ---------- wechat login button ---------- */
.wechat-btn {
  margin-bottom: 18rpx;
  background: linear-gradient(135deg, #07c160, #06ad56);
  box-shadow: 0 18rpx 36rpx rgba(7, 193, 96, 0.22);
}

.skip-btn {
  margin-bottom: 28rpx;
}

/* ---------- dev section ---------- */
.dev-section {
  padding-top: 10rpx;
}

.dev-divider {
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 24rpx;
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

.form-group {
  position: relative;
  margin-bottom: 24rpx;
}

.form-label {
  display: block;
  margin-bottom: 12rpx;
  color: #34405a;
  font-size: 26rpx;
  font-weight: 700;
}

.form-input {
  width: 100%;
  height: 94rpx;
  padding: 0 28rpx;
  border: 2rpx solid #e5ebf3;
  border-radius: 24rpx;
  background: #f8fbff;
  color: #172033;
  font-size: 28rpx;
}

.dev-login-btn {
  margin-top: 4rpx;
}

.dev-login-btn.disabled {
  opacity: 0.45;
}

/* ---------- links ---------- */
.login-links {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 20rpx;
  margin-top: 30rpx;
}

.link-item {
  color: #2868d8;
  font-size: 26rpx;
  font-weight: 600;
}

/* ---------- notice ---------- */
.notice-row {
  display: flex;
  align-items: flex-start;
  gap: 12rpx;
  padding: 0 10rpx;
}

.notice-dot {
  color: #1677ff;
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
