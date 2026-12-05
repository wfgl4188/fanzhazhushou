<script setup lang="ts">
/* ============================================================
   RiskReportsView — 风险中心 · 举报管理
   用户举报列表 · 审核处理 · 举报分类 · 处理统计
   ============================================================ */

import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Search, Refresh, View } from '@element-plus/icons-vue'
import { fetchReports, handleReport } from '../api/risk'

const loading = ref(false)

/* ---- 统计 ---- */
const stats = ref([
  { label: '举报总数', value: '0', icon: '📩', color: '#2868d8', bg: '#eef4ff' },
  { label: '待处理', value: '0', icon: '⏳', color: '#f0a040', bg: '#fff8ed' },
  { label: '已确认', value: '0', icon: '✅', color: '#22a56f', bg: '#edf9f3' },
  { label: '误报率', value: '0%', icon: '📊', color: '#7c5cf0', bg: '#f3f0ff' }
])

/* ---- Tab ---- */
const activeTab = ref('pending')

/* ---- 举报类型 ---- */
interface ReportItem {
  id: string; reporterName: string; targetDesc: string; reportType: string; riskLevel: string; status: string; content: string; createdAt: string; handlerNote: string
}

const filters = reactive({ keyword: '', reportType: 'all' as string, riskLevel: 'all' as string })
const pagination = reactive({ page: 1, pageSize: 10, total: 0 })
const list = ref<ReportItem[]>([])

const reportTypes = ['全部', '诈骗电话', '虚假APP', '诈骗短信', '社交诈骗', '兼职诈骗', '虚假广告']
const statusLabel: Record<string, string> = { pending: '待处理', reviewed: '已确认', dismissed: '已驳回' }
const statusTagType: Record<string, string> = { pending: 'warning', reviewed: 'success', dismissed: 'info' }
const riskLabel: Record<string, string> = { high: '高风险', medium: '中风险', low: '低风险' }
const riskTagType: Record<string, string> = { high: 'danger', medium: 'warning', low: 'info' }

async function fetchData() {
  loading.value = true
  try {
    const params: Record<string, unknown> = { page: pagination.page, pageSize: pagination.pageSize }
    if (activeTab.value !== 'all') params.status = activeTab.value
    const res = await fetchReports(params)
    if (res.data) {
      const rawList = (res.data.list || []) as Record<string, unknown>[]
      list.value = rawList.map((r) => ({
        id: r.id as string,
        reporterName: r.reporterId ? `用户${r.reporterId}` : '匿名',
        targetDesc: (r.reason || '') as string,
        reportType: (r.targetType || '其他') as string,
        riskLevel: 'medium',
        status: r.status as string,
        content: (r.detail || '') as string,
        createdAt: (r.createdAt as string || '').slice(0, 10),
        handlerNote: (r.handleNote || '') as string
      } as ReportItem))
      pagination.total = res.data.total
      // 更新统计
      const total = res.data.total
      const reviewed = rawList.filter((r) => r.status === 'reviewed').length
      const dismissed = rawList.filter((r) => r.status === 'dismissed').length
      const pending = rawList.filter((r) => r.status === 'pending').length
      stats.value = [
        { label: '举报总数', value: total.toLocaleString(), icon: '📩', color: '#2868d8', bg: '#eef4ff' },
        { label: '待处理', value: pending.toString(), icon: '⏳', color: '#f0a040', bg: '#fff8ed' },
        { label: '已确认', value: reviewed.toString(), icon: '✅', color: '#22a56f', bg: '#edf9f3' },
        { label: '误报率', value: (total > 0 ? (dismissed * 100 / total).toFixed(1) : '0') + '%', icon: '📊', color: '#7c5cf0', bg: '#f3f0ff' }
      ]
    }
  } catch {
    ElMessage.error('获取举报列表失败')
  } finally {
    loading.value = false
  }
}

function handleSearch() { pagination.page = 1; fetchData() }
function handleReset() { filters.keyword = ''; filters.reportType = 'all'; filters.riskLevel = 'all'; activeTab.value = 'all'; handleSearch() }

/* ---- 处理操作 ---- */
const detailVisible = ref(false)
const detailItem = ref<ReportItem | null>(null)
const handlerForm = reactive({ note: '' })

