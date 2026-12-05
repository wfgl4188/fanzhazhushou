<script setup lang="ts">
/* ============================================================
   UserTagsView — 用户标签管理
   数据来源: GET/POST/PUT/DELETE /admin/users/tags
   ============================================================ */

import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Refresh, Plus, Edit, Delete } from '@element-plus/icons-vue'
import { fetchTags, createTag, updateTag, deleteTag } from '../api/userTags'
import type { UserTagItem } from '../api/userTags'

const loading = ref(false)
const activeCategory = ref('all')
const CATEGORY_TABS = [
  { key: 'all', label: '全部标签', icon: '🏷️' },
  { key: 'system', label: '系统标签', icon: '⚙️' },
  { key: 'manual', label: '手动标签', icon: '✋' },
  { key: 'auto', label: '自动标签', icon: '🤖' },
]
const CATEGORY_LABEL: Record<string, string> = { system: '系统', manual: '手动', auto: '自动' }
const CATEGORY_TAG: Record<string, string> = { system: '', manual: 'primary', auto: 'success' }

const PRESET_COLORS = ['#2868d8', '#22a56f', '#e54545', '#f0a040', '#7c5cf0', '#e5458f', '#00b4d8', '#e9c46a', '#2a9d8f', '#6c757d']

/* ---- 统计 ---- */
const stats = ref({ total: 0, active: 0, userCount: 0, system: 0 })

/* ---- 筛选分页 ---- */
const filters = reactive({ keyword: '', status: 'all' as string })
const pagination = reactive({ page: 1, pageSize: 10, total: 0 })
const list = ref<UserTagItem[]>([])

/* ---- 编辑弹窗 ---- */
const dialogVisible = ref(false)
const dialogTitle = ref('新建标签')
const isEdit = ref(false)
const editLoading = ref(false)
const formData = reactive({ id: '', name: '', color: '#2868d8', category: 'manual', description: '', status: 'active' })

async function fetchData() {
  loading.value = true
  try {
    const params: Record<string, unknown> = { page: pagination.page, pageSize: pagination.pageSize }
    if (activeCategory.value !== 'all') params.category = activeCategory.value
    if (filters.status !== 'all') params.status = filters.status
    const res = await fetchTags(params)
    if (res.data) {
      list.value = (res.data.list || []) as UserTagItem[]
      pagination.total = res.data.total as number
      const all = list.value
      stats.value = {
        total: res.data.total as number,
        active: all.filter(t => t.status === 'active').length,
        userCount: all.reduce((s, t) => s + (t.userCount || 0), 0),
        system: all.filter(t => t.category === 'system').length,
      }
    }
  } catch { ElMessage.error('获取标签列表失败') }
  finally { loading.value = false }
}

function handleSearch() { pagination.page = 1; fetchData() }
function handleReset() { filters.keyword = ''; filters.status = 'all'; activeCategory.value = 'all'; handleSearch() }

/* ---- CRUD ---- */
function handleCreate() {
  isEdit.value = false; dialogTitle.value = '新建标签'
  formData.id = ''; formData.name = ''; formData.color = '#2868d8'
  formData.category = 'manual'; formData.description = ''; formData.status = 'active'
  dialogVisible.value = true
}

function handleEdit(row: UserTagItem) {
  isEdit.value = true; dialogTitle.value = '编辑标签'
  formData.id = row.id; formData.name = row.name; formData.color = row.color
  formData.category = row.category; formData.description = row.description || ''
  formData.status = row.status
  dialogVisible.value = true
}

async function handleSave() {
  if (!formData.name.trim()) { ElMessage.warning('请填写标签名称'); return }
  editLoading.value = true
  try {
    const params: Record<string, unknown> = {
      name: formData.name.trim(), color: formData.color,
      category: formData.category, description: formData.description || undefined,
    }
    if (isEdit.value) {
      params.status = formData.status
      await updateTag(formData.id, { ...params })
      ElMessage.success('已更新')
    } else {
      await createTag(params)
      ElMessage.success('已创建')
    }
    dialogVisible.value = false
    fetchData()
  } catch { ElMessage.error('操作失败') }
  finally { editLoading.value = false }
}

async function handleDelete(row: UserTagItem) {
  try {
    await ElMessageBox.confirm(`确认删除标签「${row.name}」？关联关系将一并清除。`, '删除确认', { type: 'warning' })
    await deleteTag(row.id)
    ElMessage.success('已删除')
    fetchData()
  } catch { /* */ }
}

onMounted(() => fetchData())
</script>

