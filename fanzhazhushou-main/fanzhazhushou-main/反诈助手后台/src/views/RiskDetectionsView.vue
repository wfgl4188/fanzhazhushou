<script setup lang="ts">
/* ============================================================
   RiskDetectionsView — 风险中心 · 检测记录列表
   分类Tab + 统计卡片 + 筛选 + 表格 + 分页 + 批量审核
   ============================================================ */

import { ref, reactive, onMounted, computed, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Refresh } from '@element-plus/icons-vue'
import { fetchDetections, fetchDetectionStats } from '../api/risk'
import type { DetectionRecord, DetectionType, RiskLevel, DetectionStatus } from '../types'

const router = useRouter()

/* ---- Tab ---- */
const activeTab = ref('all')
const TABS = [
  { key: 'all', label: '全部检测', icon: '📋' },
  { key: 'text', label: '文本检测', icon: '📝' },
  { key: 'image', label: '图片检测', icon: '🖼️' },
  { key: 'audio', label: '音频检测', icon: '🎙️' },
  { key: 'video', label: '视频检测', icon: '🎬' }
]

/* ---- 统计 ---- */
const stats = ref({ today: 0, highRisk: 0, pending: 0, reviewed: 0 })

/* ---- 筛选 ---- */
const filters = reactive({
  fraudType: 'all' as string,
  riskLevel: 'all' as string,
  status: 'all' as string,
  keyword: ''
})

/* ---- 分页 ---- */
const pagination = reactive({
  page: 1,
  pageSize: 10,
  total: 0
})

/* ---- 数据 ---- */
const list = ref<DetectionRecord[]>([])
const loading = ref(false)
const selectedIds = ref<Set<string>>(new Set())

const FRAUD_TYPES = ['冒充客服', '刷单诈骗', '虚假投资', 'AI换脸诈骗', '冒充公检法', '交友诈骗', '虚假贷款', '养老诈骗', '冒充熟人', '其他']

/* ---- 计算属性 ---- */
const allSelected = computed({
  get: () => list.value.length > 0 && list.value.every((d) => selectedIds.value.has(d.id)),
  set: (val: boolean) => {
    if (val) list.value.forEach((d) => selectedIds.value.add(d.id))
    else list.value.forEach((d) => selectedIds.value.delete(d.id))
  }
})

const isIndeterminate = computed(() => {
  const selectedCount = list.value.filter((d) => selectedIds.value.has(d.id)).length
  return selectedCount > 0 && selectedCount < list.value.length
})

/* ---- 工具函数 ---- */
function typeLabel(t: DetectionType): string {
  return { image: '图片', audio: '音频', video: '视频', text: '文本' }[t] || t
}

function typeTagType(t: DetectionType): string {
  return { image: '', audio: 'warning', video: 'danger', text: 'info' }[t] || ''
}

function riskLabel(l: RiskLevel): string {
  return { high: '高风险', medium: '中风险', low: '低风险', none: '安全' }[l]
}

function riskTagType(l: RiskLevel): string {
  return { high: 'danger', medium: 'warning', low: 'success', none: 'info' }[l]
}

function statusLabel(s: DetectionStatus): string {
  return { pending: '待审核', reviewed: '已审核', dismissed: '已忽略' }[s]
}

function statusTagType(s: DetectionStatus): string {
  return { pending: 'warning', reviewed: 'success', dismissed: 'info' }[s]
}

/* ---- 方法 ---- */
watch(activeTab, () => { pagination.page = 1; fetchData() })

function fetchData() {
  loading.value = true
  fetchDetections({
    page: pagination.page,
    pageSize: pagination.pageSize,
    type: activeTab.value === 'all' ? undefined : activeTab.value,
    fraudType: filters.fraudType,
    riskLevel: filters.riskLevel,
    status: filters.status,
    keyword: filters.keyword
  }).then(res => {
    if (res.data) {
      list.value = res.data.list
      pagination.total = res.data.total
    }
    selectedIds.value.clear()
    return fetchDetectionStats()
  }).then(res => {
    if (res && res.data) {
      stats.value = res.data
    }
  }).catch(() => {
    ElMessage.error('获取检测列表失败')
  }).finally(() => {
    loading.value = false
  })
}

