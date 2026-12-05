<script setup lang="ts">
/* ============================================================
   AiEvaluationView — AI能力中心 · AI效果评估
   数据来源: GET /admin/stats/ai/evaluation + /admin/stats/ai/overview
   ============================================================ */

import { ref, onMounted, onBeforeUnmount, nextTick } from 'vue'
import * as echarts from 'echarts'
import { fetchAiEvaluationStats, fetchAiOverview, fetchAiLatency } from '../api/analysis'

const loading = ref(true)

/* ---- 图表 refs ---- */
const accuracyChartRef = ref<HTMLDivElement>()
const modalChartRef = ref<HTMLDivElement>()
const trendChartRef = ref<HTMLDivElement>()

let accuracyChart: echarts.ECharts | null = null
let modalChart: echarts.ECharts | null = null
let trendChart: echarts.ECharts | null = null

/* ---- 统计 ---- */
const stats = ref([
  { label: 'API调用总量', value: '—', icon: '📡' },
  { label: '成功率', value: '—', icon: '✅' },
  { label: '平均延迟', value: '—', icon: '⚡' },
  { label: '在线模型数', value: '—', icon: '🤖' }
])

/* ---- 响应式数据 ---- */
const evaluation = ref<Record<string, unknown>>({})
const aiOverview = ref<Record<string, unknown>>({})
const latencyList = ref<{ model: string; calls: number; avgLatency: number; minLatency: number; maxLatency: number }[]>([])

const TYPE_LABELS: Record<string, string> = { text: '文本检测', image: '图片检测', audio: '音频检测', video: '视频检测' }

