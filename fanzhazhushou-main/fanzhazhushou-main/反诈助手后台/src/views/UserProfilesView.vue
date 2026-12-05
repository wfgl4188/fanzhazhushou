<script setup lang="ts">
/* ============================================================
   UserProfilesView — 用户画像
   数据来源: GET /admin/stats/users/* + /admin/stats/risks/overview
   ============================================================ */

import { ref, onMounted, onBeforeUnmount, nextTick } from 'vue'
import * as echarts from 'echarts'
import {
  fetchUserOverview, fetchUserSecurityScores, fetchUserAgeGroups, fetchUserMonthlyActive
} from '../api/analysis'
import { fetchRiskOverview } from '../api/analysis'

const loading = ref(true)

/* ---- 图表 refs ---- */
const scoreChartRef = ref<HTMLDivElement>()
const riskChartRef = ref<HTMLDivElement>()
const ageChartRef = ref<HTMLDivElement>()
const detectionChartRef = ref<HTMLDivElement>()

let scoreChart: echarts.ECharts | null = null
let riskChart: echarts.ECharts | null = null
let ageChart: echarts.ECharts | null = null
let detectionChart: echarts.ECharts | null = null

/* ---- 统计卡片 ---- */
const stats = ref([
  { label: '总用户', value: '—', icon: '👥' },
  { label: '有安全评分', value: '—', icon: '🛡️' },
  { label: '高风险用户', value: '—', icon: '⚠️' },
  { label: '角色类型', value: '—', icon: '🔍' }
])

/* ---- 响应式数据 ---- */
const userOverview = ref<Record<string, unknown>>({})
const riskOverview = ref<Record<string, unknown>>({})
const securityScores = ref<{ range: string; count: number }[]>([])
const monthlyActive = ref<{ month: string; newUsers: number; activeUsers: number; detectionUsers: number }[]>([])

/* ---- 角色分布 ---- */
const roleSegments = ref<{ name: string; count: number; color: string }[]>([])

const ROLE_COLORS: Record<string, string> = {
  normal: '#2868d8', elder: '#f0a040', guardian: '#22a56f', admin: '#7c5cf0'
}
const ROLE_LABELS: Record<string, string> = {
  normal: '普通用户', elder: '老年用户', guardian: '监护人', admin: '管理员'
}

async function loadData() {
  try {
    const [uo, ss, ma, ro] = await Promise.all([
      fetchUserOverview(),
      fetchUserSecurityScores(),
      fetchUserMonthlyActive(),
      fetchRiskOverview(),
    ])
    userOverview.value = (uo.data || {}) as Record<string, unknown>
    securityScores.value = (ss.data as Record<string, unknown>)?.list as { range: string; count: number }[] || []
    monthlyActive.value = (ma.data as Record<string, unknown>)?.list as { month: string; newUsers: number; activeUsers: number; detectionUsers: number }[] || []
    riskOverview.value = (ro.data || {}) as Record<string, unknown>

    // 统计卡
    const total = userOverview.value.totalUsers as number || 0
    stats.value[0].value = total.toLocaleString()
    const scoreTotal = securityScores.value.reduce((s, d) => s + d.count, 0)
    stats.value[1].value = scoreTotal.toLocaleString()
    const highRisk = riskOverview.value.highRisk as number || 0
    stats.value[2].value = highRisk.toLocaleString()
    const roles = userOverview.value.roleDistribution as Record<string, number> | undefined
    stats.value[3].value = roles ? Object.keys(roles).length.toString() : '—'

    // 角色分布
    if (roles) {
      const items: { name: string; count: number; color: string }[] = []
      for (const [k, v] of Object.entries(roles)) {
        items.push({ name: ROLE_LABELS[k] || k, count: v, color: ROLE_COLORS[k] || '#a0aec0' })
      }
      roleSegments.value = items
    }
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
  scoreChart?.dispose(); riskChart?.dispose(); ageChart?.dispose(); detectionChart?.dispose()
})

