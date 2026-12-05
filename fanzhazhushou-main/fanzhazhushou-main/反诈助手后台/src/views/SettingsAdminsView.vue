<script setup lang="ts">
/* ============================================================
   SettingsAdminsView — 系统管理 · 管理员管理
   数据来源: GET/POST/PUT /admin/admins → sys_admin_users
   ============================================================ */

import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Refresh, Plus, Edit, Delete } from '@element-plus/icons-vue'
import { fetchAdmins, createAdmin, updateAdmin } from '../api/settings'

const loading = ref(false)

const roleLabel: Record<string, string> = { super_admin: '超级管理员', admin: '管理员', operator: '运营人员', viewer: '观察员' }
const roleTagType: Record<string, string> = { super_admin: 'danger', admin: 'warning', operator: 'primary', viewer: 'info' }

const filters = reactive({ keyword: '', role: 'all' as string, status: 'all' as string })
const pagination = reactive({ page: 1, pageSize: 10, total: 0 })
const list = ref<Record<string, unknown>[]>([])

async function fetchData() {
  loading.value = true
  try {
    const params: Record<string, unknown> = { page: pagination.page, pageSize: pagination.pageSize }
    if (filters.role !== 'all') params.role = filters.role
    if (filters.status !== 'all') params.status = filters.status
    if (filters.keyword) params.keyword = filters.keyword
    const res = await fetchAdmins(params)
    if (res.data) {
      list.value = (res.data.list || []) as Record<string, unknown>[]
      pagination.total = res.data.total as number
    }
  } catch { ElMessage.error('获取管理员列表失败') }
  finally { loading.value = false }
}

function handleSearch() { pagination.page = 1; fetchData() }
function handleReset() { filters.keyword = ''; filters.role = 'all'; filters.status = 'all'; handleSearch() }

/* ---- 新建/编辑 ---- */
const dialogVisible = ref(false)
const dialogTitle = ref('新建管理员')
const isEdit = ref(false)
const formData = reactive({ id: '', username: '', nickname: '', role: 'operator', password: '' })

function handleCreate() { isEdit.value = false; dialogTitle.value = '新建管理员'; resetForm(); dialogVisible.value = true }
function handleEdit(row: Record<string, unknown>) {
  isEdit.value = true; dialogTitle.value = '编辑管理员'
  formData.id = row.id as string; formData.username = row.username as string; formData.nickname = row.nickname as string; formData.role = row.role as string; formData.password = ''
  dialogVisible.value = true
}
async function handleDelete(row: Record<string, unknown>) {
  try {
    await ElMessageBox.confirm(`确定删除管理员「${row.nickname}」？`, '确认删除', { type: 'warning' })
    await updateAdmin(row.id as string, { status: 'disabled' })
    ElMessage.success('已禁用'); fetchData()
  } catch { /* 取消 */ }
}
async function handleSave() {
  if (!formData.username || !formData.nickname) { ElMessage.warning('请填写必要信息'); return }
  try {
    if (isEdit.value) {
      const params: Record<string, unknown> = { nickname: formData.nickname, role: formData.role }
      if (formData.password) params.password = formData.password
      await updateAdmin(formData.id, params)
    } else {
      await createAdmin(formData.username, formData.password || 'Admin@123', formData.nickname, formData.role)
    }
    ElMessage.success(isEdit.value ? '已更新' : '已创建')
    dialogVisible.value = false; fetchData()
  } catch { ElMessage.error('操作失败') }
}
async function handleToggle(row: Record<string, unknown>) {
  const newStatus = row.status === 'active' ? 'disabled' : 'active'
  try {
    await updateAdmin(row.id as string, { status: newStatus })
    row.status = newStatus
    ElMessage.success(newStatus === 'active' ? `已启用: ${row.nickname}` : `已禁用: ${row.nickname}`)
  } catch { ElMessage.error('操作失败') }
}
function resetForm() { formData.id = ''; formData.username = ''; formData.nickname = ''; formData.role = 'operator'; formData.password = '' }

onMounted(() => fetchData())
</script>

