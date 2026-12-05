<template>
  <view class="record-page page safe-area-bottom" :class="uiModeClass">
    <view class="top-bar">
      <view class="back-button" @tap="goBack">‹</view>
      <text class="page-title">分析记录</text>
      <text class="clear-link" @tap="resetRecords">重置</text>
    </view>

    <scroll-view scroll-x class="filter-scroll" show-scrollbar="false">
      <view class="filter-row">
        <text v-for="filter in filters" :key="filter" class="filter-chip" :class="{ active: activeFilter === filter }" @tap="activeFilter = filter">{{ filter }}</text>
      </view>
    </scroll-view>

    <view class="record-list">
      <RecordItem v-for="record in filteredRecords" :key="record.id" :record="record" @tap="openRecord" />
    </view>

    <view v-if="!filteredRecords.length" class="empty-card card">
      <text class="empty-icon">📄</text>
      <text class="empty-title">暂无记录</text>
      <text class="empty-desc">完成一次图片、音频、视频或文本分析后，会在这里展示历史结果。</text>
      <button class="primary-btn empty-btn" @tap="goAnalysis">去分析</button>
    </view>

    <view v-if="selectedRecord" class="detail-card card">
      <view class="detail-head">
        <text class="detail-title">记录详情</text>
        <text class="close-link" @tap="selectedRecord = null">收起</text>
      </view>
      <view class="summary-row">
        <text class="summary-label">风险等级</text>
        <text class="summary-risk" :class="selectedRecord.theme">{{ selectedRecord.risk }}</text>
      </view>
      <view class="summary-row">
        <text class="summary-label">诈骗类型</text>
        <text class="summary-value">{{ selectedRecord.fraudType }}</text>
      </view>
      <text class="detail-label">风险原因</text>
      <view v-for="reason in selectedRecord.result.reasons" :key="reason" class="detail-line danger"><text>!</text><text>{{ reason }}</text></view>
      <text class="detail-label">安全建议</text>
      <view v-for="advice in selectedRecord.result.advices" :key="advice" class="detail-line safe"><text>✓</text><text>{{ advice }}</text></view>
      <view class="detail-actions">
        <button class="ghost-action" open-type="share">分享记录</button>
        <button class="primary-action" @tap="reanalyze">再次分析</button>
      </view>
    </view>
  </view>
</template>

<script>
import RecordItem from '../../components/RecordItem.vue'
import { detectionApi } from '../../common/api.js'
import { adaptDetectionRecord, adaptDetectionList, TYPE_REVERSE_MAP } from '../../common/adapter.js'

export default {
  name: 'RecordPage',
  components: { RecordItem },
  data() {
    return {
      records: [],
      filters: ['全部', '图片', '音频', '视频', '文本'],
      activeFilter: '全部',
      selectedRecord: null,
      page: 1,
      loading: false,
      loadingDetail: false,
      hasMore: true
    }
  },
  computed: {
    filteredRecords() {
      // 过滤已在服务端完成，直接返回当前列表
      return this.records
    }
  },
  watch: {
    activeFilter() {
      this.loadRecords(true)
    }
  },
  onShow() {
    this.loadRecords(true)
  },
  onReachBottom() {
    this.loadRecords(false)
  },
  onShareAppMessage() {
    return {
      title: this.selectedRecord ? `反诈分析记录：${this.selectedRecord.risk}` : 'AI智能反诈助手分析记录',
      path: '/pages/record/record'
    }
  },
  methods: {

    /* ---------- 数据加载 ---------- */

    async loadRecords(reset = false) {
      if (this.loading) return
      if (reset) {
        this.page = 1
        this.records = []
        this.hasMore = true
      }
      if (!this.hasMore) return

      this.loading = true
      try {
        const params = { page: this.page, pageSize: 10 }
        // 服务端过滤：中文 → 英文 type
        if (this.activeFilter !== '全部') {
          params.type = TYPE_REVERSE_MAP[this.activeFilter] || this.activeFilter
        }
        const data = await detectionApi.records(params)
        const adapted = adaptDetectionList(data.list || [])
        if (reset) {
          this.records = adapted
        } else {
          this.records = [...this.records, ...adapted]
        }
        this.hasMore = this.records.length < (data.total || 0)
        if (!reset) this.page++
      } catch (_e) {
        // 错误已在 request.js 统一 toast
      } finally {
        this.loading = false
      }
    },

    async openRecord(record) {
      // 兼容三种入参：完整对象 / record.id 数字 / undefined，避免请求 /records/undefined
      const pick = typeof record === 'object' && record !== null ? record
        : this.records.find((item) => String(item.id) === String(record)) || { id: record }
      // 先展示列表中的基本数据
      this.selectedRecord = pick
      if (pick.id == null) return
      // 异步加载完整详情（含分析步骤、媒体文件等）
      this.loadingDetail = true
      try {
        const data = await detectionApi.recordDetail(pick.id)
        if (data && data.record) {
          this.selectedRecord = adaptDetectionRecord(data.record)
        }
      } catch (_e) {
        // 列表数据已可用，忽略详情加载失败
      } finally {
        this.loadingDetail = false
      }
    },

    /* ---------- 操作 ---------- */

    resetRecords() {
      this.loadRecords(true)
      this.selectedRecord = null
      uni.showToast({ title: '已刷新', icon: 'none' })
    },

    reanalyze() {
      const typeMap = { '图片': 'image', '音频': 'audio', '视频': 'video', '文本': 'text' }
      uni.navigateTo({ url: `/pages/analysis/analysis?type=${typeMap[this.selectedRecord.type] || 'text'}` })
    },

    goAnalysis() {
      uni.navigateTo({ url: '/pages/analysis/analysis' })
    },

    goBack() {
      const pages = getCurrentPages()
      if (pages.length > 1) {
        uni.navigateBack()
        return
      }
      uni.switchTab({ url: '/pages/mine/mine' })
    }
  }
}
</script>

