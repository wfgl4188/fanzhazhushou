<script setup lang="ts">
/* ============================================================
   ContentNewsView — 反诈资讯管理
   统计 · 筛选 · 表格 · 编辑弹窗 · 预览弹窗
   ============================================================ */

import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Refresh, View, Edit, Delete, Upload } from '@element-plus/icons-vue'
import { fetchContents, fetchContentDetail, createContent, updateContent, deleteContent, publishContent, archiveContent } from '../api/content'
import type { ContentItem, ContentStatus } from '../types'

/* ---- 统计 ---- */
const stats = ref({ total: 0, published: 0, draft: 0, archived: 0 })

/* ---- 筛选 ---- */
const filters = reactive({
  category: 'all' as string,
  status: 'all' as string,
  keyword: ''
})

/* ---- 分页 ---- */
const pagination = reactive({ page: 1, pageSize: 10, total: 0 })

/* ---- 数据 ---- */
const list = ref<ContentItem[]>([])
const loading = ref(false)

/* ---- 编辑弹窗 ---- */
const editVisible = ref(false)
const editLoading = ref(false)
const isCreating = ref(false)
const editForm = reactive({
  id: '',
  title: '',
  summary: '',
  content: '',
  cover: '',
  category: '',
  tags: [] as string[]
})

/* ---- 预览弹窗 ---- */
const previewVisible = ref(false)
const previewItem = ref<ContentItem | null>(null)

const NEWS_CATEGORIES = ['反诈资讯', '政策法规', '诈骗预警', '安全科普', '案例分析']
const NEWS_TAGS = ['冒充客服', '刷单诈骗', '虚假投资', 'AI换脸', '冒充公检法', '养老诈骗', '交友诈骗', '安全提示']

/* ---- 数据获取 ---- */
async function fetchData() {
  loading.value = true
  try {
    const params: Record<string, unknown> = { page: pagination.page, pageSize: pagination.pageSize, type: 'news' }
    if (filters.category !== 'all') params.category = filters.category
    if (filters.status !== 'all') params.status = filters.status
    if (filters.keyword) params.keyword = filters.keyword
    const res = await fetchContents(params)
    if (res.data) {
      list.value = res.data.list
      pagination.total = res.data.total
      // 计算统计
      const all = res.data.list
      stats.value = {
        total: res.data.total,
        published: all.filter((r: ContentItem) => r.status === 'published').length,
        draft: all.filter((r: ContentItem) => r.status === 'draft').length,
        archived: all.filter((r: ContentItem) => r.status === 'archived').length
      }
    }
  } catch {
    ElMessage.error('获取资讯列表失败')
  } finally {
    loading.value = false
  }
}

function handleSearch() { pagination.page = 1; fetchData() }

function handleReset() {
  filters.category = 'all'
  filters.status = 'all'
  filters.keyword = ''
  pagination.page = 1
  fetchData()
}

function handlePageChange(page: number) { pagination.page = page; fetchData() }
function handleSizeChange(size: number) { pagination.pageSize = size; pagination.page = 1; fetchData() }

/* ---- 预览 ---- */
function handlePreview(row: ContentItem) {
  previewItem.value = row
  previewVisible.value = true
}

/* ---- 新建 ---- */
function handleCreate() {
  isCreating.value = true
  editForm.id = ''
  editForm.title = ''
  editForm.summary = ''
  editForm.content = ''
  editForm.cover = ''
  editForm.category = NEWS_CATEGORIES[0]
  editForm.tags = []
  editVisible.value = true
}

/* ---- 编辑 ---- */
function handleEdit(row: ContentItem) {
  isCreating.value = false
  editForm.id = row.id
  editForm.title = row.title
  editForm.summary = row.summary
  editForm.content = row.content || ''
  editForm.cover = row.cover || ''
  editForm.category = row.category
  editForm.tags = [...row.tags]
  editVisible.value = true
}

