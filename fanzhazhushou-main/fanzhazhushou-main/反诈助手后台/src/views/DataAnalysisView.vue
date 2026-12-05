<script setup lang="ts">
/* ============================================================
   DataAnalysisView — 数据分析模块
   用户分析 · 风险分析 · AI分析 · 学习分析
   数据来源: GET /admin/stats/* 聚合接口
   ============================================================ */

import { ref, reactive, onMounted, onBeforeUnmount, nextTick, watch } from 'vue'
import * as echarts from 'echarts'
import {
  fetchUserOverview, fetchUserTrends, fetchUserAgeGroups, fetchUserHourly,
  fetchRiskOverview, fetchRiskTrends, fetchRiskHourly, fetchRiskScoreBuckets,
  fetchAiOverview, fetchAiTrends, fetchAiLatency,
  fetchLearningOverview, fetchLearningTrends, fetchLearningQuizScores, fetchLearningDaily
} from '../api/analysis'

/* ---- 当前 tab ---- */
const activeTab = ref('user')
const TABS = [
  { key: 'user', label: '用户分析', icon: '👥' },
  { key: 'risk', label: '风险分析', icon: '⚠️' },
  { key: 'ai', label: 'AI分析', icon: '🤖' },
  { key: 'learning', label: '学习分析', icon: '📚' }
]

/* ---- 图表 refs — 用户分析 ---- */
const userGrowthRef = ref<HTMLDivElement>()
const userAgeRef = ref<HTMLDivElement>()
const userActivityRef = ref<HTMLDivElement>()
const userRegionRef = ref<HTMLDivElement>()
const userRoleRef = ref<HTMLDivElement>()
const userDeviceRef = ref<HTMLDivElement>()

/* ---- 图表 refs — 风险分析 ---- */
const riskTrendRef = ref<HTMLDivElement>()
const riskLevelRef = ref<HTMLDivElement>()
const fraudRankRef = ref<HTMLDivElement>()
const detectionTypeRef = ref<HTMLDivElement>()
const hourlyRiskRef = ref<HTMLDivElement>()
const riskScoreRef = ref<HTMLDivElement>()

/* ---- 图表 refs — AI分析 ---- */
const modelCallRef = ref<HTMLDivElement>()
const modelAccRef = ref<HTMLDivElement>()
const aiVsHumanRef = ref<HTMLDivElement>()
const modelLatencyRef = ref<HTMLDivElement>()
const detectSuccessRef = ref<HTMLDivElement>()

/* ---- 图表 refs — 学习分析 ---- */
const learningProgressRef = ref<HTMLDivElement>()
const courseRankRef = ref<HTMLDivElement>()
const quizScoreRef = ref<HTMLDivElement>()
const knowledgeRadarRef = ref<HTMLDivElement>()
const dailyLearningRef = ref<HTMLDivElement>()
const learningTimeRef = ref<HTMLDivElement>()

/* ---- 图表实例管理 ---- */
const allChartRefs: { key: string; ref: ReturnType<typeof ref<HTMLDivElement>> }[] = [
  { key: 'user', ref: userGrowthRef }, { key: 'user', ref: userAgeRef },
  { key: 'user', ref: userActivityRef }, { key: 'user', ref: userRegionRef },
  { key: 'user', ref: userRoleRef }, { key: 'user', ref: userDeviceRef },
  { key: 'risk', ref: riskTrendRef }, { key: 'risk', ref: riskLevelRef },
  { key: 'risk', ref: fraudRankRef }, { key: 'risk', ref: detectionTypeRef },
  { key: 'risk', ref: hourlyRiskRef }, { key: 'risk', ref: riskScoreRef },
  { key: 'ai', ref: modelCallRef }, { key: 'ai', ref: modelAccRef },
  { key: 'ai', ref: aiVsHumanRef }, { key: 'ai', ref: modelLatencyRef },
  { key: 'ai', ref: detectSuccessRef },
  { key: 'learning', ref: learningProgressRef }, { key: 'learning', ref: courseRankRef },
  { key: 'learning', ref: quizScoreRef }, { key: 'learning', ref: knowledgeRadarRef },
  { key: 'learning', ref: dailyLearningRef }, { key: 'learning', ref: learningTimeRef }
]

const chartInstances: Map<string, echarts.ECharts> = new Map()

/* ============================================================
   数据存储 — 全部来自 API
   ============================================================ */

// 用户分析数据
const userOverview = ref<Record<string, unknown>>({})
const userTrendsList = ref<{ date: string; count: number }[]>([])
const userAgeGroups = ref<{ group: string; count: number; percentage: number }[]>([])
const userHourly = ref<{ hour: string; count: number }[]>([])

// 风险分析数据
const riskOverview = ref<Record<string, unknown>>({})
const riskTrendsList = ref<{ date: string; total: number; highRisk: number }[]>([])
const riskHourly = ref<{ hour: string; count: number; highCount: number }[]>([])
const riskScoreBuckets = ref<{ range: string; count: number }[]>([])

// AI分析数据
const aiOverview = ref<Record<string, unknown>>({})
const aiTrendsList = ref<{ date: string; textModel: number; imageModel: number; audioModel: number; videoModel: number }[]>([])
const aiLatencyList = ref<{ model: string; calls: number; avgLatency: number; minLatency: number; maxLatency: number }[]>([])

// 学习分析数据
const learningOverview = ref<Record<string, unknown>>({})
const learningTrendsList = ref<{ date: string; courseCompletions: number; quizAttempts: number; avgScore: number }[]>([])
const learningQuizScores = ref<{ range: string; count: number }[]>([])
const learningDailyList = ref<{ date: string; activeLearners: number; completedCourses: number; quizTaken: number; totalMinutes: number }[]>([])

/* ============================================================
   数据加载
   ============================================================ */

async function loadUserData() {
  try {
    const [overview, trends, ageGroups, hourly] = await Promise.all([
      fetchUserOverview(), fetchUserTrends('12m'), fetchUserAgeGroups(), fetchUserHourly()
    ])
    if (overview.data) userOverview.value = overview.data
    if (trends.data) userTrendsList.value = trends.data.list as { date: string; count: number }[]
    if (ageGroups.data) userAgeGroups.value = ageGroups.data.list as { group: string; count: number; percentage: number }[]
    if (hourly.data) userHourly.value = hourly.data.list as { hour: string; count: number }[]
  } catch { /* 图表显示空状态 */ }
}

async function loadRiskData() {
  try {
    const [overview, trends, hourly, scoreBuckets] = await Promise.all([
      fetchRiskOverview(), fetchRiskTrends(), fetchRiskHourly(), fetchRiskScoreBuckets()
    ])
    if (overview.data) riskOverview.value = overview.data
    if (trends.data) riskTrendsList.value = trends.data.list as { date: string; total: number; highRisk: number }[]
    if (hourly.data) riskHourly.value = hourly.data.list as { hour: string; count: number; highCount: number }[]
    if (scoreBuckets.data) riskScoreBuckets.value = scoreBuckets.data.list as { range: string; count: number }[]
  } catch { /* 图表显示空状态 */ }
}

