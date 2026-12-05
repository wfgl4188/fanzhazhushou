<script setup lang="ts">
/* ============================================================
   StatsLearningView — 数据分析 · 学习分析
   数据来源: GET /admin/stats/learning/*
   ============================================================ */

import { ref, onMounted, onBeforeUnmount, nextTick } from 'vue'
import * as echarts from 'echarts'
import {
  fetchLearningOverview, fetchLearningTrends, fetchLearningQuizScores
} from '../api/analysis'

const loading = ref(true)

const courseChartRef = ref<HTMLDivElement>()
const quizChartRef = ref<HTMLDivElement>()
const scoreDistRef = ref<HTMLDivElement>()
const emptyRadarRef = ref<HTMLDivElement>()

let courseChart: echarts.ECharts | null = null
let quizChart: echarts.ECharts | null = null
let scoreDist: echarts.ECharts | null = null
let emptyRadar: echarts.ECharts | null = null

/* ---- 统计卡 ---- */
const stats = ref([
  { label: '学习用户', value: '—', icon: '📚' },
  { label: '课程数', value: '—', icon: '📖' },
  { label: '答题正确率', value: '—', icon: '🎯' },
  { label: '完成课程', value: '—', icon: '✅' }
])

/* ---- 响应式数据 ---- */
const overview = ref<Record<string, unknown>>({})
const trends = ref<{ date: string; courseCompletions: number; quizAttempts: number; avgScore: number }[]>([])
const quizScores = ref<{ range: string; count: number }[]>([])

async function loadData() {
  try {
    const [ov, tr, qs] = await Promise.all([
      fetchLearningOverview(),
      fetchLearningTrends('12m'),
      fetchLearningQuizScores(),
    ])
    overview.value = (ov.data || {}) as Record<string, unknown>
    trends.value = (tr.data as Record<string, unknown>)?.list as { date: string; courseCompletions: number; quizAttempts: number; avgScore: number }[] || []
    quizScores.value = (qs.data as Record<string, unknown>)?.list as { range: string; count: number }[] || []

    stats.value[0].value = ((overview.value.totalStudents as number) || 0).toLocaleString()
    stats.value[1].value = ((overview.value.totalCourses as number) || 0).toLocaleString()
    stats.value[2].value = ((overview.value.quizAccuracy as number) || 0).toFixed(1) + '%'
    stats.value[3].value = ((overview.value.totalCoursesCompleted as number) || 0).toLocaleString()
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
  courseChart?.dispose(); quizChart?.dispose(); scoreDist?.dispose(); emptyRadar?.dispose()
})

