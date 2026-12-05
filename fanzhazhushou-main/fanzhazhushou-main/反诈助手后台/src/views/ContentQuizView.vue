<script setup lang="ts">
/* ============================================================
   ContentQuizView — 内容运营 · 答题题库
   数据来源: GET/POST/PUT/DELETE /admin/quizzes → cms_quizzes
   ============================================================ */

import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Refresh, Plus, Edit, Delete } from '@element-plus/icons-vue'
import { fetchQuizzes, createQuiz, updateQuiz, deleteQuiz } from '../api/content'

const loading = ref(false)

/* ---- Tab 分类 (quizzes 无独立分类，按关联课程区分) ---- */
const activeCategory = ref('全部')
const categories = ref<string[]>(['全部'])

/* ---- 筛选分页 ---- */
const filters = reactive({ keyword: '', courseId: '' as string })
const pagination = reactive({ page: 1, pageSize: 10, total: 0 })
const list = ref<Record<string, unknown>[]>([])

const diffLabel: Record<string, string> = { easy: '简单', medium: '中等', hard: '困难' }
const diffTagType: Record<string, string> = { easy: 'success', medium: 'warning', hard: 'danger' }

async function fetchData() {
  loading.value = true
  try {
    const params: Record<string, unknown> = { page: pagination.page, pageSize: pagination.pageSize }
    if (filters.keyword) params.keyword = filters.keyword
    if (filters.courseId) params.courseId = filters.courseId
    const res = await fetchQuizzes(params)
    if (res.data) {
      list.value = (res.data.list || []) as Record<string, unknown>[]
      pagination.total = res.data.total as number
    }
  } catch { ElMessage.error('获取题库失败') }
  finally { loading.value = false }
}

function handleSearch() { pagination.page = 1; fetchData() }
function handleReset() { filters.keyword = ''; filters.courseId = ''; activeCategory.value = '全部'; handleSearch() }

/* ---- 新建/编辑 ---- */
const dialogVisible = ref(false)
const dialogTitle = ref('新增题目')
const isEdit = ref(false)
const formData = reactive({
  id: '', courseId: '', question: '', options: ['', '', '', ''],
  correctIndex: 0, explanation: '', sortOrder: 0
})

function handleCreate() { isEdit.value = false; dialogTitle.value = '新增题目'; resetForm(); dialogVisible.value = true }
function handleEdit(row: Record<string, unknown>) {
  isEdit.value = true; dialogTitle.value = '编辑题目'
  formData.id = row.id as string; formData.courseId = (row.courseId as string) || ''
  formData.question = row.question as string
  formData.options = (row.options as string[]) || ['', '', '', '']
  formData.correctIndex = row.correctIndex as number
  formData.explanation = (row.explanation as string) || ''
  formData.sortOrder = (row.sortOrder as number) || 0
  dialogVisible.value = true
}
async function handleDelete(row: Record<string, unknown>) {
  try {
    await ElMessageBox.confirm(`确定删除题目「${(row.question as string).slice(0, 30)}...」？`, '确认删除', { type: 'warning' })
    await deleteQuiz(row.id as string)
    ElMessage.success('已删除'); fetchData()
  } catch { /* 取消 */ }
}
async function handleSave() {
  if (!formData.question || !formData.options[0]) { ElMessage.warning('请填写题目和至少一个选项'); return }
  try {
    const payload = {
      courseId: parseInt(formData.courseId) || 1,
      question: formData.question,
      options: formData.options.filter(o => o),
      correctIndex: formData.correctIndex,
      explanation: formData.explanation,
      sortOrder: formData.sortOrder,
    }
    if (isEdit.value) {
      await updateQuiz(formData.id, payload)
    } else {
      await createQuiz(payload)
    }
    ElMessage.success(isEdit.value ? '已更新' : '已创建')
    dialogVisible.value = false; fetchData()
  } catch { ElMessage.error('操作失败') }
}

function handleAddOption() { formData.options.push('') }
function handleRemoveOption(idx: number) { if (formData.options.length > 2) formData.options.splice(idx, 1) }

function resetForm() {
  formData.id = ''; formData.courseId = ''; formData.question = ''
  formData.options = ['', '', '', '']; formData.correctIndex = 0
  formData.explanation = ''; formData.sortOrder = 0
}

onMounted(() => fetchData())
</script>

