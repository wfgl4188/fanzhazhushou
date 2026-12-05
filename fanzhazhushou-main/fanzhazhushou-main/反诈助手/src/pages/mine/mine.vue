<template>
  <view class="mine-page safe-area-bottom" :class="uiModeClass">
    <view class="mine-glow glow-blue"></view>
    <view class="mine-glow glow-green"></view>

    <view class="mine-header">
      <view class="header-copy">
        <text class="page-title">我的</text>
        <text class="page-subtitle">管理账号、记录和安全偏好</text>
      </view>
      <button class="setting-shortcut" @tap="handleMenu({ title: '设置', action: 'toast' })">
        <image class="setting-shortcut-icon" src="/static/images/setting.svg" mode="aspectFit" />
      </button>
    </view>

    <view class="profile-card" @tap="editProfile">
      <image class="avatar" :src="user.avatarUrl" mode="aspectFill" />
      <view class="profile-main">
        <view class="name-row">
          <text class="nickname">{{ user.nickName }}</text>
          <text class="role-tag">{{ currentRole.title }}</text>
        </view>
        <text class="profile-desc">{{ currentRole.desc }}</text>
      </view>
      <text class="profile-edit-hint">编辑</text>
    </view>

    <view class="stats-card">
      <view v-for="stat in stats" :key="stat.label" class="stat-item">
        <text class="stat-value">{{ stat.value }}</text>
        <text class="stat-label">{{ stat.label }}</text>
      </view>
    </view>

    <view class="section-head">
      <text class="section-title-text">我的安全资产</text>
      <text class="section-subtitle">常用记录与个人内容</text>
    </view>

    <view class="quick-grid">
      <view class="quick-card" @tap="handleMenu({ title: '分析记录', action: 'record' })">
        <image class="quick-icon" src="/static/images/mine-record.svg" mode="aspectFit" />
        <text class="quick-title">分析记录</text>
        <text class="quick-desc">查看检测历史</text>
      </view>
      <view class="quick-card" @tap="handleMenu({ title: '收藏案例', action: 'toast' })">
        <image class="quick-icon" src="/static/images/favorite.svg" mode="aspectFit" />
        <text class="quick-title">收藏案例</text>
        <text class="quick-desc">重点反复看</text>
      </view>
      <view class="quick-card" @tap="handleMenu({ title: '学习记录', action: 'toast' })">
        <image class="quick-icon" src="/static/images/learn-record.svg" mode="aspectFit" />
        <text class="quick-title">学习记录</text>
        <text class="quick-desc">掌握学习进度</text>
      </view>
    </view>

    <view class="identity-card" @tap="handleMenu({ title: '身份切换', action: 'role' })">
      <view class="identity-left">
        <image class="identity-icon" src="/static/images/switch-role.svg" mode="aspectFit" />
        <view class="identity-copy">
          <text class="identity-title">身份切换</text>
          <text class="identity-desc">当前为{{ currentRole.title }}，可切换老人或监护模式。</text>
        </view>
      </view>
      <text class="identity-action">切换</text>
    </view>

    <view class="menu-card">
      <view v-for="item in menuItems" :key="item.title" class="menu-item" @tap="handleMenu(item)">
        <image class="menu-icon" :src="item.icon" mode="aspectFit" />
        <view class="menu-copy">
          <text class="menu-title">{{ item.title }}</text>
          <text class="menu-desc">{{ item.desc }}</text>
        </view>
        <image class="menu-arrow" src="/static/images/back.svg" mode="aspectFit" />
      </view>
    </view>
  </view>
</template>

<script>
import { ROLE_OPTIONS, getStoredRole, getStoredUser, logout } from '../../utils/auth.js'
import { userApi } from '../../common/api.js'

