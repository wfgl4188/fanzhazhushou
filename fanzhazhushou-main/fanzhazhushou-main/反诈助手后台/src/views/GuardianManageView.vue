<script setup lang="ts">
/* ============================================================
   GuardianManageView — 用户中心 · 家庭守护管理
   数据来源: GET /admin/users/guardians → guardian_relations
   ============================================================ */

import { ref, reactive, computed, onMounted } from 'vue'
import { Search, Refresh, View } from '@element-plus/icons-vue'
import { ElMessageBox, ElMessage } from 'element-plus'
import { fetchGuardians, fetchAlerts, fetchAlertDetail, handleAlert } from '../api/users'

const loading = ref(false)

/* ---- 绑定统计 ---- */
const bindingStats = ref([
  { label: '绑定关系', value: 0, icon: '🔗', color: '#2868d8', bg: '#eef4ff' },
  { label: '已绑定', value: 0, icon: '✅', color: '#22a56f', bg: '#edf9f3' },
  { label: '待审核', value: 0, icon: '📬', color: '#f0a040', bg: '#fff8ed' },
  { label: '已拒绝', value: 0, icon: '🚫', color: '#e54545', bg: '#fff0f0' }
])

/* ---- 告警统计 ---- */
const alertStats = ref([
  { label: '告警总数', value: 0, icon: '⚠️', color: '#e54545', bg: '#fff0f0' },
  { label: '未读告警', value: 0, icon: '🔔', color: '#f0a040', bg: '#fff8ed' },
  { label: '已处理', value: 0, icon: '✅', color: '#22a56f', bg: '#edf9f3' },
  { label: '高风险', value: 0, icon: '🚨', color: '#d4334a', bg: '#fdeef1' }
])

/* ---- Tab ---- */
const activeTab = ref('bindings')
const stats = computed(() => (activeTab.value === 'alerts' ? alertStats.value : bindingStats.value))

/* ---- 绑定关系 ---- */
const bindingFilters = reactive({ keyword: '', status: 'all' as string })
const bindingPagination = reactive({ page: 1, pageSize: 10, total: 0 })
const bindingList = ref<Record<string, unknown>[]>([])

const statusLabel: Record<string, string> = { active: '已绑定', pending: '待审核', rejected: '已拒绝' }
const statusTagType: Record<string, string> = { active: 'success', pending: 'warning', rejected: 'danger' }

async function fetchBindings() {
  loading.value = true
  try {
    const params: Record<string, unknown> = { page: bindingPagination.page, pageSize: bindingPagination.pageSize }
    if (bindingFilters.status !== 'all') params.status = bindingFilters.status
    if (bindingFilters.keyword) params.keyword = bindingFilters.keyword
    const res = await fetchGuardians(params)
    if (res.data) {
      bindingList.value = (res.data.list || []) as Record<string, unknown>[]
      bindingPagination.total = res.data.total as number
      // 更新统计
      const all = res.data.list as Record<string, unknown>[]
      bindingStats.value[0].value = res.data.total as number
      bindingStats.value[1].value = all.filter(r => r.status === 'active').length
      bindingStats.value[2].value = all.filter(r => r.status === 'pending').length
      bindingStats.value[3].value = all.filter(r => r.status === 'rejected').length
    }
  } catch { /* 空列表 */ }
  finally { loading.value = false }
}

function handleSearch() { bindingPagination.page = 1; fetchBindings() }
function handleReset() { bindingFilters.keyword = ''; bindingFilters.status = 'all'; bindingPagination.page = 1; fetchBindings() }

/* ---- 告警 ---- */
const alertFilters = reactive({ keyword: '', status: 'all' as string, riskLevel: 'all' as string })
const alertPagination = reactive({ page: 1, pageSize: 10, total: 0 })
const alertList = ref<Record<string, unknown>[]>([])

const riskTagType: Record<string, string> = { high: 'danger', medium: 'warning', low: 'success', none: 'info' }
const alertStatusTagType: Record<string, string> = { new: 'danger', read: 'info', handled: 'success', ignored: 'info' }

async function fetchAlertsData() {
  loading.value = true
  try {
    const params: Record<string, unknown> = { page: alertPagination.page, pageSize: alertPagination.pageSize }
    if (alertFilters.status !== 'all') params.status = alertFilters.status
    if (alertFilters.riskLevel !== 'all') params.riskLevel = alertFilters.riskLevel
    if (alertFilters.keyword) params.keyword = alertFilters.keyword
    const res = await fetchAlerts(params)
    if (res.data) {
      alertList.value = (res.data.list || []) as Record<string, unknown>[]
      alertPagination.total = res.data.total as number
      const st = (res.data.stats || {}) as Record<string, number>
      alertStats.value[0].value = st.total ?? alertPagination.total
      alertStats.value[1].value = st.new ?? 0
      alertStats.value[2].value = st.handled ?? 0
      const hl = (res.data.list as Record<string, unknown>[]).filter(r => r.riskLevel === 'high').length
      alertStats.value[3].value = hl
    }
  } catch { /* 空列表 */ }
  finally { loading.value = false }
}