async function loadAiData() {
  try {
    const [overview, trends, latency] = await Promise.all([
      fetchAiOverview(), fetchAiTrends(), fetchAiLatency()
    ])
    if (overview.data) aiOverview.value = overview.data
    if (trends.data) aiTrendsList.value = trends.data.list as { date: string; textModel: number; imageModel: number; audioModel: number; videoModel: number }[]
    if (latency.data) aiLatencyList.value = latency.data.list as { model: string; calls: number; avgLatency: number; minLatency: number; maxLatency: number }[]
  } catch { /* 图表显示空状态 */ }
}

async function loadLearningData() {
  try {
    const [overview, trends, quizScores, daily] = await Promise.all([
      fetchLearningOverview(), fetchLearningTrends(), fetchLearningQuizScores(), fetchLearningDaily()
    ])
    if (overview.data) learningOverview.value = overview.data
    if (trends.data) learningTrendsList.value = trends.data.list as { date: string; courseCompletions: number; quizAttempts: number; avgScore: number }[]
    if (quizScores.data) learningQuizScores.value = quizScores.data.list as { range: string; count: number }[]
    if (daily.data) learningDailyList.value = daily.data.list as { date: string; activeLearners: number; completedCourses: number; quizTaken: number; totalMinutes: number }[]
  } catch { /* 图表显示空状态 */ }
}

/* ---- 图表工具 ---- */

function disposeCharts(tab: string) {
  for (const { key, ref } of allChartRefs) {
    if (key === tab && ref.value) {
      const existing = chartInstances.get(ref.value.id || '')
      if (existing) { existing.dispose(); chartInstances.delete(ref.value.id || '') }
    }
  }
}

function initChart(el: HTMLDivElement): echarts.ECharts {
  const id = el.id || `chart-${Math.random().toString(36).slice(2)}`
  el.id = id
  const existing = chartInstances.get(id)
  if (existing) existing.dispose()
  const instance = echarts.init(el)
  chartInstances.set(id, instance)
  return instance
}

function getTooltip() {
  return {
    backgroundColor: '#fff',
    borderColor: '#e8ecf2',
    textStyle: { color: '#172033', fontSize: 13 }
  }
}

/** 渲染"暂无数据"图表 */
function renderEmptyChart(el: HTMLDivElement | undefined, text = '暂无数据') {
  if (!el) return
  const chart = initChart(el)
  chart.setOption({
    title: { text, left: 'center', top: 'center', textStyle: { color: '#a0aec0', fontSize: 14, fontWeight: 'normal' } },
    xAxis: { show: false }, yAxis: { show: false },
    series: []
  })
}

/* ============================================================
   一、用户分析图表
   ============================================================ */

function initUserCharts() {
  initUserGrowth()
  initUserAge()
  initUserActivity()
  initUserRegion()
  initUserRole()
  initUserDevice()
}

function initUserGrowth() {
  if (!userGrowthRef.value) return
  const data = userTrendsList.value
  if (!data.length) { renderEmptyChart(userGrowthRef.value, '暂无用户增长数据'); return }
  const chart = initChart(userGrowthRef.value)
  // 计算累计
  let cumul = 0
  const cumulData = data.map(d => { cumul += d.count; return cumul })
  chart.setOption({
    tooltip: { ...getTooltip(), trigger: 'axis' },
    legend: { bottom: 0, textStyle: { color: '#647089', fontSize: 12 }, itemWidth: 10, itemHeight: 10, itemGap: 24 },
    grid: { left: 8, right: 60, top: 12, bottom: 36 },
    xAxis: { type: 'category', data: data.map(d => d.date.slice(0, 7)), axisLine: { lineStyle: { color: '#e8ecf2' } }, axisTick: { show: false }, axisLabel: { color: '#a0aec0', fontSize: 11, interval: 1 } },
    yAxis: [
      { type: 'value', name: '新增', nameTextStyle: { color: '#a0aec0', fontSize: 11 }, splitLine: { lineStyle: { color: '#f4f7fc' } }, axisLabel: { color: '#a0aec0', fontSize: 11 } },
      { type: 'value', name: '累计', nameTextStyle: { color: '#a0aec0', fontSize: 11 }, splitLine: { show: false }, axisLabel: { color: '#a0aec0', fontSize: 11 } }
    ],
    series: [
      { name: '新增用户', type: 'bar', data: data.map(d => d.count), barWidth: 10, itemStyle: { color: '#2868d8', borderRadius: [4, 4, 0, 0] }, yAxisIndex: 0 },
      { name: '累计用户', type: 'line', data: cumulData, smooth: true, symbol: 'none', lineStyle: { color: '#a0aec0', width: 2, type: 'dashed' }, yAxisIndex: 1 }
    ]
  })
}

function initUserAge() {
  if (!userAgeRef.value) return
  const data = userAgeGroups.value
  if (!data.length) { renderEmptyChart(userAgeRef.value, '暂无年龄数据'); return }
  const chart = initChart(userAgeRef.value)
  chart.setOption({
    tooltip: { ...getTooltip(), trigger: 'item', formatter: '{b}: {c} 人 ({d}%)' },
    legend: { orient: 'vertical', right: 0, top: 'center', textStyle: { color: '#647089', fontSize: 11 }, itemWidth: 8, itemHeight: 8 },
    series: [{
      type: 'pie', radius: ['55%', '78%'], center: ['38%', '50%'],
      data: data.map(d => ({ name: d.group, value: d.count })),
      label: { show: false },
      emphasis: { label: { show: true, fontSize: 13, fontWeight: 'bold' } },
      itemStyle: { borderColor: '#fff', borderWidth: 2, borderRadius: 4 },
      color: ['#2868d8', '#5b8cce', '#22a56f', '#f0a040', '#e54545', '#a78bfa', '#cbd3e0']
    }]
  })
}

function initUserActivity() {
  if (!userActivityRef.value) return
  const data = userHourly.value
  if (!data.length) { renderEmptyChart(userActivityRef.value, '暂无活跃时段数据'); return }
  const chart = initChart(userActivityRef.value)
  chart.setOption({
    tooltip: { ...getTooltip(), trigger: 'axis' },
    grid: { left: 8, right: 12, top: 12, bottom: 24 },
    xAxis: { type: 'category', data: data.map(d => d.hour), axisLine: { lineStyle: { color: '#e8ecf2' } }, axisTick: { show: false }, axisLabel: { color: '#a0aec0', fontSize: 10, interval: 3 } },
    yAxis: { type: 'value', splitLine: { lineStyle: { color: '#f4f7fc' } }, axisLabel: { color: '#a0aec0', fontSize: 11 } },
    series: [{
      type: 'line', data: data.map(d => d.count), smooth: true, symbol: 'none',
      lineStyle: { color: '#2868d8', width: 2.5 },
      areaStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: 'rgba(40,104,216,0.12)' }, { offset: 1, color: 'rgba(40,104,216,0.0)' }]) }
    }]
  })
}