function handleSearch() { pagination.page = 1; fetchData() }

function handleReset() {
  filters.fraudType = 'all'; filters.riskLevel = 'all'; filters.status = 'all'; filters.keyword = ''
  pagination.page = 1; fetchData()
}

function handlePageChange(page: number) { pagination.page = page; fetchData() }
function handleSizeChange(size: number) { pagination.pageSize = size; pagination.page = 1; fetchData() }
function goDetail(id: string) { router.push(`/risk/detail/${id}`) }

/* ---- 批量审核 ---- */
async function handleBatchReview() {
  if (selectedIds.value.size === 0) { ElMessage.warning('请先选择要审核的记录'); return }
  try {
    await ElMessageBox.confirm(`确认审核通过选中的 ${selectedIds.value.size} 条记录？`, '批量审核', { confirmButtonText: '确认', cancelButtonText: '取消', type: 'warning' })
    ElMessage.success(`已审核通过 ${selectedIds.value.size} 条记录`)
    fetchData()
  } catch { /* */ }
}

async function handleBatchDismiss() {
  if (selectedIds.value.size === 0) { ElMessage.warning('请先选择要忽略的记录'); return }
  try {
    await ElMessageBox.confirm(`确认忽略选中的 ${selectedIds.value.size} 条记录？（忽略后不再告警）`, '批量忽略', { confirmButtonText: '确认忽略', cancelButtonText: '取消', type: 'warning' })
    ElMessage.success(`已忽略 ${selectedIds.value.size} 条记录`)
    fetchData()
  } catch { /* */ }
}

onMounted(() => fetchData())
</script>

