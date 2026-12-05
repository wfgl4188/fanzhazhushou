<script setup lang="ts">
/* ============================================================
   StatsOverviewView — 数据概览仪表盘
   数据来源: 4 个 overview API + 月度活跃 + AI 评估
   ============================================================ */

import { ref, onMounted } from 'vue'
import * as echarts from 'echarts/core'
import { BarChart, LineChart, PieChart } from 'echarts/charts'
import { GridComponent, TooltipComponent, LegendComponent, TitleComponent } from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'
import {
  fetchUserOverview, fetchRiskOverview, fetchAiOverview, fetchLearningOverview,
  fetchUserMonthlyActive, fetchAiEvaluationStats,
} from '../api/analysis'

echarts.use([BarChart, LineChart, PieChart, GridComponent, TooltipComponent, LegendComponent, TitleComponent, CanvasRenderer])

const loading = ref(true)

/* ---- 核心指标 ---- */
const indicators = ref([
  { key: 'users', label: '平台用户', value: 0, icon: '👥', bg: '#eef4ff', fg: '#2868d8' },
  { key: 'risks', label: '风险检测', value: 0, icon: '🛡️', bg: '#fff0f0', fg: '#e54545' },
  { key: 'ai', label: 'AI 调用', value: 0, icon: '🤖', bg: '#f3f0ff', fg: '#7c5cf0' },
  { key: 'courses', label: '课程/题库', value: 0, tip: '', icon: '📚', bg: '#edf9f3', fg: '#22a56f' },
  { key: 'highRisk', label: '高风险事件', value: 0, icon: '⚠️', bg: '#fff8ed', fg: '#f0a040' },
  { key: 'successRate', label: 'AI 成功率', value: '', icon: '✅', bg: '#e8f5e9', fg: '#389e47' },
])

/* ---- 图表 DOM ---- */
const chartRefs = { monthly: ref<HTMLDivElement | null>(null), riskType: ref<HTMLDivElement | null>(null), aiTrend: ref<HTMLDivElement | null>(null) }
const charts: Record<string, echarts.ECharts | null> = {}

function renderEmpty(el: HTMLElement | null, text = '暂无数据') {
  if (!el) return
  const instance = echarts.init(el)
  instance.setOption({
    title: { text, left: 'center', top: 'center', textStyle: { color: '#a0aec0', fontSize: 14, fontWeight: 'normal' } },
  })
  return instance
}

/* ---- 月度活跃趋势 ---- */
function renderMonthly(data: { month: string; newUsers: number; activeUsers: number; detectionUsers: number }[]) {
  const el = chartRefs.monthly.value
  if (!el) return
  if (!data.length) { charts.monthly = renderEmpty(el); return }
  const instance = echarts.init(el)
  instance.setOption({
    tooltip: { trigger: 'axis' },
    legend: { data: ['新增用户', '活跃用户', '检测用户'], bottom: 0, textStyle: { fontSize: 11 } },
    grid: { top: 12, right: 12, bottom: 30, left: 30 },
    xAxis: { type: 'category', data: data.map(d => d.month), axisLabel: { fontSize: 10, rotate: 30 } },
    yAxis: { type: 'value', axisLabel: { fontSize: 10 } },
    series: [
      { name: '新增用户', type: 'bar', data: data.map(d => d.newUsers), itemStyle: { color: '#2868d8' }, barMaxWidth: 16 },
      { name: '活跃用户', type: 'bar', data: data.map(d => d.activeUsers), itemStyle: { color: '#22a56f' }, barMaxWidth: 16 },
      { name: '检测用户', type: 'bar', data: data.map(d => d.detectionUsers), itemStyle: { color: '#f0a040' }, barMaxWidth: 16 },
    ],
  })
  charts.monthly = instance
}

/* ---- 诈骗类型分布 ---- */
function renderRiskType(data: { name: string; count: number }[]) {
  const el = chartRefs.riskType.value
  if (!el) return
  if (!data.length) { charts.riskType = renderEmpty(el); return }
  const instance = echarts.init(el)
  instance.setOption({
    tooltip: { trigger: 'axis' },
    grid: { top: 8, right: 12, bottom: 8, left: 70 },
    xAxis: { type: 'value', axisLabel: { fontSize: 10 } },
    yAxis: { type: 'category', data: data.map(d => d.name).reverse(), axisLabel: { fontSize: 10, width: 60, overflow: 'truncate' } },
    series: [{
      type: 'bar', data: data.map(d => d.count).reverse(),
      itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [{ offset: 0, color: '#7c5cf0' }, { offset: 1, color: '#2868d8' }]) },
      barMaxWidth: 14,
    }],
  })
  charts.riskType = instance
}