function initUserRegion() {
  if (!userRegionRef.value) return
  const ov = userOverview.value
  const regions = (ov.regionTop10 as { region: string; count: number }[] | undefined) || []
  if (!regions.length) { renderEmptyChart(userRegionRef.value, '暂无地区数据'); return }
  const data = [...regions].reverse()
  const chart = initChart(userRegionRef.value)
  chart.setOption({
    tooltip: { ...getTooltip(), trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: { left: 8, right: 50, top: 4, bottom: 8 },
    xAxis: { type: 'value', axisLine: { show: false }, axisTick: { show: false }, splitLine: { lineStyle: { color: '#f4f7fc' } }, axisLabel: { color: '#a0aec0', fontSize: 11 } },
    yAxis: { type: 'category', data: data.map(d => d.region), inverse: true, axisLine: { show: false }, axisTick: { show: false }, axisLabel: { color: '#36455a', fontSize: 12 } },
    series: [{
      type: 'bar', data: data.map((d, i) => ({ value: d.count, itemStyle: { color: ['#2868d8', '#5b8cce', '#22a56f', '#f0a040', '#e54545', '#a78bfa'][i % 6], borderRadius: [0, 6, 6, 0] } })),
      barWidth: 16, label: { show: true, position: 'right', color: '#647089', fontSize: 11, formatter: '{c}' }
    }]
  })
}

function initUserRole() {
  if (!userRoleRef.value) return
  const ov = userOverview.value
  const roleDist = ov.roleDistribution as Record<string, number> | undefined
  if (!roleDist || !Object.keys(roleDist).length) { renderEmptyChart(userRoleRef.value, '暂无角色数据'); return }
  const labelMap: Record<string, string> = { normal: '普通用户', elder: '老年用户', guardian: '监护人' }
  const data = Object.entries(roleDist).map(([role, count]) => ({ label: labelMap[role] || role, count }))
  const chart = initChart(userRoleRef.value)
  chart.setOption({
    tooltip: { ...getTooltip(), trigger: 'item', formatter: '{b}: {c} 人 ({d}%)' },
    series: [{
      type: 'pie', radius: ['55%', '80%'], center: ['50%', '50%'],
      data: data.map(d => ({ name: d.label, value: d.count })),
      label: { show: true, formatter: '{b}\n{d}%', fontSize: 11, color: '#647089' },
      itemStyle: { borderColor: '#fff', borderWidth: 3, borderRadius: 4 },
      color: ['#2868d8', '#f0a040', '#22a56f']
    }]
  })
}

function initUserDevice() {
  // 设备分布暂无数据表跟踪，显示空状态
  if (!userDeviceRef.value) return
  renderEmptyChart(userDeviceRef.value, '设备分布 — 暂无数据源')
}

/* ============================================================
   二、风险分析图表
   ============================================================ */

function initRiskCharts() {
  initRiskTrend()
  initRiskLevel()
  initFraudRank()
  initDetectionType()
  initHourlyRisk()
  initRiskScoreHistogram()
}

function initRiskTrend() {
  if (!riskTrendRef.value) return
  const data = riskTrendsList.value
  if (!data.length) { renderEmptyChart(riskTrendRef.value, '暂无风险趋势数据'); return }
  const chart = initChart(riskTrendRef.value)
  chart.setOption({
    tooltip: { ...getTooltip(), trigger: 'axis' },
    legend: { bottom: 0, textStyle: { color: '#647089', fontSize: 12 }, itemWidth: 10, itemHeight: 10, itemGap: 24 },
    grid: { left: 8, right: 12, top: 12, bottom: 36 },
    xAxis: { type: 'category', data: data.map(d => d.date), axisLine: { lineStyle: { color: '#e8ecf2' } }, axisTick: { show: false }, axisLabel: { color: '#a0aec0', fontSize: 10, interval: 4 } },
    yAxis: { type: 'value', splitLine: { lineStyle: { color: '#f4f7fc' } }, axisLabel: { color: '#a0aec0', fontSize: 11 } },
    series: [
      { name: '高风险', type: 'line', data: data.map(d => d.highRisk), smooth: true, symbol: 'none', lineStyle: { color: '#e54545', width: 2 }, areaStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: 'rgba(229,69,69,0.12)' }, { offset: 1, color: 'rgba(229,69,69,0.0)' }]) } },
      { name: '总检测', type: 'line', data: data.map(d => d.total), smooth: true, symbol: 'none', lineStyle: { color: '#2868d8', width: 2 }, areaStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: 'rgba(40,104,216,0.10)' }, { offset: 1, color: 'rgba(40,104,216,0.0)' }]) } },
    ]
  })
}

function initRiskLevel() {
  if (!riskLevelRef.value) return
  const ov = riskOverview.value
  const levelDist = ov.levelDistribution as Record<string, number> | undefined
  if (!levelDist || !Object.keys(levelDist).length) { renderEmptyChart(riskLevelRef.value, '暂无风险等级数据'); return }
  const labelMap: Record<string, string> = { high: '高风险', medium: '中风险', low: '低风险', none: '安全' }
  const data = Object.entries(levelDist).map(([level, count]) => ({ label: labelMap[level] || level, count }))
  const chart = initChart(riskLevelRef.value)
  chart.setOption({
    tooltip: { ...getTooltip(), trigger: 'item', formatter: '{b}: {c} 条 ({d}%)' },
    legend: { orient: 'vertical', right: 0, top: 'center', textStyle: { color: '#647089', fontSize: 11 } },
    series: [{
      type: 'pie', radius: ['50%', '75%'], center: ['38%', '50%'],
      data: data.map(d => ({ name: d.label, value: d.count })),
      label: { show: false },
      emphasis: { label: { show: true, fontSize: 14, fontWeight: 'bold' } },
      itemStyle: { borderColor: '#fff', borderWidth: 2 },
      color: ['#e54545', '#f0a040', '#22a56f', '#cbd3e0']
    }]
  })
}

