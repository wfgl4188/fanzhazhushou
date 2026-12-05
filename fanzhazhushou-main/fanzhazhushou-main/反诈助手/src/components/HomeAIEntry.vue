<template>
  <view class="home-ai-entry">
    <view class="ai-kicker"><text class="kicker-dot"></text><text>反诈 AI 在线</text></view>
    <text class="hero-title">不确定是不是诈骗？让我先帮你判断</text>
    <text class="hero-desc">可疑短信、陌生电话、二维码、转账要求，都可以先问我。给你风险等级和下一步建议。</text>

    <view class="ask-panel">
      <view class="ask-row" @tap="handleChat">
        <image class="robot-icon" src="/static/images/robot-ai.svg" mode="aspectFit" />
        <text class="ask-placeholder">例如：客服让我点链接退款，是真的吗？</text>
        <button class="ask-button" @tap.stop="handleChat">问问</button>
      </view>
      <scroll-view scroll-x class="question-scroll" show-scrollbar="false">
        <view class="question-chips">
          <text
            v-for="question in questions"
            :key="question"
            class="question-chip"
            @tap="handleAsk(question)"
          >{{ question }}</text>
        </view>
      </scroll-view>
    </view>
  </view>
</template>

<script>
export default {
  name: 'HomeAIEntry',
  props: {
    questions: {
      type: Array,
      default: () => []
    }
  },
  emits: ['chat', 'ask'],
  methods: {
    handleChat() {
      this.$emit('chat')
    },
    handleAsk(question) {
      this.$emit('ask', question)
    }
  }
}
</script>

<style scoped>
.home-ai-entry {
  position: relative;
  overflow: hidden;
  padding: 44rpx 44rpx 38rpx;
  border-radius: 64rpx;
  background: radial-gradient(circle at 92% 10%, rgba(40, 104, 216, 0.11), transparent 32%), linear-gradient(145deg, #ffffff 0%, #fbfdff 58%, #f8fbf6 100%);
  border: 2rpx solid rgba(255, 255, 255, 0.9);
  box-shadow: 0 36rpx 84rpx rgba(34, 61, 91, 0.1);
}

.home-ai-entry::before {
  content: '';
  position: absolute;
  right: -84rpx;
  bottom: -104rpx;
  width: 320rpx;
  height: 320rpx;
  border-radius: 50%;
  background: rgba(34, 165, 111, 0.08);
}

.home-ai-entry::after {
  content: '';
  position: absolute;
  left: 0;
  top: 52rpx;
  width: 10rpx;
  height: 164rpx;
  border-radius: 0 999rpx 999rpx 0;
  background: #2868d8;
}

.ai-kicker,
.hero-title,
.hero-desc,
.ask-panel {
  position: relative;
  z-index: 1;
}

.ai-kicker {
  display: flex;
  align-items: center;
  gap: 14rpx;
  width: fit-content;
  min-height: 60rpx;
  padding: 0 24rpx;
  border-radius: 999rpx;
  color: #16734b;
  background: #edf9f3;
  font-size: 24rpx;
  font-weight: 850;
}

.kicker-dot {
  width: 14rpx;
  height: 14rpx;
  border-radius: 50%;
  background: #22a56f;
  box-shadow: 0 0 0 10rpx rgba(34, 165, 111, 0.12);
}

.hero-title {
  display: block;
  margin-top: 32rpx;
  color: #162436;
  font-size: 54rpx;
  line-height: 1.14;
  font-weight: 950;
  letter-spacing: -1.4rpx;
}

.hero-desc {
  display: block;
  margin-top: 20rpx;
  color: #6e7f91;
  font-size: 28rpx;
  line-height: 1.56;
  font-weight: 580;
}

.ask-panel {
  margin-top: 36rpx;
  padding: 20rpx;
  border-radius: 44rpx;
  background: #f5f8fc;
  border: 2rpx solid rgba(40, 104, 216, 0.08);
}

.ask-row {
  display: flex;
  align-items: center;
  gap: 18rpx;
  min-height: 92rpx;
}

.robot-icon {
  width: 92rpx;
  height: 92rpx;
  flex: 0 0 92rpx;
  filter: drop-shadow(0 18rpx 28rpx rgba(40, 104, 216, 0.16));
}

.ask-placeholder {
  flex: 1;
  min-width: 0;
  color: #9ba9b7;
  font-size: 26rpx;
  font-weight: 650;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.ask-button {
  min-width: 128rpx;
  min-height: 80rpx;
  border-radius: 28rpx;
  color: #ffffff;
  background: #2868d8;
  font-size: 27rpx;
  font-weight: 900;
  box-shadow: 0 20rpx 40rpx rgba(40, 104, 216, 0.2);
}

.question-scroll {
  margin-top: 18rpx;
  white-space: nowrap;
}

.question-chips {
  display: inline-flex;
  gap: 14rpx;
  padding-right: 8rpx;
}

.question-chip {
  flex: 0 0 auto;
  padding: 16rpx 20rpx;
  border-radius: 999rpx;
  color: #304257;
  background: #ffffff;
  border: 2rpx solid rgba(42, 69, 96, 0.1);
  font-size: 24rpx;
  font-weight: 760;
}
</style>