function handleDetail(row: ReportItem) { detailItem.value = row; handlerForm.note = row.handlerNote || ''; detailVisible.value = true }
async function handleConfirm() {
  if (!detailItem.value) return
  try {
    await handleReport(detailItem.value.id, 'reviewed', handlerForm.note)
    detailItem.value.status = 'reviewed'; detailItem.value.handlerNote = handlerForm.note
    ElMessage.success('已确认举报')
    detailVisible.value = false; fetchData()
  } catch {
    ElMessage.error('处理失败')
  }
}
async function handleDismiss() {
  if (!detailItem.value) return
  try {
    await handleReport(detailItem.value.id, 'dismissed', handlerForm.note)
    detailItem.value.status = 'dismissed'; detailItem.value.handlerNote = handlerForm.note
    ElMessage.success('已驳回举报')
    detailVisible.value = false; fetchData()
  } catch {
    ElMessage.error('处理失败')
  }
}

onMounted(() => fetchData())
</script>

<template>
  <div class="page">
    <!-- 统计卡片 -->
    <div class="stat-row">
      <div class="stat-card" v-for="s in stats" :key="s.label">
        <div class="stat-icon" :style="{background:s.bg,color:s.color}">{{ s.icon }}</div>
        <div class="stat-body"><div class="stat-label">{{ s.label }}</div><div class="stat-value">{{ s.value }}</div></div>
      </div>
    </div>

    <!-- Tab 栏 -->
    <div class="tab-bar">
      <button v-for="t in [{key:'all',label:'全部'},{key:'pending',label:'待处理'},{key:'reviewed',label:'已确认'},{key:'dismissed',label:'已驳回'}]" :key="t.key" class="tab-btn" :class="{ active: activeTab === t.key }" @click="activeTab=t.key;handleSearch()">{{ t.label }}</button>
    </div>

    <!-- 筛选栏 -->
    <div class="filter-bar">
      <el-select v-model="filters.reportType" class="filter-item-wide" @change="handleSearch">
        <el-option label="全部类型" value="all" />
        <el-option v-for="t in reportTypes.filter(x=>x!=='全部')" :key="t" :label="t" :value="t" />
      </el-select>
      <el-select v-model="filters.riskLevel" class="filter-item" @change="handleSearch">
        <el-option label="全部等级" value="all" /><el-option label="高风险" value="high" /><el-option label="中风险" value="medium" /><el-option label="低风险" value="low" />
      </el-select>
      <el-input v-model="filters.keyword" placeholder="搜索举报内容" clearable class="filter-search" :prefix-icon="Search" @clear="handleSearch" @keyup.enter="handleSearch" />
      <el-button type="primary" :icon="Search" @click="handleSearch">搜索</el-button>
      <el-button :icon="Refresh" @click="handleReset">重置</el-button>
    </div>

    <!-- 表格 -->
    <div class="table-card" v-loading="loading">
      <el-table :data="list" stripe>
        <el-table-column label="举报编号" width="90"><template #default="{ row }"><span class="mono">{{ row.id }}</span></template></el-table-column>
        <el-table-column label="举报人" width="80"><template #default="{ row }">{{ row.reporterName }}</template></el-table-column>
        <el-table-column label="举报对象" min-width="200">
          <template #default="{ row }"><span class="link" @click="handleDetail(row)">{{ row.targetDesc }}</span></template>
        </el-table-column>
        <el-table-column label="类型" width="100"><template #default="{ row }"><el-tag size="small">{{ row.reportType }}</el-tag></template></el-table-column>
        <el-table-column label="风险" width="85"><template #default="{ row }"><el-tag size="small" :type="riskTagType[row.riskLevel]">{{ riskLabel[row.riskLevel] }}</el-tag></template></el-table-column>
        <el-table-column label="状态" width="85"><template #default="{ row }"><el-tag size="small" :type="statusTagType[row.status]">{{ statusLabel[row.status] }}</el-tag></template></el-table-column>
        <el-table-column prop="createdAt" label="举报时间" width="110" />
        <el-table-column label="操作" width="80"><template #default="{ row }"><el-button size="small" type="primary" link :icon="View" @click="handleDetail(row)">处理</el-button></template></el-table-column>
      </el-table>
      <div class="pagination-wrap"><el-pagination v-model:current-page="pagination.page" v-model:page-size="pagination.pageSize" :page-sizes="[10,15,20]" :total="pagination.total" layout="total, sizes, prev, pager, next" background /></div>
    </div>

    <!-- 处理弹窗 -->
    <el-dialog v-model="detailVisible" title="举报详情 & 处理" width="640px" destroy-on-close>
      <template v-if="detailItem">
        <div class="detail">
          <h3 class="d-title">{{ detailItem.targetDesc }}</h3>
          <div class="d-meta">
            <el-tag size="small">{{ detailItem.reportType }}</el-tag>
            <el-tag size="small" :type="riskTagType[detailItem.riskLevel]">{{ riskLabel[detailItem.riskLevel] }}</el-tag>
            <el-tag size="small" :type="statusTagType[detailItem.status]">{{ statusLabel[detailItem.status] }}</el-tag>
            <span class="sep">|</span><span>{{ detailItem.reporterName }}</span>
            <span class="sep">|</span><span>{{ detailItem.createdAt }}</span>
          </div>
          <div class="d-section"><h4>📝 举报内容</h4><p>{{ detailItem.content }}</p></div>
          <div class="d-section" v-if="detailItem.handlerNote"><h4>📌 处理备注</h4><p class="note">{{ detailItem.handlerNote }}</p></div>
          <div class="d-section">
            <h4>✍️ 处理意见</h4>
            <el-input v-model="handlerForm.note" type="textarea" :rows="3" placeholder="输入处理意见..." />
          </div>
        </div>
      </template>
      <template #footer>
        <el-button @click="detailVisible = false">关闭</el-button>
        <el-button type="danger" plain @click="handleDismiss" :disabled="detailItem?.status==='dismissed'">驳回</el-button>
        <el-button type="primary" @click="handleConfirm" :disabled="detailItem?.status==='reviewed'">确认</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped>
