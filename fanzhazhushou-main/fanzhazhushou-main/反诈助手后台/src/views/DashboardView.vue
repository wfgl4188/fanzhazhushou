<script setup lang="ts">
/* ============================================================
   DashboardView — 反诈运营驾驶舱 v2
   指标卡片 · 风险趋势 · 诈骗排行 · AI 状态 · 最新检测
   ============================================================ */

import { ref, onMounted, onBeforeUnmount, nextTick } from 'vue'
import * as echarts from 'echarts'
import { fetchDashboardStats, fetchDashboardTrends, fetchFraudRanking, fetchRecentDetections } from '../api/dashboard'
import { fetchModelStatus, fetchAiEvaluation } from '../api/ai'
import type { MetricItem, FraudRankItem, AiCapabilityStatus, DetectionRecord, RiskLevel, ServiceStatus } from '../types'

/* ---- 数据 ---- */
const metricCards = ref<MetricItem[]>([])
const riskTrend = ref<{ date: string; riskCount: number; highRiskCount: number }[]>([])
const fraudRanking = ref<FraudRankItem[]>([])
const aiCapabilities = ref<AiCapabilityStatus[]>([])
const recentDetections = ref<DetectionRecord[]>([])
const loading = ref(true)

/* ---- 图表 refs ---- */
const trendChartRef = ref<HTMLDivElement>()
const fraudRankRef = ref<HTMLDivElement>()

let trendChart: echarts.ECharts | null = null
let fraudRankChart: echarts.ECharts | null = null

/* ---- 初始化 ---- */
onMounted(async () => {
  try {
    const [statsRes, trendsRes, fraudRes, recentRes, modelStatusRes, aiEvalRes] = await Promise.all([
      fetchDashboardStats(),
      fetchDashboardTrends('30d'),
      fetchFraudRanking(10),
      fetchRecentDetections(10),
      fetchModelStatus().catch(() => ({ data: null })),
      fetchAiEvaluation().catch(() => ({ data: null })),
    ])

    const stats = statsRes.data!
    metricCards.value = [
      { key: 'totalUsers', label: '总用户数', value: stats.totalUsers, icon: '👥', iconBg: '#EEF2FF', iconColor: '#4A5FFF', trendLabel: '累计注册' },
      { key: 'totalDetections', label: '检测总数', value: stats.totalDetections, icon: '🔍', iconBg: '#FFF7EE', iconColor: '#FF8A3D', trendLabel: '累计检测' },
      { key: 'highRiskDetections', label: '高危检测', value: stats.highRiskDetections, icon: '⚠️', iconBg: '#FFEEEE', iconColor: '#E54545', trendLabel: '累计高危' },
      { key: 'pendingDetections', label: '待审核', value: stats.pendingDetections, icon: '📋', iconBg: '#EEF8FF', iconColor: '#2878D8', trendLabel: '当前待处理' },
    ]

    riskTrend.value = (trendsRes.data?.list || []).map((item: Record<string, unknown>) => ({
      date: item.date as string,
      riskCount: item.detections as number,
      highRiskCount: (item.highRisk as number) || 0,
    }))

    // 诈骗排行：根据实际数据计算百分比
    const rawRanking = (fraudRes.data?.list || []) as Record<string, unknown>[]
    const totalFraud = rawRanking.reduce((sum, item) => sum + (item.count as number || 0), 0)
    fraudRanking.value = rawRanking.map((item) => ({
      name: item.name as string,
      count: item.count as number,
      percentage: totalFraud > 0 ? Math.round((item.count as number) * 1000 / totalFraud) / 10 : 0,
    }))

    // AI 评估数据 — 总体指标
    const evalData = (aiEvalRes.data || {}) as Record<string, unknown>
    const overallSuccessRate = (evalData.successRate as number) || 0
    const overallAvgLatency = (evalData.avgLatency as number) || 0
    // 从 modelComparison 按类型聚合每日调用量
    const modelComp = (evalData.modelComparison || []) as Record<string, unknown>[]
    const dailyCallsByType: Record<string, number> = { text: 0, image: 0, audio: 0, video: 0 }
    for (const m of modelComp) {
      const mn = (m.modelName as string || '').toLowerCase()
      const count = (m.count as number) || 0
      if (mn.includes('text')) dailyCallsByType.text += count
      else if (mn.includes('image') || mn.includes('视觉')) dailyCallsByType.image += count
      else if (mn.includes('audio') || mn.includes('语音')) dailyCallsByType.audio += count
      else if (mn.includes('video')) dailyCallsByType.video += count
    }

    // AI 状态：modelStatus(运行状态) + evaluation(性能指标)
    const msData = modelStatusRes.data || {}
    const types = ['text', 'image', 'audio', 'video'] as const
    const labels: Record<string, string> = { text: '文本检测', image: '图片检测', audio: '音频检测', video: '视频检测' }
    aiCapabilities.value = types.map(t => {
      const typeData = (msData as Record<string, Record<string, number>>)[t] || { total: 0, online: 0, degraded: 0, offline: 0 }
      const s: ServiceStatus = typeData.online > 0 ? 'online' : typeData.degraded > 0 ? 'degraded' : 'offline'
      return {
        name: labels[t],
        type: t as AiCapabilityStatus['type'],
        status: s,
        successRate: overallSuccessRate,
        dailyCalls: dailyCallsByType[t] || 0,
        avgLatency: overallAvgLatency,
        lastCheckAt: '',
      }
    })

    recentDetections.value = (recentRes.data?.list || []) as DetectionRecord[]
  } finally {
    loading.value = false
    await nextTick()
    initTrendChart()
    initFraudRankChart()
  }
})

