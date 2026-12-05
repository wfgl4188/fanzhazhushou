<template>
  <view v-if="member" class="family-safety-records">
    <view class="section-head compact-head">
      <view>
        <text class="section-title-text">家庭风险记录</text>
        <text class="section-subtitle">{{ member.name }} 最近的风险处理情况</text>
      </view>
      <text class="section-link">{{ records.length }}条</text>
    </view>

    <view class="family-record-card">
      <view v-for="record in records" :key="record.time" class="family-record-item">
        <view class="family-record-top">
          <text class="family-record-type">{{ record.type }}</text>
          <text class="family-record-risk" :class="riskTheme(record.risk)">{{ record.risk }}</text>
        </view>
        <text class="family-record-time">{{ record.time }}</text>
        <text class="family-record-advice">AI建议：{{ record.advice }}</text>
      </view>
    </view>
  </view>
</template>

<script>
export default {
  name: 'FamilySafetyRecords',
  props: {
    member: { type: Object, default: null }
  },
  computed: {
    records() {
      return (this.member && this.member.records) || []
    }
  },
  methods: {
    riskTheme(risk) {
      if (risk === '安全') return 'safe'
      if (risk === '高风险') return 'danger'
      return 'warning'
    }
  }
}
</script>

<style scoped>
.family-safety-records,
.section-head,
.family-record-card {
  position: relative;
  z-index: 1;
}

.section-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 24rpx;
  margin: 30rpx 2rpx 18rpx;
}

.section-title-text,
.section-subtitle,
.section-link,
.family-record-type,
.family-record-risk,
.family-record-time,
.family-record-advice {
  display: block;
}

.section-title-text {
  color: #162436;
  font-size: 34rpx;
  line-height: 1.2;
  font-weight: 950;
}

.section-subtitle {
  margin-top: 8rpx;
  color: #7b8b9f;
  font-size: 23rpx;
  line-height: 1.3;
}

.section-link {
  color: #2868d8;
  font-size: 24rpx;
  font-weight: 860;
}

.family-record-card {
  padding: 8rpx 24rpx;
  border-radius: 42rpx;
  background: #ffffff;
  border: 2rpx solid rgba(255, 255, 255, 0.92);
  box-shadow: 0 18rpx 46rpx rgba(34, 61, 91, 0.07);
}

.family-record-item {
  padding: 22rpx 0;
  border-bottom: 2rpx solid rgba(42, 69, 96, 0.06);
}

.family-record-item:last-child {
  border-bottom: 0;
}

.family-record-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18rpx;
}

.family-record-type {
  color: #162436;
  font-size: 28rpx;
  font-weight: 920;
}

.family-record-risk {
  font-size: 23rpx;
  font-weight: 900;
}

.family-record-risk.danger { color: #d94e4e; }
.family-record-risk.warning { color: #d99022; }
.family-record-risk.safe { color: #22a56f; }

.family-record-time {
  margin-top: 8rpx;
  color: #7b8b9f;
  font-size: 22rpx;
}

.family-record-advice {
  margin-top: 10rpx;
  color: #304257;
  font-size: 24rpx;
  line-height: 1.44;
}
</style>
