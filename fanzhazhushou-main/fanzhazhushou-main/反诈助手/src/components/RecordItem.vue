<template>
  <view class="record-item card" @tap="handleTap">
    <view class="type-icon">{{ record.type }}</view>
    <view class="record-main">
      <view class="record-top">
        <text class="record-title">{{ record.title }}</text>
        <text class="risk-tag" :class="record.theme">{{ record.risk }}</text>
      </view>
      <text class="record-meta">{{ record.time }} · {{ record.fraudType }}</text>
    </view>
  </view>
</template>

<script>
export default {
  name: 'RecordItem',
  props: {
    record: {
      type: Object,
      default: () => ({
        type: '文本',
        title: '分析记录',
        time: '刚刚',
        risk: '待分析',
        fraudType: '暂无类型',
        theme: 'warning'
      })
    }
  },
  emits: ['tap'],
  methods: {
    handleTap() {
      this.$emit('tap', this.record)
    }
  }
}
</script>

<style scoped>
.record-item {
  display: flex;
  align-items: center;
  gap: 18rpx;
  padding: 24rpx;
}

.type-icon {
  width: 70rpx;
  height: 70rpx;
  flex: 0 0 70rpx;
  border-radius: 24rpx;
  background: #edf5ff;
  color: #1677ff;
  text-align: center;
  line-height: 70rpx;
  font-size: 22rpx;
  font-weight: 900;
}

.record-main {
  flex: 1;
  min-width: 0;
}

.record-top {
  display: flex;
  align-items: center;
  gap: 12rpx;
}

.record-title,
.record-meta {
  display: block;
}

.record-title {
  flex: 1;
  color: #172033;
  font-size: 29rpx;
  font-weight: 900;
}

.risk-tag {
  padding: 6rpx 12rpx;
  border-radius: 999rpx;
  font-size: 21rpx;
  font-weight: 800;
}

.risk-tag.danger {
  background: #fff1f0;
  color: #ff4d4f;
}

.risk-tag.warning {
  background: #fff7e8;
  color: #f59e0b;
}

.risk-tag.safe {
  background: #eefbf4;
  color: #19b26b;
}

.record-meta {
  margin-top: 10rpx;
  color: #8a94a8;
  font-size: 23rpx;
}
</style>