async function handleSave() {
  if (!editForm.title || !editForm.summary || !editForm.category) {
    ElMessage.warning('请填写标题、摘要和分类')
    return
  }
  editLoading.value = true
  try {
    const data: Record<string, unknown> = {
      title: editForm.title,
      type: 'news',
      category: editForm.category,
      summary: editForm.summary,
      content: editForm.content,
      coverUrl: editForm.cover,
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
async function handlePublish(row: ContentItem) {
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
async function handleDelete(row: ContentItem) {
  try {
    await ElMessageBox.confirm(
      `确认删除资讯「${row.title}」？删除后不可恢复。`,
      '删除确认',
      { confirmButtonText: '确认删除', cancelButtonText: '取消', type: 'warning' }
    )
    await deleteContent(row.id)
    ElMessage.success('已删除')
    fetchData()
  } catch { /* 取消 */ }
}

/* ---- 工具函数 ---- */
function statusLabel(s: ContentStatus): string {
  return { draft: '草稿', published: '已发布', archived: '已下架' }[s]
}

function statusTagType(s: ContentStatus): string {
  return { draft: 'info', published: 'success', archived: 'warning' }[s]
}

function formatViews(n: number): string {
  if (n >= 10000) return (n / 10000).toFixed(1) + 'w'
  return n.toLocaleString()
}

function stripMarkdown(md: string): string {
  return md.replace(/[#*>`\-\[\]]/g, '').replace(/\n+/g, ' ')
}

onMounted(() => {
  fetchData()
})
</script>

<template>
  <div class="news-page">
    <!-- ====== 一、统计卡片 ====== -->
    <div class="stat-row">
      <div class="stat-item" v-for="s in [
        { key:'total', label:'资讯总数', icon:'📰', bg:'#eef4ff', fg:'#2868d8', val:stats.total },
        { key:'published', label:'已发布', icon:'✅', bg:'#edf9f3', fg:'#22a56f', val:stats.published },
        { key:'draft', label:'草稿', icon:'📝', bg:'#fff8ed', fg:'#f0a040', val:stats.draft },
        { key:'archived', label:'已下架', icon:'📦', bg:'#f4f7fc', fg:'#a0aec0', val:stats.archived }
      ]" :key="s.key">
        <div class="stat-icon" :style="{ background:s.bg, color:s.fg }">{{ s.icon }}</div>
        <div class="stat-body">
          <div class="stat-label">{{ s.label }}</div>
          <div class="stat-value">{{ s.val }}</div>
        </div>
      </div>
    </div>

    <!-- ====== 二、筛选 + 新建 ====== -->
    <div class="filter-bar">
      <div class="filter-row">
        <el-select v-model="filters.category" placeholder="分类" clearable class="filter-item" @change="handleSearch">
          <el-option label="全部分类" value="all" />
          <el-option v-for="c in NEWS_CATEGORIES" :key="c" :label="c" :value="c" />
        </el-select>

        <el-select v-model="filters.status" placeholder="状态" clearable class="filter-item" @change="handleSearch">
          <el-option label="全部状态" value="all" />
          <el-option label="已发布" value="published" />
          <el-option label="草稿" value="draft" />
          <el-option label="已下架" value="archived" />
        </el-select>

        <el-input
          v-model="filters.keyword" placeholder="搜索标题 / 摘要 / 标签"
          clearable class="filter-search" :prefix-icon="Search"
          @clear="handleSearch" @keyup.enter="handleSearch"
        />

        <el-button type="primary" :icon="Search" @click="handleSearch">搜索</el-button>
        <el-button :icon="Refresh" @click="handleReset">重置</el-button>

        <div class="filter-spacer"></div>

        <el-button type="primary" :icon="Upload" @click="handleCreate">新建资讯</el-button>
      </div>
    </div>

    <!-- ====== 三、表格 ====== -->
    <div class="table-card" v-loading="loading">
      <el-table :data="list" stripe style="width:100%">
        <el-table-column label="标题" min-width="240">
          <template #default="{ row }">
            <div class="title-cell">
              <div class="title-cover">
                <span v-if="!row.cover" class="cover-placeholder">📰</span>
                <img v-else :src="row.cover" class="cover-img" />
              </div>
              <div class="title-body">
                <span class="title-text">{{ row.title }}</span>
                <span class="title-summary">{{ row.summary.slice(0, 40) }}{{ row.summary.length > 40 ? '...' : '' }}</span>
              </div>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="分类" width="100">
          <template #default="{ row }">
            <span class="category-tag">{{ row.category }}</span>
          </template>
        </el-table-column>
        <el-table-column label="标签" width="160">
          <template #default="{ row }">
            <div class="tags-cell">
              <el-tag v-for="t in row.tags.slice(0,2)" :key="t" size="small" style="margin-right:4px;">{{ t }}</el-tag>
              <el-tag v-if="row.tags.length > 2" size="small" type="info">+{{ row.tags.length - 2 }}</el-tag>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="90">
          <template #default="{ row }">
            <el-tag size="small" :type="statusTagType(row.status)">{{ statusLabel(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="发布时间" width="110">
          <template #default="{ row }">
            <span class="time-text">{{ row.publishedAt ? row.publishedAt.slice(0, 10) : '-' }}</span>
          </template>
        </el-table-column>
        <el-table-column label="浏览量" width="90" align="center" sortable>
          <template #default="{ row }">
            {{ formatViews(row.viewCount) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="240" fixed="right">
          <template #default="{ row }">
            <el-button size="small" type="primary" link :icon="View" @click="handlePreview(row)">查看</el-button>
            <el-button size="small" type="primary" link :icon="Edit" @click="handleEdit(row)">编辑</el-button>
            <el-button
              v-if="row.status === 'draft'"
              size="small" type="success" link :icon="Upload"
              @click="handlePublish(row)"
            >发布</el-button>
            <el-button
              v-if="row.status === 'published'"
              size="small" type="warning" link
              @click="handlePublish(row)"
            >下架</el-button>
            <el-button size="small" type="danger" link :icon="Delete" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-wrap">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :page-sizes="[10, 15, 20]"
          :total="pagination.total"
          layout="total, sizes, prev, pager, next"
          background
          @current-change="handlePageChange"
          @size-change="handleSizeChange"
        />
      </div>
    </div>

    <!-- ====== 四、编辑弹窗 ====== -->
    <el-dialog
      v-model="editVisible"
      :title="isCreating ? '新建资讯' : '编辑资讯'"
      width="700px"
      :close-on-click-modal="false"
      destroy-on-close
    >
      <el-form :model="editForm" label-position="top" class="edit-form">
        <el-form-item label="标题" required>
          <el-input v-model="editForm.title" placeholder="请输入资讯标题" maxlength="100" show-word-limit />
        </el-form-item>

        <el-form-item label="摘要" required>
          <el-input v-model="editForm.summary" type="textarea" :rows="2" placeholder="请输入资讯摘要" maxlength="200" show-word-limit />
        </el-form-item>

        <el-form-item label="正文">
          <el-input v-model="editForm.content" type="textarea" :rows="8" placeholder="请输入正文内容（支持 Markdown 格式）" />
        </el-form-item>

        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="分类" required>
              <el-select v-model="editForm.category" placeholder="选择分类" style="width:100%">
                <el-option v-for="c in NEWS_CATEGORIES" :key="c" :label="c" :value="c" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="封面图 URL">
              <el-input v-model="editForm.cover" placeholder="输入封面图片链接（可选）" />
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="标签">
          <el-select v-model="editForm.tags" multiple filterable placeholder="选择或搜索标签" style="width:100%">
            <el-option v-for="t in NEWS_TAGS" :key="t" :label="t" :value="t" />
          </el-select>
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="editVisible = false">取消</el-button>
        <el-button type="primary" :loading="editLoading" @click="handleSave">保存</el-button>
      </template>
    </el-dialog>

    <!-- ====== 五、预览弹窗 ====== -->
    <el-dialog
      v-model="previewVisible"
      title="资讯预览"
      width="720px"
      destroy-on-close
    >
      <template v-if="previewItem">
        <div class="preview-body">
          <!-- 封面 -->
          <div class="preview-cover" v-if="previewItem.cover">
            <img :src="previewItem.cover" />
          </div>

          <!-- 元信息 -->
          <div class="preview-meta">
            <el-tag size="small">{{ previewItem.category }}</el-tag>
            <el-tag v-for="t in previewItem.tags" :key="t" size="small" type="info" style="margin-left:6px;">{{ t }}</el-tag>
            <span class="preview-meta-right">
              <span>{{ previewItem.publishedAt ? previewItem.publishedAt.slice(0,10) : '未发布' }}</span>
              <span style="margin-left:16px;">👁 {{ formatViews(previewItem.viewCount) }}</span>
            </span>
          </div>

          <!-- 标题 -->
          <h2 class="preview-title">{{ previewItem.title }}</h2>

          <!-- 摘要 -->
          <div class="preview-summary">{{ previewItem.summary }}</div>

          <!-- 正文 -->
          <div class="preview-content" v-if="previewItem.content">
            <pre class="content-text">{{ previewItem.content }}</pre>
          </div>
          <div class="preview-content-empty" v-else>
            暂无正文内容
          </div>
        </div>
      </template>

      <template #footer>
        <el-button @click="previewVisible = false">关闭</el-button>
        <el-button type="primary" v-if="previewItem" @click="previewVisible = false; handleEdit(previewItem!)">编辑</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped>
.news-page {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

/* ====== 统计卡片 ====== */
.stat-row {
  display: flex;
  gap: 16px;
}

.stat-item {
  flex: 1;
  background: var(--bg-card);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-lg);
  padding: 16px 20px;
  display: flex;
  align-items: center;
  gap: 14px;
  transition: box-shadow 0.2s ease;
}

.stat-item:hover { box-shadow: var(--shadow-md); }

.stat-icon {
  width: 42px; height: 42px;
  border-radius: var(--radius-md);
  display: flex; align-items: center; justify-content: center;
  font-size: 20px; flex-shrink: 0;
}

.stat-label { font-size: 13px; color: var(--text-secondary); margin-bottom: 2px; }

.stat-value { font-size: 26px; font-weight: 700; color: var(--text-primary); letter-spacing: -0.5px; line-height: 1.2; }

/* ====== 筛选 ====== */
.filter-bar {
  background: var(--bg-card);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-lg);
  padding: 16px 20px;
}

.filter-row { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
.filter-item { width: 130px; }
.filter-search { width: 220px; }
.filter-spacer { flex: 1; }

/* ====== 表格 ====== */
.table-card {
  background: var(--bg-card);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-lg);
  overflow: hidden;
}

.title-cell { display: flex; align-items: center; gap: 10px; }

.title-cover {
  width: 48px; height: 36px;
  border-radius: 4px;
  background: var(--bg-hover);
  overflow: hidden;
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0;
}

.cover-placeholder { font-size: 18px; }
.cover-img { width: 100%; height: 100%; object-fit: cover; }

.title-body { display: flex; flex-direction: column; gap: 2px; min-width: 0; }

.title-text { font-size: 14px; color: var(--text-primary); font-weight: 500; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

.title-summary { font-size: 12px; color: var(--text-placeholder); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

.category-tag {
  font-size: 13px; color: var(--text-secondary);
  padding: 2px 8px; background: var(--bg-hover); border-radius: 4px;
}

.tags-cell { display: flex; flex-wrap: wrap; gap: 2px; }

.time-text { font-size: 13px; color: var(--text-secondary); }

.pagination-wrap {
  display: flex; justify-content: flex-end;
  padding: 14px 20px;
  border-top: 1px solid var(--border-light);
}

/* ====== 编辑弹窗 ====== */
.edit-form { padding: 4px 0; }

/* ====== 预览弹窗 ====== */
.preview-body { max-height: 65vh; overflow-y: auto; }

.preview-cover {
  margin-bottom: 16px; border-radius: var(--radius-md); overflow: hidden;
}

.preview-cover img { width: 100%; max-height: 240px; object-fit: cover; display: block; }

.preview-meta {
  display: flex; align-items: center; gap: 6px; margin-bottom: 14px;
  padding-bottom: 12px; border-bottom: 1px solid var(--border-light);
}

.preview-meta-right {
  margin-left: auto; font-size: 13px; color: var(--text-placeholder);
}

.preview-title { font-size: 20px; font-weight: 700; color: var(--text-primary); margin: 0 0 12px; line-height: 1.4; }

.preview-summary { font-size: 14px; color: var(--text-secondary); line-height: 1.7; margin-bottom: 16px; padding: 14px 16px; background: var(--bg-hover); border-radius: var(--radius-sm); }

.preview-content { margin-top: 4px; }

.content-text {
  white-space: pre-wrap; font-family: var(--font-family);
  font-size: 14px; color: var(--text-regular); line-height: 1.8;
  background: transparent; padding: 0; margin: 0; border: none;
}

.preview-content-empty {
  text-align: center; padding: 40px; color: var(--text-placeholder); font-size: 14px;
}
</style>