onBeforeUnmount(() => {
  trendChart?.dispose()
  fraudRankChart?.dispose()
})

/* ---- 1. 30天风险趋势图 ---- */
function initTrendChart() {
  if (!trendChartRef.value) return
  trendChart = echarts.init(trendChartRef.value)

  const dates = riskTrend.value.map((p) => p.date)
  const risks = riskTrend.value.map((p) => p.riskCount)
  const highRisks = riskTrend.value.map((p) => p.highRiskCount)

  trendChart.setOption({
    tooltip: {
      trigger: 'axis',
      backgroundColor: '#fff',
      borderColor: '#e8ecf2',
      textStyle: { color: '#172033', fontSize: 13 },
      boxShadow: '0 4px 16px rgba(23,32,51,0.08)'
    },
    legend: {
      bottom: 0,
      textStyle: { color: '#647089', fontSize: 12 },
      itemWidth: 10,
      itemHeight: 10,
      itemGap: 24
    },
    grid: { left: 8, right: 16, top: 12, bottom: 36 },
    xAxis: {
      type: 'category',
      data: dates,
      axisLine: { lineStyle: { color: '#e8ecf2' } },
      axisTick: { show: false },
      axisLabel: {
        color: '#a0aec0',
        fontSize: 11,
        interval: 4   // 每5个标一个，避免30个标签拥挤
      }
    },
    yAxis: {
      type: 'value',
      splitLine: { lineStyle: { color: '#f4f7fc' } },
      axisLabel: { color: '#a0aec0', fontSize: 11 }
    },
    series: [
      {
        name: '风险事件',
        type: 'bar',
        data: risks,
        barWidth: 8,
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(229,69,69,0.7)' },
            { offset: 1, color: 'rgba(229,69,69,0.25)' }
          ]),
          borderRadius: [4, 4, 0, 0]
        }
      },
      {
        name: '高危事件',
        type: 'line',
        data: highRisks,
        smooth: true,
        symbol: 'circle',
        symbolSize: 4,
        lineStyle: { color: '#22a56f', width: 2.5 },
        itemStyle: { color: '#22a56f' },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(34,165,111,0.1)' },
            { offset: 1, color: 'rgba(34,165,111,0.0)' }
          ])
        }
      }
    ]
  })
}

