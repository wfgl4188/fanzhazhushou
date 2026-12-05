<script setup lang="ts">
/* ============================================================
   RiskRulesView — 风险中心 · 风险规则管理
   3 tab: 诈骗分类 · 关键词规则 · 风险等级配置
   ============================================================ */

import { ref, reactive, onMounted, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { Search, Refresh, View } from '@element-plus/icons-vue'
import { fetchRiskRules, updateRiskRuleStatus } from '../api/risk'
import type { RiskRuleConfig, RiskLevel } from '../types'

const activeTab = ref('fraud_classification')
const TABS = [
  { key: 'all', label: '全部规则', icon: '📋' },
  { key: 'fraud_classification', label: '诈骗分类', icon: '🏷️' },
  { key: 'keyword', label: '关键词规则', icon: '🔑' },
  { key: 'risk_level', label: '风险等级配置', icon: '📊' }
]

/* ---- 统计 ---- */
const stats = ref({ total: 0, enabled: 0, classification: 0, keyword: 0, levelConfig: 0 })

/* ---- 筛选 ---- */
const filters = reactive({
  fraudType: 'all' as string,
  riskLevel: 'all' as string,
  status: 'all' as string,
  keyword: ''
})

/* ---- 分页 ---- */
const pagination = reactive({ page: 1, pageSize: 10, total: 0 })
const list = ref<RiskRuleConfig[]>([])
const loading = ref(false)

/* ---- 详情 ---- */
const detailVisible = ref(false)
const detailItem = ref<RiskRuleConfig | null>(null)

function riskLabel(l: RiskLevel): string {
  return { high: '高风险', medium: '中风险', low: '低风险', none: '安全' }[l]
}

function riskTagType(l: RiskLevel): string {
  return { high: 'danger', medium: 'warning', low: 'success', none: 'info' }[l]
}

function catLabel(c: string): string {
  return { fraud_classification: '诈骗分类', keyword: '关键词规则', risk_level: '风险等级配置' }[c] || c
}

function catTagType(c: string): string {
  return { fraud_classification: 'primary', keyword: 'warning', risk_level: 'success' }[c] || 'info'
}

watch(activeTab, () => { pagination.page = 1; fetchData() })

async function fetchData() {
  loading.value = true
  try {
    const params: Record<string, unknown> = { page: pagination.page, pageSize: pagination.pageSize }
    if (filters.fraudType !== 'all') params.fraudType = filters.fraudType
    if (filters.status !== 'all') params.status = filters.status
    const res = await fetchRiskRules(params)
    if (res.data) {
      // 后端返回 { id, name, fraudType, riskLevel, keywords, description, status, createdAt }
      const rawList = res.data.list as Record<string, unknown>[]
      list.value = rawList.map((r) => ({
        id: r.id as string,
        category: ((activeTab.value !== 'all' ? activeTab.value : 'fraud_classification') as RiskRuleConfig['category']),
        name: r.name as string,
        description: (r.description || '') as string,
        fraudType: r.fraudType as string,
        keywords: (r.keywords || []) as string[],
        riskLevel: (r.riskLevel || 'low') as RiskLevel,
        weight: 0,
        enabled: r.status === 'active',
        updatedAt: (r.createdAt as string) || '',
        createdAt: (r.createdAt as string) || ''
      } as RiskRuleConfig))
      pagination.total = res.data.total
      // 计算统计
      const all = res.data.list as Record<string, unknown>[]
      stats.value = {
        total: res.data.total,
        enabled: all.filter((r) => r.status === 'active').length,
        classification: all.filter((r) => r.fraudType).length,
        keyword: all.filter((r) => (r.keywords as unknown[] || []).length > 0).length,
        levelConfig: all.filter((r) => r.riskLevel).length
      }
    }
  } catch {
    ElMessage.error('获取风险规则失败')
  } finally {
    loading.value = false
  }
}

function handleSearch() { pagination.page = 1; fetchData() }
function handleReset() { filters.fraudType = 'all'; filters.riskLevel = 'all'; filters.status = 'all'; filters.keyword = ''; pagination.page = 1; fetchData() }

function handleDetail(row: RiskRuleConfig) { detailItem.value = row; detailVisible.value = true }

async function handleToggle(row: RiskRuleConfig) {
  const newStatus = row.enabled ? 'disabled' : 'active'
  try {
    await updateRiskRuleStatus(row.id, newStatus)
    row.enabled = !row.enabled
    ElMessage.success(row.enabled ? `已启用: ${row.name}` : `已禁用: ${row.name}`)
  } catch {
    ElMessage.error('操作失败')
  }
}

onMounted(() => fetchData())
</script>

<template>
  <div class="page">
    <!-- Tab 栏 -->
    <div class="tab-bar">
      <button v-for="t in TABS" :key="t.key" class="tab-btn" :class="{ active: activeTab === t.key }" @click="activeTab = t.key">
        <span class="tab-icon">{{ t.icon }}</span> {{ t.label }}
      </button>
    </div>

    <!-- 统计卡片 -->
    <div class="stat-row">
      <div class="stat-item" v-for="s in [
        { label:'规则总数', icon:'📋', bg:'#eef4ff', fg:'#2868d8', val:stats.total },
        { label:'已启用', icon:'✅', bg:'#edf9f3', fg:'#22a56f', val:stats.enabled },
        { label:'诈骗分类', icon:'🏷️', bg:'#fff8ed', fg:'#f0a040', val:stats.classification },
        { label:'关键词/等级', icon:'⚙️', bg:'#f3f0ff', fg:'#7c5cf0', val:stats.keyword + stats.levelConfig }
      ]" :key="s.label">
        <div class="stat-icon" :style="{ background:s.bg, color:s.fg }">{{ s.icon }}</div>
        <div class="stat-body"><div class="stat-label">{{ s.label }}</div><div class="stat-value">{{ s.val }}</div></div>
      </div>
    </div>

    <!-- 筛选栏 -->
    <div class="filter-bar">
      <el-select v-model="filters.fraudType" placeholder="诈骗类型" clearable class="filter-item-wide" @change="handleSearch">
        <el-option label="全部类型" value="all" />
        <el-option v-for="ft in RISK_RULE_FRAUD_TYPES" :key="ft" :label="ft" :value="ft" />
      </el-select>
      <el-select v-model="filters.riskLevel" placeholder="风险等级" clearable class="filter-item" @change="handleSearch">
        <el-option label="全部等级" value="all" />
        <el-option label="高风险" value="high" /><el-option label="中风险" value="medium" /><el-option label="低风险" value="low" /><el-option label="安全" value="none" />
      </el-select>
      <el-select v-model="filters.status" placeholder="状态" clearable class="filter-item" @change="handleSearch">
        <el-option label="全部" value="all" /><el-option label="已启用" value="enabled" /><el-option label="已禁用" value="disabled" />
      </el-select>
      <el-input v-model="filters.keyword" placeholder="搜索名称/关键词/描述" clearable class="filter-search" :prefix-icon="Search" @clear="handleSearch" @keyup.enter="handleSearch" />
      <el-button type="primary" :icon="Search" @click="handleSearch">搜索</el-button>
      <el-button :icon="Refresh" @click="handleReset">重置</el-button>
    </div>

    <!-- 表格 -->
    <div class="table-card" v-loading="loading">
      <el-table :data="list" stripe>
        <el-table-column label="规则名称" min-width="200">
          <template #default="{ row }"><span class="link" @click="handleDetail(row)">{{ row.name }}</span></template>
        </el-table-column>
        <el-table-column label="类别" width="110">
          <template #default="{ row }"><el-tag size="small" :type="catTagType(row.category)">{{ catLabel(row.category) }}</el-tag></template>
        </el-table-column>
        <el-table-column label="适用诈骗类型" width="120">
          <template #default="{ row }"><span>{{ row.fraudType }}</span></template>
        </el-table-column>
        <el-table-column label="关键词" min-width="200">
          <template #default="{ row }">
            <div class="kw-wrap" v-if="row.keywords.length">
              <el-tag v-for="kw in row.keywords.slice(0, 4)" :key="kw" size="small" class="kw-tag">{{ kw }}</el-tag>
              <span v-if="row.keywords.length > 4" class="kw-more">+{{ row.keywords.length - 4 }}</span>
            </div>
            <span v-else class="sub-text">—</span>
          </template>
        </el-table-column>
        <el-table-column label="风险等级" width="85">
          <template #default="{ row }"><el-tag size="small" :type="riskTagType(row.riskLevel)">{{ riskLabel(row.riskLevel) }}</el-tag></template>
        </el-table-column>
        <el-table-column label="权重" width="70" align="center">
          <template #default="{ row }"><span class="weight">{{ row.weight }}</span></template>
        </el-table-column>
        <el-table-column label="状态" width="80">
          <template #default="{ row }">
            <el-switch :model-value="row.enabled" size="small" @change="handleToggle(row)" />
          </template>
        </el-table-column>
        <el-table-column label="更新时间" width="120">
          <template #default="{ row }"><span class="sub-text">{{ row.updatedAt }}</span></template>
        </el-table-column>
        <el-table-column label="操作" width="80">
          <template #default="{ row }"><el-button size="small" type="primary" link :icon="View" @click="handleDetail(row)">详情</el-button></template>
        </el-table-column>
      </el-table>
      <div class="pagination-wrap">
        <el-pagination v-model:current-page="pagination.page" v-model:page-size="pagination.pageSize" :page-sizes="[10,15,20]" :total="pagination.total" layout="total, sizes, prev, pager, next" background @current-change="()=>fetchData()" @size-change="()=>fetchData()" />
      </div>
    </div>

    <!-- 详情弹窗 -->
    <el-dialog v-model="detailVisible" title="规则详情" width="640px" destroy-on-close>
      <template v-if="detailItem">
        <div class="detail">
          <h2 class="d-title">{{ detailItem.name }}</h2>
          <div class="d-meta">
            <el-tag size="small" :type="catTagType(detailItem.category)">{{ catLabel(detailItem.category) }}</el-tag>
            <span class="sep">|</span>
            <span>{{ detailItem.fraudType }}</span>
            <span class="sep">|</span>
            <el-tag size="small" :type="riskTagType(detailItem.riskLevel)">{{ riskLabel(detailItem.riskLevel) }}</el-tag>
            <span class="sep">|</span>
            <span>权重 {{ detailItem.weight }}</span>
          </div>
          <div class="d-desc">{{ detailItem.description }}</div>
          <div class="d-kw" v-if="detailItem.keywords.length">
            <div class="d-kw-label">🔑 关键词 ({{ detailItem.keywords.length }})</div>
            <div class="d-kw-list">
              <el-tag v-for="kw in detailItem.keywords" :key="kw" size="small" class="kw-tag">{{ kw }}</el-tag>
            </div>
          </div>
          <div class="d-grid">
            <div class="d-metric"><span class="dm-l">规则 ID</span><span class="dm-v mono">{{ detailItem.id }}</span></div>
            <div class="d-metric"><span class="dm-l">类别</span><span class="dm-v">{{ catLabel(detailItem.category) }}</span></div>
            <div class="d-metric"><span class="dm-l">状态</span><span class="dm-v" :style="{ color: detailItem.enabled ? '#22a56f' : '#a0aec0' }">{{ detailItem.enabled ? '已启用' : '已禁用' }}</span></div>
            <div class="d-metric"><span class="dm-l">更新时间</span><span class="dm-v">{{ detailItem.updatedAt }}</span></div>
            <div class="d-metric"><span class="dm-l">创建时间</span><span class="dm-v">{{ detailItem.createdAt }}</span></div>
            <div class="d-metric"><span class="dm-l">风险等级</span><span class="dm-v">{{ riskLabel(detailItem.riskLevel) }}</span></div>
          </div>
        </div>
      </template>
      <template #footer><el-button @click="detailVisible = false">关闭</el-button></template>
    </el-dialog>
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
.filter-item { width: 120px; }
.filter-item-wide { width: 150px; }
.filter-search { width: 220px; }