function initFraudRank() {
  if (!fraudRankRef.value) return
  const ov = riskOverview.value
  const fraudList = (ov.fraudTypeTop10 as { name: string; count: number }[] | undefined) || []
  if (!fraudList.length) { renderEmptyChart(fraudRankRef.value, '暂无诈骗类型数据'); return }
  const data = [...fraudList].reverse()
  const chart = initChart(fraudRankRef.value)
  chart.setOption({
    tooltip: { ...getTooltip(), trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: { left: 8, right: 70, top: 4, bottom: 8 },
    xAxis: { type: 'value', axisLine: { show: false }, axisTick: { show: false }, splitLine: { lineStyle: { color: '#f4f7fc' } }, axisLabel: { color: '#a0aec0', fontSize: 11 } },
    yAxis: { type: 'category', data: data.map(d => d.name), inverse: true, axisLine: { show: false }, axisTick: { show: false }, axisLabel: { color: '#36455a', fontSize: 12 } },
    series: [{
      type: 'bar', data: data.map((d, i) => ({ value: d.count, itemStyle: { color: i < data.length - 2 ? '#5b8cce' : i < data.length - 1 ? '#f0a040' : '#e54545', borderRadius: [0, 6, 6, 0] } })),
      barWidth: 16, label: { show: true, position: 'right', color: '#647089', fontSize: 11, fontWeight: 600, formatter: '{c}' }
    }]
  })
}

function initDetectionType() {
  if (!detectionTypeRef.value) return
  const ov = riskOverview.value
  const typeDist = ov.typeDistribution as Record<string, number> | undefined
  if (!typeDist || !Object.keys(typeDist).length) { renderEmptyChart(detectionTypeRef.value, '暂无检测类型数据'); return }
  const labelMap: Record<string, string> = { text: '文本', image: '图片', audio: '音频', video: '视频' }
  const data = Object.entries(typeDist).map(([type, count]) => ({ label: labelMap[type] || type, count }))
  const chart = initChart(detectionTypeRef.value)
  chart.setOption({
    tooltip: { ...getTooltip(), trigger: 'item', formatter: (p: { name: string; value: number; percent: number }) => `${p.name}<br/>检测量: ${p.value.toLocaleString()}<br/>占比: ${p.percent}%` },
    series: [{
      type: 'pie', radius: ['55%', '80%'], center: ['50%', '50%'],
      data: data.map(d => ({ name: d.label, value: d.count })),
      label: { show: true, formatter: '{b}\n{d}%', fontSize: 11, color: '#647089' },
      itemStyle: { borderColor: '#fff', borderWidth: 3, borderRadius: 4 },
      color: ['#2868d8', '#22a56f', '#f0a040', '#e54545']
    }]
  })
}

function initHourlyRisk() {
  if (!hourlyRiskRef.value) return
  const data = riskHourly.value
  if (!data.length) { renderEmptyChart(hourlyRiskRef.value, '暂无风险时段数据'); return }
  const chart = initChart(hourlyRiskRef.value)
  chart.setOption({
    tooltip: { ...getTooltip(), trigger: 'axis' },
    legend: { bottom: 0, textStyle: { color: '#647089', fontSize: 12 }, itemWidth: 10, itemHeight: 10 },
    grid: { left: 8, right: 12, top: 12, bottom: 36 },
    xAxis: { type: 'category', data: data.map(d => d.hour), axisLine: { lineStyle: { color: '#e8ecf2' } }, axisTick: { show: false }, axisLabel: { color: '#a0aec0', fontSize: 11 } },
    yAxis: { type: 'value', splitLine: { lineStyle: { color: '#f4f7fc' } }, axisLabel: { color: '#a0aec0', fontSize: 11 } },
    series: [
      { name: '总检测', type: 'bar', data: data.map(d => d.count), barWidth: 12, itemStyle: { color: '#5b8cce', borderRadius: [4, 4, 0, 0] }, barGap: '20%' },
      { name: '高风险', type: 'bar', data: data.map(d => d.highCount), barWidth: 12, itemStyle: { color: '#e54545', borderRadius: [4, 4, 0, 0] } }
    ]
  })
}

function initRiskScoreHistogram() {
  if (!riskScoreRef.value) return
  const data = riskScoreBuckets.value
  if (!data.length) { renderEmptyChart(riskScoreRef.value, '暂无评分分布数据'); return }
  const chart = initChart(riskScoreRef.value)
  chart.setOption({
    tooltip: { ...getTooltip(), trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: { left: 8, right: 12, top: 12, bottom: 24 },
    xAxis: { type: 'category', data: data.map(d => d.range), axisLine: { lineStyle: { color: '#e8ecf2' } }, axisTick: { show: false }, axisLabel: { color: '#a0aec0', fontSize: 10 } },
    yAxis: { type: 'value', splitLine: { lineStyle: { color: '#f4f7fc' } }, axisLabel: { color: '#a0aec0', fontSize: 11 } },
    series: [{
      type: 'bar', data: data.map(d => {
        const minVal = parseInt(d.range)
        let color = '#22a56f'
        if (minVal >= 70) color = '#e54545'
        else if (minVal >= 40) color = '#f0a040'
        return { value: d.count, itemStyle: { color, borderRadius: [4, 4, 0, 0] } }
      }), barWidth: '80%', barCategoryGap: '10%'
    }]
  })
}

/* ============================================================
   三、AI分析图表
   ============================================================ */

function initAiCharts() {
  initModelCallTrend()
  initModelAccuracy()
  initAiVsHuman()
  initModelLatencyChart()
  initDetectSuccessChart()
}

function initModelCallTrend() {
  if (!modelCallRef.value) return
  const data = aiTrendsList.value
  if (!data.length) { renderEmptyChart(modelCallRef.value, '暂无AI调用趋势数据'); return }
  const chart = initChart(modelCallRef.value)
  chart.setOption({
    tooltip: { ...getTooltip(), trigger: 'axis' },
    legend: { bottom: 0, textStyle: { color: '#647089', fontSize: 12 }, itemWidth: 10, itemHeight: 10, itemGap: 16 },
    grid: { left: 8, right: 12, top: 12, bottom: 36 },
    xAxis: { type: 'category', data: data.map(d => d.date), axisLine: { lineStyle: { color: '#e8ecf2' } }, axisTick: { show: false }, axisLabel: { color: '#a0aec0', fontSize: 10, interval: 4 } },
    yAxis: { type: 'value', splitLine: { lineStyle: { color: '#f4f7fc' } }, axisLabel: { color: '#a0aec0', fontSize: 11 } },
    series: [
      { name: '文本模型', type: 'line', data: data.map(d => d.textModel), smooth: true, symbol: 'none', lineStyle: { color: '#2868d8', width: 2 }, stack: 'total', areaStyle: { color: 'rgba(40,104,216,0.06)' } },
      { name: '图片模型', type: 'line', data: data.map(d => d.imageModel), smooth: true, symbol: 'none', lineStyle: { color: '#22a56f', width: 2 }, stack: 'total', areaStyle: { color: 'rgba(34,165,111,0.06)' } },
      { name: '音频模型', type: 'line', data: data.map(d => d.audioModel), smooth: true, symbol: 'none', lineStyle: { color: '#f0a040', width: 2 }, stack: 'total', areaStyle: { color: 'rgba(240,160,64,0.06)' } },
      { name: '视频模型', type: 'line', data: data.map(d => d.videoModel), smooth: true, symbol: 'none', lineStyle: { color: '#e54545', width: 2 }, stack: 'total', areaStyle: { color: 'rgba(229,69,69,0.06)' } }
    ]
  })
}

function initModelAccuracy() {
  // 模型准确率对比 — 使用 ai/overview.modelComparison 数据
  if (!modelAccRef.value) return
  const ov = aiOverview.value
  const models = (ov.modelComparison as { modelName: string; calls: number; avgLatency: number }[] | undefined) || []
  if (!models.length) { renderEmptyChart(modelAccRef.value, '暂无模型数据'); return }
  const chart = initChart(modelAccRef.value)
  const names = models.map(m => m.modelName)
  const calls = models.map(m => m.calls)
  chart.setOption({
    tooltip: { ...getTooltip(), trigger: 'axis' },
    grid: { left: 12, right: 12, top: 12, bottom: 36 },
    xAxis: { type: 'category', data: names, axisLine: { lineStyle: { color: '#e8ecf2' } }, axisTick: { show: false }, axisLabel: { color: '#647089', fontSize: 11, rotate: 20 } },
    yAxis: { type: 'value', name: '调用次数', nameTextStyle: { color: '#a0aec0', fontSize: 11 }, splitLine: { lineStyle: { color: '#f4f7fc' } }, axisLabel: { color: '#a0aec0', fontSize: 11 } },
    series: [{
      name: '调用次数', type: 'bar', data: calls, barWidth: '50%', itemStyle: { color: '#2868d8', borderRadius: [4, 4, 0, 0] },
      label: { show: true, position: 'top', color: '#647089', fontSize: 11, formatter: '{c}' }
    }]
  })
}

function initAiVsHuman() {
  // AI vs 人工审核 — 暂无独立数据表跟踪人工审核量
  if (!aiVsHumanRef.value) return
  renderEmptyChart(aiVsHumanRef.value, 'AI vs 人工 — 暂无数据源')
}

function initModelLatencyChart() {
  if (!modelLatencyRef.value) return
  const data = aiLatencyList.value
  if (!data.length) { renderEmptyChart(modelLatencyRef.value, '暂无延迟数据'); return }
  const chart = initChart(modelLatencyRef.value)
  chart.setOption({
    tooltip: { ...getTooltip(), trigger: 'axis' },
    grid: { left: 8, right: 12, top: 12, bottom: 24 },
    xAxis: { type: 'category', data: data.map(d => d.model), axisLine: { lineStyle: { color: '#e8ecf2' } }, axisTick: { show: false }, axisLabel: { color: '#647089', fontSize: 11, rotate: 15 } },
    yAxis: { type: 'value', name: 'ms', nameTextStyle: { color: '#a0aec0', fontSize: 11 }, splitLine: { lineStyle: { color: '#f4f7fc' } }, axisLabel: { color: '#a0aec0', fontSize: 11 } },
    series: [
      { name: '最小', type: 'bar', data: data.map(d => d.minLatency), barWidth: '20%', itemStyle: { color: '#22a56f', borderRadius: [4, 4, 0, 0] } },
      { name: '平均', type: 'bar', data: data.map(d => d.avgLatency), barWidth: '20%', itemStyle: { color: '#2868d8', borderRadius: [4, 4, 0, 0] } },
      { name: '最大', type: 'bar', data: data.map(d => d.maxLatency), barWidth: '20%', itemStyle: { color: '#e54545', borderRadius: [4, 4, 0, 0] } }
    ]
  })
}

function initDetectSuccessChart() {
  // 检测成功率 — 暂无数据表跟踪
  if (!detectSuccessRef.value) return
  renderEmptyChart(detectSuccessRef.value, '检测成功率 — 暂无数据源')
}

/* ============================================================
   四、学习分析图表
   ============================================================ */

function initLearningCharts() {
  initLearningProgress()
  initCourseRankChart()
  initQuizScoreChart()
  initKnowledgeRadar()
  initDailyLearning()
  initLearningTimeChart()
}

function initLearningProgress() {
  if (!learningProgressRef.value) return
  const data = learningTrendsList.value
  if (!data.length) { renderEmptyChart(learningProgressRef.value, '暂无学习进度数据'); return }
  const chart = initChart(learningProgressRef.value)
  chart.setOption({
    tooltip: { ...getTooltip(), trigger: 'axis' },
    legend: { bottom: 0, textStyle: { color: '#647089', fontSize: 12 }, itemWidth: 10, itemHeight: 10, itemGap: 20 },
    grid: { left: 8, right: 60, top: 12, bottom: 36 },
    xAxis: { type: 'category', data: data.map(d => d.date), axisLine: { lineStyle: { color: '#e8ecf2' } }, axisTick: { show: false }, axisLabel: { color: '#a0aec0', fontSize: 11 } },
    yAxis: [
      { type: 'value', name: '完成/答题数', nameTextStyle: { color: '#a0aec0', fontSize: 11 }, splitLine: { lineStyle: { color: '#f4f7fc' } }, axisLabel: { color: '#a0aec0', fontSize: 11 } },
      { type: 'value', name: '平均分', min: 60, max: 100, nameTextStyle: { color: '#a0aec0', fontSize: 11 }, splitLine: { show: false }, axisLabel: { color: '#a0aec0', fontSize: 11 } }
    ],
    series: [
      { name: '课程完成', type: 'bar', data: data.map(d => d.courseCompletions), barWidth: 12, itemStyle: { color: '#2868d8', borderRadius: [4, 4, 0, 0] }, yAxisIndex: 0 },
      { name: '答题次数', type: 'bar', data: data.map(d => d.quizAttempts), barWidth: 12, itemStyle: { color: '#22a56f', borderRadius: [4, 4, 0, 0] }, yAxisIndex: 0 },
      { name: '平均分', type: 'line', data: data.map(d => d.avgScore), smooth: true, symbol: 'circle', symbolSize: 6, lineStyle: { color: '#f0a040', width: 3 }, yAxisIndex: 1 }
    ]
  })
}

function initCourseRankChart() {
  if (!courseRankRef.value) return
  const ov = learningOverview.value
  const courses = (ov.topCourses as { title: string; studentCount: number }[] | undefined) || []
  if (!courses.length) { renderEmptyChart(courseRankRef.value, '暂无课程数据'); return }
  const data = [...courses].sort((a, b) => b.studentCount - a.studentCount).reverse()
  const chart = initChart(courseRankRef.value)
  chart.setOption({
    tooltip: { ...getTooltip(), trigger: 'axis', axisPointer: { type: 'shadow' }, formatter: (p: { name: string; value: number }[]) => `${p[0].name}<br/>学习人数: ${p[0].value.toLocaleString()}` },
    grid: { left: 8, right: 70, top: 4, bottom: 8 },
    xAxis: { type: 'value', axisLine: { show: false }, axisTick: { show: false }, splitLine: { lineStyle: { color: '#f4f7fc' } }, axisLabel: { color: '#a0aec0', fontSize: 11 } },
    yAxis: { type: 'category', data: data.map(d => d.title), inverse: true, axisLine: { show: false }, axisTick: { show: false }, axisLabel: { color: '#36455a', fontSize: 12, width: 120, overflow: 'truncate' } },
    series: [{
      type: 'bar', data: data.map((d, i) => ({ value: d.studentCount, itemStyle: { color: ['#2868d8', '#5b8cce', '#22a56f', '#f0a040', '#e54545', '#a78bfa'][i % 6], borderRadius: [0, 6, 6, 0] } })),
      barWidth: 18, label: { show: true, position: 'right', color: '#647089', fontSize: 11, formatter: '{c}' }
    }]
  })
}

function initQuizScoreChart() {
  if (!quizScoreRef.value) return
  const data = learningQuizScores.value
  if (!data.length) { renderEmptyChart(quizScoreRef.value, '暂无答题数据'); return }
  const chart = initChart(quizScoreRef.value)
  chart.setOption({
    tooltip: { ...getTooltip(), trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: { left: 8, right: 12, top: 12, bottom: 24 },
    xAxis: { type: 'category', data: data.map(d => d.range), axisLine: { lineStyle: { color: '#e8ecf2' } }, axisTick: { show: false }, axisLabel: { color: '#a0aec0', fontSize: 10 } },
    yAxis: { type: 'value', splitLine: { lineStyle: { color: '#f4f7fc' } }, axisLabel: { color: '#a0aec0', fontSize: 11 } },
    series: [{
      type: 'bar', data: data.map(d => {
        const minVal = parseInt(d.range)
        let color = '#22a56f'
        if (minVal >= 80) color = '#22a56f'
        else if (minVal >= 60) color = '#f0a040'
        else color = '#e54545'
        return { value: d.count, itemStyle: { color, borderRadius: [4, 4, 0, 0] } }
      }), barWidth: '80%', barCategoryGap: '10%'
    }]
  })
}

function initKnowledgeRadar() {
  // 知识点掌握度 — 暂无数据表跟踪
  if (!knowledgeRadarRef.value) return
  renderEmptyChart(knowledgeRadarRef.value, '知识点掌握度 — 暂无数据源')
}

function initDailyLearning() {
  if (!dailyLearningRef.value) return
  const data = learningDailyList.value
  if (!data.length) { renderEmptyChart(dailyLearningRef.value, '暂无每日学习数据'); return }
  const chart = initChart(dailyLearningRef.value)
  chart.setOption({
    tooltip: { ...getTooltip(), trigger: 'axis' },
    legend: { bottom: 0, textStyle: { color: '#647089', fontSize: 12 }, itemWidth: 10, itemHeight: 10, itemGap: 20 },
    grid: { left: 8, right: 12, top: 12, bottom: 36 },
    xAxis: { type: 'category', data: data.map(d => d.date), axisLine: { lineStyle: { color: '#e8ecf2' } }, axisTick: { show: false }, axisLabel: { color: '#a0aec0', fontSize: 10, interval: 4 } },
    yAxis: { type: 'value', splitLine: { lineStyle: { color: '#f4f7fc' } }, axisLabel: { color: '#a0aec0', fontSize: 11 } },
    series: [
      { name: '完成课程', type: 'bar', data: data.map(d => d.completedCourses), barWidth: 8, itemStyle: { color: '#22a56f', borderRadius: [4, 4, 0, 0] } },
      { name: '答题次数', type: 'line', data: data.map(d => d.quizTaken), smooth: true, symbol: 'none', lineStyle: { color: '#2868d8', width: 2.5 }, areaStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: 'rgba(40,104,216,0.1)' }, { offset: 1, color: 'rgba(40,104,216,0.0)' }]) } },
    ]
  })
}

