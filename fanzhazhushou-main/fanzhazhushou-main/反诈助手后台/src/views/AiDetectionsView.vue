<script setup lang="ts">
/* ============================================================
   AiDetectionsView — AI 检测管理 (3 tab: 检测任务/检测结果/模型调用记录)
   ============================================================ */

import { ref, reactive, onMounted, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { Search, Refresh, View } from '@element-plus/icons-vue'
import { fetchAiTasks, fetchCallLogs } from '../api/ai'
import type { AiDetectionTask, ModelCallLog, DetectionType, RiskLevel, RuleType } from '../types'

const activeTab = ref('tasks')

/* ---- 检测任务 ---- */
const taskStats = ref({ today: 0, completed: 0, running: 0, highRisk: 0 })
const taskFilters = reactive({ type: 'all' as string, riskLevel: 'all' as string, status: 'all' as string, keyword: '' })
const taskPagination = reactive({ page: 1, pageSize: 10, total: 0 })
const taskList = ref<AiDetectionTask[]>([])
const taskLoading = ref(false)

function typeLabel(d: DetectionType): string { return { text: '文本', image: '图片', audio: '音频', video: '视频' }[d] }
function taskRiskLabel(l: RiskLevel | '-'): string { return { high: '高风险', medium: '中风险', low: '低风险', none: '安全', '-': '-' }[l] }
function taskRiskTag(l: RiskLevel | '-'): string { return { high: 'danger', medium: 'warning', low: 'success', none: 'info', '-': 'info' }[l] }
function taskStatusLabel(s: string): string { return { completed: '已完成', running: '运行中', failed: '失败' }[s] || s }
function taskStatusTag(s: string): string { return { completed: 'success', running: 'warning', failed: 'danger' }[s] || 'info' }

async function fetchTasks() {
  taskLoading.value = true
  try {
    const params: Record<string, unknown> = { page: taskPagination.page, pageSize: taskPagination.pageSize }
    if (taskFilters.type !== 'all') params.type = taskFilters.type
    if (taskFilters.riskLevel !== 'all') params.riskLevel = taskFilters.riskLevel
    if (taskFilters.status !== 'all') params.status = taskFilters.status
    if (taskFilters.keyword) params.keyword = taskFilters.keyword
    const res = await fetchAiTasks(params)
    if (res.data) {
      taskList.value = res.data.list as AiDetectionTask[]
      taskPagination.total = res.data.total
      const all = res.data.list as Record<string, unknown>[]
      taskStats.value = {
        today: res.data.total,
        completed: all.filter((r) => r.status === 'completed').length,
        running: all.filter((r) => r.status === 'running').length,
        highRisk: all.filter((r) => r.riskLevel === 'high').length
      }
    }
  } catch {
    ElMessage.error('获取任务列表失败')
  } finally {
    taskLoading.value = false
  }
}

function handleTaskSearch() { taskPagination.page = 1; fetchTasks() }
function handleTaskReset() { taskFilters.type = 'all'; taskFilters.riskLevel = 'all'; taskFilters.status = 'all'; taskFilters.keyword = ''; taskPagination.page = 1; fetchTasks() }

/* ---- 调用记录 ---- */
const logStats = ref({ total: 0, success: 0, failed: 0, avgLatency: 0 })
const logFilters = reactive({ modelName: 'all' as string, type: 'all' as string, success: 'all' as string, keyword: '' })
const logPagination = reactive({ page: 1, pageSize: 10, total: 0 })
const logList = ref<ModelCallLog[]>([])
const logLoading = ref(false)
const logDetailVisible = ref(false)
const logDetailItem = ref<ModelCallLog | null>(null)

function logTypeLabel(t: RuleType): string { return { text: '文本', image: '图片', audio: '音频', video: '视频' }[t] }

async function fetchLogs() {
  logLoading.value = true
  try {
    const params: Record<string, unknown> = { page: logPagination.page, pageSize: logPagination.pageSize }
    if (logFilters.modelName !== 'all') params.modelName = logFilters.modelName
    if (logFilters.type !== 'all') params.type = logFilters.type
    if (logFilters.success !== 'all') params.success = logFilters.success
    if (logFilters.keyword) params.keyword = logFilters.keyword
    const res = await fetchCallLogs(params)
    if (res.data) {
      logList.value = res.data.list as ModelCallLog[]
      logPagination.total = res.data.total
      const all = res.data.list as Record<string, unknown>[]
      const successCount = all.filter((r) => r.success).length
      const totalLatency = all.reduce((s, r) => s + (r.latency as number || 0), 0)
      logStats.value = {
        total: res.data.total,
        success: successCount,
        failed: res.data.total - successCount,
        avgLatency: all.length > 0 ? Math.round(totalLatency / all.length) : 0
      }
    }
  } catch {
    ElMessage.error('获取调用日志失败')
  } finally {
    logLoading.value = false
  }
}

function handleLogSearch() { logPagination.page = 1; fetchLogs() }
function handleLogReset() { logFilters.modelName = 'all'; logFilters.type = 'all'; logFilters.success = 'all'; logFilters.keyword = ''; logPagination.page = 1; fetchLogs() }

watch(activeTab, () => { activeTab.value === 'tasks' ? fetchTasks() : fetchLogs() })
onMounted(() => fetchTasks())
</script>

<template>
  <div class="page">
    <div class="tab-bar">
      <button class="tab-btn" :class="{ active: activeTab === 'tasks' }" @click="activeTab = 'tasks'"><span class="tab-icon">📋</span> 检测任务</button>
      <button class="tab-btn" :class="{ active: activeTab === 'results' }" @click="activeTab = 'results'"><span class="tab-icon">📊</span> 检测结果</button>
      <button class="tab-btn" :class="{ active: activeTab === 'logs' }" @click="activeTab = 'logs'"><span class="tab-icon">📜</span> 模型调用记录</button>
    </div>

    <!-- ====== 检测任务 ====== -->
    <template v-if="activeTab === 'tasks' || activeTab === 'results'">
      <div class="stat-row">
        <div class="stat-item" v-for="s in [
          { label:'今日任务', icon:'📋', bg:'#eef4ff', fg:'#2868d8', val:taskStats.today },
          { label:'已完成', icon:'✅', bg:'#edf9f3', fg:'#22a56f', val:taskStats.completed },
          { label:'运行中', icon:'🔄', bg:'#fff8ed', fg:'#f0a040', val:taskStats.running },
          { label:'高风险', icon:'⚠️', bg:'#fff0f0', fg:'#e54545', val:taskStats.highRisk }
        ]" :key="s.label">
          <div class="stat-icon" :style="{ background:s.bg, color:s.fg }">{{ s.icon }}</div>
          <div class="stat-body"><div class="stat-label">{{ s.label }}</div><div class="stat-value">{{ s.val }}</div></div>
        </div>
      </div>

      <div class="filter-bar">
        <el-select v-model="taskFilters.type" placeholder="检测类型" clearable class="filter-item" @change="handleTaskSearch">
          <el-option label="全部" value="all" /><el-option label="文本" value="text" /><el-option label="图片" value="image" /><el-option label="音频" value="audio" /><el-option label="视频" value="video" />
        </el-select>
        <el-select v-model="taskFilters.riskLevel" placeholder="风险等级" clearable class="filter-item" @change="handleTaskSearch">
          <el-option label="全部" value="all" /><el-option label="高风险" value="high" /><el-option label="中风险" value="medium" /><el-option label="低风险" value="low" />
        </el-select>
        <el-select v-model="taskFilters.status" placeholder="状态" clearable class="filter-item" @change="handleTaskSearch">
          <el-option label="全部" value="all" /><el-option label="已完成" value="completed" /><el-option label="运行中" value="running" /><el-option label="失败" value="failed" />
        </el-select>
        <el-input v-model="taskFilters.keyword" placeholder="搜索输入内容/结论" clearable class="filter-search" :prefix-icon="Search" @clear="handleTaskSearch" @keyup.enter="handleTaskSearch" />
        <el-button type="primary" :icon="Search" @click="handleTaskSearch">搜索</el-button>
        <el-button :icon="Refresh" @click="handleTaskReset">重置</el-button>
      </div>

      <div class="table-card" v-loading="taskLoading">
        <el-table :data="taskList" stripe>
          <el-table-column label="任务 ID" width="110"><template #default="{ row }"><span class="mono">{{ row.id }}</span></template></el-table-column>
          <el-table-column label="类型" width="60"><template #default="{ row }"><span>{{ typeLabel(row.type) }}</span></template></el-table-column>
          <el-table-column label="模型" width="130"><template #default="{ row }"><span>{{ row.modelName }}</span></template></el-table-column>
          <el-table-column label="输入内容" min-width="180" show-overflow-tooltip><template #default="{ row }"><span>{{ row.inputPreview }}</span></template></el-table-column>
          <el-table-column label="风险等级" width="80"><template #default="{ row }"><el-tag size="small" :type="taskRiskTag(row.riskLevel)">{{ taskRiskLabel(row.riskLevel) }}</el-tag></template></el-table-column>
          <el-table-column label="风险评分" width="80"><template #default="{ row }"><span :class="row.riskScore>=80?'text-danger':row.riskScore>=50?'text-warning':row.riskScore<0?'':'text-success'">{{ row.riskScore >= 0 ? row.riskScore : '-' }}</span></template></el-table-column>
          <el-table-column label="诈骗类型" width="100"><template #default="{ row }"><span class="sub-text">{{ row.fraudType }}</span></template></el-table-column>
          <el-table-column label="状态" width="80"><template #default="{ row }"><el-tag size="small" :type="taskStatusTag(row.status)">{{ taskStatusLabel(row.status) }}</el-tag></template></el-table-column>
          <el-table-column label="完成时间" width="110"><template #default="{ row }"><span class="sub-text">{{ row.completedAt === '-' ? '-' : row.completedAt.slice(5) }}</span></template></el-table-column>
        </el-table>
        <div class="pagination-wrap">
          <el-pagination v-model:current-page="taskPagination.page" v-model:page-size="taskPagination.pageSize" :page-sizes="[10,15,20]" :total="taskPagination.total" layout="total, sizes, prev, pager, next" background @current-change="()=>fetchTasks()" @size-change="()=>fetchTasks()" />
        </div>
      </div>

      <!-- 检测结论藏在表格里但可以通过 title 属性查看 -->
    </template>

    <!-- ====== 模型调用记录 ====== -->
    <template v-if="activeTab === 'logs'">
      <div class="stat-row">
        <div class="stat-item" v-for="s in [
          { label:'总调用次数', icon:'📜', bg:'#eef4ff', fg:'#2868d8', val:logStats.total },
          { label:'成功', icon:'✅', bg:'#edf9f3', fg:'#22a56f', val:logStats.success },
          { label:'失败', icon:'❌', bg:'#fff0f0', fg:'#e54545', val:logStats.failed },
          { label:'平均延迟', icon:'⏱️', bg:'#fff8ed', fg:'#f0a040', val:logStats.avgLatency+'ms' }
        ]" :key="s.label">
          <div class="stat-icon" :style="{ background:s.bg, color:s.fg }">{{ s.icon }}</div>
          <div class="stat-body"><div class="stat-label">{{ s.label }}</div><div class="stat-value">{{ s.val }}</div></div>
        </div>
      </div>

      <div class="filter-bar">
        <el-select v-model="logFilters.modelName" placeholder="模型" clearable class="filter-item-wide" @change="handleLogSearch">
          <el-option label="全部模型" value="all" />
          <el-option v-for="m in MODEL_NAMES" :key="m" :label="m" :value="m" />
        </el-select>
        <el-select v-model="logFilters.type" placeholder="类型" clearable class="filter-item" @change="handleLogSearch">
          <el-option label="全部" value="all" /><el-option label="文本" value="text" /><el-option label="图片" value="image" /><el-option label="音频" value="audio" /><el-option label="视频" value="video" />
        </el-select>
        <el-select v-model="logFilters.success" placeholder="结果" clearable class="filter-item" @change="handleLogSearch">
          <el-option label="全部" value="all" /><el-option label="成功" value="true" /><el-option label="失败" value="false" />
        </el-select>
        <el-input v-model="logFilters.keyword" placeholder="搜索模型/来源" clearable class="filter-search" :prefix-icon="Search" @clear="handleLogSearch" @keyup.enter="handleLogSearch" />
        <el-button type="primary" :icon="Search" @click="handleLogSearch">搜索</el-button>
        <el-button :icon="Refresh" @click="handleLogReset">重置</el-button>
      </div>

      <div class="table-card" v-loading="logLoading">
        <el-table :data="logList" stripe>
          <el-table-column label="时间" width="125"><template #default="{ row }"><span class="mono">{{ row.createdAt }}</span></template></el-table-column>
          <el-table-column label="模型" width="150"><template #default="{ row }"><span>{{ row.modelName }}</span></template></el-table-column>
          <el-table-column label="类型" width="60"><template #default="{ row }"><span>{{ logTypeLabel(row.type) }}</span></template></el-table-column>
          <el-table-column label="来源" width="90"><template #default="{ row }"><span>{{ row.caller }}</span></template></el-table-column>
          <el-table-column label="输入Token" width="90"><template #default="{ row }"><span>{{ row.inputTokens }}</span></template></el-table-column>
          <el-table-column label="输出Token" width="90"><template #default="{ row }"><span>{{ row.outputTokens }}</span></template></el-table-column>
          <el-table-column label="延迟" width="80"><template #default="{ row }"><span :class="row.latency>800?'text-danger':row.latency>400?'text-warning':'text-success'">{{ row.latency }}ms</span></template></el-table-column>
          <el-table-column label="结果" width="70"><template #default="{ row }"><el-tag size="small" :type="row.success?'success':'danger'">{{ row.success ? '成功' : '失败' }}</el-tag></template></el-table-column>
          <el-table-column label="错误信息" min-width="180" show-overflow-tooltip><template #default="{ row }"><span class="sub-text">{{ row.errorMsg || '-' }}</span></template></el-table-column>
        </el-table>
        <div class="pagination-wrap">
          <el-pagination v-model:current-page="logPagination.page" v-model:page-size="logPagination.pageSize" :page-sizes="[10,15,20]" :total="logPagination.total" layout="total, sizes, prev, pager, next" background @current-change="()=>fetchLogs()" @size-change="()=>fetchLogs()" />
        </div>
      </div>
    </template>
  </div>