function handleAlertSearch() { alertPagination.page = 1; fetchAlertsData() }
function handleAlertReset() { alertFilters.keyword = ''; alertFilters.status = 'all'; alertFilters.riskLevel = 'all'; alertPagination.page = 1; fetchAlertsData() }

function switchTab(key: string) {
  activeTab.value = key
  if (key === 'alerts') fetchAlertsData()
  else fetchBindings()
}

/* ---- 告警详情 ---- */
const alertDetailVisible = ref(false)
const alertDetail = ref<Record<string, unknown> | null>(null)
async function handleAlertDetail(row: Record<string, unknown>) {
  try {
    const res = await fetchAlertDetail(row.id as string)
    alertDetail.value = (res.data?.alert as Record<string, unknown>) || row
  } catch {
    alertDetail.value = row
  }
  alertDetailVisible.value = true
}

async function handleAlertAction(row: Record<string, unknown>, action: 'handled' | 'ignored', note = '') {
  try {
    await handleAlert(row.id as string, { action, note })
    fetchAlertsData()
  } catch { /* 统一错误提示 */ }
}
function confirmHandle(row: Record<string, unknown>, action: 'handled' | 'ignored') {
  ElMessageBox.confirm(`确认将该告警标记为「${action === 'handled' ? '已处理' : '已忽略'}」吗？`, '处理告警', { type: 'warning' })
    .then(() => handleAlertAction(row, action))
    .catch(() => undefined)
}

/* ---- 详情 ---- */
const detailVisible = ref(false)
const detailItem = ref<Record<string, unknown> | null>(null)
function handleDetail(row: Record<string, unknown>) { detailItem.value = row; detailVisible.value = true }

onMounted(() => fetchBindings())</script>

