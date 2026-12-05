<script setup lang="ts">
/* ============================================================
   StatsAiView — 数据分析 · AI分析
   数据来源: GET /admin/stats/ai/*
   ============================================================ */

import { ref, onMounted, onBeforeUnmount, nextTick } from 'vue'
import * as echarts from 'echarts'
import {
  fetchAiOverview, fetchAiTrends, fetchAiLatency
} from '../api/analysis'

const loading = ref(true)

const callChartRef = ref<HTMLDivElement>()
const modelPieRef = ref<HTMLDivElement>()
const latencyChartRef = ref<HTMLDivElement>()
const emptyCostRef = ref<HTMLDivElement>()

let callChart: echarts.ECharts | null = null
let modelPie: echarts.ECharts | null = null
let latencyChart: echarts.ECharts | null = null
let emptyCost: echarts.ECharts | null = null

/* ---- 统计卡 ---- */
const stats = ref([
  { label: 'API调用总量', value: '—', icon: '📡' },
  { label: '成功率', value: '—', icon: '✅' },
  { label: '平均延迟', value: '—', icon: '⚡' },
  { label: '接入模型', value: '—', icon: '🤖' }
])

/* ---- 响应式数据 ---- */
const overview = ref<Record<string, unknown>>({})
const trends = ref<{ date: string; textModel: number; imageModel: number; audioModel: number; videoModel: number }[]>([])
const latency = ref<{ model: string; calls: number; avgLatency: number; minLatency: number; maxLatency: number }[]>([])

async function loadData() {
  try {
    const [ov, tr, la] = await Promise.all([
      fetchAiOverview(),
      fetchAiTrends('7d'),
      fetchAiLatency(),
    ])
    overview.value = (ov.data || {}) as Record<string, unknown>
    trends.value = (tr.data as Record<string, unknown>)?.list as { date: string; textModel: number; imageModel: number; audioModel: number; videoModel: number }[] || []
    latency.value = (la.data as Record<string, unknown>)?.list as { model: string; calls: number; avgLatency: number; minLatency: number; maxLatency: number }[] || []

    stats.value[0].value = ((overview.value.totalCalls as number) || 0).toLocaleString()
    stats.value[1].value = ((overview.value.successRate as number) || 0).toFixed(1) + '%'
    stats.value[2].value = ((overview.value.avgLatency as number) || 0).toFixed(0) + 'ms'
    const models = overview.value.modelComparison as { modelName: string }[] | undefined
    stats.value[3].value = models ? models.length.toString() : '—'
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
  callChart?.dispose(); modelPie?.dispose(); latencyChart?.dispose(); emptyCost?.dispose()
})

