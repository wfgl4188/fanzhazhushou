<script setup lang="ts">
/* ============================================================
   ContentCoursesView — 学习课程管理
   统计 · 筛选 · 表格 · 新建/编辑弹窗(章节+题目) · 详情弹窗
   ============================================================ */

import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Refresh, View, Edit, Delete, Upload, Plus, ArrowDown, ArrowUp } from '@element-plus/icons-vue'
import { fetchContents, createContent, updateContent, deleteContent, publishContent, archiveContent } from '../api/content'
import type { Course, CourseChapter, CourseQuiz, CourseType, CourseDifficulty, ContentStatus } from '../types'

/* ---- 统计 ---- */
const stats = ref({ total: 0, published: 0, learning: 0, quiz: 0 })
const COURSE_TAGS = ['冒充客服', '刷单诈骗', '虚假投资', 'AI换脸', '信息安全', '网络钓鱼', '反诈基础']

/* ---- 筛选 ---- */
const filters = reactive({
  type: 'all' as string,
  difficulty: 'all' as string,
  status: 'all' as string,
  keyword: ''
})

/* ---- 分页 ---- */
const pagination = reactive({ page: 1, pageSize: 10, total: 0 })
const list = ref<Course[]>([])
const loading = ref(false)

/* ---- 编辑弹窗 ---- */
const editVisible = ref(false)
const editLoading = ref(false)
const isCreating = ref(false)
const editForm = reactive({
  id: '',
  title: '',
  type: 'course' as CourseType,
  difficulty: 'easy' as CourseDifficulty,
  description: '',
  cover: '',
  tags: [] as string[]
})
const editChapters = reactive<Array<{ id: string; title: string; content: string; order: number }>>([])
const editQuizzes = reactive<Array<{ id: string; question: string; options: string[]; correctIndex: number; explanation: string; order: number }>>([])

/* ---- 详情弹窗 ---- */
const detailVisible = ref(false)
const detailItem = ref<Course | null>(null)
const expandedChapters = ref<Set<string>>(new Set())
const revealedQuizzes = ref<Set<string>>(new Set())   // 已显示答案的题目

/* ---- 数据 ---- */
async function fetchData() {
  loading.value = true
  try {
    const params: Record<string, unknown> = { page: pagination.page, pageSize: pagination.pageSize, type: 'course' }
    if (filters.type !== 'all') params.type = filters.type === 'quiz' ? 'quiz' : 'course'
    if (filters.status !== 'all') params.status = filters.status
    if (filters.keyword) params.keyword = filters.keyword
    const res = await fetchContents(params)
    if (res.data) {
      const rawList = res.data.list as Record<string, unknown>[]
      list.value = rawList.map((r) => ({
        id: r.id as string,
        title: r.title as string,
        type: (r.type || 'course') as CourseType,
        difficulty: (r.difficulty || 'easy') as CourseDifficulty,
        description: (r.summary || '') as string,
        cover: r.cover as string,
        tags: (r.tags || []) as string[],
        chapters: (r.chapters || []) as CourseChapter[],
        quizzes: (r.quizzes || []) as CourseQuiz[],
        studentCount: (r.studentCount || 0) as number,
        status: r.status as ContentStatus,
        publishedAt: (r.publishedAt as string) || '',
        createdAt: (r.createdAt as string) || ''
      } as Course))
      pagination.total = res.data.total
    }
  } catch {
    ElMessage.error('获取课程列表失败')
  } finally {
    loading.value = false
  }
}

function handleSearch() { pagination.page = 1; fetchData() }
function handleReset() {
  filters.type = 'all'; filters.difficulty = 'all'
  filters.status = 'all'; filters.keyword = ''
  pagination.page = 1; fetchData()
}
function handlePageChange(page: number) { pagination.page = page; fetchData() }
function handleSizeChange(size: number) { pagination.pageSize = size; pagination.page = 1; fetchData() }

