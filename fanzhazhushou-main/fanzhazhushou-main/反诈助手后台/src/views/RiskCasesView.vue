<script setup lang="ts">
/* ============================================================
   RiskCasesView — 风险中心 · 风险案例库
   案例列表 + 详情弹窗 + 关联检测
   ============================================================ */

import { ref, reactive, onMounted } from 'vue'
import { Search, Refresh, View } from '@element-plus/icons-vue'
import { fetchContents, fetchContentDetail } from '../api/content'
import type { RiskCaseEntry, RiskLevel } from '../types'

/* ---- 统计 ---- */
const stats = ref({ total: 0, highRisk: 0, fraudTypes: 0, totalRelated: 0 })

/* ---- 筛选 ---- */
const filters = reactive({
  fraudType: 'all' as string,
  riskLevel: 'all' as string,
  keyword: ''
})

/* ---- 分页 ---- */
const pagination = reactive({ page: 1, pageSize: 10, total: 0 })
const list = ref<RiskCaseEntry[]>([])
const loading = ref(false)

/* ---- 详情弹窗 ---- */
const detailVisible = ref(false)
const detailItem = ref<RiskCaseEntry | null>(null)

function riskLabel(l: RiskLevel): string {
  return { high: '高风险', medium: '中风险', low: '低风险', none: '安全' }[l]
}

function riskTagType(l: RiskLevel): string {
  return { high: 'danger', medium: 'warning', low: 'success', none: 'info' }[l]
}

async function fetchData() {
  loading.value = true
  try {
    const params: Record<string, unknown> = { page: pagination.page, pageSize: pagination.pageSize, type: 'case' }
    if (filters.fraudType !== 'all') params.category = filters.fraudType
    if (filters.riskLevel !== 'all') params.riskLevel = filters.riskLevel
    if (filters.keyword) params.keyword = filters.keyword
    const res = await fetchContents(params)
    if (res.data) {
      const rawList = res.data.list as Record<string, unknown>[]
      list.value = rawList.map((r) => ({
        id: r.id as string,
        title: r.title as string,
        fraudType: (r.category || '') as string,
        riskLevel: (r.riskLevel || 'medium') as RiskLevel,
        summary: (r.summary || '') as string,
        process: '',
        tactics: '',
        riskPoints: '',
        suggestions: '',
        relatedDetections: 0,
        viewCount: (r.viewCount || 0) as number,
        createdAt: (r.createdAt as string) || ''
      } as RiskCaseEntry))
      pagination.total = res.data.total
      const all = rawList
      stats.value = {
        total: res.data.total,
        highRisk: all.filter((r) => r.riskLevel === 'high').length,
        fraudTypes: new Set(all.map((r) => r.category).filter(Boolean)).size,
        totalRelated: all.reduce((sum, r) => sum + ((r.viewCount || 0) as number), 0)
      }
    }
  } catch {
    /* fetch failed */
  } finally {
    loading.value = false
  }
}

function handleSearch() { pagination.page = 1; fetchData() }
function handleReset() { filters.fraudType = 'all'; filters.riskLevel = 'all'; filters.keyword = ''; pagination.page = 1; fetchData() }

async function handleDetail(row: RiskCaseEntry) {
  try {
    const res = await fetchContentDetail(row.id)
    if (res.data?.content) {
      const c = res.data.content as Record<string, unknown>
      detailItem.value = {
        ...row,
        content: c.content || '',
        process: (c.process || '') as string,
        tactics: (c.tactics || '') as string,
        riskPoints: (c.riskPoints || '') as string,
        suggestions: (c.suggestions || '') as string
      } as RiskCaseEntry
      detailVisible.value = true
    }
  } catch {
    // fallback: show basic info
    detailItem.value = row; detailVisible.value = true
  }
}

onMounted(() => fetchData())
</script>