function initCharts() {
  /* 1. 学习用户 & 完成课程趋势 */
  if (courseChartRef.value) {
    courseChart = echarts.init(courseChartRef.value)
    const data = trends.value
    if (data.length > 0) {
      courseChart.setOption({
        tooltip: { trigger: 'axis', backgroundColor: '#fff', borderColor: '#e8ecf2', textStyle: { color: '#172033' } },
        legend: { bottom: 0, textStyle: { color: '#647089', fontSize: 12 } },
        grid: { left: 8, right: 16, top: 12, bottom: 36 },
        xAxis: { type: 'category', data: data.map(d => d.date), axisLabel: { color: '#a0aec0', fontSize: 11 } },
        yAxis: { type: 'value', splitLine: { lineStyle: { color: '#f4f7fc' } }, axisLabel: { color: '#a0aec0' } },
        series: [
          { name: '答题次数', type: 'line', data: data.map(d => d.quizAttempts), smooth: true, lineStyle: { color: '#2868d8', width: 2.5 }, symbolSize: 4, areaStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: 'rgba(40,104,216,0.12)' }, { offset: 1, color: 'rgba(40,104,216,0)' }]) } },
          { name: '完成课程', type: 'bar', data: data.map(d => d.courseCompletions), barWidth: 14, itemStyle: { color: '#22a56f', borderRadius: [4, 4, 0, 0] } }
        ]
      })
    } else { courseChart = renderEmpty(courseChartRef.value, courseChart) }
  }

  /* 2. 平均分 & 答题次数趋势 */
  if (quizChartRef.value) {
    quizChart = echarts.init(quizChartRef.value)
    const data = trends.value
    if (data.length > 0) {
      quizChart.setOption({
        tooltip: { trigger: 'axis', backgroundColor: '#fff', borderColor: '#e8ecf2', textStyle: { color: '#172033' } },
        legend: { bottom: 0, textStyle: { color: '#647089', fontSize: 12 } },
        grid: { left: 8, right: 16, top: 12, bottom: 36 },
        xAxis: { type: 'category', data: data.map(d => d.date), axisLabel: { color: '#a0aec0', fontSize: 11 } },
        yAxis: [
          { type: 'value', min: 0, max: 100, splitLine: { lineStyle: { color: '#f4f7fc' } }, axisLabel: { color: '#a0aec0', formatter: '{value}分' } },
          { type: 'value', splitLine: { show: false }, axisLabel: { color: '#a0aec0' } }
        ],
        series: [
          { name: '平均分', type: 'line', data: data.map(d => d.avgScore), smooth: true, lineStyle: { color: '#22a56f', width: 2.5 }, symbolSize: 6 },
          { name: '答题次数', type: 'bar', yAxisIndex: 1, data: data.map(d => d.quizAttempts), barWidth: 14, itemStyle: { color: '#2868d8', borderRadius: [4, 4, 0, 0] } }
        ]
      })
    } else { quizChart = renderEmpty(quizChartRef.value, quizChart) }
  }

  /* 3. 答题分数分布 — 柱状图 */
  if (scoreDistRef.value) {
    scoreDist = echarts.init(scoreDistRef.value)
    const data = quizScores.value
    if (data.length > 0) {
      scoreDist.setOption({
        tooltip: { trigger: 'axis', backgroundColor: '#fff', borderColor: '#e8ecf2', textStyle: { color: '#172033' } },
        grid: { left: 8, right: 16, top: 12, bottom: 24 },
        xAxis: { type: 'category', data: data.map(d => d.range), axisLabel: { color: '#a0aec0', fontSize: 10 } },
        yAxis: { type: 'value', splitLine: { lineStyle: { color: '#f4f7fc' } }, axisLabel: { color: '#a0aec0' } },
        series: [{
          type: 'bar', barWidth: 18,
          data: data.map(d => {
            const idx = parseInt(d.range) / 10
            const color = ['#e54545', '#e08340', '#f0a040', '#e0b840', '#60c0a0', '#5b8cce', '#2868d8', '#22a56f', '#3cb878', '#22a56f'][idx] || '#a0aec0'
            return { value: d.count, itemStyle: { color, borderRadius: [4, 4, 0, 0] } }
          })
        }]
      })
    } else { scoreDist = renderEmpty(scoreDistRef.value, scoreDist) }
  }

  /* 4. 知识掌握度雷达 — 无数据源 */
  emptyRadar = renderEmpty(emptyRadarRef.value, emptyRadar, '暂无知识掌握度数据')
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
      <div class="chart-card"><h3 class="chart-title">答题 & 完成课程趋势</h3><div ref="courseChartRef" class="chart-box"></div></div>
      <div class="chart-card"><h3 class="chart-title">平均分 & 答题次数</h3><div ref="quizChartRef" class="chart-box"></div></div>
    </div>
    <div class="chart-row">
      <div class="chart-card"><h3 class="chart-title">答题分数分布</h3><div ref="scoreDistRef" class="chart-box"></div></div>
      <div class="chart-card"><h3 class="chart-title">知识掌握度雷达图</h3><div ref="emptyRadarRef" class="chart-box"></div></div>
    </div>
    <!-- 课程排行 -->
    <div class="table-card">
      <h3 class="chart-title" style="margin-bottom:12px;">热门课程 Top 8</h3>
      <el-table :data="(overview.topCourses as {title:string;studentCount:number}[] | undefined) || []" stripe size="small" empty-text="暂无数据">
        <el-table-column label="排名" width="70" align="center">
          <template #default="{ $index }"><span class="rank-num">#{{ $index + 1 }}</span></template>
        </el-table-column>
        <el-table-column prop="title" label="课程名称" min-width="180" show-overflow-tooltip />
        <el-table-column prop="studentCount" label="学习人数" width="110" align="center">
          <template #default="{ row }"><span class="count-num">{{ (row.studentCount as number)?.toLocaleString() || '—' }}</span></template>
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
.stat-value { font-size: 24px; font-weight: 700; color: var(--text-primary); }
.chart-row { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.chart-card { background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); padding: 20px; }
.chart-title { font-size: 15px; font-weight: 600; color: var(--text-primary); margin: 0 0 8px; }
.chart-box { width: 100%; height: 300px; }
.table-card { background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); padding: 20px; }
.rank-num { font-weight: 700; color: var(--color-primary); }
.count-num { font-weight: 600; color: var(--text-primary); }
</style>
