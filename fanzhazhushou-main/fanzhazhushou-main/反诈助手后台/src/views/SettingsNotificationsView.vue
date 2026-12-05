<script setup lang="ts">
/* ============================================================
   SettingsNotificationsView — 系统管理 · 消息通知
   数据来源: GET/PUT /admin/notifications → sys_notification_templates
   ============================================================ */

import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Refresh } from '@element-plus/icons-vue'
import { fetchNotifications, updateNotification } from '../api/settings'

const activeTab = ref('templates')

const typeLabel: Record<string, string> = { sms: '短信', wechat: '微信', app_push: 'App推送', email: '邮件' }
const typeTag: Record<string, string> = { sms: 'warning', wechat: 'success', app_push: '', email: 'info' }

const loading = ref(false)
const list = ref<Record<string, unknown>[]>([])
const pagination = reactive({ page: 1, pageSize: 10, total: 0 })
const filters = reactive({ type: 'all' as string, status: 'all' as string })

async function fetchData() {
  loading.value = true
  try {
    const params: Record<string, unknown> = { page: pagination.page, pageSize: pagination.pageSize }
    if (filters.type !== 'all') params.type = filters.type
    if (filters.status !== 'all') params.status = filters.status
    const res = await fetchNotifications(params)
    if (res.data) {
      list.value = (res.data.list || []) as Record<string, unknown>[]
      pagination.total = res.data.total as number
    }
  } catch { ElMessage.error('获取通知模板失败') }
  finally { loading.value = false }
}

async function handleToggle(row: Record<string, unknown>) {
  const newStatus = row.status === 'active' ? 'disabled' : 'active'
  try {
    await updateNotification(row.id as string, newStatus)
    row.status = newStatus
    ElMessage.success(newStatus === 'active' ? `已启用: ${row.name}` : `已禁用: ${row.name}`)
  } catch { ElMessage.error('操作失败') }
}

function handleSearch() { pagination.page = 1; fetchData() }

onMounted(() => fetchData())
</script>

<template>
  <div class="page">
    <!-- 统计卡片 -->
    <div class="stat-row">
      <div class="stat-card" v-for="s in [
        { label:'模板总数', icon:'📋', val:pagination.total },
        { label:'已启用', icon:'✅', val:list.filter(t=>t.status==='active').length },
        { label:'已禁用', icon:'⏸️', val:list.filter(t=>t.status==='disabled').length },
        { label:'类型数', icon:'📂', val:new Set(list.map(t=>t.type)).size }
      ]" :key="s.label">
        <div class="stat-icon">{{ s.icon }}</div>
        <div class="stat-body"><div class="stat-label">{{ s.label }}</div><div class="stat-value">{{ s.val }}</div></div>
      </div>
    </div>

    <!-- Tab -->
    <div class="tab-bar">
      <button v-for="t in [{key:'templates',label:'通知模板'}]" :key="t.key" class="tab-btn" :class="{ active: activeTab === t.key }" @click="activeTab = t.key">{{ t.label }}</button>
    </div>

    <!-- 筛选 -->
    <div class="filter-bar" v-if="activeTab === 'templates'">
      <el-select v-model="filters.type" placeholder="类型" clearable class="filter-item" @change="handleSearch">
        <el-option label="全部类型" value="all" />
        <el-option v-for="(label,key) in typeLabel" :key="key" :label="label" :value="key" />
      </el-select>
      <el-select v-model="filters.status" placeholder="状态" clearable class="filter-item" @change="handleSearch">
        <el-option label="全部状态" value="all" /><el-option label="已启用" value="active" /><el-option label="已禁用" value="disabled" />
      </el-select>
      <el-button :icon="Refresh" @click="filters.type='all';filters.status='all';handleSearch()">刷新</el-button>
    </div>

    <!-- 通知模板 -->
    <div class="table-card" v-loading="loading">
      <el-table :data="list" stripe>
        <el-table-column label="模板名称" min-width="180"><template #default="{ row }"><span>{{ row.name }}</span></template></el-table-column>
        <el-table-column label="类型" width="80"><template #default="{ row }"><el-tag size="small" :type="typeTag[row.type as string]">{{ typeLabel[row.type as string] || row.type }}</el-tag></template></el-table-column>
        <el-table-column label="标题模板" min-width="180" show-overflow-tooltip><template #default="{ row }"><span class="sub-text">{{ row.titleTemplate || '—' }}</span></template></el-table-column>
        <el-table-column label="状态" width="80"><template #default="{ row }">
          <el-switch :model-value="row.status==='active'" size="small" @change="handleToggle(row)" />
        </template></el-table-column>
        <el-table-column label="创建时间" width="120"><template #default="{ row }"><span class="sub-text">{{ (row.createdAt as string || '').slice(0, 10) }}</span></template></el-table-column>
      </el-table>
      <div class="pagination-wrap">
        <el-pagination v-model:current-page="pagination.page" v-model:page-size="pagination.pageSize" :page-sizes="[10,15,20]" :total="pagination.total" layout="total, sizes, prev, pager, next" background @current-change="fetchData" @size-change="fetchData" />
      </div>
    </div>
  </div>
</template>

<style scoped>
.page { display: flex; flex-direction: column; gap: 16px; }
.stat-row { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; }
.stat-card { background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); padding: 16px 20px; display: flex; align-items: center; gap: 14px; }
.stat-icon { font-size: 28px; }
.stat-label { font-size: 13px; color: var(--text-secondary); }
.stat-value { font-size: 24px; font-weight: 700; color: var(--text-primary); }
.tab-bar { display: flex; gap: 4px; background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); padding: 6px; }
.tab-btn { padding: 10px 20px; border: none; border-radius: var(--radius-md); background: transparent; color: var(--text-secondary); font-size: 13px; cursor: pointer; transition: all 0.15s; flex: 1; text-align: center; }
.tab-btn:hover { background: var(--bg-hover); color: var(--text-primary); }
.tab-btn.active { background: var(--color-primary); color: #fff; font-weight: 600; }
.filter-bar { background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); padding: 16px 20px; display: flex; align-items: center; gap: 12px; }
.filter-item { width: 130px; }
.table-card { background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); overflow: hidden; }
.sub-text { font-size: 13px; color: var(--text-secondary); }
.pagination-wrap { display: flex; justify-content: flex-end; padding: 14px 20px; border-top: 1px solid var(--border-light); }
</style>
