<script setup lang="ts">
/* ============================================================
   AiPromptsView — Prompt 管理 (3 tab: 检测/聊天/风险解释)
   ============================================================ */

import { ref, reactive, onMounted, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Refresh, View, Edit, Delete, Upload } from '@element-plus/icons-vue'
import { fetchPrompts, createPrompt, updatePrompt, deletePrompt } from '../api/ai'
import type { AiPrompt, ContentStatus } from '../types'

/* 后端 category ↔ 前端 type 映射 */
const CATEGORY_TO_TYPE: Record<string, AiPrompt['type']> = { detect: 'detection', chat: 'chat', evaluate: 'explanation' }
const TYPE_TO_CATEGORY: Record<string, string> = { detection: 'detect', chat: 'chat', explanation: 'evaluate' }

const activeTab = ref('all')
const TABS = [
  { key: 'all', label: '全部Prompt', icon: '📋' },
  { key: 'text', label: '文本Prompt', icon: '📝' },
  { key: 'image', label: '图片Prompt', icon: '🖼️' },
  { key: 'audio', label: '音频Prompt', icon: '🎙️' }
]

const stats = ref({ total: 0, active: 0, draft: 0, archived: 0 })
const filters = reactive({ status: 'all' as string, keyword: '' })
const pagination = reactive({ page: 1, pageSize: 10, total: 0 })
const list = ref<AiPrompt[]>([])
const loading = ref(false)

/* ---- 详情 ---- */
const detailVisible = ref(false)
const detailItem = ref<AiPrompt | null>(null)

/* ---- 编辑 ---- */
const editVisible = ref(false)
const editLoading = ref(false)
const isCreating = ref(false)
const editForm = reactive({
  id: '', name: '', type: 'detection' as 'detection' | 'chat' | 'explanation',
  fraudType: '', systemPrompt: '', userPromptTemplate: '', version: '', status: 'draft' as ContentStatus
})

watch(activeTab, () => { pagination.page = 1; fetchData() })

async function fetchData() {
  loading.value = true
  try {
    const params: Record<string, unknown> = { page: pagination.page, pageSize: pagination.pageSize }
    if (activeTab.value !== 'all') params.type = activeTab.value
    if (filters.status !== 'all') params.status = filters.status
    if (filters.keyword) params.keyword = filters.keyword
    const res = await fetchPrompts(params)
    if (res.data) {
      const rawList = (res.data.list || []) as Record<string, unknown>[]
      list.value = rawList.map((r) => ({
        id: r.id as string,
        name: r.name as string,
        type: (CATEGORY_TO_TYPE[r.category as string] || 'detection') as AiPrompt['type'],
        fraudType: (r.variables as Record<string,string> | null)?.fraudType || undefined,
        systemPrompt: r.systemPrompt as string || '',
        userPromptTemplate: r.userPromptTemplate as string || '',
        version: (r.variables as Record<string,string> | null)?.version || 'v1.0',
        status: (r.status || 'draft') as ContentStatus,
        updatedAt: (r.updatedAt as string) || '',
        createdAt: (r.createdAt as string) || ''
      } as AiPrompt))
      pagination.total = res.data.total
      const all = rawList
      stats.value = {
        total: res.data.total,
        active: all.filter((r) => r.status === 'active').length,
        draft: all.filter((r) => r.status === 'draft').length,
        archived: all.filter((r) => r.status === 'archived').length
      }
    }
  } catch {
    ElMessage.error('获取Prompt列表失败')
  } finally {
    loading.value = false
  }
}

function typeLabel(t: string): string { return { detection: '检测', chat: '聊天', explanation: '风险解释' }[t] || t }
function typeTag(t: string): string { return { detection: 'primary', chat: 'success', explanation: 'warning' }[t] || 'info' }
function statusLabel(s: ContentStatus): string { return { draft: '草稿', published: '已发布', archived: '已下架' }[s] }

function handleSearch() { pagination.page = 1; fetchData() }
function handleReset() { filters.status = 'all'; filters.keyword = ''; pagination.page = 1; fetchData() }