/* ---- 2. 诈骗类型横向柱状图 ---- */
function initFraudRankChart() {
  if (!fraudRankRef.value) return
  fraudRankChart = echarts.init(fraudRankRef.value)

  // y 轴类别（倒序，最多→最少从上到下）
  const names = [...fraudRanking.value].reverse().map((d) => d.name)
  const counts = [...fraudRanking.value].reverse().map((d) => d.count)

  const barColors = ['#e54545', '#f0a040', '#f0a040', '#2868d8', '#5b8cce']

  fraudRankChart.setOption({
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      backgroundColor: '#fff',
      borderColor: '#e8ecf2',
      textStyle: { color: '#172033', fontSize: 13 },
      formatter: (_p: unknown) => {
        const p = _p as { name: string; value: number }[]
        if (!p || p.length === 0) return ''
        const total = fraudRanking.value.reduce((s, d) => s + d.count, 0)
        const pct = ((p[0].value / total) * 100).toFixed(1)
        return `<b>${p[0].name}</b><br/>${p[0].value.toLocaleString()} 起 · 占比 ${pct}%`
      }
    },
    grid: { left: 8, right: 40, top: 4, bottom: 8 },
    xAxis: {
      type: 'value',
      axisLine: { show: false },
      axisTick: { show: false },
      splitLine: { lineStyle: { color: '#f4f7fc' } },
      axisLabel: { color: '#a0aec0', fontSize: 11, formatter: (v: number) => v >= 10000 ? (v / 10000).toFixed(1) + 'w' : v }
    },
    yAxis: {
      type: 'category',
      data: names,
      inverse: true,
      axisLine: { show: false },
      axisTick: { show: false },
      axisLabel: { color: '#36455a', fontSize: 13, fontWeight: 500 }
    },
    series: [{
      type: 'bar',
      data: counts.map((v, i) => ({
        value: v,
        itemStyle: {
          color: barColors[i],
          borderRadius: [0, 6, 6, 0]
        }
      })),
      barWidth: 18,
      label: {
        show: true,
        position: 'right',
        color: '#647089',
        fontSize: 12,
        fontWeight: 600,
        formatter: (p: { value: number }) => p.value >= 10000 ? (p.value / 10000).toFixed(1) + 'w' : p.value
      },
      emphasis: {
        scale: false
      }
    }]
  })
}

/* ---- 工具函数 ---- */
function riskTagClass(level: RiskLevel): string {
  return `risk-tag risk-${level}`
}

function riskLabel(level: RiskLevel): string {
  const map: Record<RiskLevel, string> = { high: '高风险', medium: '中风险', low: '低风险', none: '安全' }
  return map[level]
}

function typeLabel(type: string): string {
  const map: Record<string, string> = { image: '图片', audio: '音频', video: '视频', text: '文本' }
  return map[type] || type
}

function formatNum(n: number): string {
  if (n >= 10000) return (n / 10000).toFixed(1) + 'w'
  return n.toLocaleString()
}

function trendClass(val: number | undefined): string {
  if (val === undefined) return 'trend-flat'
  return val >= 0 ? 'trend-up' : 'trend-down'
}

function trendArrow(val: number | undefined): string {
  if (val === undefined) return ''
  return val >= 0 ? '↑' : '↓'
}

function statusClass(s: ServiceStatus): string {
  return `svc-${s}`
}

function statusLabel(s: ServiceStatus): string {
  return { online: '运行中', degraded: '性能下降', offline: '离线' }[s]
}

function latencyClass(ms: number): string {
  if (ms <= 200) return 'latency-good'
  if (ms <= 500) return 'latency-normal'
  return 'latency-slow'
}

function latencyLabel(ms: number): string {
  if (ms <= 200) return '快'
  if (ms <= 500) return '正常'
  return '慢'
}
</script>

