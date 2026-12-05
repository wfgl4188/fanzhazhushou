<script setup lang="ts">
/* ============================================================
   AiRagView — 知识库管理 (3 tab: 知识库列表/文档管理/索引状态)
   数据来源: GET /admin/ai/knowledge-bases + /docs → ai_knowledge_bases + ai_knowledge_docs
   ============================================================ */

import { ref, reactive, onMounted, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { Search, Refresh, View } from '@element-plus/icons-vue'
import { fetchKnowledgeBases, fetchKnowledgeDocs } from '../api/ai'

const activeTab = ref('kb')

/* ---- 知识库列表 ---- */
const kbList = ref<Record<string, unknown>[]>([])
const kbLoading = ref(false)
const kbDetailVisible = ref(false)
const kbDetailItem = ref<Record<string, unknown> | null>(null)

function kbStatusLabel(s: string): string { return { ready: '就绪', active: '就绪', indexing: '索引中', building: '索引中', error: '异常', disabled: '已禁用' }[s] || s }
function kbStatusTag(s: string): string { return { ready: 'success', active: 'success', indexing: 'warning', building: 'warning', error: 'danger', disabled: 'info' }[s] || 'info' }

async function fetchKb() {
  kbLoading.value = true
  try {
    const res = await fetchKnowledgeBases()
    kbList.value = (res.data || []) as Record<string, unknown>[]
  } catch { ElMessage.error('获取知识库列表失败') }
  finally { kbLoading.value = false }
}

function handleKbDetail(row: Record<string, unknown>) { kbDetailItem.value = row; kbDetailVisible.value = true }

/* ---- 文档管理 ---- */
const docFilters = reactive({ kbId: 'all' as string, status: 'all' as string, keyword: '' })
const docPagination = reactive({ page: 1, pageSize: 10, total: 0 })
const docList = ref<Record<string, unknown>[]>([])
const docLoading = ref(false)

function docStatusLabel(s: string): string { return { pending: '待索引', parsing: '解析中', indexed: '已索引', failed: '失败' }[s] || s }
function docStatusTag(s: string): string { return { pending: 'info', parsing: 'warning', indexed: 'success', failed: 'danger' }[s] || 'info' }

async function fetchDocs() {
  docLoading.value = true
  try {
    // 后端 docs 接口按 kb_id 返回全量，前端做分页+筛选
    let allDocs: Record<string, unknown>[] = []
    if (docFilters.kbId !== 'all') {
      const res = await fetchKnowledgeDocs(docFilters.kbId)
      allDocs = (res.data || []) as Record<string, unknown>[]
    } else {
      // 遍历所有知识库获取文档
      for (const kb of kbList.value) {
        try {
          const res = await fetchKnowledgeDocs(kb.id as string)
          const docs = (res.data || []) as Record<string, unknown>[]
          allDocs.push(...docs.map(d => ({ ...d, kbName: kb.name })))
        } catch { /* skip */ }
      }
    }
    // 前端筛选
    let filtered = allDocs
    if (docFilters.status !== 'all') filtered = filtered.filter(d => d.status === docFilters.status)
    if (docFilters.keyword) {
      const kw = docFilters.keyword.toLowerCase()
      filtered = filtered.filter(d => ((d.title as string || '').toLowerCase().includes(kw)))
    }
    docPagination.total = filtered.length
    const start = (docPagination.page - 1) * docPagination.pageSize
    docList.value = filtered.slice(start, start + docPagination.pageSize)
  } catch { ElMessage.error('获取文档列表失败') }
  finally { docLoading.value = false }
}

function handleDocSearch() { docPagination.page = 1; fetchDocs() }
function handleDocReset() { docFilters.kbId = 'all'; docFilters.status = 'all'; docFilters.keyword = ''; docPagination.page = 1; fetchDocs() }

/* ---- 索引状态 (聚合自知识库数据) ---- */
const idxList = ref<Record<string, unknown>[]>([])
const idxLoading = ref(false)

function fetchIdx() {
  idxLoading.value = true
  idxList.value = kbList.value.map(kb => ({
    kbId: kb.id,
    kbName: kb.name,
    docCount: kb.docCount || 0,
    status: kb.status || 'ready',
  }))
  idxLoading.value = false
}

function idxStatusLabel(s: string): string { return { ready: '就绪', active: '就绪', indexing: '索引中', building: '索引中', error: '异常', disabled: '已禁用' }[s] || s }
function idxStatusTag(s: string): string { return { ready: 'success', active: 'success', indexing: 'warning', building: 'warning', error: 'danger', disabled: 'info' }[s] || 'info' }

watch(activeTab, () => {
  if (activeTab.value === 'kb') fetchKb()
  else if (activeTab.value === 'docs') { if (kbList.value.length === 0) fetchKb().then(() => fetchDocs()); else fetchDocs() }
  else { if (kbList.value.length === 0) fetchKb().then(() => fetchIdx()); else fetchIdx() }
})

onMounted(() => fetchKb())
</script>

<template>
  <div class="page">
    <div class="tab-bar">
      <button class="tab-btn" :class="{ active: activeTab === 'kb' }" @click="activeTab = 'kb'"><span class="tab-icon">📚</span> 知识库列表</button>
      <button class="tab-btn" :class="{ active: activeTab === 'docs' }" @click="activeTab = 'docs'"><span class="tab-icon">📄</span> 文档管理</button>
      <button class="tab-btn" :class="{ active: activeTab === 'idx' }" @click="activeTab = 'idx'"><span class="tab-icon">🔍</span> 索引状态</button>
    </div>

    <!-- ====== 知识库列表 ====== -->
    <template v-if="activeTab === 'kb'">
      <div class="stat-row">
        <div class="stat-item" v-for="s in [
          { label:'知识库数', icon:'📚', bg:'#eef4ff', fg:'#2868d8', val:kbList.length },
          { label:'就绪', icon:'✅', bg:'#edf9f3', fg:'#22a56f', val:kbList.filter(k=>k.status==='ready'||k.status==='active').length },
          { label:'索引中', icon:'🔄', bg:'#fff8ed', fg:'#f0a040', val:kbList.filter(k=>k.status==='indexing'||k.status==='building').length },
          { label:'文档总量', icon:'📄', bg:'#f3f0ff', fg:'#7c5cf0', val:kbList.reduce((s,k)=>(s+(k.docCount as number||0)),0).toLocaleString() }
        ]" :key="s.label">
          <div class="stat-icon" :style="{ background:s.bg, color:s.fg }">{{ s.icon }}</div>
          <div class="stat-body"><div class="stat-label">{{ s.label }}</div><div class="stat-value">{{ s.val }}</div></div>
        </div>
      </div>

      <div class="table-card" v-loading="kbLoading">
        <el-table :data="kbList" stripe>
          <el-table-column label="知识库名称" min-width="180"><template #default="{ row }"><span class="link" @click="handleKbDetail(row)">{{ row.name }}</span></template></el-table-column>
          <el-table-column label="描述" min-width="280" show-overflow-tooltip><template #default="{ row }"><span class="sub-text">{{ row.description || '—' }}</span></template></el-table-column>
          <el-table-column label="文档数" width="90"><template #default="{ row }"><span>{{ (row.docCount as number || 0).toLocaleString() }}</span></template></el-table-column>
          <el-table-column label="状态" width="80"><template #default="{ row }"><el-tag size="small" :type="kbStatusTag(row.status as string)">{{ kbStatusLabel(row.status as string) }}</el-tag></template></el-table-column>
          <el-table-column label="创建时间" width="125"><template #default="{ row }"><span class="sub-text">{{ (row.createdAt as string || '').slice(0, 10) }}</span></template></el-table-column>
          <el-table-column label="操作" width="80"><template #default="{ row }"><el-button size="small" type="primary" link :icon="View" @click="handleKbDetail(row)">详情</el-button></template></el-table-column>
        </el-table>
      </div>

      <el-dialog v-model="kbDetailVisible" title="知识库详情" width="640px">
        <template v-if="kbDetailItem">
          <div class="kb-detail">
            <h2 class="kd-title">{{ kbDetailItem.name }}</h2>
            <div class="kd-meta"><el-tag size="small" :type="kbStatusTag(kbDetailItem.status as string)">{{ kbStatusLabel(kbDetailItem.status as string) }}</el-tag><span class="sep">|</span><span>{{ (kbDetailItem.docCount as number || 0).toLocaleString() }} 文档</span></div>
            <div class="kd-desc">{{ kbDetailItem.description || '暂无描述' }}</div>
            <div class="kd-grid">
              <div class="kd-m"><span class="kdm-l">ID</span><span class="kdm-v">{{ kbDetailItem.id }}</span></div>
              <div class="kd-m"><span class="kdm-l">状态</span><span class="kdm-v">{{ kbStatusLabel(kbDetailItem.status as string) }}</span></div>
              <div class="kd-m"><span class="kdm-l">文档数</span><span class="kdm-v">{{ (kbDetailItem.docCount as number || 0).toLocaleString() }}</span></div>
              <div class="kd-m"><span class="kdm-l">创建时间</span><span class="kdm-v">{{ (kbDetailItem.createdAt as string || '').slice(0, 10) }}</span></div>
            </div>
          </div>
        </template>
        <template #footer><el-button @click="kbDetailVisible = false">关闭</el-button></template>
      </el-dialog>
    </template>

    <!-- ====== 文档管理 ====== -->
    <template v-if="activeTab === 'docs'">
      <div class="stat-row">
        <div class="stat-item" v-for="s in [
          { label:'文档总数', icon:'📄', bg:'#eef4ff', fg:'#2868d8', val:docPagination.total },
          { label:'已索引', icon:'✅', bg:'#edf9f3', fg:'#22a56f', val:docList.filter(d=>d.status==='indexed').length },
          { label:'待索引', icon:'⏳', bg:'#fff8ed', fg:'#f0a040', val:docList.filter(d=>d.status==='pending'||d.status==='parsing').length },
          { label:'失败', icon:'❌', bg:'#fff0f0', fg:'#e54545', val:docList.filter(d=>d.status==='failed').length }
        ]" :key="s.label">
          <div class="stat-icon" :style="{ background:s.bg, color:s.fg }">{{ s.icon }}</div>
          <div class="stat-body"><div class="stat-label">{{ s.label }}</div><div class="stat-value">{{ s.val }}</div></div>
        </div>
      </div>

      <div class="filter-bar">
        <el-select v-model="docFilters.kbId" placeholder="知识库" clearable class="filter-item-wide" @change="handleDocSearch">
          <el-option label="全部知识库" value="all" />
          <el-option v-for="k in kbList" :key="k.id as string" :label="k.name as string" :value="k.id as string" />
        </el-select>
        <el-select v-model="docFilters.status" placeholder="状态" clearable class="filter-item" @change="handleDocSearch">
          <el-option label="全部" value="all" /><el-option label="已索引" value="indexed" /><el-option label="待索引" value="pending" /><el-option label="失败" value="failed" />
        </el-select>
        <el-input v-model="docFilters.keyword" placeholder="搜索标题" clearable class="filter-search" :prefix-icon="Search" @clear="handleDocSearch" @keyup.enter="handleDocSearch" />
        <el-button type="primary" :icon="Search" @click="handleDocSearch">搜索</el-button>
        <el-button :icon="Refresh" @click="handleDocReset">重置</el-button>
      </div>

      <div class="table-card" v-loading="docLoading">
        <el-table :data="docList" stripe>
          <el-table-column label="标题" min-width="220" show-overflow-tooltip><template #default="{ row }"><span>{{ row.title }}</span></template></el-table-column>
          <el-table-column label="知识库" width="130"><template #default="{ row }"><el-tag size="small" type="info">{{ row.kbName || '—' }}</el-tag></template></el-table-column>
          <el-table-column label="来源" width="150" show-overflow-tooltip><template #default="{ row }"><span class="sub-text">{{ row.sourceUrl || '—' }}</span></template></el-table-column>
          <el-table-column label="状态" width="80"><template #default="{ row }"><el-tag size="small" :type="docStatusTag(row.status as string)">{{ docStatusLabel(row.status as string) }}</el-tag></template></el-table-column>
          <el-table-column label="创建时间" width="125"><template #default="{ row }"><span class="sub-text">{{ (row.createdAt as string || '').slice(0, 10) }}</span></template></el-table-column>
        </el-table>
        <div class="pagination-wrap">
          <el-pagination v-model:current-page="docPagination.page" v-model:page-size="docPagination.pageSize" :page-sizes="[10,15,20]" :total="docPagination.total" layout="total, sizes, prev, pager, next" background @current-change="fetchDocs" @size-change="fetchDocs" />
        </div>
      </div>
    </template>

    <!-- ====== 索引状态 ====== -->
    <template v-if="activeTab === 'idx'">
      <div class="stat-row">
        <div class="stat-item" v-for="s in [
          { label:'知识库数', icon:'📚', bg:'#eef4ff', fg:'#2868d8', val:idxList.length },
          { label:'就绪', icon:'✅', bg:'#edf9f3', fg:'#22a56f', val:idxList.filter(i=>i.status==='ready'||i.status==='active').length },
          { label:'索引中', icon:'🔄', bg:'#fff8ed', fg:'#f0a040', val:idxList.filter(i=>i.status==='indexing'||i.status==='building').length },
          { label:'文档总量', icon:'📄', bg:'#f3f0ff', fg:'#7c5cf0', val:idxList.reduce((s,i)=>(s+(i.docCount as number||0)),0).toLocaleString() }
        ]" :key="s.label">
          <div class="stat-icon" :style="{ background:s.bg, color:s.fg }">{{ s.icon }}</div>
          <div class="stat-body"><div class="stat-label">{{ s.label }}</div><div class="stat-value">{{ s.val }}</div></div>
        </div>
      </div>

      <div class="table-card" v-loading="idxLoading">
        <el-table :data="idxList" stripe>
          <el-table-column label="知识库" min-width="180"><template #default="{ row }"><span>{{ row.kbName }}</span></template></el-table-column>
          <el-table-column label="文档数" width="100"><template #default="{ row }"><span>{{ (row.docCount as number || 0).toLocaleString() }}</span></template></el-table-column>
          <el-table-column label="状态" width="100"><template #default="{ row }"><el-tag size="small" :type="idxStatusTag(row.status as string)">{{ idxStatusLabel(row.status as string) }}</el-tag></template></el-table-column>
        </el-table>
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
.filter-item-wide { width: 150px; }
.filter-search { width: 200px; }
.table-card { background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); overflow: hidden; }
.link { color: var(--color-primary); cursor: pointer; font-weight: 500; }
.link:hover { text-decoration: underline; }
.sub-text { font-size: 13px; color: var(--text-secondary); }
.pagination-wrap { display: flex; justify-content: flex-end; padding: 14px 20px; border-top: 1px solid var(--border-light); }

/* 知识库详情 */
.kb-detail { max-height: 55vh; overflow-y: auto; }
.kd-title { font-size: 19px; font-weight: 700; color: var(--text-primary); margin: 0 0 10px; }
.kd-meta { display: flex; align-items: center; gap: 8px; font-size: 13px; color: var(--text-secondary); margin-bottom: 14px; }
.sep { color: var(--border-hover); }
.kd-desc { font-size: 14px; color: var(--text-regular); line-height: 1.8; margin-bottom: 16px; padding: 14px 16px; background: var(--bg-hover); border-radius: var(--radius-md); }
.kd-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.kd-m { background: var(--bg-hover); border-radius: var(--radius-sm); padding: 12px 14px; display: flex; flex-direction: column; gap: 4px; }
.kdm-l { font-size: 12px; color: var(--text-secondary); }
.kdm-v { font-size: 15px; font-weight: 600; color: var(--text-primary); }
</style>
