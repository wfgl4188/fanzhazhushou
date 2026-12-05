<script setup lang="ts">
/* ============================================================
   RiskDetailView — 风险详情页（增强版）
   内容展示 · AI分析过程 · AI结果 · 管理员处理记录 · 审核操作
   ============================================================ */

import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'
import { fetchDetectionDetail, reviewDetection } from '../api/risk'
import type { DetectionRecord, RiskLevel, DetectionStatus, AiAnalysisStep, AdminProcessRecord } from '../types'

const route = useRoute()
const router = useRouter()
const record = ref<DetectionRecord | null>(null)
const loading = ref(true)
const reviewNote = ref('')
const submitting = ref(false)

onMounted(async () => {
  const id = route.params.id as string
  try {
    const res = await fetchDetectionDetail(id)
    if (res.data?.record) {
      record.value = res.data.record
    }
  } catch {
    ElMessage.error('获取检测详情失败')
  } finally {
    loading.value = false
  }
})

/* ---- 工具函数 ---- */
function typeLabel(t: string): string {
  return { image: '图片', audio: '音频', video: '视频', text: '文本' }[t] || t
}

function typeIcon(t: string): string {
  return { image: '🖼️', audio: '🎙️', video: '🎬', text: '📝' }[t] || '📄'
}

function riskLabel(l: RiskLevel): string {
  return { high: '高风险', medium: '中风险', low: '低风险', none: '安全' }[l]
}

function riskColor(l: RiskLevel): string {
  return { high: '#e54545', medium: '#f0a040', low: '#22a56f', none: '#a0aec0' }[l]
}

function riskBg(l: RiskLevel): string {
  return { high: '#fff0f0', medium: '#fff8ed', low: '#edf9f3', none: '#f4f7fc' }[l]
}

function statusLabel(s: DetectionStatus): string {
  return { pending: '待审核', reviewed: '已审核', dismissed: '已忽略' }[s]
}

function statusColor(s: DetectionStatus): string {
  return { pending: '#f0a040', reviewed: '#22a56f', dismissed: '#a0aec0' }[s]
}

const scoreColor = computed(() => {
  const s = record.value?.riskScore ?? 0
  return s >= 80 ? '#e54545' : s >= 50 ? '#f0a040' : '#22a56f'
})

const scoreLabel = computed(() => {
  const s = record.value?.riskScore ?? 0
  return s >= 80 ? '高度可疑' : s >= 50 ? '需关注' : '风险较低'
})

const confidenceColor = computed(() => {
  const c = record.value?.fraudTypeConfidence ?? 0
  return c >= 90 ? '#22a56f' : c >= 70 ? '#f0a040' : '#e54545'
})

/* ---- AI步骤状态样式 ---- */
function stepStatusIcon(s: AiAnalysisStep['status']): string {
  return { success: '✅', warning: '⚠️', processing: '🔄' }[s]
}

function stepStatusColor(s: AiAnalysisStep['status']): string {
  return { success: '#22a56f', warning: '#f0a040', processing: '#2868d8' }[s]
}

/* ---- 管理员操作标签 ---- */
function adminActionLabel(a: AdminProcessRecord['action']): string {
  return { reviewed: '审核通过', dismissed: '已忽略', escalated: '已升级', noted: '备注记录', reopened: '重新打开' }[a]
}

function adminActionColor(a: AdminProcessRecord['action']): string {
  return { reviewed: '#22a56f', dismissed: '#a0aec0', escalated: '#e54545', noted: '#2868d8', reopened: '#f0a040' }[a]
}

/* ---- 操作 ---- */
async function handleReview() {
  if (submitting.value) return
  try {
    await ElMessageBox.confirm('确认审核通过该记录？', '审核确认', { confirmButtonText: '审核通过', cancelButtonText: '取消', type: 'warning' })
    submitting.value = true
    await reviewDetection(record.value!.id, 'reviewed', reviewNote.value || undefined)
    ElMessage.success('审核完成')
    router.back()
  } catch { /* */ }
  finally { submitting.value = false }
}

async function handleDismiss() {
  if (submitting.value) return
  try {
    await ElMessageBox.confirm('确认忽略该检测记录？（忽略后不再告警）', '忽略确认', { confirmButtonText: '确认忽略', cancelButtonText: '取消', type: 'warning' })
    submitting.value = true
    await reviewDetection(record.value!.id, 'dismissed', reviewNote.value || undefined)
    ElMessage.success('已忽略')
    router.back()
  } catch { /* */ }
  finally { submitting.value = false }
}