/* ---- AI 每日调用趋势 ---- */
function renderAiTrend(data: { date: string; count: number }[]) {
  const el = chartRefs.aiTrend.value
  if (!el) return
  if (!data.length) { charts.aiTrend = renderEmpty(el); return }
  const instance = echarts.init(el)
  instance.setOption({
    tooltip: { trigger: 'axis' },
    grid: { top: 12, right: 12, bottom: 20, left: 36 },
    xAxis: { type: 'category', data: data.map(d => d.date.slice(5)), axisLabel: { fontSize: 10 } },
    yAxis: { type: 'value', axisLabel: { fontSize: 10 } },
    series: [{
      type: 'line', data: data.map(d => d.count),
      smooth: true, symbol: 'none', lineStyle: { color: '#7c5cf0', width: 2 },
      areaStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: 'rgba(124,92,240,0.25)' }, { offset: 1, color: 'rgba(124,92,240,0.02)' }]) },
    }],
  })
  charts.aiTrend = instance
}

/* ---- 窗口 resize ---- */
function handleResize() { Object.values(charts).forEach(c => c?.resize?.()) }
window.addEventListener('resize', handleResize)

/* ---- 加载数据 ---- */
onMounted(async () => {
  loading.value = true
  try {
    const [userRes, riskRes, aiRes, learningRes, monthlyRes, aiEvalRes] = await Promise.all([
      fetchUserOverview(), fetchRiskOverview(), fetchAiOverview(), fetchLearningOverview(),
      fetchUserMonthlyActive(), fetchAiEvaluationStats(),
    ])

    const user = userRes.data || {} as Record<string, unknown>
    const risk = riskRes.data || {} as Record<string, unknown>
    const ai = aiRes.data || {} as Record<string, unknown>
    const learning = learningRes.data || {} as Record<string, unknown>
    const monthly = (monthlyRes.data?.list || []) as { month: string; newUsers: number; activeUsers: number; detectionUsers: number }[]
    const aiEval = aiEvalRes.data || {} as Record<string, unknown>

    indicators.value[0].value = user.totalUsers as number || 0
    indicators.value[1].value = risk.total as number || 0
    indicators.value[2].value = ai.totalCalls as number || 0
    indicators.value[3].value = `${learning.totalCourses || 0}课 / ${learning.totalQuizzes || 0}题`
    indicators.value[4].value = risk.highRisk as number || 0
    indicators.value[5].value = ai.successRate != null ? `${ai.successRate}%` : '—'

    renderMonthly(monthly)
    renderRiskType((risk.fraudTypeTop10 || []) as { name: string; count: number }[])
    renderAiTrend((ai.dailyTrend || []) as { date: string; count: number }[])
  } catch { /* */ }
  finally { loading.value = false }
})
</script>

<template>
  <div class="page" v-loading="loading">
    <!-- 核心指标卡 -->
    <div class="indicator-row">
      <div class="indicator-card" v-for="ind in indicators" :key="ind.key">
        <div class="ind-icon" :style="{ background: ind.bg, color: ind.fg }">{{ ind.icon }}</div>
        <div class="ind-body">
          <div class="ind-label">{{ ind.label }}</div>
          <div class="ind-value">{{ typeof ind.value === 'number' ? ind.value.toLocaleString() : ind.value }}</div>
        </div>
      </div>
    </div>

    <!-- 图表行 -->
    <div class="chart-grid">
      <!-- 月度活跃 -->
      <div class="chart-card chart-wide">
        <div class="chart-title">📈 月度用户活跃趋势（近6月）</div>
        <div ref="chartRefs.monthly" class="chart-box"></div>
      </div>

      <!-- 诈骗类型 Top10 -->
      <div class="chart-card">
        <div class="chart-title">🔍 诈骗类型 Top10</div>
        <div ref="chartRefs.riskType" class="chart-box"></div>
      </div>

      <!-- AI 调用趋势 -->
      <div class="chart-card">
        <div class="chart-title">🤖 AI 每日调用量（近30天）</div>
        <div ref="chartRefs.aiTrend" class="chart-box"></div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.page { display: flex; flex-direction: column; gap: 16px; }

/* 指标卡 */
.indicator-row { display: grid; grid-template-columns: repeat(6, 1fr); gap: 12px; }
.indicator-card {
  background: var(--bg-card); border: 1px solid var(--border-light);
  border-radius: var(--radius-lg); padding: 16px 18px;
  display: flex; align-items: center; gap: 14px;
  transition: box-shadow 0.2s ease;
}
.indicator-card:hover { box-shadow: var(--shadow-md); }
.ind-icon {
  width: 44px; height: 44px; border-radius: var(--radius-md);
  display: flex; align-items: center; justify-content: center; font-size: 22px; flex-shrink: 0;
}
.ind-label { font-size: 13px; color: var(--text-secondary); margin-bottom: 2px; }
.ind-value { font-size: 22px; font-weight: 700; color: var(--text-primary); letter-spacing: -0.5px; line-height: 1.2; }

/* 图表网格 */
.chart-grid { display: grid; grid-template-columns: 2fr 1fr; gap: 16px; }
.chart-card {
  background: var(--bg-card); border: 1px solid var(--border-light);
  border-radius: var(--radius-lg); padding: 16px 20px;
  display: flex; flex-direction: column;
}
.chart-wide { grid-column: 1 / -1; }
.chart-title { font-size: 14px; font-weight: 600; color: var(--text-primary); margin-bottom: 8px; }
.chart-box { flex: 1; min-height: 280px; }
</style>
