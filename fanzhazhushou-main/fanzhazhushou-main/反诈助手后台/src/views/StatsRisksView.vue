<script setup lang="ts">
/* ============================================================
   StatsRisksView — 数据分析 · 风险分析
   数据来源: GET /admin/stats/risks/*
   ============================================================ */

import { ref, onMounted, onBeforeUnmount, nextTick } from 'vue'
import * as echarts from 'echarts'
import {
  fetchRiskOverview, fetchRiskTrends, fetchRiskScoreBuckets
} from '../api/analysis'

const loading = ref(true)

const fraudChartRef = ref<HTMLDivElement>()
const levelChartRef = ref<HTMLDivElement>()
const trendChartRef = ref<HTMLDivElement>()
const scoreChartRef = ref<HTMLDivElement>()

let fraudChart: echarts.ECharts | null = null
let levelChart: echarts.ECharts | null = null
let trendChart: echarts.ECharts | null = null
let scoreChart: echarts.ECharts | null = null

/* ---- 统计卡 ---- */
const stats = ref([
  { label: '累计检测', value: '—', icon: '🔍' },
  { label: '高危检测', value: '—', icon: '🛡️' },
  { label: '待审核', value: '—', icon: '📋' },
  { label: '高危率', value: '—', icon: '📊' }
])

/* ---- 响应式数据 ---- */
const overview = ref<Record<string, unknown>>({})
const trends = ref<{ date: string; total: number; highRisk: number }[]>([])
const scoreBuckets = ref<{ range: string; count: number }[]>([])

async function loadData() {
  try {
    const [ov, tr, sb] = await Promise.all([
      fetchRiskOverview(),
      fetchRiskTrends('90d'),
      fetchRiskScoreBuckets(),
    ])
    overview.value = (ov.data || {}) as Record<string, unknown>
    trends.value = (tr.data as Record<string, unknown>)?.list as { date: string; total: number; highRisk: number }[] || []
    scoreBuckets.value = (sb.data as Record<string, unknown>)?.list as { range: string; count: number }[] || []

    const total = overview.value.total as number || 0
    const high = overview.value.highRisk as number || 0
    stats.value[0].value = total.toLocaleString()
    stats.value[1].value = high.toLocaleString()
    stats.value[2].value = ((overview.value.pending as number) || 0).toLocaleString()
    stats.value[3].value = total > 0 ? (high * 100 / total).toFixed(1) + '%' : '—'
  } catch { /* 保持空状态 */ }
}

/* ---- helper ---- */
function renderEmpty(dom: HTMLDivElement | undefined, chart: echarts.ECharts | null, text = '暂无数据'): echarts.ECharts | null {
  if (!dom) return null
  if (chart) chart.dispose()
  const c = echarts.init(dom)
  c.setOption({
    title: { text, left: 'center', top: 'center', textStyle: { color: '#a0aec0', fontSize: 14, fontWeight: 400 } },
    xAxis: { show: false }, yAxis: { show: false }, series: []
  })
  return c
}

onMounted(async () => {
  await loadData()
  loading.value = false
  await nextTick()
  initCharts()
})

onBeforeUnmount(() => {
  fraudChart?.dispose(); levelChart?.dispose(); trendChart?.dispose(); scoreChart?.dispose()
})

