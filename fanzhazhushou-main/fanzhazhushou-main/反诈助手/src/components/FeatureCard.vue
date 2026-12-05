<template>
  <view class="feature-card" :style="cardStyle" @tap="handleTap">
    <view class="feature-icon" :style="iconStyle">{{ icon }}</view>
    <view class="feature-content">
      <text class="feature-title">{{ title }}</text>
      <text class="feature-desc">{{ desc }}</text>
    </view>
  </view>
</template>

<script>
export default {
  name: 'FeatureCard',
  props: {
    icon: { type: String, default: '' },
    title: { type: String, default: '' },
    desc: { type: String, default: '' },
    bg: { type: String, default: '#f5f8ff' },
    color: { type: String, default: '#1677ff' },
    iconBg: { type: String, default: '#ffffff' }
  },
  emits: ['tap'],
  computed: {
    cardStyle() {
      return { background: this.bg }
    },
    iconStyle() {
      return { background: this.iconBg, color: this.color }
    }
  },
  methods: {
    handleTap() {
      this.$emit('tap')
    }
  }
}
</script>

<style scoped>
.feature-card {
  min-height: 174rpx;
  padding: 24rpx;
  border-radius: 28rpx;
  box-shadow: 0 14rpx 34rpx rgba(30, 54, 96, 0.07);
}

.feature-icon {
  width: 64rpx;
  height: 64rpx;
  border-radius: 22rpx;
  text-align: center;
  line-height: 64rpx;
  font-size: 30rpx;
  font-weight: 900;
  box-shadow: 0 10rpx 24rpx rgba(33, 55, 99, 0.08);
}

.feature-content {
  margin-top: 18rpx;
}

.feature-title,
.feature-desc {
  display: block;
}

.feature-title {
  color: #172033;
  font-size: 29rpx;
  font-weight: 900;
}

.feature-desc {
  margin-top: 8rpx;
  color: #6f7b92;
  font-size: 22rpx;
  line-height: 1.35;
}
</style>
