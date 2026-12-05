<template>
  <view class="analysis-result-panel">
    <view v-if="isElder" class="elder-result-card">
      <image class="elder-alert-icon" src="/static/images/risk-danger.svg" mode="aspectFit" />
      <text class="elder-warning">{{ elderWarningTitle }}</text>
      <text class="elder-result-text">{{ elderResultText }}</text>
      <view class="elder-rule-list">
        <text v-for="advice in elderAdviceList" :key="advice" class="elder-rule">{{ advice }}</text>
      </view>
      <button class="elder-contact-btn" @tap="handleContact">联系家人</button>
    </view>

    <block v-else>
      <view class="risk-summary-card" :class="`theme-${result.theme}`">
        <view class="risk-top">
          <image class="risk-icon" :src="riskIcon" mode="aspectFit" />
          <view class="risk-copy">
            <text class="risk-label">风险等级</text>
            <text class="risk-level">{{ result.level }}</text>
          </view>
          <text class="risk-badge" :class="result.theme">{{ riskStatusText }}</text>
        </view>
        <view class="fraud-row">
          <text class="fraud-label">诈骗类型</text>
          <text class="fraud-value">{{ result.fraudType }}</text>
        </view>
        <text class="risk-summary">{{ result.summary }}</text>
        <view class="ai-proof-grid">
          <view v-for="item in aiProofItems" :key="item.label" class="ai-proof-item">
            <text class="proof-label">{{ item.label }}</text>
            <text class="proof-value">{{ item.value }}</text>
          </view>
        </view>
      </view>

      <view class="detail-card">
        <view class="detail-block">
          <text class="detail-title">风险原因</text>
          <view v-for="reason in result.reasons" :key="reason" class="detail-line">
            <text class="reason-dot danger"></text>
            <text class="detail-text">{{ reason }}</text>
          </view>
        </view>

        <view class="detail-block advice-block">
          <text class="detail-title">安全建议</text>
          <view v-for="advice in result.advices" :key="advice" class="detail-line">
            <image class="check-icon" src="/static/images/check.svg" mode="aspectFit" />
            <text class="detail-text">{{ advice }}</text>
          </view>
        </view>
      </view>
    </block>

    <view class="action-row">
      <button class="ghost-action" open-type="share">分享结果</button>
      <button class="primary-action" @tap="handleSave">保存记录</button>
    </view>
  </view>
</template>

<script>
export default {
  name: 'AnalysisResultPanel',
  props: {
    result: { type: Object, default: () => ({}) },
    isElder: { type: Boolean, default: false }
  },
  emits: ['save', 'contact'],
  computed: {
    riskIcon() {
      if (this.result.theme === 'safe') return '/static/images/check.svg'
      if (this.result.theme === 'warning') return '/static/images/alert.svg'
      return '/static/images/risk-danger.svg'
    },
    riskStatusText() {
      if (this.result.theme === 'safe') return '可放心'
      if (this.result.theme === 'warning') return '需核实'
      return '先暂停'
    },
    confidenceText() {
      if (this.result.confidence) return this.result.confidence
      if (this.result.theme === 'danger') return '92%'
      if (this.result.theme === 'warning') return '76%'
      return '68%'
    },
    nextAction() {
      if (this.result.theme === 'danger') return '停止操作'
      if (this.result.theme === 'warning') return '官方核实'
      return '继续留意'
    },
    aiProofItems() {
      return [
        { label: 'AI 置信度', value: this.confidenceText },
        { label: '核验重点', value: this.result.fraudType || '来源身份' },
        { label: '下一步', value: this.nextAction }
      ]
    },
    elderWarningTitle() {
      if (this.result.theme === 'safe') return '暂时安全'
      if (this.result.theme === 'warning') return '先别急'
      return '小心！'
    },
    elderResultText() {
      if (this.result.theme === 'safe') return '暂时没发现明显诈骗，但也不要随便给验证码。'
      if (this.result.theme === 'warning') return '这个需要再问清楚，先不要点链接或转钱。'
      return '这个很可能是骗子，先停止操作。'
    },
    elderAdviceList() {
      const advices = this.result.advices && this.result.advices.length ? this.result.advices : ['不要转钱', '不要告诉验证码', '先联系家人']
      return advices.slice(0, 3)
    }
  },
  methods: {
    handleSave() {
      this.$emit('save')
    },
    handleContact() {
      this.$emit('contact')
    }
  }
}
</script>

<style scoped>
.analysis-result-panel {
  margin-top: 30rpx;
}

.risk-summary-card,
.detail-card,
.elder-result-card {
  border-radius: 60rpx;
  background: #ffffff;
  border: 2rpx solid rgba(255, 255, 255, 0.9);
  box-shadow: 0 24rpx 64rpx rgba(34, 61, 91, 0.08);
}

.risk-summary-card {
  padding: 32rpx;
  overflow: hidden;
}

