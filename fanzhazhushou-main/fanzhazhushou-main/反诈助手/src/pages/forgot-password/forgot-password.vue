<template>
  <view class="forgot-page page safe-area-bottom">

    <view class="hero-card card">
      <view class="shield-wrap">
        <view class="shield-core">?</view>
      </view>
      <text class="brand-title">找回账号</text>
      <text class="brand-subtitle">账号与微信绑定</text>
      <text class="brand-desc">你的账号与微信身份绑定。只需使用同一微信登录，即可自动找回原账号数据。</text>
    </view>

    <view class="info-card card">
      <view class="info-row">
        <text class="info-label">为什么不需要密码？</text>
        <text class="info-value">本小程序使用微信身份认证，无需单独设置密码。同一微信号登录即为同一账号，数据不会丢失。</text>
      </view>

      <view class="info-divider"></view>

      <view class="info-row">
        <text class="info-label">换了微信号？</text>
        <text class="info-value">如果更换了微信，请在登录页使用原微信扫码，或联系客服协助迁移数据。</text>
      </view>

      <view class="info-divider"></view>

      <view class="info-row">
        <text class="info-label">开发测试环境</text>
        <text class="info-value">在开发环境中，使用相同的邮箱/手机号作为账号标识登录，即可回到同一账号。</text>
      </view>
    </view>

    <button class="primary-btn" @tap="goLogin">返回登录</button>

    <view class="notice-row">
      <text class="notice-dot">●</text>
      <text class="notice-text">如果仍无法找回，请联系客服获取帮助。</text>
    </view>

  </view>
</template>

<script>
export default {
  name: 'ForgotPasswordPage',
  methods: {
    goLogin() {
      uni.reLaunch({ url: '/pages/login/login' })
    }
  }
}
</script>

<style scoped>
.forgot-page {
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
  background: linear-gradient(135deg, #f0a040, #f7c860);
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
  color: #f0a040;
  font-size: 30rpx;
  font-weight: 700;
}

.brand-desc {
  margin-top: 22rpx;
  color: #647089;
  font-size: 27rpx;
  line-height: 1.7;
}

/* ---------- info card ---------- */
.info-card {
  padding: 36rpx;
}

.info-row {
  padding: 14rpx 0;
}

.info-label,
.info-value {
  display: block;
}

.info-label {
  color: #172033;
  font-size: 28rpx;
  font-weight: 800;
  margin-bottom: 10rpx;
}

.info-value {
  color: #647089;
  font-size: 26rpx;
  line-height: 1.65;
}

.info-divider {
  height: 2rpx;
  background: #eef2f7;
  margin: 10rpx 0;
}

/* ---------- notice ---------- */
.notice-row {
  display: flex;
  align-items: flex-start;
  gap: 12rpx;
  padding: 0 10rpx;
}

.notice-dot {
  color: #f0a040;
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
