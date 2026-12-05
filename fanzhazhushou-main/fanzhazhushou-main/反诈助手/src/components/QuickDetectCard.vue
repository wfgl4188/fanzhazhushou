<template>
  <view class="quick-detect-card">
    <view class="detect-intro">
      <image class="scan-icon" src="/static/images/scan.svg" mode="aspectFit" />
      <view class="intro-copy">
        <text class="intro-title">识别链接、二维码、验证码和转账诱导</text>
        <text class="intro-desc">不确定的内容，先交给 AI 扫一遍。</text>
      </view>
    </view>

    <button
      v-if="primaryFeature"
      class="primary-detect"
      @tap="handleDetect(primaryFeature.type)"
    >
      <image class="action-icon" :src="primaryFeature.iconSrc" mode="aspectFit" />
      <view class="action-copy">
        <text class="action-title">{{ primaryFeature.title }}</text>
        <text class="action-desc">{{ primaryFeature.desc }}</text>
      </view>
      <view class="arrow">→</view>
    </button>

    <view class="secondary-row">
      <button
        v-for="feature in secondaryFeatures"
        :key="feature.type"
        class="secondary-detect"
        @tap="handleDetect(feature.type)"
      >
        <image class="secondary-icon" :src="feature.iconSrc" mode="aspectFit" />
        <text class="secondary-title">{{ feature.title }}</text>
        <text class="secondary-desc">{{ feature.shortDesc || feature.desc }}</text>
      </button>
    </view>
  </view>
</template>

<script>
export default {
  name: 'QuickDetectCard',
  props: {
    features: {
      type: Array,
      default: () => []
    }
  },
  emits: ['detect'],
  computed: {
    orderedFeatures() {
      const order = ['image', 'text', 'audio', 'video']
      return [...this.features].sort((left, right) => order.indexOf(left.type) - order.indexOf(right.type))
    },
    primaryFeature() {
      return this.orderedFeatures.find((feature) => feature.type === 'image') || this.orderedFeatures[0]
    },
    secondaryFeatures() {
      const primary = this.primaryFeature
      return this.orderedFeatures.filter((feature) => !primary || feature.type !== primary.type)
    }
  },
  methods: {
    handleDetect(type) {
      this.$emit('detect', type)
    }
  }
}
</script>

<style scoped>
.quick-detect-card {
  padding: 32rpx;
  border-radius: 60rpx;
  background: #ffffff;
  border: 2rpx solid rgba(255, 255, 255, 0.88);
  box-shadow: 0 20rpx 52rpx rgba(34, 61, 91, 0.07);
}

.detect-intro {
  display: flex;
  align-items: center;
  gap: 26rpx;
  padding-bottom: 28rpx;
  border-bottom: 2rpx solid rgba(42, 69, 96, 0.11);
}

.scan-icon {
  width: 104rpx;
  height: 104rpx;
  flex: 0 0 104rpx;
}

.intro-copy {
  flex: 1;
  min-width: 0;
}

.intro-title,
.intro-desc {
  display: block;
}

.intro-title {
  color: #162436;
  font-size: 32rpx;
  line-height: 1.25;
  font-weight: 920;
}

.intro-desc {
  margin-top: 10rpx;
  color: #6e7f91;
  font-size: 24rpx;
  line-height: 1.4;
}

.primary-detect {
  display: flex;
  align-items: center;
  gap: 22rpx;
  width: 100%;
  min-height: 180rpx;
  margin-top: 28rpx;
  padding: 26rpx;
  border-radius: 44rpx;
  background: linear-gradient(135deg, #f8fbff, #ffffff);
  border: 2rpx solid rgba(40, 104, 216, 0.16);
  text-align: left;
}

.action-icon {
  width: 84rpx;
  height: 84rpx;
  flex: 0 0 84rpx;
}

.action-copy {
  flex: 1;
  min-width: 0;
}

.action-title,
.action-desc {
  display: block;
}

.action-title {
  color: #162436;
  font-size: 30rpx;
  line-height: 1.2;
  font-weight: 900;
}

.action-desc {
  margin-top: 10rpx;
  color: #6e7f91;
  font-size: 22rpx;
  line-height: 1.35;
}

.arrow {
  width: 68rpx;
  height: 68rpx;
  flex: 0 0 68rpx;
  border-radius: 26rpx;
  color: #ffffff;
  background: #2868d8;
  text-align: center;
  line-height: 68rpx;
  font-size: 34rpx;
  font-weight: 900;
}

.secondary-row {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 14rpx;
  margin-top: 16rpx;
}

.secondary-detect {
  min-width: 0;
  min-height: 148rpx;
  padding: 18rpx 10rpx;
  border-radius: 34rpx;
  background: #fbfcfe;
  border: 2rpx solid rgba(42, 69, 96, 0.1);
  text-align: center;
}

.secondary-icon {
  width: 58rpx;
  height: 58rpx;
  margin: 0 auto;
}

.secondary-title,
.secondary-desc {
  display: block;
}

.secondary-title {
  margin-top: 12rpx;
  color: #162436;
  font-size: 25rpx;
  line-height: 1.2;
  font-weight: 900;
}

.secondary-desc {
  margin-top: 6rpx;
  color: #6e7f91;
  font-size: 20rpx;
  line-height: 1.25;
}
</style>