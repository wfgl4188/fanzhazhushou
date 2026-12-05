<script setup lang="ts">
/* ============================================================
   ContentCasesView — 诈骗案例管理
   统计 · 筛选 · 表格 · 新增/编辑弹窗 · 详情弹窗
   ============================================================ */

import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Refresh, View, Edit, Delete, Upload } from '@element-plus/icons-vue'
import { fetchContents, createContent, updateContent, deleteContent, publishContent, archiveContent } from '../api/content'
import type { FraudCase, RiskLevel, ContentStatus } from '../types'

/* ---- 统计 ---- */
const stats = ref({ total: 0, published: 0, highRisk: 0, fraudTypes: 0, relatedDetections: 0 })

/* ---- 筛选 ---- */
const filters = reactive({
  fraudType: 'all' as string,
  riskLevel: 'all' as string,
  status: 'all' as string,
  keyword: ''
})

/* ---- 分页 ---- */
const pagination = reactive({ page: 1, pageSize: 10, total: 0 })
const list = ref<FraudCase[]>([])
const loading = ref(false)

/* ---- 编辑弹窗 ---- */
const editVisible = ref(false)
const editLoading = ref(false)
const isCreating = ref(false)
const editForm = reactive({
  id: '',
  title: '',
  fraudType: '',
  riskLevel: 'medium' as RiskLevel,
  tags: [] as string[],
  summary: '',
  process: '',
  tactics: '',
  riskPoints: '',
  suggestions: '',
  cover: '',
  relatedDetections: 0
})

/* ---- 详情弹窗 ---- */
const detailVisible = ref(false)
const detailItem = ref<FraudCase | null>(null)

const CASE_FRAUD_TYPES = ['冒充客服', '刷单诈骗', '虚假投资', 'AI换脸诈骗', '冒充公检法', '交友诈骗', '虚假贷款', '养老诈骗', '其他']

/* ---- 数据 ---- */
async function fetchData() {
  loading.value = true
  try {
    const params: Record<string, unknown> = { page: pagination.page, pageSize: pagination.pageSize, type: 'case' }
    if (filters.fraudType !== 'all') params.category = filters.fraudType
    if (filters.riskLevel !== 'all') params.riskLevel = filters.riskLevel
    if (filters.status !== 'all') params.status = filters.status
    if (filters.keyword) params.keyword = filters.keyword
    const res = await fetchContents(params)
    if (res.data) {
      const rawList = res.data.list as Record<string, unknown>[]
      list.value = rawList.map((r) => ({
        id: r.id as string,
        title: r.title as string,
        fraudType: (r.category || '') as string,
        riskLevel: (r.riskLevel || 'medium') as RiskLevel,
        cover: r.cover as string,
        tags: (r.tags || []) as string[],
        status: r.status as ContentStatus,
        viewCount: (r.viewCount || 0) as number,
        summary: (r.summary || '') as string,
        process: (r.process || '') as string,
        tactics: (r.tactics || '') as string,
        riskPoints: (r.riskPoints || '') as string,
        suggestions: (r.suggestions || '') as string,
        publishedAt: (r.publishedAt as string) || '',
        createdAt: (r.createdAt as string) || ''
      } as unknown as FraudCase))
      pagination.total = res.data.total
      const all = rawList
      stats.value = {
        total: res.data.total,
        published: all.filter((r) => r.status === 'published').length,
        highRisk: all.filter((r) => r.riskLevel === 'high').length,
        fraudTypes: new Set(all.map((r) => r.category).filter(Boolean)).size,
        relatedDetections: 0
      }
    }
  } catch {
    ElMessage.error('获取案例列表失败')
  } finally {
    loading.value = false
  }
}

function handleSearch() { pagination.page = 1; fetchData() }
function handleReset() {
  filters.fraudType = 'all'; filters.riskLevel = 'all'
  filters.status = 'all'; filters.keyword = ''
  pagination.page = 1; fetchData()
}
function handlePageChange(page: number) { pagination.page = page; fetchData() }
function handleSizeChange(size: number) { pagination.pageSize = size; pagination.page = 1; fetchData() }

/* ---- 详情 ---- */
function handleDetail(row: FraudCase) {
  detailItem.value = row
  detailVisible.value = true
}

/* ---- 新建 / 编辑 ---- */
function handleCreate() {
  isCreating.value = true
  editForm.id = ''; editForm.title = ''; editForm.fraudType = CASE_FRAUD_TYPES[0]
  editForm.riskLevel = 'medium'; editForm.tags = []
  editForm.summary = ''; editForm.process = ''; editForm.tactics = ''; editForm.riskPoints = ''; editForm.suggestions = ''
  editForm.cover = ''; editForm.relatedDetections = 0
  editVisible.value = true
}