/* ---- 工具 ---- */
function typeLabel(t: CourseType): string { return t === 'course' ? '反诈课程' : '答题训练' }
function typeTag(t: CourseType): string { return t === 'course' ? 'primary' : 'success' }
function diffLabel(d: CourseDifficulty): string { return { easy: '入门', medium: '进阶', hard: '高级' }[d] }
function diffTag(d: CourseDifficulty): string { return { easy: 'success', medium: 'warning', hard: 'danger' }[d] }
function statusLabel(s: ContentStatus): string { return { draft: '草稿', published: '已发布', archived: '已下架' }[s] }
function statusTagType(s: ContentStatus): string { return { draft: 'info', published: 'success', archived: 'warning' }[s] }
function fmtNum(n: number): string { return n >= 10000 ? (n / 10000).toFixed(1) + 'w' : n.toLocaleString() }

/* ---- 详情 ---- */
function handleDetail(row: Course) {
  detailItem.value = row
  expandedChapters.value = new Set()
  revealedQuizzes.value = new Set()
  detailVisible.value = true
}

function toggleChapter(id: string) {
  const s = new Set(expandedChapters.value)
  s.has(id) ? s.delete(id) : s.add(id)
  expandedChapters.value = s
}

function revealQuiz(id: string) {
  const s = new Set(revealedQuizzes.value)
  s.has(id) ? s.delete(id) : s.add(id)
  revealedQuizzes.value = s
}

/* ---- 编缉章节 ---- */
function addChapter() {
  editChapters.push({
    id: 'CH-new-' + Date.now(),
    title: '',
    content: '',
    order: editChapters.length + 1
  })
}

function removeChapter(idx: number) {
  editChapters.splice(idx, 1)
  /* 重整 order */
  editChapters.forEach((ch, i) => { ch.order = i + 1 })
}

function moveChapter(idx: number, dir: -1 | 1) {
  const target = idx + dir
  if (target < 0 || target >= editChapters.length) return
  const tmp = { ...editChapters[idx] }
  editChapters[idx] = { ...editChapters[target], order: tmp.order }
  editChapters[target] = { ...tmp, order: target + 1 }
}

/* ---- 编辑题目 ---- */
function addQuiz() {
  editQuizzes.push({
    id: 'QZ-new-' + Date.now(),
    question: '',
    options: ['', '', '', ''],
    correctIndex: 0,
    explanation: '',
    order: editQuizzes.length + 1
  })
}

function removeQuiz(idx: number) {
  editQuizzes.splice(idx, 1)
  editQuizzes.forEach((q, i) => { q.order = i + 1 })
}

function moveQuiz(idx: number, dir: -1 | 1) {
  const target = idx + dir
  if (target < 0 || target >= editQuizzes.length) return
  const tmp = { ...editQuizzes[idx] }
  editQuizzes[idx] = { ...editQuizzes[target], order: tmp.order }
  editQuizzes[target] = { ...tmp, order: target + 1 }
}

/* ---- 新建 / 编辑 ---- */
function handleCreate() {
  isCreating.value = true
  editForm.id = ''; editForm.title = ''; editForm.type = 'course'
  editForm.difficulty = 'easy'; editForm.description = ''; editForm.cover = ''
  editForm.tags = []
  editChapters.splice(0, editChapters.length)
  editQuizzes.splice(0, editQuizzes.length)
  editVisible.value = true
}

function handleEdit(row: Course) {
  isCreating.value = false
  editForm.id = row.id; editForm.title = row.title; editForm.type = row.type
  editForm.difficulty = row.difficulty; editForm.description = row.description
  editForm.cover = row.cover || ''; editForm.tags = [...row.tags]
  /* 深拷贝章节和题目 */
  editChapters.splice(0, editChapters.length, ...row.chapters.map((ch) => ({ ...ch, content: ch.content })))
  editQuizzes.splice(0, editQuizzes.length, ...row.quizzes.map((q) => ({ ...q, options: [...q.options] })))
  editVisible.value = true
}

