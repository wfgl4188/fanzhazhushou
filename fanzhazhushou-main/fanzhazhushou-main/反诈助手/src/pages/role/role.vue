<template>
  <view class="role-page page safe-area-bottom" :class="uiModeClass">
    <view class="header-card card">
      <text class="header-kicker">选择用户身份</text>
      <text class="header-title">请选择适合你的使用模式</text>
      <text class="header-desc">身份会保存到本地，影响后续页面的信息密度和功能入口。</text>
    </view>

    <view class="role-list">
      <view
        v-for="role in roles"
        :key="role.key"
        class="role-card card"
        :class="{ active: selectedRole === role.key }"
        @tap="selectRole(role.key)"
      >
        <view class="role-icon">{{ role.icon }}</view>
        <view class="role-content">
          <view class="role-title-row">
            <text class="role-title">{{ role.title }}</text>
            <text class="role-tag">{{ role.tag }}</text>
          </view>
          <text class="role-desc">{{ role.desc }}</text>
        </view>
        <view class="radio-dot">
          <view v-if="selectedRole === role.key" class="radio-core"></view>
        </view>
      </view>
    </view>

    <button class="primary-btn confirm-btn" @tap="confirmRole">进入小程序</button>
  </view>
</template>

<script>
import { ROLE_OPTIONS, getStoredRole, setStoredRole } from '../../utils/auth.js'
import { userApi } from '../../common/api.js'

export default {
  name: 'RolePage',
  data() {
    return {
      roles: ROLE_OPTIONS,
      selectedRole: 'normal',
      syncing: false
    }
  },
  onLoad() {
    this.selectedRole = getStoredRole() || 'normal'
  },
  methods: {
    selectRole(role) {
      this.selectedRole = role
    },
    async confirmRole() {
      if (this.syncing) return
      // 先保存到本地，立即生效
      setStoredRole(this.selectedRole)
      // 同步到后端（异步，不阻塞跳转）
      this.syncing = true
      userApi.updateRole({ role: this.selectedRole }).catch(() => {
        // 后端同步失败不影响本地使用，下次进入页面时重试
      }).finally(() => {
        this.syncing = false
      })
      uni.showToast({ title: '身份已保存', icon: 'success' })
      setTimeout(() => {
        uni.reLaunch({ url: '/pages/index/index' })
      }, 500)
    }
  }
}
</script>

<style scoped>
.role-page {
  display: flex;
  flex-direction: column;
  gap: 24rpx;
  background: #f6f8fc;
}

.header-card {
  padding: 36rpx;
  background: linear-gradient(135deg, #ffffff, #eef6ff);
}

.header-kicker,
.header-title,
.header-desc,
.role-title,
.role-desc {
  display: block;
}

.header-kicker {
  color: #1677ff;
  font-size: 26rpx;
  font-weight: 800;
}

.header-title {
  margin-top: 14rpx;
  color: #172033;
  font-size: 42rpx;
  font-weight: 900;
  line-height: 1.25;
}

.header-desc {
  margin-top: 18rpx;
  color: #647089;
  font-size: 27rpx;
  line-height: 1.65;
}

.role-list {
  display: flex;
  flex-direction: column;
  gap: 22rpx;
}

.role-card {
  display: flex;
  align-items: center;
  gap: 22rpx;
  padding: 30rpx;
  border: 3rpx solid transparent;
}

.role-card.active {
  border-color: #1677ff;
  box-shadow: 0 18rpx 44rpx rgba(22, 119, 255, 0.15);
}

.role-icon {
  width: 78rpx;
  height: 78rpx;
  border-radius: 26rpx;
  background: #edf5ff;
  font-size: 38rpx;
  line-height: 78rpx;
  text-align: center;
}

.role-content {
  flex: 1;
}

.role-title-row {
  display: flex;
  align-items: center;
  gap: 12rpx;
}

.role-title {
  color: #172033;
  font-size: 32rpx;
  font-weight: 900;
}

.role-tag {
  padding: 6rpx 14rpx;
  border-radius: 999rpx;
  background: #edf5ff;
  color: #1677ff;
  font-size: 22rpx;
  font-weight: 700;
}

.role-desc {
  margin-top: 12rpx;
  color: #7a8499;
  font-size: 25rpx;
  line-height: 1.55;
}

.radio-dot {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 38rpx;
  height: 38rpx;
  border-radius: 50%;
  border: 3rpx solid #c7d2e5;
}

.role-card.active .radio-dot {
  border-color: #1677ff;
}

.radio-core {
  width: 20rpx;
  height: 20rpx;
  border-radius: 50%;
  background: #1677ff;
}

.confirm-btn {
  margin-top: 12rpx;
}
</style>