<template>
  <div class="page">
    <!-- 统计卡片 -->
    <div class="stat-row">
      <div class="stat-item" v-for="s in [
        { label:'案例总数', icon:'📚', bg:'#eef4ff', fg:'#2868d8', val:stats.total },
        { label:'高风险案例', icon:'⚠️', bg:'#fff0f0', fg:'#e54545', val:stats.highRisk },
        { label:'诈骗类型', icon:'🏷️', bg:'#fff8ed', fg:'#f0a040', val:stats.fraudTypes },
        { label:'关联检测', icon:'🔗', bg:'#f3f0ff', fg:'#7c5cf0', val:stats.totalRelated.toLocaleString() }
      ]" :key="s.label">
        <div class="stat-icon" :style="{ background:s.bg, color:s.fg }">{{ s.icon }}</div>
        <div class="stat-body"><div class="stat-label">{{ s.label }}</div><div class="stat-value">{{ s.val }}</div></div>
      </div>
    </div>

    <!-- 筛选栏 -->
    <div class="filter-bar">
      <el-select v-model="filters.fraudType" placeholder="诈骗类型" clearable class="filter-item-wide" @change="handleSearch">
        <el-option label="全部类型" value="all" />
        <el-option v-for="ft in RISK_CASE_FRAUD_TYPES" :key="ft" :label="ft" :value="ft" />
      </el-select>
      <el-select v-model="filters.riskLevel" placeholder="风险等级" clearable class="filter-item" @change="handleSearch">
        <el-option label="全部等级" value="all" />
        <el-option label="高风险" value="high" /><el-option label="中风险" value="medium" /><el-option label="低风险" value="low" />
      </el-select>
      <el-input v-model="filters.keyword" placeholder="搜索案例标题/类型" clearable class="filter-search" :prefix-icon="Search" @clear="handleSearch" @keyup.enter="handleSearch" />
      <el-button type="primary" :icon="Search" @click="handleSearch">搜索</el-button>
      <el-button :icon="Refresh" @click="handleReset">重置</el-button>
    </div>

    <!-- 表格 -->
    <div class="table-card" v-loading="loading">
      <el-table :data="list" stripe>
        <el-table-column label="案例标题" min-width="260">
          <template #default="{ row }"><span class="link" @click="handleDetail(row)">{{ row.title }}</span></template>
        </el-table-column>
        <el-table-column label="诈骗类型" width="120">
          <template #default="{ row }"><el-tag size="small">{{ row.fraudType }}</el-tag></template>
        </el-table-column>
        <el-table-column label="风险等级" width="90">
          <template #default="{ row }"><el-tag size="small" :type="riskTagType(row.riskLevel)">{{ riskLabel(row.riskLevel) }}</el-tag></template>
        </el-table-column>
        <el-table-column prop="summary" label="案例摘要" min-width="280" show-overflow-tooltip />
        <el-table-column label="关联检测" width="90" align="center">
          <template #default="{ row }"><span class="num">{{ row.relatedDetections }}</span></template>
        </el-table-column>
        <el-table-column label="浏览" width="80" align="center">
          <template #default="{ row }"><span class="sub-text">{{ row.viewCount.toLocaleString() }}</span></template>
        </el-table-column>
        <el-table-column prop="createdAt" label="收录时间" width="120" />
        <el-table-column label="操作" width="80">
          <template #default="{ row }"><el-button size="small" type="primary" link :icon="View" @click="handleDetail(row)">详情</el-button></template>
        </el-table-column>
      </el-table>
      <div class="pagination-wrap">
        <el-pagination v-model:current-page="pagination.page" v-model:page-size="pagination.pageSize" :page-sizes="[10,15,20]" :total="pagination.total" layout="total, sizes, prev, pager, next" background @current-change="()=>fetchData()" @size-change="()=>fetchData()" />
      </div>
    </div>

    <!-- 详情弹窗 -->
    <el-dialog v-model="detailVisible" title="风险案例详情" width="760px" destroy-on-close>
      <template v-if="detailItem">
        <div class="detail">
          <h2 class="d-title">{{ detailItem.title }}</h2>
          <div class="d-meta">
            <el-tag size="small">{{ detailItem.fraudType }}</el-tag>
            <el-tag size="small" :type="riskTagType(detailItem.riskLevel)">{{ riskLabel(detailItem.riskLevel) }}</el-tag>
            <span class="sep">|</span>
            <span>{{ detailItem.relatedDetections }} 次关联检测</span>
            <span class="sep">|</span>
            <span>{{ detailItem.viewCount.toLocaleString() }} 次浏览</span>
          </div>
          <div class="d-section">
            <h4>📋 案例概述</h4>
            <p>{{ detailItem.summary }}</p>
          </div>
          <div class="d-section">
            <h4>📖 诈骗过程</h4>
            <p class="pre-wrap">{{ detailItem.process }}</p>
          </div>
          <div class="d-section">
            <h4>🎯 诈骗套路</h4>
            <p class="pre-wrap">{{ detailItem.tactics }}</p>
          </div>
          <div class="d-section">
            <h4>⚠️ 风险点</h4>
            <p class="pre-wrap">{{ detailItem.riskPoints }}</p>
          </div>
          <div class="d-section">
            <h4>🛡️ 防范建议</h4>
            <div class="suggestion-box">{{ detailItem.suggestions }}</div>
          </div>
        </div>
      </template>
      <template #footer><el-button @click="detailVisible = false">关闭</el-button></template>
    </el-dialog>
  </div>
</template>

<style scoped>
.page { display: flex; flex-direction: column; gap: 16px; }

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
.num { font-weight: 600; color: var(--text-primary); }
.pagination-wrap { display: flex; justify-content: flex-end; padding: 14px 20px; border-top: 1px solid var(--border-light); }

/* 详情弹窗 */
.detail { max-height: 60vh; overflow-y: auto; }
.d-title { font-size: 19px; font-weight: 700; color: var(--text-primary); margin: 0 0 10px; }
.d-meta { display: flex; align-items: center; gap: 8px; font-size: 13px; color: var(--text-secondary); margin-bottom: 18px; }
.sep { color: var(--border-hover); }
.d-section { margin-bottom: 16px; }
.d-section h4 { font-size: 14px; font-weight: 600; color: var(--text-primary); margin: 0 0 8px; }
.d-section p { font-size: 14px; color: var(--text-regular); line-height: 1.8; margin: 0; }
.pre-wrap { white-space: pre-wrap; }
.suggestion-box { background: #edf9f3; color: #16734b; padding: 14px 16px; border-radius: var(--radius-md); font-size: 14px; line-height: 1.8; white-space: pre-wrap; }
</style>
