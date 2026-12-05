<template>
  <view class="knowledge-entry" @tap="handleTap">
    <view class="knowledge-copy">
      <text class="knowledge-kicker">{{ kicker }}</text>
      <text class="knowledge-title">{{ title }}</text>
      <text class="knowledge-desc">{{ desc }}</text>
    </view>
    <image class="knowledge-visual" src="/static/images/book.svg" mode="aspectFit" />
  </view>
</template>

<script>
export default {
  name: 'HomeKnowledgeEntry',
  props: {
    kicker: { type: String, default: '3分钟小知识' },
    title: { type: String, default: '客服退款，先回官方 App 核实' },
    desc: { type: String, default: '凡是要求共享屏幕、输入验证码、下载会议软件，都要暂停。' }
  },
  emits: ['open'],
  methods: {
    handleTap() {
      this.$emit('open')
    }
  }
}
</script>

<style scoped>
.knowledge-entry {
  position: relative;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 28rpx;
  padding: 32rpx;
  border-radius: 60rpx;
  background: radial-gradient(circle at 96% 0%, rgba(34, 165, 111, 0.12), transparent 34%), linear-gradient(135deg, #fffdf8, #ffffff 58%, #f4faf6);
  border: 2rpx solid rgba(255, 255, 255, 0.9);
  box-shadow: 0 20rpx 52rpx rgba(34, 61, 91, 0.07);
}

.knowledge-copy {
  flex: 1;
  min-width: 0;
}

.knowledge-kicker {
  display: inline-flex;
  width: fit-content;
  padding: 12rpx 18rpx;
  border-radius: 999rpx;
  color: #93620f;
  background: #fff6e8;
  font-size: 22rpx;
  font-weight: 850;
}

.knowledge-title,
.knowledge-desc {
  display: block;
}

.knowledge-title {
  margin-top: 20rpx;
  color: #162436;
  font-size: 34rpx;
  line-height: 1.32;
  font-weight: 920;
}

.knowledge-desc {
  margin-top: 14rpx;
  color: #6e7f91;
  font-size: 24rpx;
  line-height: 1.5;
}

.knowledge-visual {
  width: 144rpx;
  height: 192rpx;
  flex: 0 0 144rpx;
}
</style>