<template>
  <div class="dashboard" v-loading="loading">
    <!-- ====== 一、核心指标卡片 3×2 ====== -->
    <div class="metric-grid">
      <div class="metric-card" v-for="card in metricCards" :key="card.key">
        <div class="metric-icon" :style="{ background: card.iconBg, color: card.iconColor }">
          {{ card.icon }}
        </div>
        <div class="metric-body">
          <div class="metric-header">
            <span class="metric-label">{{ card.label }}</span>
            <span v-if="card.trend !== undefined" :class="['metric-trend', trendClass(card.trend)]">
              {{ trendArrow(card.trend) }} {{ Math.abs(card.trend) }}%
            </span>
          </div>
          <div class="metric-value">
            {{ formatNum(card.value) }}
            <span class="metric-unit" v-if="card.unit">{{ card.unit }}</span>
          </div>
          <div class="metric-sub" v-if="card.trendLabel">{{ card.trendLabel }}</div>
        </div>
      </div>
    </div>

    <!-- ====== 二、风险趋势 + 三、诈骗排行 ====== -->
    <div class="middle-grid">
      <!-- 30 天风险趋势 -->
      <div class="chart-card chart-card--trend">
        <div class="chart-header">
          <h3 class="chart-title">风险趋势分析</h3>
          <span class="chart-subtitle">近30天</span>
        </div>
        <div ref="trendChartRef" class="chart-box"></div>
      </div>

      <!-- 诈骗类型排行 -->
      <div class="chart-card chart-card--rank">
        <div class="chart-header">
          <h3 class="chart-title">诈骗类型排行</h3>
        </div>
        <div ref="fraudRankRef" class="chart-box chart-box--rank"></div>
        <!-- 图例 -->
        <div class="rank-legend">
          <div class="rank-legend-item" v-for="(item, idx) in fraudRanking" :key="item.name">
            <span class="rank-dot" :style="{ background: ['#e54545','#f0a040','#2868d8','#5b8cce','#e54545','#22a56f','#7c5cf0','#f0a040','#2868d8','#a0aec0'][idx] || '#a0aec0' }"></span>
            <span class="rank-name">{{ item.name }}</span>
            <span class="rank-pct">{{ item.percentage }}%</span>
          </div>
        </div>
      </div>
    </div>

    <!-- ====== 四、AI 能力状态 ====== -->
    <div class="ai-status-section">
      <div class="section-title">AI 能力状态</div>
      <div class="ai-status-grid">
        <div class="ai-card" v-for="svc in aiCapabilities" :key="svc.type">
          <div class="ai-card-top">
            <span :class="['svc-dot', statusClass(svc.status)]"></span>
            <span class="ai-name">{{ svc.name }}</span>
            <span :class="['svc-badge', statusClass(svc.status)]">{{ statusLabel(svc.status) }}</span>
          </div>
          <div class="ai-card-stats">
            <div class="ai-stat">
              <span class="ai-stat-label">成功率</span>
              <span class="ai-stat-value">{{ svc.successRate }}%</span>
            </div>
            <div class="ai-stat">
              <span class="ai-stat-label">今日调用</span>
              <span class="ai-stat-value">{{ formatNum(svc.dailyCalls) }}</span>
            </div>
            <div class="ai-stat">
              <span class="ai-stat-label">延迟</span>
              <span :class="['ai-stat-value', latencyClass(svc.avgLatency)]">
                {{ svc.avgLatency }}ms
                <span class="latency-tag">{{ latencyLabel(svc.avgLatency) }}</span>
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- ====== 五、最新风险检测 ====== -->
    <div class="list-card">
      <div class="list-header">
        <h3 class="list-title">最新风险检测</h3>
        <span class="list-action">查看全部 →</span>
      </div>
      <div class="table-wrap">
        <table class="data-table">
          <thead>
            <tr>
              <th>检测编号</th>
              <th>用户</th>
              <th>类型</th>
              <th>诈骗类别</th>
              <th>风险等级</th>
              <th>风险评分</th>
              <th>状态</th>
              <th>检测时间</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="row in recentDetections" :key="row.id">
              <td class="cell-mono">{{ row.id }}</td>
              <td>{{ row.userName }}</td>
              <td><span class="type-badge">{{ typeLabel(row.type) }}</span></td>
              <td>{{ row.fraudType }}</td>
              <td><span :class="riskTagClass(row.riskLevel)">{{ riskLabel(row.riskLevel) }}</span></td>
              <td>
                <div class="score-bar">
                  <div class="score-fill" :style="{ width: row.riskScore + '%', background: row.riskLevel === 'high' ? '#e54545' : row.riskLevel === 'medium' ? '#f0a040' : '#22a56f' }"></div>
                </div>
                <span class="score-text">{{ row.riskScore }}</span>
              </td>
              <td>
                <span class="status-dot" :class="row.status"></span>
                {{ row.status === 'pending' ? '待审核' : row.status === 'reviewed' ? '已审核' : '已忽略' }}
              </td>
              <td class="cell-mono cell-time">{{ row.createdAt.slice(5, 16) }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<style scoped>
.dashboard {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

/* ====== 一、指标卡片 3×2 ====== */
.metric-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.metric-card {
  background: var(--bg-card);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-lg);
  padding: 18px 20px;
  display: flex;
  align-items: flex-start;
  gap: 14px;
  transition: box-shadow 0.2s ease;
}

.metric-card:hover {
  box-shadow: var(--shadow-md);
}

.metric-icon {
  width: 42px;
  height: 42px;
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  flex-shrink: 0;
}

.metric-body {
  flex: 1;
  min-width: 0;
}

.metric-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.metric-label {
  font-size: 13px;
  color: var(--text-secondary);
}

.metric-trend {
  font-size: 12px;
  font-weight: 600;
  white-space: nowrap;
}

.trend-up { color: var(--color-danger); }
.trend-down { color: var(--color-success); }
.trend-flat { color: var(--text-placeholder); }

.metric-value {
  font-size: 28px;
  font-weight: 700;
  color: var(--text-primary);
  letter-spacing: -0.5px;
  line-height: 1.2;
  margin-top: 2px;
}

.metric-unit {
  font-size: 14px;
  font-weight: 500;
  color: var(--text-secondary);
  margin-left: 2px;
}

.metric-sub {
  font-size: 12px;
  color: var(--text-placeholder);
  margin-top: 2px;
}

/* ====== 二/三、中间区域 趋势 + 排行 ====== */
.middle-grid {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: 16px;
}

.chart-card {
  background: var(--bg-card);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-lg);
  padding: 20px;
  display: flex;
  flex-direction: column;
}