async function loadData() {
  try {
    const [ev, ov, la] = await Promise.all([
      fetchAiEvaluationStats(),
      fetchAiOverview(),
      fetchAiLatency(),
    ])
    evaluation.value = (ev.data || {}) as Record<string, unknown>
    aiOverview.value = (ov.data || {}) as Record<string, unknown>
    latencyList.value = (la.data as Record<string, unknown>)?.list as { model: string; calls: number; avgLatency: number; minLatency: number; maxLatency: number }[] || []

    const mAcc = evaluation.value.modelAccuracy as Record<string, { accuracy: number; modelCount: number }> | undefined
    const totalCalls = (evaluation.value.totalCalls as number) || 0
    const successRate = (evaluation.value.successRate as number) || 0
    const avgLatency = (evaluation.value.avgLatency as number) || 0
    const modelCount = mAcc ? Object.values(mAcc).reduce((s, v) => s + v.modelCount, 0) : 0

    stats.value[0].value = totalCalls.toLocaleString()
    stats.value[1].value = successRate.toFixed(1) + '%'
    stats.value[2].value = avgLatency.toFixed(0) + 'ms'
    stats.value[3].value = modelCount.toString()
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

onBeforeUnmount(() => { accuracyChart?.dispose(); modalChart?.dispose(); trendChart?.dispose() })

function initCharts() {
  /* 1. 核心指标仪表盘 */
  if (accuracyChartRef.value) {
    accuracyChart = echarts.init(accuracyChartRef.value)
    const accuracy = (evaluation.value.successRate as number) || 0
    const totalCalls = (evaluation.value.totalCalls as number) || 0
    const avgLat = (evaluation.value.avgLatency as number) || 0
    const latencyScore = Math.min(100, Math.max(0, 100 - (avgLat / 10)))

    accuracyChart.setOption({
      series: [
        {
          type: 'gauge', center: ['22%', '55%'], radius: '75%', startAngle: 200, endAngle: -20,
          axisLine: { show: true, lineStyle: { width: 14, color: [[0.3, '#e54545'], [0.7, '#f0a040'], [0.9, '#5b8cce'], [1, '#22a56f']] } },
          pointer: { icon: 'circle', length: '50%', width: 8, itemStyle: { color: 'inherit' } },
          axisTick: { show: false }, splitLine: { show: false }, axisLabel: { show: false },
          detail: { valueAnimation: true, fontSize: 20, fontWeight: 700, color: '#172033', offsetCenter: [0, '65%'], formatter: '{value}%' },
          title: { offsetCenter: [0, '92%'], fontSize: 13, color: '#647089' },
          data: [{ value: parseFloat(accuracy.toFixed(1)), name: '成功率' }]
        },
        {
          type: 'gauge', center: ['78%', '55%'], radius: '75%', startAngle: 200, endAngle: -20,
          axisLine: { show: true, lineStyle: { width: 14, color: [[0.3, '#e54545'], [0.7, '#f0a040'], [0.9, '#5b8cce'], [1, '#22a56f']] } },
          pointer: { icon: 'circle', length: '50%', width: 8 }, axisTick: { show: false }, splitLine: { show: false }, axisLabel: { show: false },
          detail: { valueAnimation: true, fontSize: 20, fontWeight: 700, color: '#172033', offsetCenter: [0, '65%'], formatter: '{value}分' },
          title: { offsetCenter: [0, '92%'], fontSize: 13, color: '#647089' },
          data: [{ value: parseFloat(latencyScore.toFixed(1)), name: '延迟评分' }]
        }
      ]
    })
  }

  /* 2. 各模态准确率对比 — 柱状图 */
  if (modalChartRef.value) {
    modalChart = echarts.init(modalChartRef.value)
    const mAcc = evaluation.value.modelAccuracy as Record<string, { accuracy: number; modelCount: number }> | undefined
    if (mAcc && Object.keys(mAcc).length > 0) {
      const types = Object.keys(mAcc)
      const labels = types.map(t => TYPE_LABELS[t] || t)
      const colors: Record<string, string> = { text: '#2868d8', image: '#22a56f', audio: '#f0a040', video: '#7c5cf0' }
      modalChart.setOption({
        tooltip: { trigger: 'axis', backgroundColor: '#fff', borderColor: '#e8ecf2', textStyle: { color: '#172033' } },
        grid: { left: 8, right: 16, top: 12, bottom: 24 },
        xAxis: { type: 'category', data: labels, axisLabel: { color: '#a0aec0' } },
        yAxis: { type: 'value', min: 0, max: 100, splitLine: { lineStyle: { color: '#f4f7fc' } }, axisLabel: { color: '#a0aec0', formatter: '{value}%' } },
        series: [{
          type: 'bar', barWidth: 28,
          data: types.map(t => ({
            value: mAcc[t].accuracy,
            itemStyle: { color: colors[t] || '#a0aec0', borderRadius: [4, 4, 0, 0] }
          })),
          label: { show: true, position: 'top', color: '#647089', fontSize: 11, formatter: '{c}%' }
        }]
      })
    } else { modalChart = renderEmpty(modalChartRef.value, modalChart) }
  }

  /* 3. 月度调用趋势 */
  if (trendChartRef.value) {
    trendChart = echarts.init(trendChartRef.value)
    const data = (evaluation.value.monthlyTrend as { month: string; totalCalls: number; successRate: number }[] | undefined) || []
    if (data.length > 0) {
      trendChart.setOption({
        tooltip: { trigger: 'axis', backgroundColor: '#fff', borderColor: '#e8ecf2', textStyle: { color: '#172033' } },
        legend: { bottom: 0, textStyle: { color: '#647089', fontSize: 12 } },
        grid: { left: 8, right: 16, top: 12, bottom: 36 },
        xAxis: { type: 'category', data: data.map(d => d.month), axisLabel: { color: '#a0aec0', fontSize: 11 } },
        yAxis: [
          { type: 'value', splitLine: { lineStyle: { color: '#f4f7fc' } }, axisLabel: { color: '#a0aec0' } },
          { type: 'value', min: 0, max: 100, axisLabel: { color: '#a0aec0', formatter: '{value}%' } }
        ],
        series: [
          { name: '调用量', type: 'bar', data: data.map(d => d.totalCalls), barWidth: 18, itemStyle: { color: '#2868d8', borderRadius: [4, 4, 0, 0] } },
          { name: '成功率', type: 'line', yAxisIndex: 1, data: data.map(d => d.successRate), smooth: true, lineStyle: { color: '#22a56f', width: 2.5 }, symbolSize: 6 }
        ]
      })
    } else { trendChart = renderEmpty(trendChartRef.value, trendChart) }
  }
}
</script>

<template>
  <div class="page" v-loading="loading">
    <!-- 统计卡片 -->
    <div class="stat-row">
      <div class="stat-card" v-for="s in stats" :key="s.label">
        <div class="stat-icon">{{ s.icon }}</div>
        <div class="stat-body">
          <div class="stat-label">{{ s.label }}</div>
          <div class="stat-value">{{ s.value }}</div>
        </div>
      </div>
    </div>

    <!-- 仪表盘 + 模态对比 -->
    <div class="chart-row">
      <div class="chart-card">
        <h3 class="chart-title">核心指标仪表盘</h3>
        <div ref="accuracyChartRef" class="chart-box"></div>
      </div>
      <div class="chart-card">
        <h3 class="chart-title">各模态准确率对比</h3>
        <div ref="modalChartRef" class="chart-box"></div>
      </div>
    </div>

    <!-- 趋势 + 模型列表 -->
    <div class="chart-row">
      <div class="chart-card">
        <h3 class="chart-title">月度调用量 & 成功率</h3>
        <div ref="trendChartRef" class="chart-box"></div>
      </div>
      <div class="chart-card">
        <h3 class="chart-title">模型调用概览</h3>
        <el-table :data="(aiOverview.modelComparison as {modelName:string;calls:number;avgLatency:number}[] | undefined) || []" stripe size="small" max-height="280" empty-text="暂无数据">
          <el-table-column prop="modelName" label="模型" min-width="100" show-overflow-tooltip />
          <el-table-column prop="calls" label="调用次数" width="100" align="center">
            <template #default="{ row }"><span class="num">{{ row.calls?.toLocaleString() || '—' }}</span></template>
          </el-table-column>
          <el-table-column label="延迟" width="90" align="center">
            <template #default="{ row }"><span>{{ row.avgLatency?.toFixed(0) || '—' }}ms</span></template>
          </el-table-column>
        </el-table>
      </div>
    </div>

    <!-- 模型延迟排行 -->
    <div class="table-card">
      <h3 class="chart-title" style="margin-bottom:12px;">模型延迟排行</h3>
      <el-table :data="latencyList.slice(0, 8)" stripe size="small" empty-text="暂无数据">
        <el-table-column label="模型" min-width="160" show-overflow-tooltip>
          <template #default="{ row }"><span>{{ row.model }}</span></template>
        </el-table-column>
        <el-table-column label="调用次数" width="110" align="center">
          <template #default="{ row }"><span class="num">{{ row.calls?.toLocaleString() || '—' }}</span></template>
        </el-table-column>
        <el-table-column label="平均延迟" width="110" align="center">
          <template #default="{ row }"><span :style="{color:row.avgLatency<200?'#22a56f':row.avgLatency<500?'#f0a040':'#e54545',fontWeight:'700'}">{{ row.avgLatency?.toFixed(0) || '—' }}ms</span></template>
        </el-table-column>
        <el-table-column label="最小" width="80" align="center">
          <template #default="{ row }"><span>{{ row.minLatency?.toFixed(0) || '—' }}ms</span></template>
        </el-table-column>
        <el-table-column label="最大" width="80" align="center">
          <template #default="{ row }"><span>{{ row.maxLatency?.toFixed(0) || '—' }}ms</span></template>
        </el-table-column>
      </el-table>
    </div>
  </div>
</template>

<style scoped>
.page { display: flex; flex-direction: column; gap: 16px; }

.stat-row { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; }
.stat-card { background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); padding: 18px 20px; display: flex; align-items: center; gap: 14px; }
.stat-icon { font-size: 28px; }
.stat-label { font-size: 13px; color: var(--text-secondary); }
.stat-value { font-size: 24px; font-weight: 700; color: var(--text-primary); display: flex; align-items: baseline; gap: 8px; }

.chart-row { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.chart-card { background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); padding: 20px; }
.chart-title { font-size: 15px; font-weight: 600; color: var(--text-primary); margin: 0 0 8px; }
.chart-box { width: 100%; height: 280px; }

.table-card { background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); padding: 20px; }
.num { font-weight: 700; color: var(--text-primary); }
</style>