.table-card { background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); overflow: hidden; }
.link { color: var(--color-primary); cursor: pointer; font-weight: 500; }
.link:hover { text-decoration: underline; }
.sub-text { font-size: 13px; color: var(--text-secondary); }
.weight { font-weight: 700; color: var(--text-primary); }
.kw-wrap { display: flex; flex-wrap: wrap; gap: 4px; align-items: center; }
.kw-tag { margin: 0; }
.kw-more { font-size: 12px; color: var(--text-placeholder); }
.pagination-wrap { display: flex; justify-content: flex-end; padding: 14px 20px; border-top: 1px solid var(--border-light); }

/* 详情 */
.detail { max-height: 55vh; overflow-y: auto; }
.d-title { font-size: 18px; font-weight: 700; color: var(--text-primary); margin: 0 0 10px; }
.d-meta { display: flex; align-items: center; gap: 8px; font-size: 13px; color: var(--text-secondary); margin-bottom: 14px; }
.sep { color: var(--border-hover); }
.d-desc { font-size: 14px; color: var(--text-regular); line-height: 1.8; margin-bottom: 16px; padding: 14px 16px; background: var(--bg-hover); border-radius: var(--radius-md); }
.d-kw { margin-bottom: 16px; }
.d-kw-label { font-size: 14px; font-weight: 600; color: var(--text-primary); margin-bottom: 8px; }
.d-kw-list { display: flex; flex-wrap: wrap; gap: 6px; }
.d-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.d-metric { background: var(--bg-hover); border-radius: var(--radius-sm); padding: 12px 14px; display: flex; flex-direction: column; gap: 4px; }
.dm-l { font-size: 12px; color: var(--text-secondary); }
.dm-v { font-size: 15px; font-weight: 600; color: var(--text-primary); }
.mono { font-family: 'SF Mono','Menlo',monospace; font-size: 13px; }
</style>