function initCharts() {
  /* 1. 各模态API调用趋势 — 多折线 */
  if (callChartRef.value) {
    callChart = echarts.init(callChartRef.value)
    const data = trends.value
    if (data.length > 0) {
      const dates = data.map(d => d.date.slice(5))
      callChart.setOption({
        tooltip: { trigger: 'axis', backgroundColor: '#fff', borderColor: '#e8ecf2', textStyle: { color: '#172033' } },
        legend: { bottom: 0, textStyle: { color: '#647089', fontSize: 11 } },
        grid: { left: 8, right: 16, top: 12, bottom: 36 },
        xAxis: { type: 'category', data: dates, axisLabel: { color: '#a0aec0' } },
        yAxis: { type: 'value', splitLine: { lineStyle: { color: '#f4f7fc' } }, axisLabel: { color: '#a0aec0' } },
        series: [
          { name: '文本', type: 'line', data: data.map(d => d.textModel), smooth: true, lineStyle: { color: '#2868d8', width: 2 }, symbolSize: 3 },
          { name: '图片', type: 'line', data: data.map(d => d.imageModel), smooth: true, lineStyle: { color: '#22a56f', width: 2 }, symbolSize: 3 },
          { name: '音频', type: 'line', data: data.map(d => d.audioModel), smooth: true, lineStyle: { color: '#f0a040', width: 2 }, symbolSize: 3 },
          { name: '视频', type: 'line', data: data.map(d => d.videoModel), smooth: true, lineStyle: { color: '#7c5cf0', width: 2 }, symbolSize: 3 }
        ]
      })
    } else { callChart = renderEmpty(callChartRef.value, callChart) }
  }

  /* 2. 各模型调用占比 — 饼图 */
  if (modelPieRef.value) {
    modelPie = echarts.init(modelPieRef.value)
    const models = (overview.value.modelComparison as { modelName: string; calls: number }[] | undefined) || []
    if (models.length > 0) {
      const colors = ['#2868d8', '#22a56f', '#f0a040', '#7c5cf0', '#e08340', '#5b8cce', '#e54545']
      modelPie.setOption({
        tooltip: { trigger: 'item', backgroundColor: '#fff', borderColor: '#e8ecf2', textStyle: { color: '#172033' }, formatter: '{b}: {c} ({d}%)' },
        series: [{
          type: 'pie', radius: ['45%', '68%'], center: ['50%', '50%'],
          itemStyle: { borderRadius: 3, borderColor: '#fff', borderWidth: 2 },
          label: { formatter: '{b}\n{d}%', fontSize: 10, color: '#647089' },
          data: models.map((m, i) => ({ value: m.calls, name: m.modelName, itemStyle: { color: colors[i % colors.length] } }))
        }]
      })
    } else { modelPie = renderEmpty(modelPieRef.value, modelPie) }
  }

  /* 3. 模型延迟对比 — 横向柱状图 */
  if (latencyChartRef.value) {
    latencyChart = echarts.init(latencyChartRef.value)
    const data = latency.value
    if (data.length > 0) {
      const top = data.slice(0, 10).reverse()
      latencyChart.setOption({
        tooltip: { trigger: 'axis', backgroundColor: '#fff', borderColor: '#e8ecf2', textStyle: { color: '#172033' } },
        grid: { left: 4, right: 16, top: 8, bottom: 4, containLabel: true },
        xAxis: { type: 'value', name: 'ms', splitLine: { lineStyle: { color: '#f4f7fc' } }, axisLabel: { color: '#a0aec0' } },
        yAxis: { type: 'category', axisLabel: { color: '#647089', fontSize: 11, width: 100, overflow: 'truncate' }, data: top.map(d => d.model) },
        series: [{
          type: 'bar', barWidth: 14,
          data: top.map((d, i) => {
            const latencyMs = d.avgLatency
            const color = latencyMs < 200 ? '#22a56f' : latencyMs < 500 ? '#5b8cce' : latencyMs < 1000 ? '#f0a040' : '#e54545'
            return { value: latencyMs, itemStyle: { color, borderRadius: [0, 4, 4, 0] } }
          }),
          label: { show: true, position: 'right', color: '#647089', fontSize: 10, formatter: '{c} ms' }
        }]
      })
    } else { latencyChart = renderEmpty(latencyChartRef.value, latencyChart) }
  }

  /* 4. 月度成本 — 无数据源 */
  emptyCost = renderEmpty(emptyCostRef.value, emptyCost, '暂无成本数据')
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
      <div class="chart-card"><h3 class="chart-title">各模态API调用趋势（近7日）</h3><div ref="callChartRef" class="chart-box"></div></div>
      <div class="chart-card"><h3 class="chart-title">各模型调用占比</h3><div ref="modelPieRef" class="chart-box"></div></div>
    </div>
    <div class="chart-row">
      <div class="chart-card"><h3 class="chart-title">模型平均延迟对比</h3><div ref="latencyChartRef" class="chart-box"></div></div>
      <div class="chart-card"><h3 class="chart-title">月度成本趋势</h3><div ref="emptyCostRef" class="chart-box"></div></div>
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