.chart-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 4px;
  flex-shrink: 0;
}

.chart-title {
  font-size: 15px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.chart-subtitle {
  font-size: 12px;
  color: var(--text-placeholder);
}

.chart-box {
  flex: 1;
  min-height: 280px;
  width: 100%;
}

.chart-box--rank {
  min-height: 210px;
}

/* ---- 排行图例 ---- */
.rank-legend {
  display: flex;
  flex-wrap: wrap;
  gap: 6px 14px;
  padding-top: 12px;
  border-top: 1px solid var(--border-light);
}

.rank-legend-item {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 12px;
  color: var(--text-secondary);
}

.rank-dot {
  width: 8px;
  height: 8px;
  border-radius: 2px;
  flex-shrink: 0;
}

.rank-pct {
  color: var(--text-placeholder);
  font-weight: 500;
}

/* ====== 四、AI 能力状态 ====== */
.ai-status-section {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.section-title {
  font-size: 15px;
  font-weight: 600;
  color: var(--text-primary);
}

.ai-status-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 14px;
}

.ai-card {
  background: var(--bg-card);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-lg);
  padding: 16px 18px;
  display: flex;
  flex-direction: column;
  gap: 14px;
  transition: box-shadow 0.2s ease;
}

.ai-card:hover {
  box-shadow: var(--shadow-md);
}

.ai-card-top {
  display: flex;
  align-items: center;
  gap: 8px;
}

.svc-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  flex-shrink: 0;
}