async function handleSave() {
  if (!editForm.title) { ElMessage.warning('请填写课程名称'); return }
  editLoading.value = true
  try {
    const chapters: CourseChapter[] = editChapters
      .filter((ch) => ch.title)
      .map((ch, i) => ({ id: ch.id, title: ch.title, content: ch.content, order: i + 1 }))

    const quizzes: CourseQuiz[] = editQuizzes
      .filter((q) => q.question)
      .map((q, i) => ({
        id: q.id, question: q.question,
        options: q.options.map((o) => o || '（空选项）'),
        correctIndex: q.correctIndex, explanation: q.explanation,
        order: i + 1
      }))

    const data: Record<string, unknown> = {
      title: editForm.title,
      type: editForm.type,
      summary: editForm.description,
      coverUrl: editForm.cover,
      content: JSON.stringify({ chapters, quizzes, difficulty: editForm.difficulty, tags: editForm.tags }),
      status: 'draft'
    }
    if (isCreating.value) {
      await createContent(data)
      ElMessage.success('新建成功')
    } else {
      await updateContent(editForm.id, data)
      ElMessage.success('保存成功')
    }
    editVisible.value = false
    fetchData()
  } catch {
    ElMessage.error('保存失败')
  } finally {
    editLoading.value = false
  }
}

/* ---- 发布 / 下架 ---- */
async function handlePublish(row: Course) {
  try {
    if (row.status === 'draft') {
      await publishContent(row.id)
      row.status = 'published'
      ElMessage.success('已发布')
    } else if (row.status === 'published') {
      await archiveContent(row.id)
      row.status = 'archived'
      ElMessage.success('已下架')
    }
  } catch {
    ElMessage.error('操作失败')
  }
}

/* ---- 删除 ---- */
async function handleDelete(row: Course) {
  try {
    await ElMessageBox.confirm(
      `确认删除课程「${row.title}」？删除后无法恢复。`,
      '删除确认',
      { confirmButtonText: '确认删除', cancelButtonText: '取消', type: 'warning' }
    )
    await deleteContent(row.id)
    ElMessage.success('已删除')
    fetchData()
  } catch { /* 取消 */ }
}

/* ---- 章节+题目计数 ---- */
function chapterCount(row: Course): number { return row.chapters.length }
function quizCount(row: Course): number { return row.quizzes.length }

/* ---- 选项字母 ---- */
const OPT_LETTERS = ['A', 'B', 'C', 'D']

onMounted(() => {
  fetchData()
})
</script>