function handleDetail(row: AiPrompt) { detailItem.value = row; detailVisible.value = true }

function handleCreate() {
  isCreating.value = true
  editForm.id = ''; editForm.name = ''; editForm.type = 'detection'
  editForm.fraudType = ''; editForm.systemPrompt = ''; editForm.userPromptTemplate = ''
  editForm.version = 'v1.0'; editForm.status = 'draft'
  editVisible.value = true
}

function handleEdit(row: AiPrompt) {
  isCreating.value = false
  editForm.id = row.id; editForm.name = row.name; editForm.type = row.type
  editForm.fraudType = row.fraudType || ''; editForm.systemPrompt = row.systemPrompt
  editForm.userPromptTemplate = row.userPromptTemplate
  editForm.version = row.version; editForm.status = row.status
  editVisible.value = true
}

async function handleSave() {
  if (!editForm.name || !editForm.systemPrompt) { ElMessage.warning('请填写名称和系统提示词'); return }
  editLoading.value = true
  try {
    const category = TYPE_TO_CATEGORY[editForm.type] || 'detect'
    const promptType = activeTab.value !== 'all' ? activeTab.value : 'text'
    const variables: Record<string, string> = {}
    if (editForm.fraudType) variables.fraudType = editForm.fraudType
    if (editForm.version) variables.version = editForm.version

    const params: Record<string, unknown> = {
      name: editForm.name,
      type: promptType,
      category,
      systemPrompt: editForm.systemPrompt,
      userPromptTemplate: editForm.userPromptTemplate,
      status: editForm.status,
    }
    if (Object.keys(variables).length > 0) params.variables = JSON.stringify(variables)

    if (isCreating.value) {
      await createPrompt(params)
      ElMessage.success('创建成功')
    } else {
      await updatePrompt(editForm.id, params)
      ElMessage.success('保存成功')
    }
    editVisible.value = false
    await fetchData()
  } catch {
    ElMessage.error(isCreating.value ? '创建失败' : '保存失败')
  } finally {
    editLoading.value = false
  }
}

async function handlePublish(row: AiPrompt) {
  const newStatus = row.status === 'draft' ? 'published' : 'archived'
  try {
    await updatePrompt(row.id, { status: newStatus })
    row.status = newStatus
    ElMessage.success(newStatus === 'published' ? '已发布' : '已下架')
  } catch { ElMessage.error('操作失败') }
}