export default {
  name: 'MinePage',
  data() {
    return {
      user: { nickName: '微信用户', avatarUrl: '/static/logo.png' },
      role: 'normal',
      profileStats: null,
      menuItems: [
        { title: '分析记录', desc: '查看图片、文本、音视频检测结果', icon: '/static/images/mine-record.svg', action: 'record' },
        { title: '收藏案例', desc: '管理已收藏的诈骗案例', icon: '/static/images/favorite.svg', action: 'toast' },
        { title: '学习记录', desc: '查看课程学习和答题训练进度', icon: '/static/images/learn-record.svg', action: 'toast' },
        { title: '设置', desc: '通知、隐私和通用设置', icon: '/static/images/setting.svg', action: 'toast' },
        { title: '身份切换', desc: '切换普通、老年或监护模式', icon: '/static/images/switch-role.svg', action: 'role' },
        { title: '退出登录', desc: '退出当前账号并返回登录页', icon: '/static/images/back.svg', action: 'logout' }
      ]
    }
  },
  computed: {
    currentRole() {
      return ROLE_OPTIONS.find((item) => item.key === this.role) || ROLE_OPTIONS[0]
    },
    stats() {
      const s = this.profileStats
      if (s) {
        return [
          { label: '分析记录', value: s.detectionCount || 0 },
          { label: '高风险', value: s.highRiskCount || 0 },
          { label: '已学习', value: s.learnedCount || 0 }
        ]
      }
      return [
        { label: '分析记录', value: 0 },
        { label: '高风险', value: 0 },
        { label: '已学习', value: 0 }
      ]
    }
  },
  onShow() {
    this.role = getStoredRole() || 'normal'
    this.loadProfile()
  },
  methods: {
    async loadProfile() {
      try {
        const data = await userApi.profile({ silent: true })
        if (data && data.user) {
          this.user = data.user
        }
        if (data && data.stats) {
          this.profileStats = data.stats
        }
      } catch (_e) {
        // 网络异常或未登录 → 使用缓存数据
        const cached = getStoredUser()
        if (cached) {
          this.user = cached
        }
      }
    },
    editProfile() {
      // 弹出昵称修改弹窗
      uni.showModal({
        title: '修改昵称',
        content: '当前昵称：' + (this.user.nickName || '微信用户'),
        editable: true,
        placeholderText: '请输入新昵称',
        success: async (res) => {
          if (!res.confirm || !res.content) return
          const newNickname = res.content.trim()
          if (!newNickname || newNickname === this.user.nickName) return
          try {
            await userApi.updateProfile({ nickname: newNickname })
            this.user = { ...this.user, nickName: newNickname }
            uni.showToast({ title: '昵称已更新', icon: 'success' })
          } catch (_e) {
            uni.showToast({ title: '保存失败，请重试', icon: 'none' })
          }
        }
      })
    },
    handleMenu(item) {
      if (item.action === 'record') {
        uni.navigateTo({ url: '/pages/record/record' })
        return
      }
      if (item.action === 'role') {
        uni.navigateTo({ url: '/pages/role/role' })
        return
      }
      if (item.action === 'logout') {
        uni.showModal({
          title: '退出登录',
          content: '确定退出当前账号吗？',
          confirmText: '退出',
          success: (res) => {
            if (!res.confirm) return
            logout()
          }
        })
        return
      }
      uni.showToast({ title: `${item.title}将在后续完善`, icon: 'none' })
    }
  }
}
</script>

<style scoped>
.mine-page {
  position: relative;
  min-height: 100vh;
  overflow: hidden;
  padding: 28rpx 28rpx 56rpx;
  box-sizing: border-box;
  background: linear-gradient(180deg, #f4f8ff 0%, #faf7f1 44%, #ffffff 100%);
}

.mine-glow {
  position: absolute;
  border-radius: 50%;
  pointer-events: none;
}

.glow-blue {
  top: -220rpx;
  right: -170rpx;
  width: 520rpx;
  height: 520rpx;
  background: radial-gradient(circle, rgba(40, 104, 216, 0.14) 0%, rgba(40, 104, 216, 0.05) 48%, rgba(40, 104, 216, 0) 72%);
}

.glow-green {
  left: -220rpx;
  top: 440rpx;
  width: 430rpx;
  height: 430rpx;
  background: radial-gradient(circle, rgba(34, 165, 111, 0.1) 0%, rgba(34, 165, 111, 0.04) 48%, rgba(34, 165, 111, 0) 72%);
}

.mine-header,
.profile-card,
.stats-card,
.section-head,
.quick-grid,
.identity-card,
.menu-card {
  position: relative;
  z-index: 1;
}

.mine-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20rpx;
  padding: 6rpx 0 24rpx;
}