<template>
  <div class="page">
    <!-- 统计卡 -->
    <div class="stat-row">
      <div class="stat-card" v-for="s in [
        { label:'题目总数', value:pagination.total, icon:'📝', bg:'#eef4ff', fg:'#2868d8' },
        { label:'当前页', value:list.length, icon:'📋', bg:'#edf9f3', fg:'#22a56f' },
        { label:'选项平均', value:list.length ? Math.round(list.reduce((s,r)=>(s+((r.options as any[])?.length||0)),0)/list.length*10)/10 : 0, unit:'个', icon:'📊', bg:'#f3f0ff', fg:'#7c5cf0' },
        { label:'筛选结果', value:pagination.total, icon:'🔍', bg:'#fff8ed', fg:'#f0a040' }
      ]" :key="s.label">
        <div class="stat-icon" :style="{ background:s.bg, color:s.fg }">{{ s.icon }}</div>
        <div class="stat-body"><div class="stat-label">{{ s.label }}</div><div class="stat-value">{{ s.value }}<span class="stat-unit" v-if="s.unit">{{ s.unit }}</span></div></div>
      </div>
    </div>

    <!-- 筛选 -->
    <div class="filter-bar">
      <el-input v-model="filters.keyword" placeholder="搜索题目" clearable class="filter-search" :prefix-icon="Search" @clear="handleSearch" @keyup.enter="handleSearch" />
      <el-button type="primary" :icon="Search" @click="handleSearch">搜索</el-button>
      <el-button :icon="Refresh" @click="handleReset">重置</el-button>
      <div class="filter-spacer"></div>
      <el-button type="primary" :icon="Plus" @click="handleCreate">新增题目</el-button>
    </div>

    <!-- 表格 -->
    <div class="table-card" v-loading="loading">
      <el-table :data="list" stripe>
        <el-table-column label="题目" min-width="260" show-overflow-tooltip>
          <template #default="{ row }"><span>{{ row.question }}</span></template>
        </el-table-column>
        <el-table-column label="课程ID" width="90">
          <template #default="{ row }"><span class="sub-text">{{ row.courseId || '—' }}</span></template>
        </el-table-column>
        <el-table-column label="选项数" width="80">
          <template #default="{ row }"><span>{{ (row.options as any[] || []).length }}</span></template>
        </el-table-column>
        <el-table-column label="正确答案" width="80">
          <template #default="{ row }"><el-tag size="small" type="success">第{{ (row.correctIndex as number) + 1 }}项</el-tag></template>
        </el-table-column>
        <el-table-column label="解释" min-width="140" show-overflow-tooltip>
          <template #default="{ row }"><span class="sub-text">{{ row.explanation || '—' }}</span></template>
        </el-table-column>
        <el-table-column label="创建时间" width="120">
          <template #default="{ row }"><span class="sub-text">{{ (row.createdAt as string || '').slice(0, 10) }}</span></template>
        </el-table-column>
        <el-table-column label="操作" width="130">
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
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="640px" destroy-on-close>
      <el-form :model="formData" label-width="80px">
        <el-form-item label="课程ID" required>
          <el-input-number v-model="formData.courseId" :min="1" placeholder="关联课程ID" class="w-full" />
        </el-form-item>
        <el-form-item label="题目" required>
          <el-input v-model="formData.question" type="textarea" :rows="3" placeholder="题目内容" />
        </el-form-item>
        <el-form-item label="选项">
          <div class="options-list">
            <div v-for="(_, idx) in formData.options" :key="idx" class="option-row">
              <el-radio v-model="formData.correctIndex" :value="idx" class="option-radio" />
              <el-input v-model="formData.options[idx]" :placeholder="`选项 ${idx + 1}`" class="option-input" />
              <el-button size="small" type="danger" :icon="Delete" circle @click="handleRemoveOption(idx)" :disabled="formData.options.length <= 2" />
            </div>
          </div>
          <el-button size="small" @click="handleAddOption" class="mt-8">+ 添加选项</el-button>
        </el-form-item>
        <el-form-item label="解释">
          <el-input v-model="formData.explanation" type="textarea" :rows="2" placeholder="答案解析" />
        </el-form-item>
        <el-form-item label="排序">
          <el-input-number v-model="formData.sortOrder" :min="0" />
        </el-form-item>
      </el-form>
      <template #footer><el-button @click="dialogVisible = false">取消</el-button><el-button type="primary" @click="handleSave">保存</el-button></template>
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
.stat-unit { font-size: 14px; font-weight: 500; color: var(--text-secondary); margin-left: 2px; }
.filter-bar { background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); padding: 16px 20px; display: flex; align-items: center; gap: 12px; }
.filter-search { width: 220px; }
.filter-spacer { flex: 1; }
.table-card { background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); overflow: hidden; }
.sub-text { font-size: 13px; color: var(--text-secondary); }
.pagination-wrap { display: flex; justify-content: flex-end; padding: 14px 20px; border-top: 1px solid var(--border-light); }
.w-full { width: 100%; }
.mt-8 { margin-top: 8px; }
.options-list { display: flex; flex-direction: column; gap: 8px; width: 100%; }
.option-row { display: flex; align-items: center; gap: 8px; }
.option-radio { flex-shrink: 0; }
.option-input { flex: 1; }
</style>