function initLearningTimeChart() {
  // 学习时长分布 — 暂无数据表跟踪
  if (!learningTimeRef.value) return
  renderEmptyChart(learningTimeRef.value, '学习时长分布 — 暂无数据源')
}

/* ============================================================
   生命周期 & Tab 切换
   ============================================================ */

watch(activeTab, async (tab) => {
  await nextTick()
  disposeCharts(tab)
  // 首次切换到某 tab 时加载数据
  switch (tab) {
    case 'user': if (!Object.keys(userOverview.value).length) await loadUserData(); initUserCharts(); break
    case 'risk': if (!Object.keys(riskOverview.value).length) await loadRiskData(); initRiskCharts(); break
    case 'ai': if (!Object.keys(aiOverview.value).length) await loadAiData(); initAiCharts(); break
    case 'learning': if (!Object.keys(learningOverview.value).length) await loadLearningData(); initLearningCharts(); break
  }
})

onMounted(async () => {
  await nextTick()
  await loadUserData()
  initUserCharts()
})

onBeforeUnmount(() => {
  chartInstances.forEach(c => c.dispose())
  chartInstances.clear()
})

/* ---- 窗口 resize ---- */
function handleResize() {
  chartInstances.forEach(c => c.resize())
}
window.addEventListener('resize', handleResize)
onBeforeUnmount(() => window.removeEventListener('resize', handleResize))