function initCharts() {
  const COLORS = ['#e54545', '#e07146', '#f0a040', '#e0b840', '#5b8cce', '#2868d8', '#7c5cf0', '#22a56f', '#a0aec0', '#60c0a0']

  /* 1. 诈骗类型分布 — 横向柱状图 */
  if (fraudChartRef.value) {
    fraudChart = echarts.init(fraudChartRef.value)
    const rows = (overview.value.fraudTypeTop10 as { name: string; count: number }[] | undefined) || []
    if (rows.length > 0) {
      const top8 = rows.slice(0, 8).reverse()
      fraudChart.setOption({
        tooltip: { trigger: 'axis', backgroundColor: '#fff', borderColor: '#e8ecf2', textStyle: { color: '#172033' } },
        grid: { left: 4, right: 16, top: 8, bottom: 4, containLabel: true },
        xAxis: { type: 'value', splitLine: { lineStyle: { color: '#f4f7fc' } }, axisLabel: { color: '#a0aec0' } },
        yAxis: { type: 'category', axisLabel: { color: '#647089', width: 80, overflow: 'truncate', fontSize: 11 }, data: top8.map(r => r.name) },
        series: [{
          type: 'bar', barWidth: 16,
          data: top8.map((r, i) => ({ value: r.count, itemStyle: { color: COLORS[COLORS.length - 1 - (i % COLORS.length)], borderRadius: [0, 4, 4, 0] } })),
          label: { show: true, position: 'right', color: '#647089', fontSize: 11 }
        }]
      })
    } else { fraudChart = renderEmpty(fraudChartRef.value, fraudChart) }
  }

  /* 2. 风险等级分布 — 饼图 */
  if (levelChartRef.value) {
    levelChart = echarts.init(levelChartRef.value)
    const dist = overview.value.levelDistribution as Record<string, number> | undefined
    if (dist && Object.keys(dist).length > 0) {
      const levelColors: Record<string, string> = { high: '#e54545', medium: '#f0a040', low: '#5b8cce', none: '#22a56f' }
      const levelLabels: Record<string, string> = { high: '高风险', medium: '中风险', low: '低风险', none: '安全' }
      const pieData = Object.entries(dist).map(([k, v]) => ({
        value: v, name: levelLabels[k] || k,
        itemStyle: { color: levelColors[k] || '#a0aec0' }
      }))
      levelChart.setOption({
        tooltip: { trigger: 'item', backgroundColor: '#fff', borderColor: '#e8ecf2', textStyle: { color: '#172033' } },
        legend: { bottom: 0, textStyle: { color: '#647089' } },
        series: [{
          type: 'pie', radius: ['48%', '70%'], center: ['50%', '45%'],
          itemStyle: { borderRadius: 3, borderColor: '#fff', borderWidth: 2 },
          label: { show: false }, data: pieData
        }]
      })
    } else { levelChart = renderEmpty(levelChartRef.value, levelChart) }
  }

  /* 3. 检测 & 高危趋势 — 双折线 */
  if (trendChartRef.value) {
    trendChart = echarts.init(trendChartRef.value)
    const data = trends.value
    if (data.length > 0) {
      const dates = data.map(d => d.date.slice(5))
      trendChart.setOption({
        tooltip: { trigger: 'axis', backgroundColor: '#fff', borderColor: '#e8ecf2', textStyle: { color: '#172033' } },
        legend: { bottom: 0, textStyle: { color: '#647089', fontSize: 12 } },
        grid: { left: 8, right: 16, top: 12, bottom: 36 },
        xAxis: { type: 'category', data: dates, axisLabel: { color: '#a0aec0', rotate: dates.length > 20 ? 30 : 0 } },
        yAxis: { type: 'value', splitLine: { lineStyle: { color: '#f4f7fc' } }, axisLabel: { color: '#a0aec0' } },
        series: [
          { name: '检测量', type: 'line', data: data.map(d => d.total), smooth: true, lineStyle: { color: '#2868d8', width: 2.5 }, symbolSize: 3, areaStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: 'rgba(40,104,216,0.1)' }, { offset: 1, color: 'rgba(40,104,216,0)' }]) } },
          { name: '高危', type: 'line', data: data.map(d => d.highRisk), smooth: true, lineStyle: { color: '#e54545', width: 2.5 }, symbolSize: 3 }
        ]
      })
    } else { trendChart = renderEmpty(trendChartRef.value, trendChart) }
  }

  /* 4. 风险评分分布 — 柱状图 */
  if (scoreChartRef.value) {
    scoreChart = echarts.init(scoreChartRef.value)
    const data = scoreBuckets.value
    if (data.length > 0) {
      scoreChart.setOption({
        tooltip: { trigger: 'axis', backgroundColor: '#fff', borderColor: '#e8ecf2', textStyle: { color: '#172033' } },
        grid: { left: 8, right: 16, top: 12, bottom: 24 },
        xAxis: { type: 'category', data: data.map(d => d.range), axisLabel: { color: '#a0aec0', fontSize: 10 } },
        yAxis: { type: 'value', splitLine: { lineStyle: { color: '#f4f7fc' } }, axisLabel: { color: '#a0aec0' } },
        series: [{
          type: 'bar', barWidth: 18,
          data: data.map(d => {
            const num = d.count
            const idx = parseInt(d.range) / 10
            const color = ['#22a56f', '#5b8cce', '#2868d8', '#7c5cf0', '#e0b840', '#f0a040', '#e08340', '#e07146', '#e54545', '#c03030'][idx] || '#a0aec0'
            return { value: num, itemStyle: { color, borderRadius: [4, 4, 0, 0] } }
          })
        }]
      })
    } else { scoreChart = renderEmpty(scoreChartRef.value, scoreChart) }
  }
}
</script>

<template>
  <div class="page" v-loading="loading">
    <div class="stat-row">
      <div class="stat-card" v-for="s in stats" :key="s.label">
        <div class="stat-icon">{{ s.icon }}</div><div class="stat-body"><div class="stat-label">{{ s.label }}</div><div class="stat-value">{{ s.value }}</div></div>
      </div>
    </div>
    <div class="chart-row">
      <div class="chart-card"><h3 class="chart-title">诈骗类型分布 Top 8</h3><div ref="fraudChartRef" class="chart-box"></div></div>
      <div class="chart-card"><h3 class="chart-title">风险等级分布</h3><div ref="levelChartRef" class="chart-box"></div></div>
    </div>
    <div class="chart-row">
      <div class="chart-card"><h3 class="chart-title">检测 & 高危趋势</h3><div ref="trendChartRef" class="chart-box"></div></div>
      <div class="chart-card"><h3 class="chart-title">风险评分分布</h3><div ref="scoreChartRef" class="chart-box"></div></div>
    </div>
  </div>
</template>

<style scoped>
.page { display: flex; flex-direction: column; gap: 16px; }
.stat-row { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; }
.stat-card { background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); padding: 18px 20px; display: flex; align-items: center; gap: 14px; }
.stat-icon { font-size: 28px; }
.stat-label { font-size: 13px; color: var(--text-secondary); }
.stat-value { font-size: 24px; font-weight: 700; color: var(--text-primary); }
.chart-row { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.chart-card { background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); padding: 20px; }
.chart-title { font-size: 15px; font-weight: 600; color: var(--text-primary); margin: 0 0 8px; }
.chart-box { width: 100%; height: 300px; }
</style>
