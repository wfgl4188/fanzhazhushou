<template>
  <view class="chat-list">
    <view
      v-for="message in messages"
      :key="message.id"
      class="message-row"
      :class="message.role"
    >
      <image
        v-if="message.role === 'ai'"
        class="avatar ai-avatar"
        src="/static/images/robot-ai.svg"
        mode="aspectFit"
      />
      <view class="bubble-wrap">
        <view class="bubble">
          <text class="message-text">{{ message.content }}</text>
          <view v-if="message.result" class="result-panel">
            <view class="risk-line">
              <text class="risk-label">风险等级</text>
              <text class="risk-value" :class="message.result.theme">{{ message.result.level }}</text>
            </view>
            <view class="result-block">
              <text class="result-title">AI 判断原因</text>
              <view v-for="reason in message.result.reasons" :key="reason" class="result-row">
                <view class="reason-dot" :class="message.result.theme"></view>
                <text class="result-item">{{ reason }}</text>
              </view>
            </view>
            <view class="result-block advice">
              <text class="result-title">安全建议</text>
              <view v-for="advice in message.result.advices" :key="advice" class="result-row">
                <image class="check-icon" src="/static/images/check.svg" mode="aspectFit" />
                <text class="result-item">{{ advice }}</text>
              </view>
            </view>
          </view>
        </view>
      </view>
      <image
        v-if="message.role === 'user'"
        class="avatar user-avatar"
        src="/static/images/user-avatar.svg"
        mode="aspectFit"
      />
    </view>
  </view>
</template>

<script>
export default {
  name: 'AIChat',
  props: {
    messages: {
      type: Array,
      default: () => []
    }
  }
}
</script>

<style scoped>
.chat-list {
  display: flex;
  flex-direction: column;
  gap: 30rpx;
}

.message-row {
  display: flex;
  align-items: flex-start;
  gap: 16rpx;
}

.message-row.user {
  justify-content: flex-end;
}

.avatar {
  width: 68rpx;
  height: 68rpx;
  flex: 0 0 68rpx;
  border-radius: 24rpx;
}

.ai-avatar {
  box-shadow: 0 14rpx 28rpx rgba(40, 104, 216, 0.14);
}

.user-avatar {
  box-shadow: 0 12rpx 26rpx rgba(34, 61, 91, 0.06);
}

.bubble-wrap {
  max-width: 590rpx;
}

.bubble {
  position: relative;
  padding: 24rpx 26rpx;
  border-radius: 12rpx 30rpx 30rpx 30rpx;
  background: #ffffff;
  border: 2rpx solid rgba(255, 255, 255, 0.92);
  box-shadow: 0 18rpx 46rpx rgba(34, 61, 91, 0.08);
}

.message-row.ai .bubble::before {
  content: '';
  position: absolute;
  left: -10rpx;
  top: 18rpx;
  width: 22rpx;
  height: 22rpx;
  border-radius: 6rpx;
  background: #ffffff;
  transform: rotate(45deg);
}

.message-row.user .bubble {
  border-radius: 30rpx 12rpx 30rpx 30rpx;
  background: #2868d8;
  border-color: #2868d8;
  box-shadow: 0 18rpx 40rpx rgba(40, 104, 216, 0.18);
}

.message-row.user .bubble::after {
  content: '';
  position: absolute;
  right: -10rpx;
  top: 18rpx;
  width: 22rpx;
  height: 22rpx;
  border-radius: 6rpx;
  background: #2868d8;
  transform: rotate(45deg);
}

.message-text,
.risk-label,
.risk-value,
.result-title,
.result-item {
  display: block;
}

.message-text {
  position: relative;
  z-index: 1;
  color: #162436;
  font-size: 28rpx;
  line-height: 1.62;
}

.message-row.user .message-text {
  color: #ffffff;
}

.result-panel {
  position: relative;
  z-index: 1;
  margin-top: 22rpx;
  padding: 24rpx;
  border-radius: 28rpx;
  background: #f7faff;
  border: 2rpx solid rgba(40, 104, 216, 0.08);
}

.risk-line {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18rpx;
  padding-bottom: 18rpx;
  border-bottom: 2rpx solid rgba(42, 69, 96, 0.06);
}

.risk-label {
  color: #6e7f91;
  font-size: 23rpx;
  font-weight: 720;
}

.risk-value {
  font-size: 30rpx;
  font-weight: 940;
}

.risk-value.danger {
  color: #d94e4e;
}

.risk-value.warning {
  color: #d99022;
}

.risk-value.safe {
  color: #22a56f;
}

.result-block {
  margin-top: 20rpx;
}

.result-title {
  color: #162436;
  font-size: 25rpx;
  font-weight: 900;
}

.result-row {
  display: flex;
  align-items: flex-start;
  gap: 14rpx;
  margin-top: 12rpx;
}

.reason-dot {
  width: 14rpx;
  height: 14rpx;
  flex: 0 0 14rpx;
  margin-top: 12rpx;
  border-radius: 50%;
  background: #d99022;
}

.reason-dot.danger {
  background: #d94e4e;
}

.reason-dot.safe {
  background: #22a56f;
}

.check-icon {
  width: 30rpx;
  height: 30rpx;
  flex: 0 0 30rpx;
  margin-top: 3rpx;
}

.result-item {
  flex: 1;
  color: #304257;
  font-size: 24rpx;
  line-height: 1.5;
}

.result-block.advice {
  padding: 20rpx;
  border-radius: 24rpx;
  background: #f5fbf8;
}
</style>
