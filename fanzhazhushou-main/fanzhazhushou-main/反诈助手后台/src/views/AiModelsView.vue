<script setup lang="ts">
/* ============================================================
   AiModelsView — AI 模型管理 (4 tab: 文本/图片/音频/视频)
   ============================================================ */

import { ref, reactive, onMounted, computed, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { Search, Refresh, View } from '@element-plus/icons-vue'
import { fetchModels, fetchModelStatus } from '../api/ai'
import type { AiModel, RuleType, ServiceStatus } from '../types'

const activeTab = ref('text')
const TABS: { key: string; label: string; icon: string }[] = [
  { key: 'all', label: '全部模型', icon: '🤖' },
  { key: 'text', label: '文本检测', icon: '📝' },
  { key: 'image', label: '图片检测', icon: '🖼️' },
  { key: 'audio', label: '音频检测', icon: '🎙️' },
  { key: 'video', label: '视频检测', icon: '🎬' }
]

const stats = ref({ total: 0, online: 0, degraded: 0, avgAccuracy: 0 })
const filters = reactive({ status: 'all' as string, keyword: '' })
const pagination = reactive({ page: 1, pageSize: 10, total: 0 })
const list = ref<AiModel[]>([])
const loading = ref(false)
const detailItem = ref<AiModel | null>(null)
const detailVisible = ref(false)

watch(activeTab, () => { pagination.page = 1; fetchData() })

async function fetchData() {
  loading.value = true
  try {
    const type = activeTab.value === 'all' ? undefined : activeTab.value
    const params: Record<string, unknown> = { page: pagination.page, pageSize: pagination.pageSize }
    if (type) params.type = type
    if (filters.status !== 'all') params.status = filters.status
    if (filters.keyword) params.keyword = filters.keyword
    const [listRes, statusRes] = await Promise.all([
      fetchModels(params),
      fetchModelStatus()
    ])
    if (listRes.data) {
      list.value = listRes.data.list as AiModel[]
      pagination.total = listRes.data.total
    }
    if (statusRes.data) {
      const s = statusRes.data as Record<string, unknown>
      const text = s.text as Record<string, number> || {}
      const image = s.image as Record<string, number> || {}
      const audio = s.audio as Record<string, number> || {}
      const video = s.video as Record<string, number> || {}
      const online = (text.online || 0) + (image.online || 0) + (audio.online || 0) + (video.online || 0)
      const degraded = (text.degraded || 0) + (image.degraded || 0) + (audio.degraded || 0) + (video.degraded || 0)
      const offline = (text.offline || 0) + (image.offline || 0) + (audio.offline || 0) + (video.offline || 0)
      stats.value = { total: online + degraded + offline, online, degraded, avgAccuracy: 0 }
    }
  } catch {
    ElMessage.error('获取模型列表失败')
  } finally {
    loading.value = false
  }
}

function handleSearch() { pagination.page = 1; fetchData() }
function handleReset() { filters.status = 'all'; filters.keyword = ''; pagination.page = 1; fetchData() }

function typeLabel(t: RuleType): string { return { text: '文本检测', image: '图片检测', audio: '音频检测', video: '视频检测' }[t] }
function statusLabel(s: ServiceStatus): string { return { online: '在线', degraded: '降级', offline: '离线' }[s] }
function statusTagType(s: ServiceStatus): string { return { online: 'success', degraded: 'warning', offline: 'danger' }[s] }

function handleDetail(row: AiModel) { detailItem.value = row; detailVisible.value = true }

onMounted(() => fetchData())
</script>

<template>
  <div class="page">
    <div class="tab-bar">
      <button v-for="t in TABS" :key="t.key" class="tab-btn" :class="{ active: activeTab === t.key }" @click="activeTab = t.key">
        <span class="tab-icon">{{ t.icon }}</span> {{ t.label }}
      </button>
    </div>

    <div class="stat-row">
      <div class="stat-item" v-for="s in [
        { key:'total', label:'模型总数', icon:'🧠', bg:'#eef4ff', fg:'#2868d8', val:stats.total },
        { key:'online', label:'在线', icon:'✅', bg:'#edf9f3', fg:'#22a56f', val:stats.online },
        { key:'degraded', label:'降级/离线', icon:'⚠️', bg:'#fff0f0', fg:'#e54545', val:stats.degraded },
        { key:'avgAcc', label:'平均准确率', icon:'🎯', bg:'#fff8ed', fg:'#f0a040', val:stats.avgAccuracy+'%' }
      ]" :key="s.key" @dblclick="s.key==='total'?activeTab='all':null">
        <div class="stat-icon" :style="{ background:s.bg, color:s.fg }">{{ s.icon }}</div>
        <div class="stat-body"><div class="stat-label">{{ s.label }}</div><div class="stat-value">{{ s.val }}</div></div>
      </div>
    </div>

    <div class="filter-bar">
      <el-select v-model="filters.status" placeholder="状态" clearable class="filter-item" @change="handleSearch">
        <el-option label="全部" value="all" /><el-option label="在线" value="online" /><el-option label="降级" value="degraded" /><el-option label="离线" value="offline" />
      </el-select>
      <el-input v-model="filters.keyword" placeholder="搜索模型名称" clearable class="filter-search" :prefix-icon="Search" @clear="handleSearch" @keyup.enter="handleSearch" />
      <el-button type="primary" :icon="Search" @click="handleSearch">搜索</el-button>
      <el-button :icon="Refresh" @click="handleReset">重置</el-button>
    </div>

    <div class="table-card" v-loading="loading">
      <el-table :data="list" stripe>
        <el-table-column label="模型名称" min-width="200">
          <template #default="{ row }"><span class="link" @click="handleDetail(row)">{{ row.name }}</span></template>
        </el-table-column>
        <el-table-column label="版本" width="90"><template #default="{ row }"><el-tag size="small" type="info">{{ row.version }}</el-tag></template></el-table-column>
        <el-table-column label="类型" width="100"><template #default="{ row }"><span>{{ typeLabel(row.type) }}</span></template></el-table-column>
        <el-table-column label="准确率" width="90"><template #default="{ row }"><span :class="row.accuracy>=95?'text-success':row.accuracy>=85?'text-warning':'text-danger'">{{ row.accuracy }}%</span></template></el-table-column>
        <el-table-column label="平均延迟" width="100"><template #default="{ row }">{{ row.avgLatency }}ms</template></el-table-column>
        <el-table-column label="QPS" width="80"><template #default="{ row }">{{ row.qps }}</template></el-table-column>
        <el-table-column label="状态" width="80"><template #default="{ row }"><el-tag size="small" :type="statusTagType(row.status)">{{ statusLabel(row.status) }}</el-tag></template></el-table-column>
        <el-table-column label="最后训练" width="110"><template #default="{ row }"><span class="sub-text">{{ row.lastTrained }}</span></template></el-table-column>
        <el-table-column label="操作" width="80"><template #default="{ row }"><el-button size="small" type="primary" link :icon="View" @click="handleDetail(row)">详情</el-button></template></el-table-column>
      </el-table>
      <div class="pagination-wrap">
        <el-pagination v-model:current-page="pagination.page" v-model:page-size="pagination.pageSize" :page-sizes="[10,15,20]" :total="pagination.total" layout="total, sizes, prev, pager, next" background @current-change="()=>fetchData()" @size-change="()=>fetchData()" />
      </div>
    </div>

    <el-dialog v-model="detailVisible" title="模型详情" width="640px">
      <template v-if="detailItem">
        <div class="detail">
          <h2 class="d-title">{{ detailItem.name }}</h2>
          <div class="d-meta"><el-tag size="small" :type="statusTagType(detailItem.status)">{{ statusLabel(detailItem.status) }}</el-tag> <span class="sep">|</span> {{ typeLabel(detailItem.type) }} <span class="sep">|</span> {{ detailItem.version }} <span class="sep">|</span> {{ detailItem.provider }}</div>
          <div class="d-desc">{{ detailItem.description }}</div>
          <div class="d-grid">
            <div class="d-metric"><span class="dm-label">准确率</span><span class="dm-val">{{ detailItem.accuracy }}%</span></div>
            <div class="d-metric"><span class="dm-label">平均延迟</span><span class="dm-val">{{ detailItem.avgLatency }}ms</span></div>
            <div class="d-metric"><span class="dm-label">QPS</span><span class="dm-val">{{ detailItem.qps }}</span></div>
            <div class="d-metric"><span class="dm-label">最后训练</span><span class="dm-val">{{ detailItem.lastTrained }}</span></div>
            <div class="d-metric"><span class="dm-label">创建时间</span><span class="dm-val">{{ detailItem.createdAt }}</span></div>
            <div class="d-metric"><span class="dm-label">模型 ID</span><span class="dm-val mono">{{ detailItem.id }}</span></div>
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
.filter-search { width: 220px; }
.table-card { background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); overflow: hidden; }
.link { color: var(--color-primary); cursor: pointer; font-weight: 500; }
.link:hover { text-decoration: underline; }
.sub-text { font-size: 13px; color: var(--text-secondary); }
.pagination-wrap { display: flex; justify-content: flex-end; padding: 14px 20px; border-top: 1px solid var(--border-light); }
.text-success { color: var(--color-success); font-weight: 600; }
.text-warning { color: var(--color-warning); font-weight: 600; }
.text-danger { color: var(--color-danger); font-weight: 600; }
.detail { max-height: 55vh; overflow-y: auto; }
.d-title { font-size: 19px; font-weight: 700; color: var(--text-primary); margin: 0 0 10px; }
.d-meta { display: flex; align-items: center; gap: 8px; font-size: 13px; color: var(--text-secondary); margin-bottom: 14px; }
.sep { color: var(--border-hover); }
.d-desc { font-size: 14px; color: var(--text-regular); line-height: 1.8; margin-bottom: 16px; padding: 14px 16px; background: var(--bg-hover); border-radius: var(--radius-md); }
.d-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.d-metric { background: var(--bg-hover); border-radius: var(--radius-sm); padding: 12px 14px; display: flex; flex-direction: column; gap: 4px; }
.dm-label { font-size: 12px; color: var(--text-secondary); }
.dm-val { font-size: 16px; font-weight: 600; color: var(--text-primary); }
.mono { font-family: 'SF Mono','Menlo',monospace; font-size: 13px; }
</style>