.page { display: flex; flex-direction: column; gap: 16px; }

.stat-row { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; }
.stat-card { background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); padding: 16px 20px; display: flex; align-items: center; gap: 14px; }
.stat-icon { width: 42px; height: 42px; border-radius: var(--radius-md); display: flex; align-items: center; justify-content: center; font-size: 20px; flex-shrink: 0; }
.stat-label { font-size: 13px; color: var(--text-secondary); }
.stat-value { font-size: 24px; font-weight: 700; color: var(--text-primary); }

.tab-bar { display: flex; gap: 4px; background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); padding: 6px; }
.tab-btn { padding: 10px 18px; border: none; border-radius: var(--radius-md); background: transparent; color: var(--text-secondary); font-size: 13px; cursor: pointer; transition: all 0.15s; }
.tab-btn:hover { background: var(--bg-hover); color: var(--text-primary); }
.tab-btn.active { background: var(--color-primary); color: #fff; font-weight: 600; }

.filter-bar { background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); padding: 16px 20px; display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
.filter-item { width: 120px; }
.filter-item-wide { width: 150px; }
.filter-search { width: 220px; }

.table-card { background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); overflow: hidden; }
.link { color: var(--color-primary); cursor: pointer; font-weight: 500; }
.link:hover { text-decoration: underline; }
.mono { font-family: 'SF Mono','Menlo',monospace; font-size: 13px; color: var(--text-secondary); }
.pagination-wrap { display: flex; justify-content: flex-end; padding: 14px 20px; border-top: 1px solid var(--border-light); }

.detail { max-height: 55vh; overflow-y: auto; }
.d-title { font-size: 18px; font-weight: 700; color: var(--text-primary); margin: 0 0 10px; }
.d-meta { display: flex; align-items: center; gap: 8px; font-size: 13px; color: var(--text-secondary); margin-bottom: 16px; flex-wrap: wrap; }
.d-section { margin-bottom: 16px; }
.d-section h4 { font-size: 14px; font-weight: 600; color: var(--text-primary); margin: 0 0 8px; }
.d-section p { font-size: 14px; color: var(--text-regular); line-height: 1.8; margin: 0; }
.note { background: #edf9f3; color: #16734b; padding: 12px 14px; border-radius: var(--radius-md); }
.sep { color: var(--border-hover); }
</style>
