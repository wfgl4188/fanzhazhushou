<script setup lang="ts">
/* ============================================================
   StatsUsersView — 数据分析 · 用户分析
   数据来源: GET /admin/stats/users/*
   ============================================================ */

import { ref, onMounted, onBeforeUnmount, nextTick } from 'vue'
import * as echarts from 'echarts'
import {
  fetchUserOverview, fetchUserTrends, fetchUserHourly, fetchUserAgeGroups
} from '../api/analysis'

const loading = ref(true)

const growthChartRef = ref<HTMLDivElement>()
const hourlyChartRef = ref<HTMLDivElement>()
const ageChartRef = ref<HTMLDivElement>()
const emptyRetentionRef = ref<HTMLDivElement>()

let growthChart: echarts.ECharts | null = null
let hourlyChart: echarts.ECharts | null = null
let ageChart: echarts.ECharts | null = null
let emptyRetention: echarts.ECharts | null = null

/* ---- 统计卡 ---- */
const stats = ref([
  { label: '累计用户', value: '—', icon: '👥' },
  { label: '今日新增', value: '—', icon: '📈' },
  { label: '角色类型', value: '—', icon: '🔄' },
  { label: '标记风险等级', value: '—', icon: '⚠️' }
])

/* ---- 响应式数据 ---- */
const userOverview = ref<Record<string, unknown>>({})
const userTrends = ref<{ date: string; count: number }[]>([])
const userHourly = ref<{ hour: string; count: number }[]>([])
const userAgeGroups = ref<{ group: string; count: number; percentage: number }[]>([])

async function loadData() {
  try {
    const [overviewRes, trendsRes, hourlyRes, ageGroupsRes] = await Promise.all([
      fetchUserOverview(),
      fetchUserTrends('90d'),
      fetchUserHourly(),
      fetchUserAgeGroups(),
    ])
    userOverview.value = (overviewRes.data || {}) as Record<string, unknown>
    userTrends.value = ((trendsRes.data as Record<string, unknown>)?.list as { date: string; count: number }[]) || []
    userHourly.value = (hourlyRes.data as Record<string, unknown>)?.list as { hour: string; count: number }[] || []
    userAgeGroups.value = (ageGroupsRes.data as Record<string, unknown>)?.list as { group: string; count: number; percentage: number }[] || []

    // stats
    const overview = userOverview.value
    stats.value[0].value = (overview.totalUsers as number)?.toLocaleString() || '—'
    stats.value[1].value = (overview.newUsersToday as number)?.toLocaleString() || '—'
    const roles = overview.roleDistribution as Record<string, number> | undefined
    stats.value[2].value = roles ? Object.keys(roles).length.toString() : '—'
    const risks = overview.riskLevelDistribution as Record<string, number> | undefined
    stats.value[3].value = risks ? Object.keys(risks).length.toString() : '—'
  } catch { /* 保持空状态 */ }
}

