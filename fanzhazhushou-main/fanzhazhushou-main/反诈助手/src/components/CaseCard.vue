<template>
  <view class="case-card card" @tap="handleTap">
    <view class="case-head">
      <view class="case-icon">案</view>
      <view class="case-main">
        <view class="title-row">
          <text class="case-title">{{ item.title }}</text>
          <text class="case-tag">{{ item.tag }}</text>
        </view>
        <text class="case-meta">{{ item.type }} · {{ item.people }}</text>
      </view>
    </view>
    <text class="case-desc">{{ item.process }}</text>
    <view class="risk-preview">
      <text v-for="risk in previewRisks" :key="risk" class="risk-chip">{{ risk }}</text>
    </view>
  </view>
</template>

<script>
export default {
  name: 'CaseCard',
  props: {
    item: {
      type: Object,
      default: () => ({
        title: '诈骗案例',
        tag: '风险',
        type: '案例类型',
        people: '0人已学习',
        process: '案例内容将在后续阶段完善。',
        risks: []
      })
    }
  },
  emits: ['tap'],
  computed: {
    previewRisks() {
      return (this.item.risks || []).slice(0, 2)
    }
  },
  methods: {
    handleTap() {
      this.$emit('tap', this.item)
    }
  }
}
</script>

<style scoped>
.case-card {
  padding: 28rpx;
}

.case-head {
  display: flex;
  align-items: center;
  gap: 18rpx;
}

.case-icon {
  width: 68rpx;
  height: 68rpx;
  flex: 0 0 68rpx;
  border-radius: 22rpx;
  background: #edf5ff;
  color: #1677ff;
  text-align: center;
  line-height: 68rpx;
  font-size: 28rpx;
  font-weight: 900;
}

.case-main {
  flex: 1;
  min-width: 0;
}

.title-row {
  display: flex;
  align-items: center;
  gap: 12rpx;
}

.case-title,
.case-meta,
.case-desc {
  display: block;
}

.case-title {
  flex: 1;
  color: #172033;
  font-size: 30rpx;
  font-weight: 900;
}

.case-tag {
  padding: 6rpx 12rpx;
  border-radius: 999rpx;
  background: #fff1f0;
  color: #ff4d4f;
  font-size: 21rpx;
  font-weight: 800;
}

.case-meta {
  margin-top: 8rpx;
  color: #8a94a8;
  font-size: 23rpx;
}

.case-desc {
  margin-top: 20rpx;
  color: #556176;
  font-size: 25rpx;
  line-height: 1.55;
}

.risk-preview {
  display: flex;
  flex-wrap: wrap;
  gap: 12rpx;
  margin-top: 18rpx;
}

.risk-chip {
  padding: 8rpx 14rpx;
  border-radius: 999rpx;
  background: #f6f8fc;
  color: #647089;
  font-size: 22rpx;
}
</style>