function goBack() { router.back() }
</script>

<template>
  <div class="detail-page" v-loading="loading">
    <!-- 顶部导航 -->
    <div class="detail-top">
      <button class="back-btn" @click="goBack">
        <el-icon><ArrowLeft /></el-icon>
        <span>返回列表</span>
      </button>
      <div class="top-status" v-if="record">
        <span class="status-badge" :style="{ background: statusColor(record.status) + '18', color: statusColor(record.status) }">
          {{ statusLabel(record.status) }}
        </span>
      </div>
    </div>

    <template v-if="record">
      <div class="detail-grid">
        <!-- 左侧：详细内容 -->
        <div class="detail-main">
          <!-- 检测内容卡片 -->
          <div class="info-card">
            <div class="card-head">
              <h3 class="card-title">{{ typeIcon(record.type) }} 检测内容</h3>
              <el-tag size="small">{{ typeLabel(record.type) }}</el-tag>
            </div>
            <div class="content-display">
              <div v-if="record.type === 'text'" class="text-content">{{ record.content }}</div>
              <div v-else-if="record.type === 'image'" class="media-placeholder">
                <div class="media-icon">🖼️</div>
                <div class="media-name">{{ record.content }}</div>
                <div class="media-hint">图片内容预览（后续接入文件服务）</div>
              </div>
              <div v-else-if="record.type === 'audio'" class="media-placeholder audio">
                <div class="media-icon">🎙️</div>
                <div class="media-name">{{ record.content }}</div>
                <div class="audio-mock"><div class="audio-wave"></div><div class="audio-time">02:34</div></div>
              </div>
              <div v-else-if="record.type === 'video'" class="media-placeholder video">
                <div class="media-icon">🎬</div>
                <div class="media-name">{{ record.content }}</div>
                <div class="media-hint">视频内容预览（后续接入文件服务）</div>
              </div>
            </div>
          </div>

          <!-- 🆕 AI 分析过程 -->
          <div class="info-card" v-if="record.aiAnalysisSteps && record.aiAnalysisSteps.length">
            <div class="card-head">
              <h3 class="card-title">🧠 AI 分析过程</h3>
              <el-tag size="small" type="info">{{ record.aiAnalysisSteps.length }} 步分析</el-tag>
            </div>
            <div class="analysis-steps">
              <div
                class="step-item"
                v-for="step in record.aiAnalysisSteps"
                :key="step.step"
                :style="{ borderLeftColor: stepStatusColor(step.status) }"
              >
                <div class="step-header">
                  <span class="step-badge" :style="{ background: stepStatusColor(step.status) + '18', color: stepStatusColor(step.status) }">
                    {{ stepStatusIcon(step.status) }} 步骤 {{ step.step }}
                  </span>
                  <span class="step-name">{{ step.name }}</span>
                  <span class="step-conf" :style="{ color: stepStatusColor(step.status) }">
                    置信度 {{ step.confidence }}%
                  </span>
                </div>
                <div class="step-desc">{{ step.description }}</div>
                <div class="step-result" :style="{ background: stepStatusColor(step.status) + '08' }">
                  {{ step.result }}
                </div>
              </div>
            </div>
          </div>

          <!-- AI 分析结果 -->
          <div class="info-card">
            <div class="card-head">
              <h3 class="card-title">🤖 AI 分析结果</h3>
              <span v-if="record.modelName" class="card-extra">{{ record.modelName }}</span>
            </div>

            <!-- 风险等级 + 评分 -->
            <div class="risk-summary">
              <div class="risk-level-badge" :style="{ background: riskBg(record.riskLevel), color: riskColor(record.riskLevel) }">
                {{ riskLabel(record.riskLevel) }}
              </div>
              <div class="risk-score">
                <div class="score-ring" :style="{ '--score': record.riskScore, '--color': scoreColor }">
                  <svg width="80" height="80" viewBox="0 0 80 80">
                    <circle cx="40" cy="40" r="34" fill="none" stroke="#e8ecf2" stroke-width="6" />
                    <circle cx="40" cy="40" r="34" fill="none" :stroke="scoreColor" stroke-width="6" stroke-linecap="round"
                      :stroke-dasharray="2 * Math.PI * 34"
                      :stroke-dashoffset="2 * Math.PI * 34 * (1 - record.riskScore / 100)"
                      transform="rotate(-90 40 40)" />
                  </svg>
                  <span class="score-num" :style="{ color: scoreColor }">{{ record.riskScore }}</span>
                </div>
                <span class="score-label">{{ scoreLabel }}</span>
              </div>
              <!-- 🆕 诈骗类型判断置信度 -->
              <div class="fraud-conf" v-if="record.fraudTypeConfidence">
                <div class="conf-ring" :style="{ '--pct': record.fraudTypeConfidence, '--clr': confidenceColor }">
                  <svg width="60" height="60" viewBox="0 0 60 60">
                    <circle cx="30" cy="30" r="26" fill="none" stroke="#e8ecf2" stroke-width="5" />
                    <circle cx="30" cy="30" r="26" fill="none" :stroke="confidenceColor" stroke-width="5" stroke-linecap="round"
                      :stroke-dasharray="2 * Math.PI * 26"
                      :stroke-dashoffset="2 * Math.PI * 26 * (1 - record.fraudTypeConfidence / 100)"
                      transform="rotate(-90 30 30)" />
                  </svg>
                  <span class="conf-num" :style="{ color: confidenceColor }">{{ record.fraudTypeConfidence }}%</span>
                </div>
                <span class="conf-label">类型置信度</span>
              </div>
            </div>

            <!-- 分析详情 -->
            <div class="analysis-detail">
              <div class="detail-row">
                <span class="detail-label">诈骗类型</span>
                <span class="detail-value">{{ record.fraudType }}</span>
              </div>
              <div class="detail-row">
                <span class="detail-label">风险原因</span>
                <span class="detail-value detail-reason">{{ record.reason }}</span>
              </div>
              <div class="detail-row">
                <span class="detail-label">防范建议</span>
                <span class="detail-value detail-suggestion">{{ record.suggestion }}</span>
              </div>
            </div>
          </div>

          <!-- 审核记录 -->
          <div class="info-card" v-if="record.reviewer">
            <div class="card-head"><h3 class="card-title">📋 审核记录</h3></div>
            <div class="review-log">
              <div class="detail-row"><span class="detail-label">审核人</span><span class="detail-value">{{ record.reviewer }}</span></div>
              <div class="detail-row" v-if="record.reviewNote"><span class="detail-label">审核备注</span><span class="detail-value">{{ record.reviewNote }}</span></div>
              <div class="detail-row" v-if="record.reviewedAt"><span class="detail-label">审核时间</span><span class="detail-value">{{ record.reviewedAt }}</span></div>
            </div>
          </div>

          <!-- 🆕 管理员处理记录 -->
          <div class="info-card" v-if="record.adminProcessRecords && record.adminProcessRecords.length">
            <div class="card-head">
              <h3 class="card-title">🛡️ 管理员处理记录</h3>
              <span class="card-extra">{{ record.adminProcessRecords.length }} 条记录</span>
            </div>
            <div class="process-timeline">
              <div class="tl-item" v-for="apr in record.adminProcessRecords" :key="apr.id">
                <div class="tl-dot" :style="{ background: adminActionColor(apr.action) }"></div>
                <div class="tl-content">
                  <div class="tl-header">
                    <span class="tl-badge" :style="{ background: adminActionColor(apr.action) + '18', color: adminActionColor(apr.action) }">
                      {{ adminActionLabel(apr.action) }}
                    </span>
                    <span class="tl-operator">{{ apr.operator }}</span>
                    <span class="tl-time">{{ apr.createdAt }}</span>
                  </div>
                  <div class="tl-note">{{ apr.note }}</div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 右侧：用户信息 + 操作 -->
        <div class="detail-side">
          <!-- 用户信息 -->
          <div class="info-card side-card">
            <div class="card-head"><h3 class="card-title">👤 用户信息</h3></div>
            <div class="user-info">
              <div class="user-avatar-large">{{ record.userName.charAt(0) }}</div>
              <div class="user-name-large">{{ record.userName }}</div>
              <div class="user-id">ID: {{ record.userId }}</div>
            </div>
            <div class="side-detail-list">
              <div class="detail-row"><span class="detail-label">风险编号</span><span class="detail-value mono">{{ record.id }}</span></div>
              <div class="detail-row"><span class="detail-label">检测类型</span><span class="detail-value">{{ typeLabel(record.type) }}</span></div>
              <div class="detail-row" v-if="record.modelName"><span class="detail-label">检测模型</span><span class="detail-value">{{ record.modelName }}</span></div>
              <div class="detail-row"><span class="detail-label">检测时间</span><span class="detail-value">{{ record.createdAt }}</span></div>
            </div>
          </div>

          <!-- 审核操作 -->
          <div class="info-card side-card" v-if="record.status === 'pending'">
            <div class="card-head"><h3 class="card-title">⚡ 操作</h3></div>
            <div class="action-area">
              <el-input v-model="reviewNote" type="textarea" :rows="3" placeholder="审核备注（可选）" size="default" />
              <div class="action-btns">
                <el-button type="success" size="default" @click="handleReview" :loading="submitting" style="flex:1">审核通过</el-button>
                <el-button type="info" size="default" @click="handleDismiss" :loading="submitting" style="flex:1">忽略</el-button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </template>

    <!-- 空状态 -->
    <div class="empty-state" v-if="!loading && !record">
      <div class="empty-icon">🔍</div>
      <h3>记录未找到</h3>
      <p>检测记录不存在或已被删除</p>
      <el-button @click="goBack">返回列表</el-button>
    </div>
  </div>