async function handleDelete(row: AiPrompt) {
  try {
    await ElMessageBox.confirm(`确认删除「${row.name}」？`, '删除确认', { confirmButtonText: '确认', cancelButtonText: '取消', type: 'warning' })
    await deletePrompt(row.id)
    await fetchData()
    ElMessage.success('已删除')
  } catch { /* canceled or error */ }
}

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
        { label:'Prompt总数', icon:'📋', bg:'#eef4ff', fg:'#2868d8', val:stats.total },
        { label:'检测Prompt', icon:'🔍', bg:'#edf9f3', fg:'#22a56f', val:stats.detection },
        { label:'聊天Prompt', icon:'💬', bg:'#fff8ed', fg:'#f0a040', val:stats.chat },
        { label:'风险解释', icon:'🛡️', bg:'#f3f0ff', fg:'#7c5cf0', val:stats.explanation }
      ]" :key="s.label">
        <div class="stat-icon" :style="{ background:s.bg, color:s.fg }">{{ s.icon }}</div>
        <div class="stat-body"><div class="stat-label">{{ s.label }}</div><div class="stat-value">{{ s.val }}</div></div>
      </div>
    </div>

    <div class="filter-bar">
      <el-select v-model="filters.status" placeholder="状态" clearable class="filter-item" @change="handleSearch">
        <el-option label="全部" value="all" /><el-option label="已发布" value="published" /><el-option label="草稿" value="draft" /><el-option label="已下架" value="archived" />
      </el-select>
      <el-input v-model="filters.keyword" placeholder="搜索名称/内容" clearable class="filter-search" :prefix-icon="Search" @clear="handleSearch" @keyup.enter="handleSearch" />
      <el-button type="primary" :icon="Search" @click="handleSearch">搜索</el-button>
      <el-button :icon="Refresh" @click="handleReset">重置</el-button>
      <div class="filter-spacer"></div>
      <el-button type="primary" :icon="Upload" @click="handleCreate">新建Prompt</el-button>
    </div>

    <div class="table-card" v-loading="loading">
      <el-table :data="list" stripe>
        <el-table-column label="Prompt名称" min-width="180"><template #default="{ row }"><span class="link" @click="handleDetail(row)">{{ row.name }}</span></template></el-table-column>
        <el-table-column label="类型" width="100"><template #default="{ row }"><el-tag size="small" :type="typeTag(row.type)">{{ typeLabel(row.type) }}</el-tag></template></el-table-column>
        <el-table-column label="适用诈骗类型" width="120"><template #default="{ row }"><span class="sub-text">{{ row.fraudType || '—' }}</span></template></el-table-column>
        <el-table-column label="版本" width="80"><template #default="{ row }"><el-tag size="small" type="info">{{ row.version }}</el-tag></template></el-table-column>
        <el-table-column label="状态" width="80"><template #default="{ row }"><el-tag size="small" :type="row.status==='published'?'success':row.status==='draft'?'info':'warning'">{{ statusLabel(row.status) }}</el-tag></template></el-table-column>
        <el-table-column label="调用次数" width="100"><template #default="{ row }"><span v-if="row.results !== undefined">{{ row.results.toLocaleString() }}</span><span v-else class="sub-text">—</span></template></el-table-column>
        <el-table-column label="更新时间" width="125"><template #default="{ row }"><span class="sub-text">{{ row.updatedAt }}</span></template></el-table-column>
        <el-table-column label="操作" width="240" fixed="right">
          <template #default="{ row }">
            <el-button size="small" type="primary" link :icon="View" @click="handleDetail(row)">详情</el-button>
            <el-button size="small" type="primary" link :icon="Edit" @click="handleEdit(row)">编辑</el-button>
            <el-button v-if="row.status==='draft'" size="small" type="success" link :icon="Upload" @click="handlePublish(row)">发布</el-button>
            <el-button v-if="row.status==='published'" size="small" type="warning" link @click="handlePublish(row)">下架</el-button>
            <el-button size="small" type="danger" link :icon="Delete" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <div class="pagination-wrap">
        <el-pagination v-model:current-page="pagination.page" v-model:page-size="pagination.pageSize" :page-sizes="[10,15,20]" :total="pagination.total" layout="total, sizes, prev, pager, next" background @current-change="fetchData" @size-change="fetchData" />
      </div>
    </div>

    <!-- 详情弹窗 -->
    <el-dialog v-model="detailVisible" title="Prompt 详情" width="700px">
      <template v-if="detailItem">
        <div class="pd">
          <h2 class="pd-title">{{ detailItem.name }} <el-tag size="small" :type="typeTag(detailItem.type)">{{ typeLabel(detailItem.type) }}</el-tag> <el-tag size="small" type="info">{{ detailItem.version }}</el-tag></h2>
          <div class="pd-block"><div class="pd-label">🤖 System Prompt</div><pre class="pd-text">{{ detailItem.systemPrompt }}</pre></div>
          <div class="pd-block"><div class="pd-label">👤 User Prompt 模板</div><pre class="pd-text">{{ detailItem.userPromptTemplate }}</pre></div>
          <div class="pd-meta">
            <div class="pdm"><span class="pdm-l">ID</span><span class="pdm-v mono">{{ detailItem.id }}</span></div>
            <div class="pdm"><span class="pdm-l">更新</span><span class="pdm-v">{{ detailItem.updatedAt }}</span></div>
            <div class="pdm" v-if="detailItem.results !== undefined"><span class="pdm-l">调用</span><span class="pdm-v">{{ detailItem.results.toLocaleString() }}</span></div>
          </div>
        </div>
      </template>
      <template #footer><el-button @click="detailVisible = false">关闭</el-button><el-button v-if="detailItem" type="primary" @click="detailVisible = false; handleEdit(detailItem!)">编辑</el-button></template>
    </el-dialog>

    <!-- 编辑弹窗 -->
    <el-dialog v-model="editVisible" :title="isCreating ? '新建 Prompt' : '编辑 Prompt'" width="720px" :close-on-click-modal="false" destroy-on-close>
      <el-form :model="editForm" label-position="top" class="edit-form">
        <el-row :gutter="16">
          <el-col :span="12"><el-form-item label="名称" required><el-input v-model="editForm.name" placeholder="Prompt 名称" /></el-form-item></el-col>
          <el-col :span="8"><el-form-item label="类型" required>
            <el-select v-model="editForm.type" style="width:100%"><el-option label="检测Prompt" value="detection" /><el-option label="聊天Prompt" value="chat" /><el-option label="风险解释Prompt" value="explanation" /></el-select>
          </el-form-item></el-col>
          <el-col :span="4"><el-form-item label="版本"><el-input v-model="editForm.version" placeholder="v1.0" /></el-form-item></el-col>
        </el-row>
        <el-form-item v-if="editForm.type === 'detection'" label="适用诈骗类型"><el-input v-model="editForm.fraudType" placeholder="如：通用 / 冒充客服 / 虚假投资（留空表示通用）" /></el-form-item>
        <el-form-item label="System Prompt" required><el-input v-model="editForm.systemPrompt" type="textarea" :rows="6" placeholder="系统级提示词，定义模型的行为和角色" /></el-form-item>
        <el-form-item label="User Prompt 模板"><el-input v-model="editForm.userPromptTemplate" type="textarea" :rows="4" placeholder="用户提示词模板，可使用 {content} {question} 等占位符" /></el-form-item>
        <el-form-item label="状态"><el-radio-group v-model="editForm.status"><el-radio-button value="draft">草稿</el-radio-button><el-radio-button value="published">已发布</el-radio-button><el-radio-button value="archived">已下架</el-radio-button></el-radio-group></el-form-item>
      </el-form>
      <template #footer><el-button @click="editVisible = false">取消</el-button><el-button type="primary" :loading="editLoading" @click="handleSave">保存</el-button></template>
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
.filter-item { width: 110px; }
.filter-search { width: 220px; }
.filter-spacer { flex: 1; }
.table-card { background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); overflow: hidden; }
.link { color: var(--color-primary); cursor: pointer; font-weight: 500; }
.link:hover { text-decoration: underline; }
.sub-text { font-size: 13px; color: var(--text-secondary); }
.pagination-wrap { display: flex; justify-content: flex-end; padding: 14px 20px; border-top: 1px solid var(--border-light); }

/* 详情 */
.pd { max-height: 60vh; overflow-y: auto; }
.pd-title { font-size: 17px; font-weight: 700; color: var(--text-primary); margin: 0 0 16px; display: flex; align-items: center; gap: 8px; }
.pd-block { margin-bottom: 14px; }
.pd-label { font-size: 14px; font-weight: 600; color: var(--text-primary); margin-bottom: 8px; }
.pd-text { font-size: 13px; color: var(--text-regular); line-height: 1.7; white-space: pre-wrap; background: var(--bg-hover); border: 1px solid var(--border-light); border-radius: var(--radius-sm); padding: 14px 16px; margin: 0; font-family: inherit; }
.pd-meta { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 12px; }
.pdm { background: var(--bg-hover); border-radius: var(--radius-sm); padding: 10px 14px; display: flex; flex-direction: column; gap: 4px; }
.pdm-l { font-size: 12px; color: var(--text-secondary); }
.pdm-v { font-size: 14px; font-weight: 600; color: var(--text-primary); }
.mono { font-family: 'SF Mono','Menlo',monospace; font-size: 13px; }

/* 编辑 */
.edit-form { padding: 4px 0; }
</style>
