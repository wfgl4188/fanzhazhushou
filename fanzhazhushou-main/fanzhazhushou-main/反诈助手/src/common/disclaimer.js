/**
 * AI 检测免责声明（产品级统一文案）
 *
 * 产品口径：AI 检测是「辅助预警」能力，不是终局判定——
 * 任何结果都必须允许用户二次核实（官方渠道 / 家人 / 96110），
 * 所有展示 AI 结论的位置都要带上这一声明，且文案保持同一份来源。
 *
 * 用法：
 *   import { AI_DISCLAIMER } from '@/common/disclaimer.js'
 *   <text>{{ AI_DISCLAIMER.short }}</text>
 */
export const AI_DISCLAIMER = {
  /** 卡片标题 */
  title: 'AI 辅助预警说明',
  /** 极简版：用于按钮下方、标签、列表备注等窄位置 */
  short: 'AI 辅助预警，结果仅供参考',
  /** 标准版：用于检测结果卡片底部 */
  full: '本检测结果由 AI 模型自动生成，仅作为风险预警参考，不构成事实认定或处置结论，不能完全替代人工判断。',
  /** 完整版：含处置指引，用于检测入口、弹窗等显著位置 */
  complete: '本检测结果由 AI 模型自动生成，仅作为风险预警参考，不构成事实认定或处置结论，不能完全替代人工判断。是否涉及诈骗，请以公安机关、银行、官方客服核实结果为准。',
  /** 行动提示：给用户下一步该做什么 */
  action: '拿不准就先停下：不转账、不给验证码，问家人或拨打 96110 反诈专线。'
}

/** 上下文关联研判标签前缀（由监控端下发，混杂在 hit_rules 里） */
export const CONTEXT_TAG_PREFIX = '上下文·'

/**
 * 拆分预警命中项：普通规则 vs 上下文研判标签
 * @param {string[]} rules
 * @returns {{ rules: string[], contextTags: string[] }}
 */
export function splitAlertRules(rules = []) {
  const list = Array.isArray(rules) ? rules : []
  return {
    rules: list.filter((item) => typeof item === 'string' && !item.startsWith(CONTEXT_TAG_PREFIX)),
    contextTags: list
      .filter((item) => typeof item === 'string' && item.startsWith(CONTEXT_TAG_PREFIX))
      .map((item) => item.slice(CONTEXT_TAG_PREFIX.length))
  }
}

export default AI_DISCLAIMER
