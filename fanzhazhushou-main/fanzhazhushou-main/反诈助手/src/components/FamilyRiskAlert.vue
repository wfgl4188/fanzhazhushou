<template>
  <view class="family-risk-alert" @tap="handleOpen">
    <view class="family-alert-head">
      <image class="family-alert-icon" src="/static/images/alert.svg" mode="aspectFit" />
      <view class="family-alert-copy">
        <text class="family-alert-label">家庭风险提醒</text>
        <text class="family-alert-title">{{ alert.title }}</text>
      </view>
      <text class="risk-status pending">待处理</text>
    </view>
    <view class="family-risk-body">
      <view class="risk-info-row">
        <text class="risk-info-label">风险等级</text>
        <text class="risk-info-value danger">{{ alert.level }}风险</text>
      </view>
      <view class="risk-info-row">
        <text class="risk-info-label">诈骗类型</text>
        <text class="risk-info-value">{{ alert.fraudType }}</text>
      </view>
      <text class="family-advice">AI分析：{{ reasonText }}，建议立即提醒家人暂停操作。</text>
    </view>
  </view>
</template>

<script>
export default {
  name: 'FamilyRiskAlert',
  props: {
    alert: { type: Object, default: () => ({ reasons: [] }) }
  },
  emits: ['open'],
  computed: {
    reasonText() {
      return (this.alert.reasons || []).join('、')
    }
  },
  methods: {
    handleOpen() {
      this.$emit('open')
    }
  }
}
</script>

<style scoped>
.family-risk-alert {
  position: relative;
  z-index: 1;
  margin-top: 20rpx;
  padding: 26rpx;
  border-radius: 42rpx;
  background: linear-gradient(135deg, #ffffff 0%, #fffaf1 100%);
  border: 2rpx solid rgba(217, 144, 34, 0.14);
  box-shadow: 0 18rpx 46rpx rgba(34, 61, 91, 0.07);
}

.family-alert-head,
.risk-info-row {
  display: flex;
  align-items: center;
}

.family-alert-head {
  gap: 18rpx;
}

.family-alert-icon {
  width: 72rpx;
  height: 72rpx;
  flex: 0 0 72rpx;
}

.family-alert-copy {
  flex: 1;
  min-width: 0;
}

.family-alert-label,
.family-alert-title,
.risk-info-label,
.risk-info-value,
.family-advice {
  display: block;
}

.family-alert-label {
  color: #93620f;
  font-size: 22rpx;
  font-weight: 860;
}

.family-alert-title {
  margin-top: 6rpx;
  color: #162436;
  font-size: 29rpx;
  line-height: 1.28;
  font-weight: 940;
}

.risk-status {
  flex: 0 0 auto;
  padding: 9rpx 16rpx;
  border-radius: 999rpx;
  font-size: 22rpx;
  font-weight: 880;
}

.risk-status.pending {
  color: #93620f;
  background: #fff3df;
}

.family-risk-body {
  margin-top: 22rpx;
  padding: 22rpx;
  border-radius: 30rpx;
  background: rgba(255, 255, 255, 0.72);
}

.risk-info-row {
  justify-content: space-between;
  gap: 18rpx;
  margin-bottom: 14rpx;
}

.risk-info-label {
  color: #7b8b9f;
  font-size: 23rpx;
  font-weight: 760;
}

.risk-info-value {
  color: #162436;
  font-size: 24rpx;
  font-weight: 900;
}

.risk-info-value.danger {
  color: #d94e4e;
}

.family-advice {
  color: #304257;
  font-size: 24rpx;
  line-height: 1.5;
}
</style>