.risk-summary-card.theme-danger {
  border-color: rgba(217, 78, 78, 0.16);
  background: linear-gradient(145deg, #ffffff 0%, #fff8f8 100%);
}

.risk-summary-card.theme-warning {
  border-color: rgba(217, 144, 34, 0.16);
  background: linear-gradient(145deg, #ffffff 0%, #fffaf1 100%);
}

.risk-summary-card.theme-safe {
  border-color: rgba(34, 165, 111, 0.16);
  background: linear-gradient(145deg, #ffffff 0%, #f5fbf8 100%);
}

.risk-top {
  display: flex;
  align-items: center;
  gap: 22rpx;
}

.risk-icon {
  width: 92rpx;
  height: 92rpx;
  flex: 0 0 92rpx;
}

.risk-copy {
  flex: 1;
  min-width: 0;
}

.risk-label,
.risk-level,
.fraud-label,
.fraud-value,
.risk-summary,
.detail-title,
.detail-text {
  display: block;
}

.risk-label,
.fraud-label {
  color: #6e7f91;
  font-size: 23rpx;
  font-weight: 720;
}

.risk-level {
  margin-top: 8rpx;
  color: #162436;
  font-size: 42rpx;
  line-height: 1.1;
  font-weight: 950;
}

.risk-badge {
  flex: 0 0 auto;
  padding: 12rpx 18rpx;
  border-radius: 999rpx;
  font-size: 22rpx;
  font-weight: 900;
}

.risk-badge.danger {
  color: #b73535;
  background: #fff0f0;
}

.risk-badge.warning {
  color: #93620f;
  background: #fff6e8;
}

.risk-badge.safe {
  color: #16734b;
  background: #edf9f3;
}

.fraud-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24rpx;
  margin-top: 30rpx;
  padding: 24rpx;
  border-radius: 34rpx;
  background: rgba(255, 255, 255, 0.72);
  border: 2rpx solid rgba(42, 69, 96, 0.08);
}

.fraud-value {
  color: #162436;
  font-size: 27rpx;
  line-height: 1.3;
  font-weight: 900;
  text-align: right;
}

.risk-summary {
  margin-top: 22rpx;
  color: #304257;
  font-size: 26rpx;
  line-height: 1.55;
}

.ai-proof-grid {
  display: flex;
  gap: 14rpx;
  margin-top: 24rpx;
}

.ai-proof-item {
  flex: 1;
  min-width: 0;
  padding: 18rpx;
  border-radius: 28rpx;
  background: rgba(255, 255, 255, 0.76);
  border: 2rpx solid rgba(42, 69, 96, 0.07);
}

.proof-label,
.proof-value {
  display: block;
}

.proof-label {
  color: #7b8b9f;
  font-size: 21rpx;
  font-weight: 760;
}

.proof-value {
  margin-top: 8rpx;
  color: #162436;
  font-size: 24rpx;
  line-height: 1.25;
  font-weight: 920;
}
.detail-card {
  margin-top: 22rpx;
  padding: 32rpx;
}

.detail-block + .detail-block {
  margin-top: 30rpx;
}

.detail-title {
  margin-bottom: 18rpx;
  color: #162436;
  font-size: 32rpx;
  line-height: 1.2;
  font-weight: 940;
}

.detail-line {
  display: flex;
  align-items: flex-start;
  gap: 18rpx;
  padding: 14rpx 0;
}

.reason-dot {
  width: 16rpx;
  height: 16rpx;
  flex: 0 0 16rpx;
  margin-top: 12rpx;
  border-radius: 50%;
}

.reason-dot.danger {
  background: #d94e4e;
}

.check-icon {
  width: 34rpx;
  height: 34rpx;
  flex: 0 0 34rpx;
  margin-top: 2rpx;
}

.detail-text {
  flex: 1;
  color: #304257;
  font-size: 26rpx;
  line-height: 1.48;
}

.advice-block {
  padding: 24rpx;
  border-radius: 36rpx;
  background: #f5fbf8;
}

.action-row {
  display: flex;
  gap: 18rpx;
  margin-top: 24rpx;
}

.ghost-action,
.primary-action {
  flex: 1;
  min-height: 92rpx;
  margin: 0;
  border-radius: 32rpx;
  font-size: 28rpx;
  font-weight: 920;
  line-height: 92rpx;
}

.ghost-action::after,
.primary-action::after,
.elder-contact-btn::after {
  border: 0;
}

.ghost-action {
  color: #2868d8;
  background: #edf4ff;
}

.primary-action {
  color: #ffffff;
  background: #2868d8;
  box-shadow: 0 24rpx 48rpx rgba(40, 104, 216, 0.2);
}

.elder-result-card {
  padding: 38rpx;
}

.elder-alert-icon {
  width: 96rpx;
  height: 96rpx;
}

.elder-warning,
.elder-result-text,
.elder-rule {
  display: block;
}

.elder-warning {
  margin-top: 18rpx;
  color: #d94e4e;
  font-size: 46rpx;
  font-weight: 950;
}

.elder-result-text {
  margin-top: 12rpx;
  color: #162436;
  font-size: 40rpx;
  line-height: 1.28;
  font-weight: 940;
}

.elder-rule-list {
  margin-top: 24rpx;
}

.elder-rule {
  margin-top: 14rpx;
  color: #304257;
  font-size: 34rpx;
  line-height: 1.35;
  font-weight: 850;
}

.elder-contact-btn {
  min-height: 108rpx;
  margin-top: 30rpx;
  border-radius: 32rpx;
  color: #ffffff;
  background: #2868d8;
  font-size: 34rpx;
  font-weight: 920;
  line-height: 108rpx;
}
</style>