<template>
  <div class="courses-page">
    <!-- ====== 一、统计卡片 ====== -->
    <div class="stat-row">
      <div class="stat-item" v-for="s in [
        { key:'total', label:'课程总数', icon:'📚', bg:'#eef4ff', fg:'#2868d8', val:stats.total },
        { key:'published', label:'已发布', icon:'✅', bg:'#edf9f3', fg:'#22a56f', val:stats.published },
        { key:'learning', label:'学习人次', icon:'👨‍🎓', bg:'#fff8ed', fg:'#f0a040', val:stats.learning },
        { key:'quiz', label:'答题训练', icon:'✍️', bg:'#f3f0ff', fg:'#7c5cf0', val:stats.quiz }
      ]" :key="s.key">
        <div class="stat-icon" :style="{ background:s.bg, color:s.fg }">{{ s.icon }}</div>
        <div class="stat-body">
          <div class="stat-label">{{ s.label }}</div>
          <div class="stat-value">{{ s.key === 'learning' ? fmtNum(s.val) : s.val }}</div>
        </div>
      </div>
    </div>

    <!-- ====== 二、筛选 + 新建 ====== -->
    <div class="filter-bar">
      <div class="filter-row">
        <el-select v-model="filters.type" placeholder="课程类型" clearable class="filter-item" @change="handleSearch">
          <el-option label="全部类型" value="all" />
          <el-option label="反诈课程" value="course" />
          <el-option label="答题训练" value="quiz" />
        </el-select>

        <el-select v-model="filters.difficulty" placeholder="难度" clearable class="filter-item" @change="handleSearch">
          <el-option label="全部难度" value="all" />
          <el-option label="入门" value="easy" />
          <el-option label="进阶" value="medium" />
          <el-option label="高级" value="hard" />
        </el-select>

        <el-select v-model="filters.status" placeholder="状态" clearable class="filter-item" @change="handleSearch">
          <el-option label="全部状态" value="all" />
          <el-option label="已发布" value="published" />
          <el-option label="草稿" value="draft" />
          <el-option label="已下架" value="archived" />
        </el-select>

        <el-input
          v-model="filters.keyword" placeholder="搜索课程名称 / 描述 / 标签"
          clearable class="filter-search" :prefix-icon="Search"
          @clear="handleSearch" @keyup.enter="handleSearch"
        />

        <el-button type="primary" :icon="Search" @click="handleSearch">搜索</el-button>
        <el-button :icon="Refresh" @click="handleReset">重置</el-button>
        <div class="filter-spacer"></div>
        <el-button type="primary" :icon="Upload" @click="handleCreate">新建课程</el-button>
      </div>
    </div>

    <!-- ====== 三、表格 ====== -->
    <div class="table-card" v-loading="loading">
      <el-table :data="list" stripe style="width:100%">
        <el-table-column label="课程名称" min-width="260" show-overflow-tooltip>
          <template #default="{ row }">
            <div class="course-title-cell" @click="handleDetail(row)">
              <div class="course-title">{{ row.title }}</div>
              <div class="course-desc">{{ row.description.slice(0, 50) }}{{ row.description.length > 50 ? '…' : '' }}</div>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="类型" width="100">
          <template #default="{ row }">
            <el-tag size="small" :type="typeTag(row.type)">{{ typeLabel(row.type) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="难度" width="80">
          <template #default="{ row }">
            <el-tag size="small" :type="diffTag(row.difficulty)">{{ diffLabel(row.difficulty) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="内容" width="120">
          <template #default="{ row }">
            <span class="content-count">{{ chapterCount(row) }}章 · {{ quizCount(row) }}题</span>
          </template>
        </el-table-column>
        <el-table-column label="学习人数" width="110" align="center" sortable>
          <template #default="{ row }">{{ fmtNum(row.studentCount) }}</template>
        </el-table-column>
        <el-table-column label="状态" width="90">
          <template #default="{ row }">
            <el-tag size="small" :type="statusTagType(row.status)">{{ statusLabel(row.status) }}</el-tag>
          </template>
        </el-table-column>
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
        <el-pagination
          v-model:current-page="pagination.page" v-model:page-size="pagination.pageSize"
          :page-sizes="[10, 15, 20]" :total="pagination.total"
          layout="total, sizes, prev, pager, next" background
          @current-change="handlePageChange" @size-change="handleSizeChange"
        />
      </div>
    </div>

    <!-- ====== 四、编辑弹窗 ====== -->
    <el-dialog v-model="editVisible" :title="isCreating ? '新建课程' : '编辑课程'" width="880px" :close-on-click-modal="false" destroy-on-close>
      <div class="edit-body">
        <!-- 基础信息 -->
        <div class="edit-section-label">📋 基础信息</div>
        <el-form :model="editForm" label-position="top" class="edit-form">
          <el-form-item label="课程名称" required>
            <el-input v-model="editForm.title" placeholder="请输入课程名称" maxlength="100" show-word-limit />
          </el-form-item>

          <el-row :gutter="16">
            <el-col :span="8">
              <el-form-item label="课程类型" required>
                <el-select v-model="editForm.type" style="width:100%">
                  <el-option label="反诈课程" value="course" />
                  <el-option label="答题训练" value="quiz" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="8">
              <el-form-item label="难度" required>
                <el-select v-model="editForm.difficulty" style="width:100%">
                  <el-option label="入门" value="easy" />
                  <el-option label="进阶" value="medium" />
                  <el-option label="高级" value="hard" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="8">
              <el-form-item label="标签">
                <el-select v-model="editForm.tags" multiple filterable placeholder="选择标签" style="width:100%">
                  <el-option v-for="t in COURSE_TAGS" :key="t" :label="t" :value="t" />
                </el-select>
              </el-form-item>
            </el-col>
          </el-row>

          <el-form-item label="课程简介">
            <el-input v-model="editForm.description" type="textarea" :rows="3" placeholder="简要描述课程内容和学习目标" />
          </el-form-item>
        </el-form>

        <!-- 章节管理 -->
        <div class="edit-section-label">
          📖 章节管理
          <span class="section-hint">（{{ editChapters.length }} 章）</span>
          <el-button size="small" type="primary" :icon="Plus" @click="addChapter" style="margin-left:auto;">添加章节</el-button>
        </div>
        <div class="edit-chapters">
          <div class="chapter-card" v-for="(ch, ci) in editChapters" :key="ch.id">
            <div class="chapter-header">
              <span class="chapter-num">第 {{ ci + 1 }} 章</span>
              <div class="chapter-actions">
                <el-button size="small" :icon="ArrowUp" :disabled="ci === 0" @click="moveChapter(ci, -1)" circle />
                <el-button size="small" :icon="ArrowDown" :disabled="ci === editChapters.length - 1" @click="moveChapter(ci, 1)" circle />
                <el-button size="small" type="danger" :icon="Delete" @click="removeChapter(ci)" circle />
              </div>
            </div>
            <el-input v-model="ch.title" placeholder="章节标题" class="chapter-title-input" />
            <el-input v-model="ch.content" type="textarea" :rows="4" placeholder="章节内容（支持 Markdown 格式）" class="chapter-content-input" />
          </div>
          <div v-if="editChapters.length === 0" class="empty-hint">暂无章节，点击"添加章节"开始编辑</div>
        </div>

        <!-- 题目管理 -->
        <div class="edit-section-label">
          ✍️ 题目管理
          <span class="section-hint">（{{ editQuizzes.length }} 题）</span>
          <el-button size="small" type="success" :icon="Plus" @click="addQuiz" style="margin-left:auto;">添加题目</el-button>
        </div>
        <div class="edit-quizzes">
          <div class="quiz-card" v-for="(q, qi) in editQuizzes" :key="q.id">
            <div class="quiz-header">
              <span class="quiz-num">第 {{ qi + 1 }} 题</span>
              <div class="quiz-actions">
                <el-button size="small" :icon="ArrowUp" :disabled="qi === 0" @click="moveQuiz(qi, -1)" circle />
                <el-button size="small" :icon="ArrowDown" :disabled="qi === editQuizzes.length - 1" @click="moveQuiz(qi, 1)" circle />
                <el-button size="small" type="danger" :icon="Delete" @click="removeQuiz(qi)" circle />
              </div>
            </div>
            <el-input v-model="q.question" placeholder="题目内容" class="quiz-question-input" />
            <div class="quiz-options">
              <div class="quiz-option-row" v-for="(opt, oi) in q.options" :key="oi">
                <span class="option-letter" :class="{ correct: q.correctIndex === oi }">{{ OPT_LETTERS[oi] }}</span>
                <el-input v-model="q.options[oi]" :placeholder="'选项 ' + OPT_LETTERS[oi]" size="small" />
              </div>
            </div>
            <div class="quiz-meta-row">
              <span class="meta-label">正确答案：</span>
              <el-select v-model="q.correctIndex" size="small" style="width:120px;">
                <el-option v-for="(_, oi) in q.options" :key="oi" :label="'选项 ' + OPT_LETTERS[oi]" :value="oi" />
              </el-select>
            </div>
            <el-input v-model="q.explanation" type="textarea" :rows="2" placeholder="答案解析" class="quiz-explanation-input" />
          </div>
          <div v-if="editQuizzes.length === 0" class="empty-hint">暂无题目，点击"添加题目"开始编辑</div>
        </div>
      </div>

      <template #footer>
        <el-button @click="editVisible = false">取消</el-button>
        <el-button type="primary" :loading="editLoading" @click="handleSave">保存</el-button>
      </template>
    </el-dialog>

    <!-- ====== 五、详情弹窗 ====== -->
    <el-dialog v-model="detailVisible" title="课程详情" width="800px" destroy-on-close>
      <template v-if="detailItem">
        <div class="detail-body">
          <!-- 头部 -->
          <div class="detail-head">
            <h2 class="detail-title">{{ detailItem.title }}</h2>
            <div class="detail-meta">
              <el-tag size="small" :type="typeTag(detailItem.type)">{{ typeLabel(detailItem.type) }}</el-tag>
              <span class="meta-divider">|</span>
              <el-tag size="small" :type="diffTag(detailItem.difficulty)">{{ diffLabel(detailItem.difficulty) }}</el-tag>
              <span class="meta-divider">|</span>
              <span>👨‍🎓 {{ fmtNum(detailItem.studentCount) }} 人学习</span>
              <span class="meta-divider">|</span>
              <span>{{ detailItem.publishedAt ? detailItem.publishedAt.slice(0,10) : '未发布' }}</span>
            </div>
            <p class="detail-desc" v-if="detailItem.description">{{ detailItem.description }}</p>
            <div class="detail-tags" v-if="detailItem.tags.length">
              <el-tag v-for="t in detailItem.tags" :key="t" size="small" type="info" style="margin-right:6px;">{{ t }}</el-tag>
            </div>
          </div>

          <!-- 章节列表 -->
          <div class="detail-section" v-if="detailItem.chapters.length">
            <div class="section-head">📖 课程章节 ({{ detailItem.chapters.length }})</div>
            <div class="chapter-list">
              <div class="chapter-detail-card" v-for="ch in detailItem.chapters" :key="ch.id">
                <div class="cdc-header" @click="toggleChapter(ch.id)">
                  <div class="cdc-title">
                    <span class="cdc-num">第{{ ch.order }}章</span>
                    {{ ch.title }}
                  </div>
                  <span class="cdc-arrow" :class="{ expanded: expandedChapters.has(ch.id) }">▶</span>
                </div>
                <div class="cdc-content" v-show="expandedChapters.has(ch.id)">
                  <div class="cdc-text">{{ ch.content }}</div>
                </div>
              </div>
            </div>
          </div>

          <!-- 题目列表 -->
          <div class="detail-section" v-if="detailItem.quizzes.length">
            <div class="section-head">✍️ 课后题目 ({{ detailItem.quizzes.length }})</div>
            <div class="quiz-list">
              <div class="quiz-detail-card" v-for="q in detailItem.quizzes" :key="q.id">
                <div class="qdc-question">
                  <span class="qdc-num">Q{{ q.order }}</span>
                  {{ q.question }}
                </div>
                <div class="qdc-options">
                  <div class="qdc-opt" v-for="(opt, oi) in q.options" :key="oi"
                    :class="{ correct: revealedQuizzes.has(q.id) && q.correctIndex === oi }">
                    <span class="opt-letter">{{ OPT_LETTERS[oi] }}</span>
                    {{ opt }}
                  </div>
                </div>
                <div class="qdc-footer">
                  <el-button size="small" type="primary" link @click="revealQuiz(q.id)">
                    {{ revealedQuizzes.has(q.id) ? '隐藏答案' : '查看答案' }}
                  </el-button>
                </div>
                <div class="qdc-explanation" v-show="revealedQuizzes.has(q.id)">
                  <div class="explanation-label">💡 答案解析</div>
                  <div class="explanation-content">{{ q.explanation }}</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </template>

      <template #footer>
        <el-button @click="detailVisible = false">关闭</el-button>
        <el-button v-if="detailItem" type="primary" @click="detailVisible = false; handleEdit(detailItem!)">编辑</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped>
.courses-page { display: flex; flex-direction: column; gap: 16px; }

/* ====== 统计 ====== */
.stat-row { display: flex; gap: 16px; }
.stat-item {
  flex: 1; background: var(--bg-card); border: 1px solid var(--border-light);
  border-radius: var(--radius-lg); padding: 16px 20px;
  display: flex; align-items: center; gap: 14px; transition: box-shadow 0.2s ease;
}
.stat-item:hover { box-shadow: var(--shadow-md); }
.stat-icon {
  width: 42px; height: 42px; border-radius: var(--radius-md);
  display: flex; align-items: center; justify-content: center; font-size: 20px; flex-shrink: 0;
}
.stat-label { font-size: 13px; color: var(--text-secondary); margin-bottom: 2px; }
.stat-value { font-size: 26px; font-weight: 700; color: var(--text-primary); letter-spacing: -0.5px; line-height: 1.2; }

/* ====== 筛选 ====== */
.filter-bar {
  background: var(--bg-card); border: 1px solid var(--border-light);
  border-radius: var(--radius-lg); padding: 16px 20px;
}
.filter-row { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
.filter-item { width: 120px; }
.filter-search { width: 220px; }
.filter-spacer { flex: 1; }

/* ====== 表格 ====== */
.table-card {
  background: var(--bg-card); border: 1px solid var(--border-light);
  border-radius: var(--radius-lg); overflow: hidden;
}
.course-title-cell { cursor: pointer; }
.course-title { color: var(--color-primary); font-weight: 500; font-size: 14px; }
.course-title:hover { text-decoration: underline; }
.course-desc { font-size: 12px; color: var(--text-secondary); margin-top: 2px; }
.content-count { font-size: 13px; color: var(--text-secondary); }
.pagination-wrap {
  display: flex; justify-content: flex-end;
  padding: 14px 20px; border-top: 1px solid var(--border-light);
}

/* ====== 编辑弹窗 ====== */
.edit-body { max-height: 62vh; overflow-y: auto; padding: 4px 0; }
.edit-section-label {
  display: flex; align-items: center; gap: 8px;
  font-size: 15px; font-weight: 700; color: var(--text-primary);
  padding: 16px 0 10px; border-bottom: 1px solid var(--border-light);
  margin-bottom: 12px; margin-top: 8px;
}
.edit-section-label:first-child { margin-top: 0; }
.section-hint { font-size: 13px; font-weight: 400; color: var(--text-secondary); }

/* 章节卡片 */
.edit-chapters { display: flex; flex-direction: column; gap: 10px; }
.chapter-card {
  background: var(--bg-hover); border: 1px solid var(--border-light);
  border-radius: var(--radius-md); padding: 14px 16px;
}
.chapter-header {
  display: flex; align-items: center; justify-content: space-between;
  margin-bottom: 10px;
}
.chapter-num { font-weight: 600; font-size: 14px; color: var(--color-primary); }
.chapter-actions { display: flex; gap: 4px; }
.chapter-title-input { margin-bottom: 8px; }
.chapter-content-input { }

/* 题目卡片 */
.edit-quizzes { display: flex; flex-direction: column; gap: 10px; }
.quiz-card {
  background: var(--bg-hover); border: 1px solid var(--border-light);
  border-radius: var(--radius-md); padding: 14px 16px;
}
.quiz-header {
  display: flex; align-items: center; justify-content: space-between;
  margin-bottom: 10px;
}
.quiz-num { font-weight: 600; font-size: 14px; color: var(--color-success); }
.quiz-actions { display: flex; gap: 4px; }
.quiz-question-input { margin-bottom: 10px; }
.quiz-options { display: flex; flex-direction: column; gap: 6px; margin-bottom: 10px; }
.quiz-option-row { display: flex; align-items: center; gap: 10px; }
.option-letter {
  width: 26px; height: 26px; border-radius: 50%;
  background: var(--bg-hover); border: 1px solid var(--border-hover);
  display: flex; align-items: center; justify-content: center;
  font-size: 12px; font-weight: 700; color: var(--text-secondary); flex-shrink: 0;
}
.option-letter.correct { background: var(--color-success); border-color: var(--color-success); color: #fff; }
.quiz-meta-row { display: flex; align-items: center; gap: 8px; margin-bottom: 8px; }
.meta-label { font-size: 13px; color: var(--text-secondary); }
.quiz-explanation-input { }
.empty-hint { text-align: center; color: var(--text-secondary); font-size: 13px; padding: 20px; }

/* ====== 详情弹窗 ====== */
.detail-body { max-height: 62vh; overflow-y: auto; }
.detail-head { margin-bottom: 20px; padding-bottom: 16px; border-bottom: 1px solid var(--border-light); }
.detail-title { font-size: 19px; font-weight: 700; color: var(--text-primary); margin: 0 0 10px; line-height: 1.4; }
.detail-meta { display: flex; align-items: center; gap: 8px; font-size: 13px; color: var(--text-secondary); }
.meta-divider { color: var(--border-hover); }
.detail-desc { font-size: 14px; color: var(--text-regular); line-height: 1.7; margin: 10px 0 0; }
.detail-tags { margin-top: 10px; }

/* 章节详情 */
.detail-section { margin-bottom: 18px; }
.section-head { font-size: 15px; font-weight: 600; color: var(--text-primary); margin-bottom: 10px; }

.chapter-list { display: flex; flex-direction: column; gap: 8px; }
.chapter-detail-card { border: 1px solid var(--border-light); border-radius: var(--radius-md); overflow: hidden; }
.cdc-header {
  display: flex; align-items: center; justify-content: space-between;
  padding: 12px 14px; cursor: pointer; background: var(--bg-hover);
  user-select: none; transition: background 0.15s;
}
.cdc-header:hover { background: var(--bg-active); }
.cdc-title { font-size: 14px; font-weight: 500; color: var(--text-primary); }
.cdc-num { color: var(--color-primary); margin-right: 6px; font-size: 13px; }
.cdc-arrow { font-size: 10px; color: var(--text-secondary); transition: transform 0.2s; }
.cdc-arrow.expanded { transform: rotate(90deg); }
.cdc-content { padding: 14px 16px; border-top: 1px solid var(--border-light); }
.cdc-text { font-size: 14px; color: var(--text-regular); line-height: 1.8; white-space: pre-wrap; }

/* 题目详情 */
.quiz-list { display: flex; flex-direction: column; gap: 10px; }
.quiz-detail-card {
  border: 1px solid var(--border-light); border-radius: var(--radius-md);
  padding: 14px 16px; background: var(--bg-hover);
}
.qdc-question { font-size: 14px; font-weight: 600; color: var(--text-primary); margin-bottom: 10px; }
.qdc-num { color: var(--color-success); margin-right: 6px; }
.qdc-options { display: flex; flex-direction: column; gap: 4px; margin-bottom: 10px; }
.qdc-opt {
  font-size: 13px; color: var(--text-regular); padding: 6px 10px;
  border-radius: var(--radius-sm); display: flex; align-items: center; gap: 8px;
}
.qdc-opt.correct { background: #edf9f3; color: #16734b; font-weight: 600; }
.opt-letter {
  width: 22px; height: 22px; border-radius: 50%;
  background: var(--bg-active); display: flex; align-items: center; justify-content: center;
  font-size: 12px; font-weight: 700; color: var(--text-secondary); flex-shrink: 0;
}
.qdc-opt.correct .opt-letter { background: var(--color-success); color: #fff; }
.qdc-footer { }
.qdc-explanation {
  margin-top: 10px; padding: 12px 14px;
  background: #eef4ff; border-radius: var(--radius-sm);
}
.explanation-label { font-size: 13px; font-weight: 600; color: var(--color-primary); margin-bottom: 4px; }
.explanation-content { font-size: 13px; color: var(--text-regular); line-height: 1.6; }
</style>