function initCharts() {
  /* 1. 安全评分分布 — 柱状图 */
  if (scoreChartRef.value) {
    scoreChart = echarts.init(scoreChartRef.value)
    const data = securityScores.value
    if (data.length > 0) {
      scoreChart.setOption({
        tooltip: { trigger: 'axis', backgroundColor: '#fff', borderColor: '#e8ecf2', textStyle: { color: '#172033', fontSize: 13 } },
        grid: { left: 8, right: 16, top: 12, bottom: 24 },
        xAxis: { type: 'category', data: data.map(d => d.range), axisLabel: { color: '#a0aec0' } },
        yAxis: { type: 'value', splitLine: { lineStyle: { color: '#f4f7fc' } }, axisLabel: { color: '#a0aec0' } },
        series: [{
          type: 'bar', barWidth: 24,
          data: data.map((d, i) => ({
            value: d.count,
            itemStyle: { color: ['#e54545', '#f0a040', '#2868d8', '#5b8cce', '#22a56f'][i] || '#a0aec0', borderRadius: [4, 4, 0, 0] }
          }))
        }]
      })
    } else { scoreChart = renderEmpty(scoreChartRef.value, scoreChart) }
  }

  /* 2. 风险倾向分布 — 饼图 (来自风险概览的 levelDistribution) */
  if (riskChartRef.value) {
    riskChart = echarts.init(riskChartRef.value)
    const dist = riskOverview.value.levelDistribution as Record<string, number> | undefined
    if (dist && Object.keys(dist).length > 0) {
      const colors: Record<string, string> = { high: '#e54545', medium: '#f0a040', low: '#5b8cce', none: '#22a56f' }
      const names: Record<string, string> = { high: '高风险', medium: '中风险', low: '低风险', none: '安全' }
      riskChart.setOption({
        tooltip: { trigger: 'item', backgroundColor: '#fff', borderColor: '#e8ecf2', textStyle: { color: '#172033' } },
        legend: { bottom: 0, textStyle: { color: '#647089', fontSize: 12 } },
        series: [{
          type: 'pie', radius: ['55%', '78%'], center: ['50%', '45%'],
          itemStyle: { borderRadius: 4, borderColor: '#fff', borderWidth: 3 },
          label: { show: false }, emphasis: { scale: false },
          data: Object.entries(dist).map(([k, v]) => ({
            value: v, name: names[k] || k,
            itemStyle: { color: colors[k] || '#a0aec0' }
          }))
        }]
      })
    } else { riskChart = renderEmpty(riskChartRef.value, riskChart) }
  }

  /* 3. 年龄段-身份交叉 — 柱状图 (从年龄组做基底，无交叉数据时仅显示年龄分布) */
  if (ageChartRef.value) {
    ageChart = echarts.init(ageChartRef.value)
    // 无真正的交叉数据，显示年龄分布替代
    const roles = userOverview.value.roleDistribution as Record<string, number> | undefined
    if (roles && Object.keys(roles).length > 0) {
      const names = Object.keys(roles).map(k => ROLE_LABELS[k] || k)
      const counts = Object.values(roles)
      const colors = Object.keys(roles).map(k => ROLE_COLORS[k] || '#a0aec0')
      ageChart.setOption({
        tooltip: { trigger: 'axis', backgroundColor: '#fff', borderColor: '#e8ecf2', textStyle: { color: '#172033' } },
        grid: { left: 8, right: 16, top: 12, bottom: 24 },
        xAxis: { type: 'category', data: names, axisLabel: { color: '#a0aec0' } },
        yAxis: { type: 'value', splitLine: { lineStyle: { color: '#f4f7fc' } }, axisLabel: { color: '#a0aec0' } },
        series: [{
          type: 'bar', barWidth: 32,
          data: counts.map((count, i) => ({
            value: count,
            itemStyle: { color: colors[i], borderRadius: [4, 4, 0, 0] }
          }))
        }]
      })
    } else { ageChart = renderEmpty(ageChartRef.value, ageChart) }
  }

  /* 4. 用户活跃与检测趋势 — 双折线 */
  if (detectionChartRef.value) {
    detectionChart = echarts.init(detectionChartRef.value)
    const data = monthlyActive.value
    if (data.length > 0) {
      detectionChart.setOption({
        tooltip: { trigger: 'axis', backgroundColor: '#fff', borderColor: '#e8ecf2', textStyle: { color: '#172033' } },
        legend: { bottom: 0, textStyle: { color: '#647089', fontSize: 12 } },
        grid: { left: 8, right: 16, top: 12, bottom: 36 },
        xAxis: { type: 'category', data: data.map(d => d.month), axisLabel: { color: '#a0aec0', fontSize: 11 } },
        yAxis: { type: 'value', splitLine: { lineStyle: { color: '#f4f7fc' } }, axisLabel: { color: '#a0aec0' } },
        series: [
          { name: '月活跃', type: 'line', data: data.map(d => d.activeUsers), smooth: true, lineStyle: { color: '#2868d8', width: 2.5 }, itemStyle: { color: '#2868d8' }, symbolSize: 4 },
          { name: '检测用户', type: 'line', data: data.map(d => d.detectionUsers), smooth: true, lineStyle: { color: '#22a56f', width: 2.5 }, itemStyle: { color: '#22a56f' }, symbolSize: 4 }
        ]
      })
    } else { detectionChart = renderEmpty(detectionChartRef.value, detectionChart) }
  }
}