<style scoped>
.record-page { background: #ffffff; }
.top-bar { display: flex; align-items: center; justify-content: space-between; padding: 18rpx 0 20rpx; }
.back-button { width: 58rpx; height: 58rpx; border-radius: 20rpx; background: #f6f8fc; color: #172033; text-align: center; line-height: 52rpx; font-size: 50rpx; }
.page-title { color: #172033; font-size: 34rpx; font-weight: 900; }
.clear-link { width: 58rpx; color: #9aa4b7; font-size: 24rpx; text-align: right; }
.filter-scroll { width: 100%; white-space: nowrap; }
.filter-row { display: flex; gap: 14rpx; padding-bottom: 20rpx; }
.filter-chip { flex: 0 0 auto; padding: 14rpx 22rpx; border-radius: 999rpx; background: #f6f8fc; color: #647089; font-size: 24rpx; font-weight: 800; }
.filter-chip.active { background: #1677ff; color: #ffffff; box-shadow: 0 12rpx 26rpx rgba(22,119,255,0.18); }
.record-list { display: flex; flex-direction: column; gap: 18rpx; }
.empty-card { margin-top: 24rpx; padding: 44rpx 32rpx; text-align: center; }
.empty-icon, .empty-title, .empty-desc { display: block; }
.empty-icon { font-size: 64rpx; }
.empty-title { margin-top: 18rpx; color: #172033; font-size: 32rpx; font-weight: 900; }
.empty-desc { margin-top: 12rpx; color: #7a8499; font-size: 25rpx; line-height: 1.6; }
.empty-btn { margin-top: 26rpx; }
.detail-card { margin-top: 22rpx; padding: 30rpx; }
.detail-head { display: flex; align-items: center; justify-content: space-between; gap: 18rpx; }
.detail-title, .detail-label, .summary-label, .summary-risk, .summary-value { display: block; }
.detail-title { flex: 1; color: #172033; font-size: 32rpx; font-weight: 900; }
.close-link { color: #1677ff; font-size: 24rpx; font-weight: 800; }
.summary-row { display: flex; align-items: center; justify-content: space-between; gap: 20rpx; margin-top: 20rpx; padding: 20rpx; border-radius: 22rpx; background: #f7f9fd; }
.summary-label { color: #7a8499; font-size: 24rpx; }
.summary-risk, .summary-value { color: #172033; font-size: 26rpx; font-weight: 900; }
.summary-risk.danger { color: #ff4d4f; }
.summary-risk.warning { color: #f59e0b; }
.summary-risk.safe { color: #19b26b; }
.detail-label { margin-top: 24rpx; color: #172033; font-size: 28rpx; font-weight: 900; }
.detail-line { display: flex; gap: 12rpx; margin-top: 14rpx; color: #46536a; font-size: 25rpx; line-height: 1.45; }
.detail-line.danger text:first-child { color: #ff4d4f; font-weight: 900; }
.detail-line.safe text:first-child { color: #19b26b; font-weight: 900; }
.detail-actions { display: flex; gap: 18rpx; margin-top: 26rpx; }
.ghost-action, .primary-action { display: flex; align-items: center; justify-content: center; flex: 1; min-height: 84rpx; border-radius: 26rpx; font-size: 27rpx; font-weight: 900; }
.ghost-action { background: #edf5ff; color: #1677ff; }
.primary-action { background: linear-gradient(135deg, #1677ff, #34c5ff); color: #ffffff; box-shadow: 0 14rpx 30rpx rgba(22,119,255,0.2); }
</style>
