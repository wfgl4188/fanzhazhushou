<template>
  <view class="home-notice-card" @tap="handleOpen">
    <image class="notice-icon" src="/static/images/alert.svg" mode="aspectFit" />
    <view class="notice-copy">
      <text class="notice-title">{{ noticeTitle }}</text>
      <text class="notice-desc">{{ noticeDesc }}</text>
    </view>
    <text class="detail-link">详情</text>
  </view>
</template>

<script>
export default {
  name: 'HomeNoticeCard',
  props: {
    noticeTitle: { type: String, default: '今日发现 1 条可疑内容' },
    noticeDesc: { type: String, default: '疑似退款客服链接，建议先核实官方渠道。' }
  },
  emits: ['open'],
  methods: {
    handleOpen() {
      this.$emit('open')
    }
  }
}
</script>

<style scoped>
.home-notice-card {
  display: grid;
  grid-template-columns: auto 1fr auto;
  align-items: center;
  gap: 24rpx;
  padding: 30rpx;
  border-radius: 48rpx;
  background: #ffffff;
  border: 2rpx solid rgba(255, 255, 255, 0.9);
  box-shadow: 0 20rpx 52rpx rgba(34, 61, 91, 0.07);
}

.notice-icon {
  width: 88rpx;
  height: 88rpx;
  flex: 0 0 88rpx;
}

.notice-copy {
  min-width: 0;
}

.notice-title,
.notice-desc {
  display: block;
}

.notice-title {
  color: #162436;
  font-size: 30rpx;
  line-height: 1.25;
  font-weight: 900;
}

.notice-desc {
  margin-top: 10rpx;
  color: #6e7f91;
  font-size: 24rpx;
  line-height: 1.35;
}

.detail-link {
  color: #2868d8;
  font-size: 24rpx;
  font-weight: 860;
  white-space: nowrap;
}
</style>