</template>

<style scoped>
.page { display: flex; flex-direction: column; gap: 16px; }
.tab-bar { display: flex; gap: 4px; background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); padding: 6px; }
.tab-btn { flex: 1; display: flex; align-items: center; justify-content: center; gap: 4px; padding: 10px 8px; border: none; border-radius: var(--radius-md); background: transparent; color: var(--text-secondary); font-size: 13px; cursor: pointer; transition: all 0.15s; }
.tab-btn:hover { background: var(--bg-hover); color: var(--text-primary); }
.tab-btn.active { background: var(--color-primary); color: #fff; font-weight: 600; }
.tab-icon { font-size: 15px; }
.stat-row { display: flex; gap: 16px; }
.stat-item { flex: 1; background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); padding: 16px 20px; display: flex; align-items: center; gap: 14px; transition: box-shadow 0.2s ease; }
.stat-item:hover { box-shadow: var(--shadow-md); }
.stat-icon { width: 42px; height: 42px; border-radius: var(--radius-md); display: flex; align-items: center; justify-content: center; font-size: 20px; flex-shrink: 0; }
.stat-label { font-size: 13px; color: var(--text-secondary); margin-bottom: 2px; }
.stat-value { font-size: 26px; font-weight: 700; color: var(--text-primary); letter-spacing: -0.5px; line-height: 1.2; }
.filter-bar { background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); padding: 16px 20px; display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
.filter-item { width: 100px; }
.filter-item-wide { width: 160px; }
.filter-search { width: 200px; }
.table-card { background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); overflow: hidden; }
.sub-text { font-size: 13px; color: var(--text-secondary); }
.mono { font-family: 'SF Mono','Menlo',monospace; font-size: 12px; }
.pagination-wrap { display: flex; justify-content: flex-end; padding: 14px 20px; border-top: 1px solid var(--border-light); }
.text-success { color: var(--color-success); font-weight: 600; }
.text-warning { color: var(--color-warning); font-weight: 600; }
.text-danger { color: var(--color-danger); font-weight: 600; }
</style>