<template>
  <div class="page">
    <!-- 统计卡 -->
    <div class="stat-row">
      <div class="stat-card" v-for="s in stats" :key="s.label">
        <div class="stat-icon" :style="{ background: s.bg, color: s.color }">{{ s.icon }}</div>
        <div class="stat-body"><div class="stat-label">{{ s.label }}</div><div class="stat-value">{{ s.value.toLocaleString() }}</div></div>
      </div>
    </div>

    <!-- Tab -->
    <div class="tab-bar">
      <button v-for="t in [{key:'bindings',label:'绑定关系'},{key:'alerts',label:'告警记录'}]" :key="t.key" class="tab-btn" :class="{ active: activeTab === t.key }" @click="switchTab(t.key)">{{ t.label }}</button>
    </div>

    <!-- 绑定关系 -->
    <template v-if="activeTab === 'bindings'">
      <div class="filter-bar">
        <el-select v-model="bindingFilters.status" placeholder="状态" clearable class="filter-item" @change="handleSearch">
          <el-option label="全部" value="all" /><el-option label="已绑定" value="active" /><el-option label="待审核" value="pending" /><el-option label="已拒绝" value="rejected" />
        </el-select>
        <el-input v-model="bindingFilters.keyword" placeholder="搜索姓名" clearable class="filter-search" :prefix-icon="Search" @clear="handleSearch" @keyup.enter="handleSearch" />
        <el-button type="primary" :icon="Search" @click="handleSearch">搜索</el-button>
        <el-button :icon="Refresh" @click="handleReset">重置</el-button>
      </div>

      <div class="table-card" v-loading="loading">
        <el-table :data="bindingList" stripe>
          <el-table-column label="监护人" width="100"><template #default="{ row }"><span class="link" @click="handleDetail(row)">{{ row.guardianName }}</span></template></el-table-column>
          <el-table-column label="被守护人" width="100"><template #default="{ row }"><span>{{ row.wardName }}</span></template></el-table-column>
          <el-table-column label="关系" width="80"><template #default="{ row }"><el-tag size="small" type="info">{{ row.relation || '—' }}</el-tag></template></el-table-column>
          <el-table-column label="状态" width="90"><template #default="{ row }"><el-tag size="small" :type="statusTagType[row.status as string]">{{ statusLabel[row.status as string] || row.status }}</el-tag></template></el-table-column>
          <el-table-column label="创建时间" width="125"><template #default="{ row }"><span class="sub-text">{{ (row.createdAt as string || '').slice(0, 10) }}</span></template></el-table-column>
          <el-table-column label="更新时间" width="125"><template #default="{ row }"><span class="sub-text">{{ (row.updatedAt as string || '').slice(0, 10) }}</span></template></el-table-column>
          <el-table-column label="操作" width="80"><template #default="{ row }"><el-button size="small" type="primary" link :icon="View" @click="handleDetail(row)">详情</el-button></template></el-table-column>
        </el-table>
        <div class="pagination-wrap">
          <el-pagination v-model:current-page="bindingPagination.page" v-model:page-size="bindingPagination.pageSize" :page-sizes="[10,15,20]" :total="bindingPagination.total" layout="total, sizes, prev, pager, next" background @current-change="fetchBindings" @size-change="fetchBindings" />
        </div>
      </div>

      <!-- 详情弹窗 -->
      <el-dialog v-model="detailVisible" title="守护关系详情" width="520px">
        <template v-if="detailItem">
          <el-descriptions :column="2" border size="small">
            <el-descriptions-item label="监护人">{{ detailItem.guardianName }}</el-descriptions-item>
            <el-descriptions-item label="被守护人">{{ detailItem.wardName }}</el-descriptions-item>
            <el-descriptions-item label="关系">{{ detailItem.relation || '—' }}</el-descriptions-item>
            <el-descriptions-item label="状态"><el-tag size="small" :type="statusTagType[detailItem.status as string]">{{ statusLabel[detailItem.status as string] }}</el-tag></el-descriptions-item>
            <el-descriptions-item label="创建时间">{{ (detailItem.createdAt as string || '').slice(0, 16) }}</el-descriptions-item>
            <el-descriptions-item label="更新时间">{{ (detailItem.updatedAt as string || '').slice(0, 16) }}</el-descriptions-item>
            <el-descriptions-item label="监护人ID">{{ detailItem.guardianId }}</el-descriptions-item>
            <el-descriptions-item label="被守护人ID">{{ detailItem.wardId }}</el-descriptions-item>
          </el-descriptions>
        </template>
        <template #footer><el-button @click="detailVisible = false">关闭</el-button></template>
      </el-dialog>
    </template>

    <!-- 告警记录 -->
    <template v-if="activeTab === 'alerts'">
      <div class="filter-bar">
        <el-select v-model="alertFilters.status" placeholder="状态" clearable class="filter-item" @change="handleAlertSearch">
          <el-option label="全部" value="all" /><el-option label="未读" value="new" /><el-option label="已读" value="read" /><el-option label="已处理" value="handled" /><el-option label="已忽略" value="ignored" />
        </el-select>
        <el-select v-model="alertFilters.riskLevel" placeholder="风险等级" clearable class="filter-item" @change="handleAlertSearch">
          <el-option label="全部" value="all" /><el-option label="高风险" value="high" /><el-option label="中风险" value="medium" /><el-option label="低风险" value="low" />
        </el-select>
        <el-input v-model="alertFilters.keyword" placeholder="搜索内容 / 诈骗类型" clearable class="filter-search" :prefix-icon="Search" @clear="handleAlertSearch" @keyup.enter="handleAlertSearch" />
        <el-button type="primary" :icon="Search" @click="handleAlertSearch">搜索</el-button>
        <el-button :icon="Refresh" @click="handleAlertReset">重置</el-button>
      </div>

      <div class="table-card" v-loading="loading">
        <el-table :data="alertList" stripe>
          <el-table-column label="被守护人" width="100"><template #default="{ row }"><span class="link" @click="handleAlertDetail(row)">{{ row.wardName }}</span></template></el-table-column>
          <el-table-column label="监护人" width="100"><template #default="{ row }"><span>{{ row.guardianName }}</span></template></el-table-column>
          <el-table-column label="风险" width="80"><template #default="{ row }"><el-tag size="small" :type="riskTagType[row.riskLevel as string] || 'info'">{{ row.riskLabel || row.riskLevel }}</el-tag></template></el-table-column>
          <el-table-column label="诈骗类型" width="110"><template #default="{ row }"><span class="sub-text">{{ row.fraudType || '—' }}</span></template></el-table-column>
          <el-table-column label="内容预览" min-width="180"><template #default="{ row }"><span class="ellipsis" :title="row.contentPreview as string">{{ row.contentPreview }}</span></template></el-table-column>
          <el-table-column label="状态" width="80"><template #default="{ row }"><el-tag size="small" :type="alertStatusTagType[row.status as string] || 'info'">{{ row.statusLabel || row.status }}</el-tag></template></el-table-column>
          <el-table-column label="推送渠道" width="90"><template #default="{ row }"><span class="sub-text">{{ row.notifyChannel || '—' }}</span></template></el-table-column>
          <el-table-column label="时间" width="110"><template #default="{ row }"><span class="sub-text">{{ (row.createdAt as string || '').slice(0, 16) }}</span></template></el-table-column>
          <el-table-column label="操作" width="120"><template #default="{ row }">
            <el-button size="small" link type="primary" :icon="View" @click="handleAlertDetail(row)">详情</el-button>
            <el-button size="small" link type="success" @click="confirmHandle(row, 'handled')">处理</el-button>
          </template></el-table-column>
        </el-table>
        <div class="pagination-wrap">
          <el-pagination v-model:current-page="alertPagination.page" v-model:page-size="alertPagination.pageSize" :page-sizes="[10,15,20]" :total="alertPagination.total" layout="total, sizes, prev, pager, next" background @current-change="fetchAlertsData" @size-change="fetchAlertsData" />
        </div>
      </div>

      <!-- 告警详情弹窗 -->
      <el-dialog v-model="alertDetailVisible" title="守护告警详情" width="560px">
        <template v-if="alertDetail">
          <el-descriptions :column="2" border size="small">
            <el-descriptions-item label="被守护人">{{ alertDetail.wardName }}</el-descriptions-item>
            <el-descriptions-item label="监护人">{{ alertDetail.guardianName }}</el-descriptions-item>
            <el-descriptions-item label="风险等级"><el-tag size="small" :type="riskTagType[alertDetail.riskLevel as string] || 'info'">{{ alertDetail.riskLabel || alertDetail.riskLevel }}</el-tag></el-descriptions-item>
            <el-descriptions-item label="状态"><el-tag size="small" :type="alertStatusTagType[alertDetail.status as string] || 'info'">{{ alertDetail.statusLabel || alertDetail.status }}</el-tag></el-descriptions-item>
            <el-descriptions-item label="诈骗类型">{{ alertDetail.fraudType || '—' }}</el-descriptions-item>
            <el-descriptions-item label="推送渠道">{{ alertDetail.notifyChannel || '—' }}</el-descriptions-item>
            <el-descriptions-item label="风险评分">{{ alertDetail.riskScore }}</el-descriptions-item>
            <el-descriptions-item label="生成时间">{{ (alertDetail.createdAt as string || '').slice(0, 16) }}</el-descriptions-item>
          </el-descriptions>
          <div v-if="alertDetail.record" class="record-block">
            <div class="record-title">原检测记录</div>
            <div class="record-content">{{ (alertDetail.record as any).content || '—' }}</div>
            <div v-if="(alertDetail.record as any).reason" class="record-line"><b>原因：</b>{{ (alertDetail.record as any).reason }}</div>
            <div v-if="(alertDetail.record as any).suggestion" class="record-line"><b>建议：</b>{{ (alertDetail.record as any).suggestion }}</div>
          </div>
        </template>
        <template #footer>
          <el-button @click="alertDetailVisible = false">关闭</el-button>
          <el-button v-if="alertDetail && alertDetail.status !== 'handled'" type="success" @click="confirmHandle(alertDetail, 'handled'); alertDetailVisible = false">标记已处理</el-button>
        </template>
      </el-dialog>
    </template>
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
.tab-btn { flex: 1; padding: 10px 20px; border: none; border-radius: var(--radius-md); background: transparent; color: var(--text-secondary); font-size: 13px; cursor: pointer; transition: all 0.15s; text-align: center; }
.tab-btn:hover { background: var(--bg-hover); color: var(--text-primary); }
.tab-btn.active { background: var(--color-primary); color: #fff; font-weight: 600; }
.filter-bar { background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); padding: 16px 20px; display: flex; align-items: center; gap: 12px; }
.filter-item { width: 110px; }
.filter-search { width: 200px; }
.table-card { background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); overflow: hidden; }
.link { color: var(--color-primary); cursor: pointer; font-weight: 500; }
.link:hover { text-decoration: underline; }
.sub-text { font-size: 13px; color: var(--text-secondary); }
.pagination-wrap { display: flex; justify-content: flex-end; padding: 14px 20px; border-top: 1px solid var(--border-light); }
.ellipsis { display: inline-block; max-width: 100%; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.record-block { margin-top: 16px; padding: 12px 14px; border-radius: var(--radius-md); background: var(--bg-hover); }
.record-title { font-size: 13px; font-weight: 600; margin-bottom: 6px; }
.record-content { font-size: 13px; line-height: 1.6; color: var(--text-primary); word-break: break-all; }
.record-line { margin-top: 6px; font-size: 13px; line-height: 1.5; color: var(--text-secondary); }
.empty-hint { padding: 60px 20px; text-align: center; color: var(--text-secondary); font-size: 14px; }
</style>