<template>
  <div class="detections-page">
    <!-- Tab 栏 -->
    <div class="tab-bar">
      <button v-for="t in TABS" :key="t.key" class="tab-btn" :class="{ active: activeTab === t.key }" @click="activeTab = t.key">
        <span class="tab-icon">{{ t.icon }}</span> {{ t.label }}
      </button>
    </div>

    <!-- 统计卡片 -->
    <div class="stat-row">
      <div class="stat-item" v-for="s in [
        { label:'今日检测', icon:'📋', bg:'#eef4ff', fg:'#2868d8', val:stats.today },
        { label:'高风险待审', icon:'⚠️', bg:'#fff0f0', fg:'#e54545', val:stats.highRisk },
        { label:'待审核', icon:'⏳', bg:'#fff8ed', fg:'#f0a040', val:stats.pending },
        { label:'已处理', icon:'✅', bg:'#edf9f3', fg:'#22a56f', val:stats.reviewed }
      ]" :key="s.label">
        <div class="stat-icon" :style="{ background:s.bg, color:s.fg }">{{ s.icon }}</div>
        <div class="stat-body"><div class="stat-label">{{ s.label }}</div><div class="stat-value">{{ s.val }}</div></div>
      </div>
    </div>

    <!-- 筛选栏 -->
    <div class="filter-bar">
      <div class="filter-row">
        <el-select v-model="filters.fraudType" placeholder="诈骗类型" clearable class="filter-item-wide" @change="handleSearch">
          <el-option label="全部类型" value="all" />
          <el-option v-for="ft in FRAUD_TYPES" :key="ft" :label="ft" :value="ft" />
        </el-select>
        <el-select v-model="filters.riskLevel" placeholder="风险等级" clearable class="filter-item" @change="handleSearch">
          <el-option label="全部等级" value="all" />
          <el-option label="高风险" value="high" /><el-option label="中风险" value="medium" /><el-option label="低风险" value="low" /><el-option label="安全" value="none" />
        </el-select>
        <el-select v-model="filters.status" placeholder="审核状态" clearable class="filter-item" @change="handleSearch">
          <el-option label="全部状态" value="all" />
          <el-option label="待审核" value="pending" /><el-option label="已审核" value="reviewed" /><el-option label="已忽略" value="dismissed" />
        </el-select>
        <el-input v-model="filters.keyword" placeholder="搜索编号 / 用户 / 类型 / 内容" clearable class="filter-search" :prefix-icon="Search" @clear="handleSearch" @keyup.enter="handleSearch" />
        <el-button type="primary" :icon="Search" @click="handleSearch">搜索</el-button>
        <el-button :icon="Refresh" @click="handleReset">重置</el-button>
      </div>
    </div>

    <!-- 批量操作 -->
    <div class="batch-bar" v-if="selectedIds.size > 0">
      <span class="batch-info">已选 <b>{{ selectedIds.size }}</b> 条</span>
      <el-button type="success" size="small" @click="handleBatchReview">批量审核通过</el-button>
      <el-button type="info" size="small" @click="handleBatchDismiss">批量忽略</el-button>
    </div>

    <!-- 表格 -->
    <div class="table-card" v-loading="loading">
      <el-table :data="list" stripe style="width: 100%" row-class-name="clickable-row" @row-click="(row: DetectionRecord) => goDetail(row.id)">
        <el-table-column width="48">
          <template #default="{ row }">
            <el-checkbox :model-value="selectedIds.has(row.id)" @change="(val: boolean) => val ? selectedIds.add(row.id) : selectedIds.delete(row.id)" @click.stop />
          </template>
        </el-table-column>
        <el-table-column width="52">
          <template #header><el-checkbox v-model="allSelected" :indeterminate="isIndeterminate" /></template>
        </el-table-column>
        <el-table-column prop="id" label="风险编号" width="185" />
        <el-table-column prop="userName" label="用户" width="80" />
        <el-table-column prop="type" label="检测类型" width="80">
          <template #default="{ row }"><el-tag size="small" :type="typeTagType(row.type)">{{ typeLabel(row.type) }}</el-tag></template>
        </el-table-column>
        <el-table-column prop="content" label="检测内容" min-width="180" show-overflow-tooltip />
        <el-table-column prop="fraudType" label="诈骗类型" width="105" />
        <el-table-column prop="riskLevel" label="风险等级" width="85">
          <template #default="{ row }"><el-tag size="small" :type="riskTagType(row.riskLevel)">{{ riskLabel(row.riskLevel) }}</el-tag></template>
        </el-table-column>
        <el-table-column prop="riskScore" label="AI评分" width="75" align="center">
          <template #default="{ row }">
            <span :style="{ color: row.riskScore >= 80 ? '#e54545' : row.riskScore >= 50 ? '#f0a040' : '#22a56f', fontWeight: 700 }">{{ row.riskScore }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }"><el-tag size="small" :type="statusTagType(row.status)">{{ statusLabel(row.status) }}</el-tag></template>
        </el-table-column>
        <el-table-column prop="createdAt" label="检测时间" width="160" />
      </el-table>

      <div class="pagination-wrap">
        <el-pagination v-model:current-page="pagination.page" v-model:page-size="pagination.pageSize" :page-sizes="[10,15,20]" :total="pagination.total" layout="total, sizes, prev, pager, next" background @current-change="handlePageChange" @size-change="handleSizeChange" />
      </div>
    </div>
  </div>
</template>

<style scoped>
.detections-page { display: flex; flex-direction: column; gap: 16px; }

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

.filter-bar { background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); padding: 16px 20px; }
.filter-row { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
.filter-item { width: 120px; }
.filter-item-wide { width: 150px; }
.filter-search { width: 240px; }

.batch-bar { background: var(--color-primary-light); border: 1px solid rgba(40,104,216,0.15); border-radius: var(--radius-md); padding: 10px 16px; display: flex; align-items: center; gap: 12px; }
.batch-info { font-size: 13px; color: var(--text-secondary); }
.batch-info b { color: var(--color-primary); }

.table-card { background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); overflow: hidden; }
.pagination-wrap { display: flex; justify-content: flex-end; padding: 14px 20px; border-top: 1px solid var(--border-light); }
:deep(.clickable-row) { cursor: pointer; }
</style>