/* ---- helper ---- */
function renderEmpty(dom: HTMLDivElement | undefined, chart: echarts.ECharts | null, text = '暂无数据'): echarts.ECharts | null {
  if (!dom) return null
  if (chart) chart.dispose()
  const c = echarts.init(dom)
  c.setOption({
    title: { text, left: 'center', top: 'center', textStyle: { color: '#a0aec0', fontSize: 14, fontWeight: 400 } },
    xAxis: { show: false }, yAxis: { show: false },
    series: []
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
  growthChart?.dispose(); hourlyChart?.dispose(); ageChart?.dispose(); emptyRetention?.dispose()
})

function initCharts() {
  /* 1. 用户增长趋势 — 日新增用户 */
  if (growthChartRef.value) {
    growthChart = echarts.init(growthChartRef.value)
    const data = userTrends.value
    if (data.length > 0) {
      const dates = data.map(d => d.date.slice(5))
      const counts = data.map(d => d.count)
      growthChart.setOption({
        tooltip: { trigger: 'axis', backgroundColor: '#fff', borderColor: '#e8ecf2', textStyle: { color: '#172033' } },
        grid: { left: 8, right: 16, top: 12, bottom: 24 },
        xAxis: { type: 'category', data: dates, axisLabel: { color: '#a0aec0', rotate: dates.length > 30 ? 30 : 0 } },
        yAxis: { type: 'value', splitLine: { lineStyle: { color: '#f4f7fc' } }, axisLabel: { color: '#a0aec0' } },
        series: [{
          name: '日新增', type: 'bar', data: counts, barWidth: Math.max(4, Math.floor(280 / dates.length)),
          itemStyle: { color: '#2868d8', borderRadius: [4, 4, 0, 0] }
        }]
      })
    } else { growthChart = renderEmpty(growthChartRef.value, growthChart) }
  }

  /* 2. 用户留存率 — 无数据源 */
  emptyRetention = renderEmpty(emptyRetentionRef.value, emptyRetention, '暂无留存数据')

  /* 3. 活跃时段分布 (24h) */
  if (hourlyChartRef.value) {
    hourlyChart = echarts.init(hourlyChartRef.value)
    const data = userHourly.value
    if (data.length > 0) {
      hourlyChart.setOption({
        tooltip: { trigger: 'axis', backgroundColor: '#fff', borderColor: '#e8ecf2', textStyle: { color: '#172033' } },
        grid: { left: 8, right: 16, top: 12, bottom: 24 },
        xAxis: { type: 'category', data: data.map(d => d.hour), axisLabel: { color: '#a0aec0' } },
        yAxis: { type: 'value', splitLine: { lineStyle: { color: '#f4f7fc' } }, axisLabel: { color: '#a0aec0' } },
        series: [{
          name: '活跃用户', type: 'bar', data: data.map(d => d.count), barWidth: 12,
          itemStyle: { color: '#5b8cce', borderRadius: [4, 4, 0, 0] }
        }]
      })
    } else { hourlyChart = renderEmpty(hourlyChartRef.value, hourlyChart) }
  }

  /* 4. 年龄分布 (饼图, 替代渠道来源) */
  if (ageChartRef.value) {
    ageChart = echarts.init(ageChartRef.value)
    const data = userAgeGroups.value.filter(g => g.count > 0)
    if (data.length > 0) {
      const colors = ['#2868d8', '#22a56f', '#f0a040', '#7c5cf0', '#e54545', '#5b8cce', '#e08340', '#a0aec0']
      ageChart.setOption({
        tooltip: { trigger: 'item', backgroundColor: '#fff', borderColor: '#e8ecf2', textStyle: { color: '#172033' }, formatter: '{b}: {c} ({d}%)' },
        series: [{
          type: 'pie', radius: ['45%', '68%'], center: ['50%', '50%'],
          label: { formatter: '{b}\n{d}%', fontSize: 10, color: '#647089' },
          itemStyle: { borderRadius: 3, borderColor: '#fff', borderWidth: 2 },
          data: data.map((d, i) => ({ value: d.count, name: d.group, itemStyle: { color: colors[i % colors.length] } }))
        }]
      })
    } else { ageChart = renderEmpty(ageChartRef.value, ageChart) }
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
      <div class="chart-card"><h3 class="chart-title">用户增长趋势</h3><div ref="growthChartRef" class="chart-box"></div></div>
      <div class="chart-card"><h3 class="chart-title">用户留存率</h3><div ref="emptyRetentionRef" class="chart-box"></div></div>
    </div>
    <div class="chart-row">
      <div class="chart-card"><h3 class="chart-title">24小时活跃分布</h3><div ref="hourlyChartRef" class="chart-box"></div></div>
      <div class="chart-card"><h3 class="chart-title">年龄分布</h3><div ref="ageChartRef" class="chart-box"></div></div>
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
