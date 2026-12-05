<template>
  <view class="alert-page safe-area-bottom">
    <view class="alert-head">
      <text class="alert-title">{{ pageTitle }}</text>
      <text class="alert-desc">{{ pageDesc }}</text>
    </view>

    <view class="filter-row">
      <view
        v-for="tab in tabs"
        :key="tab.value"
        class="filter-item"
        :class="{ active: status === tab.value }"
        @tap="switchTab(tab.value)"
      >
        <text class="filter-text">{{ tab.label }}</text>
      </view>
    </view>

    <view v-if="loading && !list.length" class="state-card">
      <text class="state-text">加载中…</text>
    </view>

    <view v-else-if="!list.length" class="state-card">
      <text class="state-text">{{ emptyText }}</text>
    </view>

    <view v-else class="alert-list">
      <view v-for="item in list" :key="item.key" class="alert-card">
        <view class="alert-card-top">
          <text class="alert-card-title">{{ item.title }}</text>
          <text class="alert-card-level" :class="item.theme">{{ item.levelLabel }}</text>
        </view>
        <text class="alert-card-preview">{{ item.preview }}</text>
        <view class="alert-card-foot">
          <text class="alert-card-time">{{ item.time }}</text>
          <text class="alert-card-status" :class="{ done: item.handled }">{{ item.statusLabel }}</text>
        </view>
        <view class="alert-actions">
          <button class="alert-button ghost" @tap="markRead(item)">标记已读</button>
          <button class="alert-button primary" @tap="markHandled(item)">标记已处理</button>
        </view>
      </view>

      <view v-if="hasMore" class="load-more" @tap="loadMore">
        <text class="load-more-text">加载更多</text>
      </view>
    </view>
  </view>
</template>

<script>
import { guardianApi, userApi } from '../../common/api.js'

export default {
  name: 'AlertPage',
  data() {
    return {
      // scope=guardian 使用 guardian_alerts；scope=ward 使用 alert_records（不可混用）
      scope: 'guardian',
      status: 'all',
      list: [],
      page: 1,
      total: 0,
      loading: false,
      wardUnavailable: false
    }
  },
  computed: {
    isGuardianScope() {
      return this.scope === 'guardian'
    },
    tabs() {
      return [
        { label: '全部', value: 'all' },
        { label: '待处理', value: 'pending' },
        { label: '已处理', value: 'handled' }
      ]
    },
    pageTitle() {
      return this.isGuardianScope ? '家人预警' : '我的预警'
    },
    pageDesc() {
      return this.isGuardianScope
        ? '家人命中的风险内容会在这里提醒你'
        : '家人为你开启的守护提醒记录'
    },
    hasMore() {
      return this.list.length < this.total
    },
    emptyText() {
      if (!this.isGuardianScope && this.wardUnavailable) {
        return '预警记录暂不可用，请稍后再试'
      }
      if (this.status === 'pending') return '暂无待处理的预警'
      if (this.status === 'handled') return '暂无已处理的预警'
      return this.isGuardianScope ? '暂无家人预警，家人命中风险后会在这里展示' : '暂无预警记录'
    }
  },
  onLoad(query = {}) {
    this.scope = query && query.scope === 'ward' ? 'ward' : 'guardian'
    uni.setNavigationBarTitle({ title: this.pageTitle })
  },
  onShow() {
    this.loadList(true)
  },
  methods: {
    /* ---------- 数据加载 ---------- */

    async loadList(reset = false) {
      if (this.loading) return
      if (reset) {
        this.page = 1
        this.list = []
      }
      this.loading = true
      const params = { page: this.page, pageSize: 10 }
      if (this.status !== 'all') params.status = this.status
      try {
        if (this.isGuardianScope) {
          const data = await guardianApi.alerts(params)
          const rawList = (data && data.list) || []
          const mapped = rawList.map(this.mapGuardianAlert)
          this.list = reset ? mapped : this.list.concat(mapped)
          this.total = (data && data.total) || this.list.length
        } else {
          const data = await userApi.myAlerts(params)
          const rawList = (data && data.list) || []
          const mapped = rawList.map(this.mapWardAlert)
          this.list = reset ? mapped : this.list.concat(mapped)
          this.total = (data && data.total) || this.list.length
          this.wardUnavailable = false
        }
      } catch (_e) {
        // 错误提示已由 request.js 统一处理（ward 视角为静默请求）
        if (!this.isGuardianScope) {
          this.wardUnavailable = true
        }
      } finally {
        this.loading = false
      }
    },

    loadMore() {
      if (this.loading || !this.hasMore) return
      this.page += 1
      this.loadList(false)
    },

    /* ---------- 数据适配 ---------- */

    mapGuardianAlert(raw) {
      const alert = raw || {}
      const isHigh = alert.riskLevel === 'high'
      const handled = alert.status === 'handled' || alert.status === 'ignored'
      return {
        key: 'g-' + (alert.id === undefined ? Math.random() : alert.id),
        id: alert.id,
        title: `${alert.wardName || '家人'} · ${alert.fraudType || alert.riskLabel || '风险预警'}`,
        levelLabel: alert.riskLabel || (isHigh ? '高风险' : '中风险'),
        theme: isHigh ? 'danger' : 'warning',
        preview: alert.contentPreview || alert.summary || '点击了解风险详情',
        time: alert.createdAt || '',
        statusLabel: alert.statusLabel || (handled ? '已处理' : '待处理'),
        handled
      }
    },

    mapWardAlert(raw) {
      const record = raw || {}
      const isHigh = record.riskLevel === 'high'
      return {
        key: 'w-' + (record.id === undefined ? Math.random() : record.id),
        id: record.id,
        title: record.title || record.fraudType || record.riskLabel || '风险预警',
        levelLabel: record.riskLabel || (isHigh ? '高风险' : '中风险'),
        theme: isHigh ? 'danger' : 'warning',
        preview: record.contentPreview || record.summary || '家人已收到该风险提醒',
        time: record.createdAt || '',
        statusLabel: record.statusLabel || '已送达',
        handled: true
      }
    },

    /* ---------- 交互 ---------- */

    switchTab(value) {
      if (this.status === value) return
      this.status = value
      this.loadList(true)
    },

    async markRead(item) {
      if (!this.isGuardianScope) return
      try {
        await guardianApi.readAlert(item.id)
        item.statusLabel = item.handled ? item.statusLabel : '已读'
      } catch (_e) {
        /* 错误提示已由 request.js 统一处理 */
      }
    },

    async markHandled(item) {
      if (!this.isGuardianScope || item.handled) return
      try {
        await guardianApi.handleAlert(item.id, { action: 'handled' })
        uni.showToast({ title: '已标记处理', icon: 'success' })
        this.loadList(true)
      } catch (_e) {
        /* 错误提示已由 request.js 统一处理 */
      }
    }
  }
}
</script>