<template>
  <div class="page">
    <!-- 标签分类 Tab -->
    <div class="tab-bar">
      <button v-for="t in CATEGORY_TABS" :key="t.key" class="tab-btn" :class="{ active: activeCategory === t.key }" @click="activeCategory = t.key; handleSearch()">
        <span class="tab-icon">{{ t.icon }}</span> {{ t.label }}
      </button>
    </div>

    <!-- 统计卡 -->
    <div class="stat-row">
      <div class="stat-card" v-for="s in [
        { label:'标签总数', value:stats.total, icon:'🏷️', bg:'#eef4ff', fg:'#2868d8' },
        { label:'已启用', value:stats.active, icon:'✅', bg:'#edf9f3', fg:'#22a56f' },
        { label:'覆盖用户', value:stats.userCount, icon:'👥', bg:'#f3f0ff', fg:'#7c5cf0' },
        { label:'系统标签', value:stats.system, icon:'⚙️', bg:'#fff8ed', fg:'#f0a040' }
      ]" :key="s.label">
        <div class="stat-icon" :style="{ background: s.bg, color: s.fg }">{{ s.icon }}</div>
        <div class="stat-body"><div class="stat-label">{{ s.label }}</div><div class="stat-value">{{ s.value.toLocaleString() }}</div></div>
      </div>
    </div>

    <!-- 筛选 -->
    <div class="filter-bar">
      <el-select v-model="filters.status" placeholder="状态" clearable class="filter-item" @change="handleSearch">
        <el-option label="全部" value="all" /><el-option label="已启用" value="active" /><el-option label="已禁用" value="disabled" />
      </el-select>
      <el-input v-model="filters.keyword" placeholder="搜索标签名称" clearable class="filter-search" :prefix-icon="Search" @clear="handleSearch" @keyup.enter="handleSearch" />
      <el-button type="primary" :icon="Search" @click="handleSearch">搜索</el-button>
      <el-button :icon="Refresh" @click="handleReset">重置</el-button>
      <div class="filter-spacer"></div>
      <el-button type="primary" :icon="Plus" @click="handleCreate">新建标签</el-button>
    </div>

    <!-- 表格 -->
    <div class="table-card" v-loading="loading">
      <el-table :data="list" stripe>
        <el-table-column label="标签名称" min-width="160">
          <template #default="{ row }">
            <div class="tag-name-cell">
              <span class="tag-dot" :style="{ background: row.color }"></span>
              <span class="tag-name">{{ row.name }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="分类" width="90">
          <template #default="{ row }"><el-tag size="small" :type="CATEGORY_TAG[row.category] || 'info'">{{ CATEGORY_LABEL[row.category] || row.category }}</el-tag></template>
        </el-table-column>
        <el-table-column label="描述" min-width="160" show-overflow-tooltip>
          <template #default="{ row }"><span class="sub-text">{{ row.description || '—' }}</span></template>
        </el-table-column>
        <el-table-column label="覆盖用户" width="100" align="center">
          <template #default="{ row }"><span class="user-count">{{ row.userCount.toLocaleString() }}</span></template>
        </el-table-column>
        <el-table-column label="状态" width="80">
          <template #default="{ row }">
            <el-tag size="small" :type="row.status === 'active' ? 'success' : 'info'">{{ row.status === 'active' ? '启用' : '禁用' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="创建时间" width="110">
          <template #default="{ row }"><span class="sub-text">{{ (row.createdAt || '').slice(0, 10) }}</span></template>
        </el-table-column>
        <el-table-column label="操作" width="130" fixed="right">
          <template #default="{ row }">
            <el-button size="small" type="primary" link :icon="Edit" @click="handleEdit(row)">编辑</el-button>
            <el-button size="small" type="danger" link :icon="Delete" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <div class="pagination-wrap">
        <el-pagination v-model:current-page="pagination.page" v-model:page-size="pagination.pageSize" :page-sizes="[10,15,20]" :total="pagination.total" layout="total, sizes, prev, pager, next" background @current-change="fetchData" @size-change="fetchData" />
      </div>
    </div>

    <!-- 编辑弹窗 -->
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="500px" destroy-on-close>
      <el-form :model="formData" label-width="60px">
        <el-form-item label="名称" required><el-input v-model="formData.name" placeholder="标签名称" maxlength="20" /></el-form-item>
        <el-form-item label="分类">
          <el-radio-group v-model="formData.category">
            <el-radio-button value="manual">手动</el-radio-button>
            <el-radio-button value="auto">自动</el-radio-button>
            <el-radio-button value="system">系统</el-radio-button>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="颜色">
          <div class="color-picker-row">
            <button v-for="c in PRESET_COLORS" :key="c" class="color-chip" :class="{ active: formData.color === c }" :style="{ background: c }" @click="formData.color = c" />
            <el-color-picker v-model="formData.color" size="small" :predefine="PRESET_COLORS" />
          </div>
        </el-form-item>
        <el-form-item label="描述"><el-input v-model="formData.description" type="textarea" :rows="2" placeholder="标签说明" /></el-form-item>
        <el-form-item v-if="isEdit" label="状态">
          <el-switch v-model="formData.status" active-value="active" inactive-value="disabled" active-text="启用" inactive-text="禁用" />
        </el-form-item>
      </el-form>
      <template #footer><el-button @click="dialogVisible = false">取消</el-button><el-button type="primary" :loading="editLoading" @click="handleSave">保存</el-button></template>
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

.stat-row { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; }
.stat-card { background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); padding: 16px 20px; display: flex; align-items: center; gap: 14px; }
.stat-icon { width: 42px; height: 42px; border-radius: var(--radius-md); display: flex; align-items: center; justify-content: center; font-size: 20px; flex-shrink: 0; }
.stat-label { font-size: 13px; color: var(--text-secondary); }
.stat-value { font-size: 24px; font-weight: 700; color: var(--text-primary); }

.filter-bar { background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); padding: 16px 20px; display: flex; align-items: center; gap: 12px; }
.filter-item { width: 110px; }
.filter-search { width: 200px; }
.filter-spacer { flex: 1; }

.table-card { background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); overflow: hidden; }
.sub-text { font-size: 13px; color: var(--text-secondary); }
.user-count { font-weight: 600; color: var(--text-primary); }
.tag-name-cell { display: flex; align-items: center; gap: 8px; }
.tag-dot { width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0; }
.tag-name { font-weight: 500; }
.pagination-wrap { display: flex; justify-content: flex-end; padding: 14px 20px; border-top: 1px solid var(--border-light); }

.color-picker-row { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
.color-chip { width: 24px; height: 24px; border-radius: 6px; border: 2px solid transparent; cursor: pointer; padding: 0; transition: border-color 0.15s; }
.color-chip.active { border-color: var(--color-primary); box-shadow: 0 0 0 1px #fff inset; }
</style>