<template>
  <div class="page">
    <div class="filter-bar">
      <el-select v-model="filters.role" class="filter-item" @change="handleSearch">
        <el-option label="全部角色" value="all" />
        <el-option v-for="(label,key) in roleLabel" :key="key" :label="label" :value="key" />
      </el-select>
      <el-select v-model="filters.status" class="filter-item" @change="handleSearch">
        <el-option label="全部状态" value="all" /><el-option label="正常" value="active" /><el-option label="已禁用" value="disabled" />
      </el-select>
      <el-input v-model="filters.keyword" placeholder="搜索账号/姓名" clearable class="filter-search" :prefix-icon="Search" @clear="handleSearch" @keyup.enter="handleSearch" />
      <el-button type="primary" :icon="Search" @click="handleSearch">搜索</el-button>
      <el-button :icon="Refresh" @click="handleReset">重置</el-button>
      <div class="filter-spacer"></div>
      <el-button type="primary" :icon="Plus" @click="handleCreate">新建管理员</el-button>
    </div>

    <div class="table-card" v-loading="loading">
      <el-table :data="list" stripe>
        <el-table-column label="账号" width="120"><template #default="{ row }"><span class="mono">{{ row.username }}</span></template></el-table-column>
        <el-table-column label="姓名" width="100"><template #default="{ row }"><span class="link" @click="handleEdit(row)">{{ row.nickname }}</span></template></el-table-column>
        <el-table-column label="角色" width="120"><template #default="{ row }"><el-tag size="small" :type="roleTagType[row.role as string]">{{ roleLabel[row.role as string] }}</el-tag></template></el-table-column>
        <el-table-column label="状态" width="80"><template #default="{ row }"><el-switch :model-value="row.status==='active'" size="small" @change="handleToggle(row)" /></template></el-table-column>
        <el-table-column prop="lastLoginAt" label="最后登录" width="165"><template #default="{ row }"><span class="sub-text">{{ (row.lastLoginAt as string || '').slice(0, 16) }}</span></template></el-table-column>
        <el-table-column label="创建时间" width="120"><template #default="{ row }"><span class="sub-text">{{ (row.createdAt as string || '').slice(0, 10) }}</span></template></el-table-column>
        <el-table-column label="操作" width="130">
          <template #default="{ row }">
            <el-button size="small" type="primary" link :icon="Edit" @click="handleEdit(row)">编辑</el-button>
            <el-button size="small" type="danger" link :icon="Delete" @click="handleDelete(row)" :disabled="row.role==='super_admin'">禁用</el-button>
          </template>
        </el-table-column>
      </el-table>
      <div class="pagination-wrap">
        <el-pagination v-model:current-page="pagination.page" v-model:page-size="pagination.pageSize" :page-sizes="[10,15,20]" :total="pagination.total" layout="total, sizes, prev, pager, next" background @current-change="fetchData" @size-change="fetchData" />
      </div>
    </div>

    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="520px" destroy-on-close>
      <el-form :model="formData" label-width="80px">
        <el-form-item label="账号" required><el-input v-model="formData.username" placeholder="登录账号" :disabled="isEdit" /></el-form-item>
        <el-form-item label="姓名" required><el-input v-model="formData.nickname" placeholder="显示名称" /></el-form-item>
        <el-form-item label="角色" required>
          <el-select v-model="formData.role" class="w-full">
            <el-option v-for="(label,key) in roleLabel" :key="key" :label="label" :value="key" :disabled="key==='super_admin'" />
          </el-select>
        </el-form-item>
        <el-form-item :label="isEdit ? '新密码(留空不修改)' : '密码'"><el-input v-model="formData.password" type="password" placeholder="登录密码" show-password /></el-form-item>
      </el-form>
      <template #footer><el-button @click="dialogVisible = false">取消</el-button><el-button type="primary" @click="handleSave">保存</el-button></template>
    </el-dialog>
  </div>
</template>

<style scoped>
.page { display: flex; flex-direction: column; gap: 16px; }
.filter-bar { background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); padding: 16px 20px; display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
.filter-item { width: 140px; }
.filter-search { width: 220px; }
.filter-spacer { flex: 1; }
.table-card { background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); overflow: hidden; }
.link { color: var(--color-primary); cursor: pointer; font-weight: 500; }
.link:hover { text-decoration: underline; }
.mono { font-family: 'SF Mono','Menlo',monospace; font-size: 13px; color: var(--text-secondary); }
.sub-text { font-size: 13px; color: var(--text-secondary); }
.pagination-wrap { display: flex; justify-content: flex-end; padding: 14px 20px; border-top: 1px solid var(--border-light); }
.w-full { width: 100%; }
</style>