</template>

<style scoped>
.detail-page { display: flex; flex-direction: column; gap: 20px; }

/* ---- 顶部导航 ---- */
.detail-top { display: flex; align-items: center; justify-content: space-between; }
.back-btn { display: flex; align-items: center; gap: 6px; padding: 6px 14px; border: 1px solid var(--border-base); border-radius: var(--radius-md); background: var(--bg-white); color: var(--text-secondary); font-size: 13px; cursor: pointer; transition: all 0.15s; }
.back-btn:hover { background: var(--bg-hover); color: var(--text-primary); border-color: var(--border-hover); }
.status-badge { padding: 4px 14px; border-radius: 999px; font-size: 13px; font-weight: 600; }

/* ---- 两栏布局 ---- */
.detail-grid { display: grid; grid-template-columns: 1fr 380px; gap: 20px; align-items: start; }
.detail-main { display: flex; flex-direction: column; gap: 20px; min-width: 0; }
.detail-side { display: flex; flex-direction: column; gap: 20px; }

/* ---- 卡片 ---- */
.info-card { background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); padding: 20px 24px; }
.card-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 16px; padding-bottom: 14px; border-bottom: 1px solid var(--border-light); }
.card-title { font-size: 15px; font-weight: 600; color: var(--text-primary); margin: 0; }
.card-extra { font-size: 12px; color: var(--text-placeholder); }