function handleEdit(row: FraudCase) {
  isCreating.value = false
  editForm.id = row.id; editForm.title = row.title; editForm.fraudType = row.fraudType
  editForm.riskLevel = row.riskLevel; editForm.tags = [...row.tags]
  editForm.summary = (row as any).summary || ''; editForm.process = row.process; editForm.tactics = row.tactics
  editForm.riskPoints = row.riskPoints; editForm.suggestions = row.suggestions
  editForm.cover = row.cover || ''; editForm.relatedDetections = (row as any).relatedDetections || 0
  editVisible.value = true
}

async function handleSave() {
  if (!editForm.title || !editForm.fraudType || !editForm.process) {
    ElMessage.warning('请填写标题、诈骗类型和诈骗过程')
    return
  }
  editLoading.value = true
  try {
    const data: Record<string, unknown> = {
      title: editForm.title,
      type: 'case',
      category: editForm.fraudType,
      summary: editForm.summary,
      content: JSON.stringify({
        process: editForm.process,
        tactics: editForm.tactics,
        riskPoints: editForm.riskPoints,
        suggestions: editForm.suggestions
      }),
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
async function handlePublish(row: FraudCase) {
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
async function handleDelete(row: FraudCase) {
  try {
    await ElMessageBox.confirm(
      `确认删除案例「${row.title}」？`,
      '删除确认',
      { confirmButtonText: '确认删除', cancelButtonText: '取消', type: 'warning' }
    )
    await deleteContent(row.id)
    ElMessage.success('已删除')
    fetchData()
  } catch { /* 取消 */ }
}

/* ---- 工具 ---- */
function riskLabel(l: RiskLevel): string {
  return { high: '高风险', medium: '中风险', low: '低风险', none: '安全' }[l]
}
function riskTagType(l: RiskLevel): string {
  return { high: 'danger', medium: 'warning', low: 'success', none: 'info' }[l]
}
function statusLabel(s: ContentStatus): string {
  return { draft: '草稿', published: '已发布', archived: '已下架' }[s]
}
function statusTagType(s: ContentStatus): string {
  return { draft: 'info', published: 'success', archived: 'warning' }[s]
}
function formatViews(n: number): string {
  return n >= 10000 ? (n / 10000).toFixed(1) + 'w' : n.toLocaleString()
}

onMounted(() => {
  fetchData()
})
</script>

<template>
  <div class="cases-page">
    <!-- ====== 一、统计卡片 ====== -->
    <div class="stat-row">
      <div class="stat-item" v-for="s in [
        { key:'total', label:'案例总数', icon:'📋', bg:'#eef4ff', fg:'#2868d8', val:stats.total },
        { key:'published', label:'已发布', icon:'✅', bg:'#edf9f3', fg:'#22a56f', val:stats.published },
        { key:'highRisk', label:'高风险案例', icon:'⚠️', bg:'#fff0f0', fg:'#e54545', val:stats.highRisk },
        { key:'fraudTypes', label:'诈骗类型', icon:'🏷️', bg:'#fff8ed', fg:'#f0a040', val:stats.fraudTypes },
        { key:'relatedDetections', label:'关联检测', icon:'🔗', bg:'#f3f0ff', fg:'#7c5cf0', val:stats.relatedDetections.toLocaleString() }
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
        <el-select v-model="filters.fraudType" placeholder="诈骗类型" clearable class="filter-item" @change="handleSearch">
          <el-option label="全部类型" value="all" />
          <el-option v-for="t in CASE_FRAUD_TYPES" :key="t" :label="t" :value="t" />
        </el-select>

        <el-select v-model="filters.riskLevel" placeholder="风险等级" clearable class="filter-item" @change="handleSearch">
          <el-option label="全部等级" value="all" />
          <el-option label="高风险" value="high" />
          <el-option label="中风险" value="medium" />
          <el-option label="低风险" value="low" />
        </el-select>

        <el-select v-model="filters.status" placeholder="状态" clearable class="filter-item" @change="handleSearch">
          <el-option label="全部状态" value="all" />
          <el-option label="已发布" value="published" />
          <el-option label="草稿" value="draft" />
          <el-option label="已下架" value="archived" />
        </el-select>

        <el-input
          v-model="filters.keyword" placeholder="搜索标题 / 类型 / 标签"
          clearable class="filter-search" :prefix-icon="Search"
          @clear="handleSearch" @keyup.enter="handleSearch"
        />

        <el-button type="primary" :icon="Search" @click="handleSearch">搜索</el-button>
        <el-button :icon="Refresh" @click="handleReset">重置</el-button>
        <div class="filter-spacer"></div>
        <el-button type="primary" :icon="Upload" @click="handleCreate">新建案例</el-button>
      </div>
    </div>

    <!-- ====== 三、表格 ====== -->
    <div class="table-card" v-loading="loading">
      <el-table :data="list" stripe style="width:100%">
        <el-table-column label="案例标题" min-width="280" show-overflow-tooltip>
          <template #default="{ row }">
            <span class="case-title" @click="handleDetail(row)">{{ row.title }}</span>
          </template>
        </el-table-column>
        <el-table-column label="诈骗类型" width="120">
          <template #default="{ row }">
            <span class="type-tag">{{ row.fraudType }}</span>
          </template>
        </el-table-column>
        <el-table-column label="风险等级" width="100">
          <template #default="{ row }">
            <el-tag size="small" :type="riskTagType(row.riskLevel)">{{ riskLabel(row.riskLevel) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="发布时间" width="110">
          <template #default="{ row }">
            <span class="time-text">{{ row.publishedAt ? row.publishedAt.slice(0, 10) : '-' }}</span>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="90">
          <template #default="{ row }">
            <el-tag size="small" :type="statusTagType(row.status)">{{ statusLabel(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="浏览量" width="90" align="center" sortable>
          <template #default="{ row }">{{ formatViews(row.viewCount) }}</template>
        </el-table-column>
        <el-table-column label="关联检测" width="90" align="center">
          <template #default="{ row }"><span :class="(row as any).relatedDetections>0?'num-detection':'sub-text'">{{ (row as any).relatedDetections || 0 }}</span></template>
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
    <el-dialog v-model="editVisible" :title="isCreating ? '新建案例' : '编辑案例'" width="760px" :close-on-click-modal="false" destroy-on-close>
      <el-form :model="editForm" label-position="top" class="edit-form">
        <el-form-item label="案例标题" required>
          <el-input v-model="editForm.title" placeholder="请输入案例标题" maxlength="100" show-word-limit />
        </el-form-item>

        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="诈骗类型" required>
              <el-select v-model="editForm.fraudType" placeholder="选择诈骗类型" style="width:100%">
                <el-option v-for="t in CASE_FRAUD_TYPES" :key="t" :label="t" :value="t" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="风险等级" required>
              <el-radio-group v-model="editForm.riskLevel">
                <el-radio-button value="high"><span class="text-danger">高风险</span></el-radio-button>
                <el-radio-button value="medium"><span class="text-warning">中风险</span></el-radio-button>
                <el-radio-button value="low"><span class="text-success">低风险</span></el-radio-button>
              </el-radio-group>
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="标签">
          <el-select v-model="editForm.tags" multiple filterable placeholder="选择或新建标签" style="width:100%">
            <el-option v-for="t in CASE_FRAUD_TYPES" :key="t" :label="t" :value="t" />
          </el-select>
        </el-form-item>

        <el-form-item label="案例概述">
          <el-input v-model="editForm.summary" type="textarea" :rows="3" placeholder="案例简要概述，用于列表展示" maxlength="200" show-word-limit />
        </el-form-item>

        <el-form-item label="诈骗过程" required>
          <el-input v-model="editForm.process" type="textarea" :rows="6" placeholder="详细描述诈骗发生的过程、时间线、涉及金额等" />
        </el-form-item>

        <el-form-item label="诈骗套路">
          <el-input v-model="editForm.tactics" type="textarea" :rows="4" placeholder="分析诈骗分子的具体手法、话术、技术手段等" />
        </el-form-item>

        <el-form-item label="风险点">
          <el-input v-model="editForm.riskPoints" type="textarea" :rows="4" placeholder="列出该案例中的关键风险信号和警示点" />
        </el-form-item>

        <el-form-item label="防范建议">
          <el-input v-model="editForm.suggestions" type="textarea" :rows="4" placeholder="给出针对性的防范措施和建议" />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="editVisible = false">取消</el-button>
        <el-button type="primary" :loading="editLoading" @click="handleSave">保存</el-button>
      </template>
    </el-dialog>

    <!-- ====== 五、详情弹窗 ====== -->
    <el-dialog v-model="detailVisible" title="案例详情" width="760px" destroy-on-close>
      <template v-if="detailItem">
        <div class="detail-body">
          <!-- 头部信息 -->
          <div class="detail-head">
            <h2 class="detail-title">{{ detailItem.title }}</h2>
            <div class="detail-meta">
              <el-tag size="small" :type="riskTagType(detailItem.riskLevel)">{{ riskLabel(detailItem.riskLevel) }}</el-tag>
              <span class="meta-divider">|</span>
              <span class="meta-fraud-type">{{ detailItem.fraudType }}</span>
              <span class="meta-divider">|</span>
              <span>{{ detailItem.publishedAt ? detailItem.publishedAt.slice(0,10) : '未发布' }}</span>
              <span class="meta-divider">|</span>
              <span>👁 {{ formatViews(detailItem.viewCount) }}</span>
              <span class="meta-divider">|</span>
              <span>🔗 {{ (detailItem as any).relatedDetections || 0 }} 次关联检测</span>
            </div>
            <div class="detail-tags" v-if="detailItem.tags.length">
              <el-tag v-for="t in detailItem.tags" :key="t" size="small" type="info" style="margin-right:6px;">{{ t }}</el-tag>
            </div>
          </div>

          <!-- 案例概述 -->
          <div class="detail-section" v-if="(detailItem as any).summary">
            <div class="section-head">📋 案例概述</div>
            <div class="section-content">{{ (detailItem as any).summary }}</div>
          </div>

          <!-- 诈骗过程 -->
          <div class="detail-section">
            <div class="section-head">🕐 诈骗过程</div>
            <div class="section-content">{{ detailItem.process }}</div>
          </div>

          <!-- 诈骗套路 -->
          <div class="detail-section" v-if="detailItem.tactics">
            <div class="section-head">🎯 诈骗套路</div>
            <div class="section-content">{{ detailItem.tactics }}</div>
          </div>

          <!-- 风险点 -->
          <div class="detail-section" v-if="detailItem.riskPoints">
            <div class="section-head">⚠️ 风险点</div>
            <div class="section-content">{{ detailItem.riskPoints }}</div>
          </div>

          <!-- 防范建议 -->
          <div class="detail-section" v-if="detailItem.suggestions">
            <div class="section-head">🛡️ 防范建议</div>
            <div class="section-content suggestions">{{ detailItem.suggestions }}</div>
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
.cases-page { display: flex; flex-direction: column; gap: 16px; }

/* ====== 统计 ====== */
.stat-row { display: grid; grid-template-columns: repeat(5, 1fr); gap: 16px; }
.stat-item {
  flex: 1; background: var(--bg-card); border: 1px solid var(--border-light);
  border-radius: var(--radius-lg); padding: 16px 20px;
  display: flex; align-items: center; gap: 14px; transition: box-shadow 0.2s ease;
}
.stat-item:hover { box-shadow: var(--shadow-md); }
.num-detection { font-weight: 700; color: var(--color-primary); }
.sub-text { font-size: 13px; color: var(--text-secondary); }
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
.filter-item { width: 130px; }
.filter-search { width: 220px; }
.filter-spacer { flex: 1; }

/* ====== 表格 ====== */
.table-card {
  background: var(--bg-card); border: 1px solid var(--border-light);
  border-radius: var(--radius-lg); overflow: hidden;
}
.case-title { color: var(--color-primary); cursor: pointer; font-weight: 500; }
.case-title:hover { text-decoration: underline; }
.type-tag { font-size: 13px; color: var(--text-secondary); padding: 2px 8px; background: var(--bg-hover); border-radius: 4px; }
.time-text { font-size: 13px; color: var(--text-secondary); }
.pagination-wrap {
  display: flex; justify-content: flex-end;
  padding: 14px 20px; border-top: 1px solid var(--border-light);
}

/* ====== 编辑弹窗 ====== */
.edit-form { padding: 4px 0; }

/* ====== 详情弹窗 ====== */
.detail-body { max-height: 62vh; overflow-y: auto; }

.detail-head { margin-bottom: 20px; padding-bottom: 16px; border-bottom: 1px solid var(--border-light); }

.detail-title { font-size: 19px; font-weight: 700; color: var(--text-primary); margin: 0 0 10px; line-height: 1.4; }

.detail-meta {
  display: flex; align-items: center; gap: 8px;
  font-size: 13px; color: var(--text-secondary);
}
.meta-divider { color: var(--border-hover); }
.meta-fraud-type { font-weight: 600; color: var(--text-primary); }
.detail-tags { margin-top: 10px; }

.detail-section {
  margin-bottom: 18px;
  background: var(--bg-hover);
  border-radius: var(--radius-md);
  padding: 16px 18px;
}

.section-head {
  font-size: 15px; font-weight: 600; color: var(--text-primary);
  margin-bottom: 10px; padding-bottom: 10px;
  border-bottom: 1px solid var(--border-light);
}

.section-content {
  font-size: 14px; color: var(--text-regular); line-height: 1.8;
  white-space: pre-wrap;
}

.section-content.suggestions {
  color: #16734b; background: #edf9f3;
  padding: 12px 16px; border-radius: var(--radius-sm);
}

.text-danger { color: var(--color-danger); }
.text-warning { color: var(--color-warning); }
.text-success { color: var(--color-success); }
</style>