.header-copy {
  flex: 1;
  min-width: 0;
}

.page-title,
.page-subtitle,
.nickname,
.profile-desc,
.stat-value,
.stat-label,
.section-title-text,
.section-subtitle,
.quick-title,
.quick-desc,
.identity-title,
.identity-desc,
.menu-title,
.menu-desc {
  display: block;
}

.page-title {
  color: #162436;
  font-size: 40rpx;
  line-height: 1.18;
  font-weight: 950;
  letter-spacing: -0.8rpx;
}

.page-subtitle {
  margin-top: 8rpx;
  color: #6e7f91;
  font-size: 24rpx;
  line-height: 1.3;
}

.setting-shortcut {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 76rpx;
  height: 76rpx;
  flex: 0 0 76rpx;
  margin: 0;
  padding: 0;
  border-radius: 28rpx;
  background: rgba(255, 255, 255, 0.86);
  border: 2rpx solid rgba(42, 69, 96, 0.08);
  box-shadow: 0 12rpx 28rpx rgba(34, 61, 91, 0.06);
}

.setting-shortcut::after {
  border: 0;
}

.setting-shortcut-icon {
  width: 48rpx;
  height: 48rpx;
}

.profile-card {
  display: flex;
  align-items: center;
  gap: 24rpx;
  min-height: 190rpx;
  padding: 30rpx;
  border-radius: 54rpx;
  background: linear-gradient(135deg, #ffffff 0%, #f6f9ff 100%);
  border: 2rpx solid rgba(255, 255, 255, 0.92);
  box-shadow: 0 24rpx 64rpx rgba(34, 61, 91, 0.08);
}

.avatar {
  width: 118rpx;
  height: 118rpx;
  flex: 0 0 118rpx;
  border-radius: 40rpx;
  background: #edf4ff;
  border: 4rpx solid #ffffff;
  box-shadow: 0 16rpx 34rpx rgba(34, 61, 91, 0.08);
}

.profile-main {
  flex: 1;
  min-width: 0;
}

.name-row {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 12rpx;
}

.nickname {
  color: #162436;
  font-size: 36rpx;
  line-height: 1.2;
  font-weight: 950;
}

.role-tag {
  padding: 8rpx 14rpx;
  border-radius: 999rpx;
  background: #edf4ff;
  color: #2868d8;
  font-size: 21rpx;
  font-weight: 880;
}

.profile-desc {
  margin-top: 12rpx;
  color: #6e7f91;
  font-size: 25rpx;
  line-height: 1.46;
}

.profile-edit-hint {
  flex: 0 0 auto;
  padding: 10rpx 16rpx;
  border-radius: 999rpx;
  color: #2868d8;
  background: #edf4ff;
  font-size: 22rpx;
  font-weight: 860;
}

.stats-card {
  display: flex;
  align-items: center;
  margin-top: 22rpx;
  padding: 24rpx 10rpx;
  border-radius: 42rpx;
  background: rgba(255, 255, 255, 0.9);
  border: 2rpx solid rgba(255, 255, 255, 0.92);
  box-shadow: 0 18rpx 46rpx rgba(34, 61, 91, 0.06);
}

.stat-item {
  flex: 1;
  min-width: 0;
  text-align: center;
  border-right: 2rpx solid rgba(42, 69, 96, 0.06);
}

.stat-item:last-child {
  border-right: 0;
}

.stat-value {
  color: #162436;
  font-size: 38rpx;
  line-height: 1;
  font-weight: 950;
}

.stat-label {
  margin-top: 10rpx;
  color: #7b8b9f;
  font-size: 22rpx;
  font-weight: 760;
}

.section-head {
  margin: 34rpx 2rpx 18rpx;
}

.section-title-text {
  color: #162436;
  font-size: 34rpx;
  line-height: 1.2;
  font-weight: 950;
}

.section-subtitle {
  margin-top: 8rpx;
  color: #7b8b9f;
  font-size: 23rpx;
  line-height: 1.3;
}

.quick-grid {
  display: flex;
  gap: 16rpx;
}

.quick-card {
  flex: 1;
  min-width: 0;
  min-height: 188rpx;
  padding: 22rpx 14rpx;
  border-radius: 38rpx;
  background: #ffffff;
  border: 2rpx solid rgba(255, 255, 255, 0.92);
  box-shadow: 0 16rpx 40rpx rgba(34, 61, 91, 0.06);
  text-align: center;
}

.quick-icon {
  width: 70rpx;
  height: 70rpx;
  margin: 0 auto;
}

.quick-title {
  margin-top: 14rpx;
  color: #162436;
  font-size: 25rpx;
  line-height: 1.2;
  font-weight: 920;
}

.quick-desc {
  margin-top: 8rpx;
  color: #7b8b9f;
  font-size: 20rpx;
  line-height: 1.28;
}

.identity-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20rpx;
  margin-top: 22rpx;
  padding: 26rpx;
  border-radius: 42rpx;
  background: linear-gradient(135deg, #ffffff 0%, #f5fbf8 100%);
  border: 2rpx solid rgba(34, 165, 111, 0.12);
  box-shadow: 0 18rpx 46rpx rgba(34, 61, 91, 0.06);
}

.identity-left {
  display: flex;
  align-items: center;
  gap: 18rpx;
  flex: 1;
  min-width: 0;
}

.identity-icon {
  width: 82rpx;
  height: 82rpx;
  flex: 0 0 82rpx;
}

.identity-copy {
  flex: 1;
  min-width: 0;
}

.identity-title {
  color: #162436;
  font-size: 30rpx;
  line-height: 1.2;
  font-weight: 940;
}

.identity-desc {
  margin-top: 8rpx;
  color: #6e7f91;
  font-size: 23rpx;
  line-height: 1.42;
}

.identity-action {
  flex: 0 0 auto;
  padding: 11rpx 18rpx;
  border-radius: 999rpx;
  color: #2868d8;
  background: #edf4ff;
  font-size: 23rpx;
  font-weight: 880;
}

.menu-card {
  margin-top: 22rpx;
  padding: 10rpx 24rpx;
  border-radius: 42rpx;
  background: #ffffff;
  border: 2rpx solid rgba(255, 255, 255, 0.92);
  box-shadow: 0 18rpx 46rpx rgba(34, 61, 91, 0.06);
}

.menu-item {
  display: flex;
  align-items: center;
  gap: 18rpx;
  min-height: 112rpx;
  border-bottom: 2rpx solid rgba(42, 69, 96, 0.06);
}

.menu-item:last-child {
  border-bottom: 0;
}

.menu-icon {
  width: 62rpx;
  height: 62rpx;
  flex: 0 0 62rpx;
}

.menu-copy {
  flex: 1;
  min-width: 0;
}

.menu-title {
  color: #162436;
  font-size: 28rpx;
  line-height: 1.2;
  font-weight: 900;
}

.menu-desc {
  margin-top: 8rpx;
  color: #7b8b9f;
  font-size: 22rpx;
  line-height: 1.3;
}

.menu-arrow {
  width: 34rpx;
  height: 34rpx;
  flex: 0 0 34rpx;
  opacity: 0.36;
  transform: rotate(180deg);
}
</style>
