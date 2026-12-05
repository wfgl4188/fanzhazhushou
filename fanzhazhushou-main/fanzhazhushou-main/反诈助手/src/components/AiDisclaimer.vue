<template>
  <view class="ai-disclaimer" :class="[`ai-disclaimer-${variant}`, { 'is-inline': inline }]">
    <text class="disclaimer-icon">{{ iconText }}</text>
    <view class="disclaimer-copy">
      <text v-if="showTitle" class="disclaimer-title">{{ title }}</text>
      <text class="disclaimer-text">{{ text }}</text>
      <text v-if="showAction" class="disclaimer-action">{{ actionText }}</text>
    </view>
  </view>
</template>

<script>
/**
 * AI 免责声明卡片
 *
 * 产品要求：凡是展示 AI 检测结论的位置，都必须标注「AI 仅作辅助预警，不能完全替代人工判断」。
 *
 * @prop variant  card=白底卡片（检测入口/结果位） | plain=浅灰底紧凑条（列表/脚注）
 * @prop mode     brief=极简文案 | normal=标准文案 | full=完整文案（含官方核实口径）
 * @prop action   是否展示行动提示（96110）
 */
import { AI_DISCLAIMER } from '../common/disclaimer.js'

export default {
  name: 'AiDisclaimer',
  props: {
    variant: {
      type: String,
      default: 'card'
    },
    mode: {
      type: String,
      default: 'normal'
    },
    action: {
      type: Boolean,
      default: false
    },
    inline: {
      type: Boolean,
      default: false
    },
    title: {
      type: String,
      default: AI_DISCLAIMER.title
    }
  },
  computed: {
    iconText() {
      return '⚠'
    },
    showTitle() {
      return this.variant === 'card' && !this.inline
    },
    text() {
      if (this.mode === 'brief') return AI_DISCLAIMER.short
      if (this.mode === 'full') return AI_DISCLAIMER.complete
      return AI_DISCLAIMER.full
    },
    showAction() {
      return this.action && !!AI_DISCLAIMER.action
    },
    actionText() {
      return AI_DISCLAIMER.action
    }
  }
}
</script>

<style scoped>
.ai-disclaimer {
  display: flex;
  align-items: flex-start;
  gap: 12rpx;
}

.ai-disclaimer-card {
  padding: 22rpx 24rpx;
  border-radius: 28rpx;
  background: #f7f8fa;
  border: 2rpx solid rgba(42, 69, 96, 0.06);
}

.ai-disclaimer-plain {
  padding: 16rpx 18rpx;
  border-radius: 20rpx;
  background: rgba(247, 248, 250, 0.9);
}

.ai-disclaimer.is-inline {
  padding: 0;
  background: transparent;
  border: 0;
}

.disclaimer-icon {
  flex: 0 0 auto;
  font-size: 24rpx;
  line-height: 1.5;
}

.disclaimer-copy {
  flex: 1;
  min-width: 0;
}

.disclaimer-title,
.disclaimer-text,
.disclaimer-action {
  display: block;
}

.disclaimer-title {
  color: #162436;
  font-size: 24rpx;
  line-height: 1.35;
  font-weight: 880;
}

.disclaimer-text {
  margin-top: 8rpx;
  color: #6e7f91;
  font-size: 22rpx;
  line-height: 1.6;
  font-weight: 620;
}

.ai-disclaimer.is-inline .disclaimer-text {
  margin-top: 0;
}

.disclaimer-action {
  margin-top: 8rpx;
  color: #b73535;
  font-size: 22rpx;
  line-height: 1.6;
  font-weight: 760;
}
</style>
