<script>
import { fetchUserInfo, getStoredRole, getStoredUser, isLoggedIn } from './utils/auth.js'

export default {
  onLaunch() {
    console.log('AI anti-fraud guardian launched')
    this.initAuth()
  },
  methods: {
    async initAuth() {
      // 无 token → 直接跳转登录页
      if (!isLoggedIn()) {
        uni.reLaunch({ url: '/pages/login/login' })
        return
      }

      // 有 token → 从后端刷新用户信息，校验 token 有效性
      const remoteUser = await fetchUserInfo()

      if (!remoteUser) {
        // token 已失效或网络异常 → 跳转登录页
        // 不清除 token — 网络恢复后可重试
        const cachedUser = getStoredUser()
        if (!cachedUser) {
          uni.reLaunch({ url: '/pages/login/login' })
          return
        }
        // 有缓存用户 → 先用缓存，不强制重新登录（网络容错）
      }

      // 检查角色
      const role = getStoredRole()
      if (!role) {
        uni.reLaunch({ url: '/pages/role/role' })
      }
    }
  }
}
</script>

<style>
page {
  min-height: 100%;
  background: #f6f8fc;
  color: #172033;
  font-family: -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Helvetica, Arial, sans-serif;
}

view,
text,
button,
input,
textarea {
  box-sizing: border-box;
}

button {
  margin: 0;
  padding: 0;
  line-height: 1;
  border: 0;
  background: transparent;
}

button::after {
  border: 0;
}

.page {
  min-height: 100vh;
  padding: 28rpx;
  padding-bottom: 56rpx;
}

.safe-area-bottom {
  padding-bottom: calc(36rpx + env(safe-area-inset-bottom));
}

.card {
  border-radius: 32rpx;
  background: #ffffff;
  box-shadow: 0 18rpx 50rpx rgba(33, 55, 99, 0.08);
}

.section-title {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin: 36rpx 2rpx 20rpx;
  font-size: 34rpx;
  font-weight: 800;
  color: #172033;
}

.muted {
  color: #7a8499;
}

.primary-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 96rpx;
  border-radius: 28rpx;
  background: linear-gradient(135deg, #1677ff, #34c5ff);
  color: #ffffff;
  font-size: 30rpx;
  font-weight: 700;
  box-shadow: 0 18rpx 36rpx rgba(22, 119, 255, 0.22);
}

.ghost-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 88rpx;
  border-radius: 26rpx;
  background: #edf5ff;
  color: #1677ff;
  font-size: 28rpx;
  font-weight: 700;
}

.elder-mode text {
  font-size: 32rpx !important;
  line-height: 1.5 !important;
}

.elder-mode .page-title,
.elder-mode .home-title,
.elder-mode .header-title,
.elder-mode .section-title,
.elder-mode .section-title-text,
.elder-mode .featured-title,
.elder-mode .detail-title,
.elder-mode .status-title {
  font-size: 44rpx !important;
  line-height: 1.22 !important;
  font-weight: 950 !important;
}

.elder-mode .page-subtitle,
.elder-mode .home-subtitle,
.elder-mode .section-subtitle,
.elder-mode .header-subtitle,
.elder-mode .article-summary,
.elder-mode .detail-text,
.elder-mode .menu-desc,
.elder-mode .profile-desc {
  font-size: 30rpx !important;
  line-height: 1.48 !important;
}

.elder-mode button {
  min-height: 96rpx !important;
  border-radius: 32rpx !important;
  font-size: 32rpx !important;
  font-weight: 900 !important;
}

.elder-mode input,
.elder-mode textarea {
  min-height: 96rpx !important;
  font-size: 32rpx !important;
  line-height: 1.5 !important;
}

.elder-mode .card,
.elder-mode .profile-card,
.elder-mode .status-card,
.elder-mode .featured-card,
.elder-mode .article-detail,
.elder-mode .ai-advice-card {
  border-radius: 44rpx !important;
}

.elder-mode .primary-btn,
.elder-mode .ghost-btn {
  min-height: 108rpx !important;
  font-size: 34rpx !important;
}

.elder-mode .nav-item {
  font-size: 24rpx !important;
}

.guardian-mode .family-member-status,
.guardian-mode .family-risk-alert,
.guardian-mode .family-safety-records {
  display: block;
}
</style>
