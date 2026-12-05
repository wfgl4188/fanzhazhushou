<template>
  <scroll-view scroll-x class="mode-scroll" show-scrollbar="false">
    <view class="mode-row">
      <button
        v-for="mode in modes"
        :key="mode.type"
        class="mode-chip"
        :class="[{ active: activeType === mode.type }, `mode-${mode.type}`]"
        @tap="handleSwitch(mode.type)"
      >
        <image class="mode-icon" :src="iconMap[mode.type]" mode="aspectFit" />
        <text class="mode-text">{{ mode.short }}</text>
      </button>
    </view>
  </scroll-view>
</template>

<script>
export default {
  name: 'AnalysisModeTabs',
  props: {
    modes: { type: Array, default: () => [] },
    activeType: { type: String, default: 'image' }
  },
  emits: ['switch'],
  data() {
    return {
      iconMap: {
        image: '/static/images/image-detect.svg',
        text: '/static/images/text-detect.svg',
        audio: '/static/images/audio-detect.svg',
        video: '/static/images/video-detect.svg'
      }
    }
  },
  methods: {
    handleSwitch(type) {
      this.$emit('switch', type)
    }
  }
}
</script>

<style scoped>
.mode-scroll {
  margin: 2rpx -28rpx 0;
  white-space: nowrap;
}

.mode-row {
  display: inline-flex;
  gap: 16rpx;
  padding: 0 28rpx 12rpx;
}

.mode-chip {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12rpx;
  min-height: 76rpx;
  margin: 0;
  padding: 0 22rpx 0 14rpx;
  border-radius: 999rpx;
  background: #ffffff;
  border: 2rpx solid rgba(42, 69, 96, 0.1);
  box-shadow: 0 10rpx 24rpx rgba(34, 61, 91, 0.05);
  line-height: 1;
}

.mode-chip::after {
  border: 0;
}

.mode-chip.active {
  border-color: rgba(40, 104, 216, 0.2);
  background: #edf4ff;
  box-shadow: 0 16rpx 32rpx rgba(40, 104, 216, 0.12);
}

.mode-icon {
  width: 48rpx;
  height: 48rpx;
  flex: 0 0 48rpx;
}

.mode-text {
  color: #304257;
  font-size: 27rpx;
  font-weight: 860;
}

.mode-chip.active .mode-text {
  color: #2868d8;
}
</style>