/* ============================================================
   工具函数
   ============================================================ */
const _formatter = new Intl.NumberFormat()
function formatNum(n: number): string {
  if (n >= 10000) return (n / 10000).toFixed(1) + 'w'
  return _formatter.format(n)
}

function trendClass(v: number): string { return v >= 0 ? 'trend-up' : 'trend-down' }
function trendArrow(v: number): string { return v >= 0 ? '↑' : '↓' }
</script>

<template>
  <div class="analysis-page">
    <!-- ====== Tab 导航 ====== -->
    <div class="tab-bar">
      <button v-for="t in TABS" :key="t.key" class="tab-btn" :class="{ active: activeTab === t.key }" @click="activeTab = t.key">
        <span class="tab-icon">{{ t.icon }}</span> {{ t.label }}
      </button>
    </div>

    <!-- ====================================================================
         一、用户分析
         ==================================================================== -->
    <template v-if="activeTab === 'user'">
      <!-- 统计卡 -->
      <div class="stat-row">
        <div class="stat-card" v-for="s in [
          { label:'累计用户', value:formatNum(userOverview.totalUsers as number||0), icon:'👥', bg:'#eef4ff', fg:'#2868d8' },
          { label:'今日新增', value:formatNum(userOverview.newUsersToday as number||0), unit:'人', icon:'➕', bg:'#edf9f3', fg:'#22a56f' },
          { label:'风险等级分布', value:(Object.keys(userOverview.riskLevelDistribution as Record<string,number>||{})).length, unit:'类', icon:'📊', bg:'#fff8ed', fg:'#f0a040' },
          { label:'角色类型', value:(Object.keys(userOverview.roleDistribution as Record<string,number>||{})).length, unit:'类', icon:'🧓', bg:'#fff0f0', fg:'#e54545' }
        ]" :key="s.label">
          <div class="stat-icon" :style="{ background: s.bg, color: s.fg }">{{ s.icon }}</div>
          <div class="stat-body">
            <div class="stat-label">{{ s.label }}</div>
            <div class="stat-value">{{ s.value }}<span class="stat-unit" v-if="s.unit">{{ s.unit }}</span></div>
          </div>
        </div>
      </div>

      <!-- Row 1: 用户增长趋势 + 年龄分布 -->
      <div class="chart-row cols-2-1">
        <div class="chart-card">
          <div class="chart-header"><h3 class="chart-title">用户增长趋势</h3><span class="chart-sub">近12个月</span></div>
          <div ref="userGrowthRef" class="chart-box chart-h340"></div>
        </div>
        <div class="chart-card">
          <div class="chart-header"><h3 class="chart-title">年龄分布</h3></div>
          <div ref="userAgeRef" class="chart-box chart-h340"></div>
        </div>
      </div>

      <!-- Row 2: 活跃时段 + 地区分布 -->
      <div class="chart-row cols-1-1">
        <div class="chart-card">
          <div class="chart-header"><h3 class="chart-title">活跃时段分布</h3><span class="chart-sub">24小时</span></div>
          <div ref="userActivityRef" class="chart-box chart-h300"></div>
        </div>
        <div class="chart-card">
          <div class="chart-header"><h3 class="chart-title">地区分布 TOP10</h3></div>
          <div ref="userRegionRef" class="chart-box chart-h300"></div>
        </div>
      </div>

      <!-- Row 3: 角色分布 + 设备分布 -->
      <div class="chart-row cols-1-1">
        <div class="chart-card">
          <div class="chart-header"><h3 class="chart-title">用户角色分布</h3></div>
          <div ref="userRoleRef" class="chart-box chart-h300"></div>
        </div>
        <div class="chart-card">
          <div class="chart-header"><h3 class="chart-title">设备品牌分布 TOP5</h3></div>
          <div ref="userDeviceRef" class="chart-box chart-h300"></div>
        </div>
      </div>
    </template>

    <!-- ====================================================================
         二、风险分析
         ==================================================================== -->
    <template v-if="activeTab === 'risk'">
      <!-- 统计卡 -->
      <div class="stat-row">
        <div class="stat-card" v-for="s in [
          { label:'检测总量', value:formatNum(riskOverview.total as number||0), icon:'🔍', bg:'#eef4ff', fg:'#2868d8' },
          { label:'高风险检出', value:formatNum(riskOverview.highRisk as number||0), unit:'条', icon:'🔴', bg:'#fff0f0', fg:'#e54545' },
          { label:'待审核', value:formatNum(riskOverview.pending as number||0), unit:'条', icon:'📊', bg:'#fff8ed', fg:'#f0a040' },
          { label:'诈骗类型', value:(riskOverview.fraudTypeTop10 as any[]||[]).length, unit:'类', icon:'🤖', bg:'#edf9f3', fg:'#22a56f' }
        ]" :key="s.label">
          <div class="stat-icon" :style="{ background: s.bg, color: s.fg }">{{ s.icon }}</div>
          <div class="stat-body">
            <div class="stat-label">{{ s.label }}</div>
            <div class="stat-value">{{ s.value }}<span class="stat-unit" v-if="s.unit">{{ s.unit }}</span></div>
          </div>
        </div>
      </div>

      <!-- Row 1: 风险趋势 + 风险等级 -->
      <div class="chart-row cols-2-1">
        <div class="chart-card">
          <div class="chart-header"><h3 class="chart-title">风险趋势</h3><span class="chart-sub">近30天</span></div>
          <div ref="riskTrendRef" class="chart-box chart-h340"></div>
        </div>
        <div class="chart-card">
          <div class="chart-header"><h3 class="chart-title">风险等级分布</h3></div>
          <div ref="riskLevelRef" class="chart-box chart-h340"></div>
        </div>
      </div>

      <!-- Row 2: 诈骗类型排行 + 检测类型分布 -->
      <div class="chart-row cols-1-1">
        <div class="chart-card">
          <div class="chart-header"><h3 class="chart-title">诈骗类型排行 TOP10</h3></div>
          <div ref="fraudRankRef" class="chart-box chart-h340"></div>
        </div>
        <div class="chart-card">
          <div class="chart-header"><h3 class="chart-title">检测类型分布</h3></div>
          <div ref="detectionTypeRef" class="chart-box chart-h340"></div>
        </div>
      </div>

      <!-- Row 3: 风险时段 + 评分分布 -->
      <div class="chart-row cols-1-1">
        <div class="chart-card">
          <div class="chart-header"><h3 class="chart-title">风险时段分布</h3></div>
          <div ref="hourlyRiskRef" class="chart-box chart-h300"></div>
        </div>
        <div class="chart-card">
          <div class="chart-header"><h3 class="chart-title">风险评分分布</h3></div>
          <div ref="riskScoreRef" class="chart-box chart-h300"></div>
        </div>
      </div>
    </template>

    <!-- ====================================================================
         三、AI分析
         ==================================================================== -->
    <template v-if="activeTab === 'ai'">
      <!-- 统计卡 -->
      <div class="stat-row">
        <div class="stat-card" v-for="s in [
          { label:'总调用量', value:formatNum(aiOverview.totalCalls as number||0), icon:'⚡', bg:'#eef4ff',fg:'#2868d8' },
          { label:'成功率', value:(aiOverview.successRate as number||0).toFixed(1), unit:'%', icon:'🎯', bg:'#edf9f3',fg:'#22a56f' },
          { label:'平均延迟', value:(aiOverview.avgLatency as number||0).toFixed(0), unit:'ms', icon:'⏱️', bg:'#fff8ed',fg:'#f0a040' },
          { label:'活跃模型', value:(aiOverview.modelComparison as any[]||[]).length, unit:'个', icon:'🧠', bg:'#eef4ff',fg:'#5b8cce' }
        ]" :key="s.label">
          <div class="stat-icon" :style="{ background: s.bg, color: s.fg }">{{ s.icon }}</div>
          <div class="stat-body">
            <div class="stat-label">{{ s.label }}</div>
            <div class="stat-value">{{ s.value }}<span class="stat-unit" v-if="s.unit">{{ s.unit }}</span></div>
          </div>
        </div>
      </div>

      <!-- Row 1: 模型调用趋势 + 模型准确率 -->
      <div class="chart-row cols-1-1">
        <div class="chart-card">
          <div class="chart-header"><h3 class="chart-title">模型调用趋势</h3><span class="chart-sub">近30天</span></div>
          <div ref="modelCallRef" class="chart-box chart-h340"></div>
        </div>
        <div class="chart-card">
          <div class="chart-header"><h3 class="chart-title">模型准确率对比</h3></div>
          <div ref="modelAccRef" class="chart-box chart-h340"></div>
        </div>
      </div>

      <!-- Row 2: AI vs 人工 + 模型延迟 -->
      <div class="chart-row cols-1-1">
        <div class="chart-card">
          <div class="chart-header"><h3 class="chart-title">AI 检测 vs 人工审核</h3><span class="chart-sub">近12个月</span></div>
          <div ref="aiVsHumanRef" class="chart-box chart-h320"></div>
        </div>
        <div class="chart-card">
          <div class="chart-header"><h3 class="chart-title">模型延迟对比</h3></div>
          <div ref="modelLatencyRef" class="chart-box chart-h320"></div>
        </div>
      </div>

      <!-- Row 3: 检测成功率 -->
      <div class="chart-row cols-1">
        <div class="chart-card">
          <div class="chart-header"><h3 class="chart-title">各类型检测成功率 & 误报率</h3></div>
          <div ref="detectSuccessRef" class="chart-box chart-h280"></div>
        </div>
      </div>
    </template>

    <!-- ====================================================================
         四、学习分析
         ==================================================================== -->
    <template v-if="activeTab === 'learning'">
      <!-- 统计卡 -->
      <div class="stat-row">
        <div class="stat-card" v-for="s in [
          { label:'累计学员', value:formatNum(learningOverview.totalStudents as number||0), icon:'👨‍🎓', bg:'#eef4ff', fg:'#2868d8' },
          { label:'完成课程', value:formatNum(learningOverview.totalCoursesCompleted as number||0), icon:'✅', bg:'#edf9f3', fg:'#22a56f' },
          { label:'答题次数', value:formatNum(learningOverview.totalQuizAttempts as number||0), icon:'📝', bg:'#fff8ed', fg:'#f0a040' },
          { label:'答题正确率', value:(learningOverview.quizAccuracy as number||0).toFixed(1), unit:'%', icon:'⭐', bg:'#eef4ff', fg:'#5b8cce' }
        ]" :key="s.label">
          <div class="stat-icon" :style="{ background: s.bg, color: s.fg }">{{ s.icon }}</div>
          <div class="stat-body">
            <div class="stat-label">{{ s.label }}</div>
            <div class="stat-value">{{ s.value }}<span class="stat-unit" v-if="s.unit">{{ s.unit }}</span></div>
          </div>
        </div>
      </div>

      <!-- Row 1: 学习进度 + 课程排行 -->
      <div class="chart-row cols-1-1">
        <div class="chart-card">
          <div class="chart-header"><h3 class="chart-title">学习进度趋势</h3><span class="chart-sub">近12个月</span></div>
          <div ref="learningProgressRef" class="chart-box chart-h340"></div>
        </div>
        <div class="chart-card">
          <div class="chart-header"><h3 class="chart-title">热门课程 TOP8</h3></div>
          <div ref="courseRankRef" class="chart-box chart-h340"></div>
        </div>
      </div>

      <!-- Row 2: 答题分数 + 知识点掌握度 -->
      <div class="chart-row cols-1-1">
        <div class="chart-card">
          <div class="chart-header"><h3 class="chart-title">答题分数分布</h3></div>
          <div ref="quizScoreRef" class="chart-box chart-h320"></div>
        </div>
        <div class="chart-card">
          <div class="chart-header"><h3 class="chart-title">知识点掌握度</h3></div>
          <div ref="knowledgeRadarRef" class="chart-box chart-h320"></div>
        </div>
      </div>

      <!-- Row 3: 每日活跃 + 学习时长 -->
      <div class="chart-row cols-1-1">
        <div class="chart-card">
          <div class="chart-header"><h3 class="chart-title">每日学习活跃</h3><span class="chart-sub">近30天</span></div>
          <div ref="dailyLearningRef" class="chart-box chart-h300"></div>
        </div>
        <div class="chart-card">
          <div class="chart-header"><h3 class="chart-title">学习时长分布</h3></div>
          <div ref="learningTimeRef" class="chart-box chart-h300"></div>
        </div>
      </div>
    </template>
  </div>