/* ---- 内容展示 ---- */
.content-display { min-height: 80px; }
.text-content { background: var(--bg-hover); border-radius: var(--radius-md); padding: 16px 20px; font-size: 14px; line-height: 1.7; color: var(--text-regular); white-space: pre-wrap; word-break: break-all; }
.media-placeholder { border: 2px dashed var(--border-base); border-radius: var(--radius-md); padding: 40px 24px; text-align: center; color: var(--text-secondary); }
.media-placeholder.audio { border-style: solid; border-color: var(--border-light); background: var(--bg-hover); }
.media-icon { font-size: 40px; margin-bottom: 10px; }
.media-name { font-size: 14px; font-weight: 500; color: var(--text-primary); word-break: break-all; }
.media-hint { font-size: 12px; color: var(--text-placeholder); margin-top: 8px; }
.audio-mock { display: flex; align-items: center; gap: 12px; justify-content: center; margin-top: 12px; }
.audio-wave { width: 160px; height: 36px; background: linear-gradient(90deg, #e8ecf2 50%, transparent 50%); background-size: 8px 100%; border-radius: 4px; }
.audio-time { font-size: 13px; color: var(--text-placeholder); font-family: monospace; }

/* ---- 🆕 AI 分析步骤 ---- */
.analysis-steps { display: flex; flex-direction: column; gap: 0; }
.step-item { padding: 14px 0 14px 16px; border-left: 3px solid; margin-left: 4px; position: relative; }
.step-item:not(:last-child) { padding-bottom: 16px; margin-bottom: 0; }
.step-header { display: flex; align-items: center; gap: 10px; margin-bottom: 6px; }
.step-badge { padding: 2px 10px; border-radius: 999px; font-size: 12px; font-weight: 600; }
.step-name { font-size: 14px; font-weight: 600; color: var(--text-primary); }
.step-conf { font-size: 12px; font-weight: 600; margin-left: auto; }
.step-desc { font-size: 13px; color: var(--text-secondary); margin-bottom: 8px; padding-left: 2px; }
.step-result { font-size: 13px; color: var(--text-regular); line-height: 1.6; padding: 10px 14px; border-radius: var(--radius-sm); }

/* ---- 风险摘要 ---- */
.risk-summary { display: flex; align-items: center; gap: 20px; margin-bottom: 20px; padding-bottom: 16px; border-bottom: 1px solid var(--border-light); flex-wrap: wrap; }
.risk-level-badge { padding: 8px 20px; border-radius: 999px; font-size: 16px; font-weight: 700; }
.risk-score { display: flex; align-items: center; gap: 12px; }
.score-ring { position: relative; display: flex; align-items: center; justify-content: center; }
.score-num { position: absolute; font-size: 22px; font-weight: 800; }
.score-label { font-size: 13px; color: var(--text-secondary); }

/* 🆕 置信度环 */
.fraud-conf { display: flex; align-items: center; gap: 10px; margin-left: 8px; }
.conf-ring { position: relative; display: flex; align-items: center; justify-content: center; }
.conf-num { position: absolute; font-size: 16px; font-weight: 700; }
.conf-label { font-size: 12px; color: var(--text-placeholder); }

/* ---- 分析详情 ---- */
.analysis-detail, .review-log, .side-detail-list { display: flex; flex-direction: column; gap: 14px; }
.detail-row { display: flex; gap: 12px; }
.detail-label { width: 80px; flex-shrink: 0; font-size: 13px; color: var(--text-placeholder); font-weight: 500; padding-top: 1px; }
.detail-value { flex: 1; font-size: 14px; color: var(--text-primary); line-height: 1.6; min-width: 0; }
.detail-value.mono { font-family: 'SF Mono', Consolas, monospace; font-size: 13px; color: var(--text-secondary); }
.detail-reason { color: var(--text-regular); }
.detail-suggestion { color: #16734b; background: #edf9f3; padding: 10px 14px; border-radius: var(--radius-sm); }

/* ---- 🆕 管理员处理记录 ---- */
.process-timeline { display: flex; flex-direction: column; }
.tl-item { display: flex; gap: 14px; position: relative; padding-bottom: 16px; }
.tl-item:not(:last-child)::after { content: ''; position: absolute; left: 6px; top: 16px; bottom: 0; width: 2px; background: var(--border-light); }
.tl-dot { width: 14px; height: 14px; border-radius: 50%; flex-shrink: 0; margin-top: 3px; border: 2px solid var(--bg-card); box-shadow: 0 0 0 2px currentColor; }
.tl-content { flex: 1; min-width: 0; }
.tl-header { display: flex; align-items: center; gap: 8px; margin-bottom: 6px; flex-wrap: wrap; }
.tl-badge { padding: 2px 10px; border-radius: 999px; font-size: 12px; font-weight: 600; }
.tl-operator { font-size: 13px; font-weight: 600; color: var(--text-primary); }
.tl-time { font-size: 12px; color: var(--text-placeholder); margin-left: auto; }
.tl-note { font-size: 13px; color: var(--text-regular); line-height: 1.6; background: var(--bg-hover); border-radius: var(--radius-sm); padding: 10px 14px; }

/* ---- 用户信息 ---- */
.user-info { text-align: center; padding-bottom: 16px; border-bottom: 1px solid var(--border-light); margin-bottom: 14px; }
.user-avatar-large { width: 52px; height: 52px; border-radius: 50%; background: var(--color-primary); color: #fff; font-size: 22px; font-weight: 700; display: flex; align-items: center; justify-content: center; margin: 0 auto 10px; }
.user-name-large { font-size: 16px; font-weight: 600; color: var(--text-primary); }
.user-id { font-size: 12px; color: var(--text-placeholder); margin-top: 4px; font-family: monospace; }

/* ---- 操作区 ---- */
.action-area { display: flex; flex-direction: column; gap: 12px; }
.action-btns { display: flex; gap: 10px; }

/* ---- 空状态 ---- */
.empty-state { text-align: center; padding: 80px 24px; background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); }
.empty-icon { font-size: 48px; margin-bottom: 12px; }
.empty-state h3 { margin: 0 0 6px; color: var(--text-primary); font-size: var(--font-size-lg); }
.empty-state p { color: var(--text-secondary); margin-bottom: 20px; }

@media (max-width: 1100px) {
  .detail-grid { grid-template-columns: 1fr; }
}
</style>