function formatNum(n: number): string {
  if (n >= 10000) return (n / 10000).toFixed(1) + 'w'
  return n.toLocaleString()
}
</script>

<template>
  <div class="profiles-page" v-loading="loading">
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

    <!-- 图表区第一行 -->
    <div class="chart-row">
      <div class="chart-card">
        <h3 class="chart-title">安全评分分布</h3>
        <div ref="scoreChartRef" class="chart-box"></div>
      </div>
      <div class="chart-card">
        <h3 class="chart-title">风险等级分布</h3>
        <div ref="riskChartRef" class="chart-box"></div>
      </div>
    </div>

    <!-- 图表区第二行 -->
    <div class="chart-row">
      <div class="chart-card">
        <h3 class="chart-title">角色分布</h3>
        <div ref="ageChartRef" class="chart-box"></div>
      </div>
      <div class="chart-card">
        <h3 class="chart-title">月活跃 & 检测用户趋势</h3>
        <div ref="detectionChartRef" class="chart-box"></div>
      </div>
    </div>

    <!-- 角色分布表 -->
    <div class="table-card">
      <h3 class="chart-title" style="margin-bottom:16px;">用户角色分布</h3>
      <el-table :data="roleSegments" stripe empty-text="暂无数据">
        <el-table-column label="用户角色" width="150">
          <template #default="{ row }"><span class="role-dot" :style="{background:row.color}"></span>{{ row.name }}</template>
        </el-table-column>
        <el-table-column label="人数" width="120"><template #default="{ row }">{{ formatNum(row.count) }}</template></el-table-column>
        <el-table-column label="占比" width="120">
          <template #default="{ row }">{{ ((roleSegments.reduce((s,r)=>s+r.count,0)||1) > 0 ? (row.count / (roleSegments.reduce((s,r)=>s+r.count,0)||1) * 100) : 0).toFixed(1) }}%</template>
        </el-table-column>
        <el-table-column label="分布">
          <template #default="{ row }">
            <div class="table-bar"><div class="table-bar-fill" :style="{width:(row.count/(roleSegments.reduce((s,r)=>s+r.count,0)||1)*100)+'%',background:row.color}"></div></div>
          </template>
        </el-table-column>
      </el-table>
    </div>
  </div>
</template>

<style scoped>
.profiles-page { display: flex; flex-direction: column; gap: 16px; }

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
.role-dot { display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 8px; vertical-align: middle; }
.table-bar { height: 8px; border-radius: 4px; background: #e8ecf2; overflow: hidden; }
.table-bar-fill { height: 100%; border-radius: 4px; transition: width 0.5s ease; }
</style>