<style scoped>
.alert-page {
  min-height: 100vh;
  padding: 28rpx 28rpx 56rpx;
  box-sizing: border-box;
  background: linear-gradient(180deg, #f4f8ff 0%, #faf7f1 44%, #ffffff 100%);
}

.alert-head {
  padding: 6rpx 0 20rpx;
}

.alert-title,
.alert-desc,
.filter-text,
.state-text,
.alert-card-title,
.alert-card-level,
.alert-card-preview,
.alert-card-time,
.alert-card-status,
.load-more-text {
  display: block;
}

.alert-title {
  color: #162436;
  font-size: 40rpx;
  line-height: 1.18;
  font-weight: 950;
  letter-spacing: -0.8rpx;
}

.alert-desc {
  margin-top: 8rpx;
  color: #6e7f91;
  font-size: 24rpx;
  line-height: 1.36;
}

.filter-row {
  display: flex;
  gap: 14rpx;
  margin: 18rpx 0 22rpx;
}

.filter-item {
  flex: 1;
  padding: 16rpx 0;
  border-radius: 26rpx;
  background: rgba(255, 255, 255, 0.86);
  border: 2rpx solid rgba(42, 69, 96, 0.07);
  text-align: center;
}

.filter-item.active {
  background: #2868d8;
  border-color: #2868d8;
}

.filter-text {
  color: #6e7f91;
  font-size: 25rpx;
  font-weight: 880;
}

.filter-item.active .filter-text {
  color: #ffffff;
}

.state-card {
  margin-top: 20rpx;
  padding: 60rpx 28rpx;
  border-radius: 42rpx;
  background: rgba(255, 255, 255, 0.88);
  border: 2rpx solid rgba(42, 69, 96, 0.07);
  text-align: center;
}

.state-text {
  color: #7b8b9f;
  font-size: 25rpx;
  line-height: 1.5;
}

.alert-list {
  display: flex;
  flex-direction: column;
  gap: 18rpx;
}

.alert-card {
  padding: 26rpx;
  border-radius: 42rpx;
  background: #ffffff;
  border: 2rpx solid rgba(255, 255, 255, 0.92);
  box-shadow: 0 18rpx 46rpx rgba(34, 61, 91, 0.07);
}

.alert-card-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18rpx;
}

.alert-card-title {
  flex: 1;
  min-width: 0;
  color: #162436;
  font-size: 29rpx;
  line-height: 1.28;
  font-weight: 940;
}

.alert-card-level {
  flex: 0 0 auto;
  font-size: 23rpx;
  font-weight: 900;
}

.alert-card-level.danger {
  color: #d94e4e;
}

.alert-card-level.warning {
  color: #d99022;
}

.alert-card-preview {
  margin-top: 14rpx;
  color: #304257;
  font-size: 25rpx;
  line-height: 1.5;
}

.alert-card-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18rpx;
  margin-top: 16rpx;
}

.alert-card-time {
  color: #7b8b9f;
  font-size: 22rpx;
}

.alert-card-status {
  flex: 0 0 auto;
  padding: 8rpx 16rpx;
  border-radius: 999rpx;
  color: #93620f;
  background: #fff3df;
  font-size: 22rpx;
  font-weight: 880;
}

.alert-card-status.done {
  color: #16734b;
  background: #edf9f3;
}

.alert-actions {
  display: flex;
  gap: 16rpx;
  margin-top: 22rpx;
}

.alert-button {
  flex: 1;
  min-height: 74rpx;
  margin: 0;
  padding: 0;
  border-radius: 26rpx;
  font-size: 25rpx;
  font-weight: 920;
  line-height: 74rpx;
}

.alert-button::after {
  border: 0;
}

.alert-button.primary {
  color: #ffffff;
  background: #2868d8;
}

.alert-button.ghost {
  color: #2868d8;
  background: #edf4ff;
}

.load-more {
  padding: 24rpx 0 8rpx;
  text-align: center;
}

.load-more-text {
  color: #2868d8;
  font-size: 25rpx;
  font-weight: 880;
}
</style>
