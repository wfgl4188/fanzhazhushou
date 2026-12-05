<template>
  <view class="risk-card card" :class="themeClass">
    <view class="risk-top">
      <view class="risk-mark">!</view>
      <view class="risk-title-wrap">
        <text class="risk-label">风险等级</text>
        <text class="risk-level">{{ level }}</text>
      </view>
    </view>
    <view class="risk-meta">
      <text class="meta-label">诈骗类型</text>
      <text class="meta-value">{{ fraudType }}</text>
    </view>
    <text class="risk-desc">{{ desc }}</text>
  </view>
</template>

<script>
export default {
  name: 'RiskCard',
  props: {
    level: { type: String, default: '待分析' },
    fraudType: { type: String, default: '暂无类型' },
    desc: { type: String, default: '分析结果将在后续阶段接入 mock 数据。' },
    theme: { type: String, default: 'danger' }
  },
  computed: {
    themeClass() {
      return `theme-${this.theme}`
    }
  }
}
</script>

<style scoped>
.risk-card {
  padding: 30rpx;
  overflow: hidden;
}

.risk-top {
  display: flex;
  align-items: center;
  gap: 20rpx;
}

.risk-mark {
  width: 82rpx;
  height: 82rpx;
  border-radius: 28rpx;
  color: #ffffff;
  text-align: center;
  line-height: 82rpx;
  font-size: 48rpx;
  font-weight: 900;
}

.risk-title-wrap {
  flex: 1;
}

.risk-label,
.risk-level,
.meta-label,
.meta-value,
.risk-desc {
  display: block;
}

.risk-label,
.meta-label {
  color: #7a8499;
  font-size: 24rpx;
}

.risk-level {
  margin-top: 8rpx;
  font-size: 38rpx;
  font-weight: 900;
}

.risk-meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20rpx;
  margin-top: 28rpx;
  padding: 22rpx;
  border-radius: 22rpx;
  background: #ffffff;
}

.meta-value {
  color: #172033;
  font-size: 27rpx;
  font-weight: 800;
}

.risk-desc {
  margin-top: 18rpx;
  color: #647089;
  font-size: 25rpx;
  line-height: 1.55;
}

.theme-danger {
  background: linear-gradient(135deg, #fff3f2, #ffffff);
}

.theme-danger .risk-mark {
  background: linear-gradient(135deg, #ff4d4f, #ff8a73);
}

.theme-danger .risk-level {
  color: #e93535;
}

.theme-warning {
  background: linear-gradient(135deg, #fff7e8, #ffffff);
}

.theme-warning .risk-mark {
  background: linear-gradient(135deg, #f59e0b, #ffc05a);
}

.theme-warning .risk-level {
  color: #d97706;
}

.theme-safe {
  background: linear-gradient(135deg, #eefbf4, #ffffff);
}

.theme-safe .risk-mark {
  background: linear-gradient(135deg, #19b26b, #5edc99);
}

.theme-safe .risk-level {
  color: #15945a;
}
</style>