</template>

<style scoped>
.analysis-page {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

/* ====== Tab 导航 ====== */
.tab-bar {
  display: flex;
  gap: 4px;
  background: var(--bg-card);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-lg);
  padding: 6px;
}

.tab-btn {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 10px 12px;
  border: none;
  border-radius: var(--radius-md);
  background: transparent;
  color: var(--text-secondary);
  font-size: 14px;
  font-family: var(--font-family);
  cursor: pointer;
  transition: all 0.15s ease;
}

.tab-btn:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.tab-btn.active {
  background: var(--color-primary);
  color: #fff;
  font-weight: 600;
}

.tab-icon { font-size: 16px; }

/* ====== 统计卡片 ====== */
.stat-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

.stat-card {
  background: var(--bg-card);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-lg);
  padding: 18px 20px;
  display: flex;
  align-items: center;
  gap: 14px;
  transition: box-shadow 0.2s ease;
}

.stat-card:hover { box-shadow: var(--shadow-md); }

.stat-icon {
  width: 42px; height: 42px;
  border-radius: var(--radius-md);
  display: flex; align-items: center; justify-content: center;
  font-size: 20px; flex-shrink: 0;
}

.stat-body { flex: 1; min-width: 0; }

.stat-label {
  font-size: 13px; color: var(--text-secondary);
  display: flex; align-items: center; gap: 8px;
}