.svc-online { background: #22a56f; }
.svc-degraded { background: #f0a040; }
.svc-offline { background: #e54545; }

.ai-name {
  flex: 1;
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
}

.svc-badge {
  font-size: 11px;
  padding: 2px 8px;
  border-radius: 999px;
  font-weight: 600;
}

.svc-online.svc-badge {
  background: #edf9f3;
  color: #22a56f;
}

.svc-degraded.svc-badge {
  background: #fff8ed;
  color: #f0a040;
}

.svc-offline.svc-badge {
  background: #fff0f0;
  color: #e54545;
}

.ai-card-stats {
  display: flex;
  justify-content: space-between;
  gap: 8px;
}

.ai-stat {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.ai-stat-label {
  font-size: 11px;
  color: var(--text-placeholder);
}

.ai-stat-value {
  font-size: 15px;
  font-weight: 700;
  color: var(--text-primary);
}

.latency-good { color: #22a56f; }
.latency-normal { color: #f0a040; }
.latency-slow { color: #e54545; }

.latency-tag {
  font-size: 10px;
  font-weight: 500;
  margin-left: 4px;
  padding: 1px 5px;
  border-radius: 999px;
  background: #f4f7fc;
  color: var(--text-secondary);
}

/* ====== 五、最新风险列表 ====== */
.list-card {
  background: var(--bg-card);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-lg);
  overflow: hidden;
}

.list-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 18px 20px 12px;
}

.list-title {
  font-size: 15px;
  font-weight: 600;
  color: var(--text-primary);
}

.list-action {
  font-size: 13px;
  color: var(--color-primary);
  cursor: pointer;
  font-weight: 500;
}

.list-action:hover {
  text-decoration: underline;
}

.table-wrap {
  overflow-x: auto;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
  min-width: 800px;
}

.data-table th {
  text-align: left;
  padding: 10px 20px;
  background: var(--bg-hover);
  color: var(--text-secondary);
  font-weight: 600;
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 0.4px;
  border-bottom: 1px solid var(--border-light);
  white-space: nowrap;
}

.data-table td {
  padding: 13px 20px;
  border-bottom: 1px solid var(--border-light);
  color: var(--text-regular);
  white-space: nowrap;
}

.data-table tr:last-child td {
  border-bottom: none;
}

.data-table tbody tr:hover td {
  background: var(--bg-hover);
}

.cell-mono {
  font-family: 'SF Mono', 'Consolas', monospace;
  font-size: 12px;
  color: var(--text-placeholder);
}

.cell-time {
  color: var(--text-placeholder);
}

/* ---- 类型标签 ---- */
.type-badge {
  display: inline-block;
  padding: 2px 10px;
  border-radius: 999px;
  background: var(--bg-hover);
  font-size: 12px;
  color: var(--text-secondary);
}

/* ---- 风险标签 ---- */
.risk-tag {
  display: inline-block;
  padding: 2px 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 600;
}

.risk-high { background: var(--risk-high-bg); color: var(--risk-high); }
.risk-medium { background: var(--risk-medium-bg); color: var(--risk-medium); }
.risk-low { background: var(--risk-low-bg); color: var(--risk-low); }
.risk-none { background: var(--bg-hover); color: var(--text-placeholder); }

/* ---- 评分条 ---- */
.score-bar {
  display: inline-block;
  width: 60px;
  height: 6px;
  border-radius: 3px;
  background: #e8ecf2;
  vertical-align: middle;
  margin-right: 6px;
}

.score-fill {
  height: 100%;
  border-radius: 3px;
  transition: width 0.3s ease;
}

.score-text {
  font-size: 12px;
  color: var(--text-secondary);
  font-weight: 600;
}

/* ---- 状态指示 ---- */
.status-dot {
  display: inline-block;
  width: 6px;
  height: 6px;
  border-radius: 50%;
  margin-right: 6px;
  vertical-align: middle;
}

.status-dot.pending { background: var(--color-warning); }
.status-dot.reviewed { background: var(--color-success); }
.status-dot.dismissed { background: var(--text-placeholder); }

/* ====== 响应式 ====== */
@media (max-width: 1400px) {
  .metric-grid { grid-template-columns: repeat(3, 1fr); }
  .ai-status-grid { grid-template-columns: repeat(5, 1fr); }
}

@media (max-width: 1200px) {
  .metric-grid { grid-template-columns: repeat(2, 1fr); }
  .middle-grid { grid-template-columns: 1fr; }
  .chart-box { min-height: 240px; }
  .ai-status-grid { grid-template-columns: repeat(3, 1fr); }
}

@media (max-width: 768px) {
  .metric-grid { grid-template-columns: 1fr; }
  .ai-status-grid { grid-template-columns: repeat(2, 1fr); }
}
</style>