.stat-trend { font-size: 12px; font-weight: 600; white-space: nowrap; }
.trend-up { color: var(--color-danger); }
.trend-down { color: var(--color-success); }

.stat-value {
  font-size: 26px; font-weight: 700; color: var(--text-primary);
  letter-spacing: -0.5px; line-height: 1.2; margin-top: 2px;
}

.stat-unit {
  font-size: 14px; font-weight: 500; color: var(--text-secondary); margin-left: 2px;
}

/* ====== 图表行 ====== */
.chart-row {
  display: grid;
  gap: 16px;
}

.cols-2-1 { grid-template-columns: 2fr 1fr; }
.cols-1-1 { grid-template-columns: 1fr 1fr; }
.cols-1   { grid-template-columns: 1fr; }

.chart-card {
  background: var(--bg-card);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-lg);
  padding: 20px;
  display: flex;
  flex-direction: column;
}

.chart-header {
  display: flex; align-items: center; justify-content: space-between;
  margin-bottom: 4px; flex-shrink: 0;
}

.chart-title {
  font-size: 15px; font-weight: 600; color: var(--text-primary); margin: 0;
}

.chart-sub {
  font-size: 12px; color: var(--text-placeholder);
}

.chart-box { width: 100%; }
.chart-h280 { min-height: 280px; }
.chart-h300 { min-height: 300px; }
.chart-h320 { min-height: 320px; }
.chart-h340 { min-height: 340px; }

/* ====== 响应式 ====== */
@media (max-width: 1400px) {
  .stat-row { grid-template-columns: repeat(4, 1fr); }
}

@media (max-width: 1200px) {
  .stat-row { grid-template-columns: repeat(2, 1fr); }
  .cols-2-1 { grid-template-columns: 1fr; }
  .cols-1-1 { grid-template-columns: 1fr; }
  .chart-box { min-height: 260px; }
}

@media (max-width: 768px) {
  .stat-row { grid-template-columns: 1fr; }
  .tab-btn { font-size: 12px; padding: 8px 6px; }
  .chart-box { min-height: 240px; }
}
</style>
