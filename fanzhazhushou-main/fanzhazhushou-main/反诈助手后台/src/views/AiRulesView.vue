<script setup lang="ts">
/* ============================================================
   AiRulesView — AI 风险规则管理
   统计 · 筛选 · 表格(启停开关) · 新增/编辑弹窗 · 详情弹窗
   ============================================================ */

import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Refresh, View, Edit, Delete, Upload, Plus } from '@element-plus/icons-vue'
import { fetchRiskRules, updateRiskRuleStatus, createRiskRule, updateRiskRule, deleteRiskRule } from '../api/risk'
import type { AiRuleConfig, RuleType, RiskLevel } from '../types'

const RULE_FRAUD_TYPES = ['冒充客服', '刷单诈骗', '虚假投资', 'AI换脸诈骗', '冒充公检法', '交友诈骗', '虚假贷款', '养老诈骗', '其他']

/* ---- 统计 ---- */
const stats = ref({ total: 0, enabled: 0, disabled: 0, types: 0 })

/* ---- 筛选 ---- */
const filters = reactive({
  type: 'all' as string,
  fraudType: 'all' as string,
  riskLevel: 'all' as string,
  status: 'all' as string,
  keyword: ''
})

/* ---- 分页 ---- */
const pagination = reactive({ page: 1, pageSize: 10, total: 0 })
const list = ref<AiRuleConfig[]>([])
const loading = ref(false)

/* ---- 编辑弹窗 ---- */
const editVisible = ref(false)
const editLoading = ref(false)
const isCreating = ref(false)
const editForm = reactive({
  id: '',
  name: '',
  type: 'text' as RuleType,
  fraudType: '',
  riskLevel: 'medium' as RiskLevel,
  keywords: [] as string[],
  description: '',
  enabled: true
})
const keywordInput = ref('')

/* ---- 详情弹窗 ---- */
const detailVisible = ref(false)
const detailItem = ref<AiRuleConfig | null>(null)

/* ---- 数据 ---- */
async function fetchData() {
  loading.value = true
  try {
    const params: Record<string, unknown> = { page: pagination.page, pageSize: pagination.pageSize }
    if (filters.fraudType !== 'all') params.fraudType = filters.fraudType
    if (filters.status !== 'all') params.status = filters.status
    const res = await fetchRiskRules(params)
    if (res.data) {
      const rawList = res.data.list as Record<string, unknown>[]
      list.value = rawList.map((r) => ({
        id: r.id as string,
        name: r.name as string,
        type: (r.type || 'text') as RuleType,
        fraudType: r.fraudType as string,
        riskLevel: (r.riskLevel || 'medium') as RiskLevel,
        keywords: (r.keywords || []) as string[],
        description: (r.description || '') as string,
        enabled: r.status === 'active',
        updatedAt: (r.createdAt as string) || '',
        createdAt: (r.createdAt as string) || ''
      } as AiRuleConfig))
      pagination.total = res.data.total
      const all = rawList
      stats.value = {
        total: res.data.total,
        enabled: all.filter((r) => r.status === 'active').length,
        disabled: all.filter((r) => r.status !== 'active').length,
        types: new Set(all.map((r) => r.fraudType).filter(Boolean)).size
      }
    }
  } catch {
    ElMessage.error('获取规则列表失败')
  } finally {
    loading.value = false
  }
}

function handleSearch() { pagination.page = 1; fetchData() }
function handleReset() {
  filters.type = 'all'; filters.fraudType = 'all'
  filters.riskLevel = 'all'; filters.status = 'all'; filters.keyword = ''
  pagination.page = 1; fetchData()
}
function handlePageChange(page: number) { pagination.page = page; fetchData() }
function handleSizeChange(size: number) { pagination.pageSize = size; pagination.page = 1; fetchData() }

/* ---- 工具 ---- */
function typeIcon(t: RuleType): string { return { text: '📝', image: '🖼️', audio: '🎙️', video: '🎬' }[t] }
function typeLabel(t: RuleType): string { return { text: '文本规则', image: '图片规则', audio: '音频规则', video: '视频规则' }[t] }
function typeTag(t: RuleType): string { return { text: '', image: 'success', audio: 'warning', video: 'danger' }[t] }
function riskLabel(l: RiskLevel): string { return { high: '高风险', medium: '中风险', low: '低风险', none: '安全' }[l] }
function riskTagType(l: RiskLevel): string { return { high: 'danger', medium: 'warning', low: 'success', none: 'info' }[l] }

/* ---- 启停切换 ---- */
async function handleToggle(row: AiRuleConfig) {
  const newStatus = row.enabled ? 'disabled' : 'active'
  try {
    await updateRiskRuleStatus(row.id, newStatus)
    row.enabled = !row.enabled
    ElMessage.success(row.enabled ? `规则「${row.name}」已启用` : `规则「${row.name}」已关闭`)
  } catch {
    ElMessage.error('操作失败')
  }
}

/* ---- 详情 ---- */
function handleDetail(row: AiRuleConfig) {
  detailItem.value = row
  detailVisible.value = true
}

/* ---- 关键词管理 ---- */
function addKeyword() {
  const kw = keywordInput.value.trim()
  if (kw && !editForm.keywords.includes(kw)) {
    editForm.keywords.push(kw)
  }
  keywordInput.value = ''
}

function removeKeyword(idx: number) {
  editForm.keywords.splice(idx, 1)
}

/* ---- 新建 / 编辑 ---- */
function handleCreate() {
  isCreating.value = true
  editForm.id = ''; editForm.name = ''; editForm.type = 'text'
  editForm.fraudType = RULE_FRAUD_TYPES[0]; editForm.riskLevel = 'medium'
  editForm.keywords = []; editForm.description = ''; editForm.enabled = true
  keywordInput.value = ''
  editVisible.value = true
}

function handleEdit(row: AiRuleConfig) {
  isCreating.value = false
  editForm.id = row.id; editForm.name = row.name; editForm.type = row.type
  editForm.fraudType = row.fraudType; editForm.riskLevel = row.riskLevel
  editForm.keywords = [...row.keywords]; editForm.description = row.description
  editForm.enabled = row.enabled
  keywordInput.value = ''
  editVisible.value = true
}

async function handleSave() {
  if (!editForm.name || !editForm.fraudType || editForm.keywords.length === 0) {
    ElMessage.warning('请填写规则名称、诈骗类型和至少一个关键词')
    return
  }
  editLoading.value = true
  try {
    const params: Record<string, unknown> = {
      name: editForm.name,
      type: editForm.type,
      fraudType: editForm.fraudType,
      riskLevel: editForm.riskLevel,
      keywords: JSON.stringify(editForm.keywords),
      description: editForm.description,
      status: editForm.enabled ? 'active' : 'disabled',
    }
    if (isCreating.value) {
      await createRiskRule(params)
      ElMessage.success('新建成功')
    } else {
      await updateRiskRule(editForm.id, params)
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

/* ---- 删除 ---- */
async function handleDelete(row: AiRuleConfig) {
  try {
    await ElMessageBox.confirm(
      `确认删除规则「${row.name}」？`,
      '删除确认',
      { confirmButtonText: '确认删除', cancelButtonText: '取消', type: 'warning' }
    )
    await deleteRiskRule(row.id)
    await fetchData()
    ElMessage.success('已删除')
  } catch { /* 取消 */ }
}

onMounted(() => {
  fetchData()
})
</script>

<template>
  <div class="rules-page">
    <!-- ====== 一、统计卡片 ====== -->
    <div class="stat-row">
      <div class="stat-item" v-for="s in [
        { key:'total', label:'规则总数', icon:'🛡️', bg:'#eef4ff', fg:'#2868d8', val:stats.total },
        { key:'enabled', label:'已启用', icon:'✅', bg:'#edf9f3', fg:'#22a56f', val:stats.enabled },
        { key:'disabled', label:'已禁用', icon:'⏸️', bg:'#f5f5f5', fg:'#999', val:stats.disabled },
        { key:'types', label:'规则类型', icon:'📂', bg:'#fff8ed', fg:'#f0a040', val:stats.types }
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
        <el-select v-model="filters.type" placeholder="规则类型" clearable class="filter-item" @change="handleSearch">
          <el-option label="全部类型" value="all" />
          <el-option label="📝 文本规则" value="text" />
          <el-option label="🖼️ 图片规则" value="image" />
          <el-option label="🎙️ 音频规则" value="audio" />
          <el-option label="🎬 视频规则" value="video" />
        </el-select>

        <el-select v-model="filters.fraudType" placeholder="诈骗类型" clearable class="filter-item" @change="handleSearch">
          <el-option label="全部类型" value="all" />
          <el-option v-for="t in RULE_FRAUD_TYPES" :key="t" :label="t" :value="t" />
        </el-select>

        <el-select v-model="filters.riskLevel" placeholder="风险等级" clearable class="filter-item" @change="handleSearch">
          <el-option label="全部等级" value="all" />
          <el-option label="高风险" value="high" />
          <el-option label="中风险" value="medium" />
          <el-option label="低风险" value="low" />
        </el-select>

        <el-select v-model="filters.status" placeholder="启用状态" clearable class="filter-item" @change="handleSearch">
          <el-option label="全部状态" value="all" />
          <el-option label="已启用" value="enabled" />
          <el-option label="已禁用" value="disabled" />
        </el-select>

        <el-input
          v-model="filters.keyword" placeholder="搜索规则名称 / 关键词"
          clearable class="filter-search" :prefix-icon="Search"
          @clear="handleSearch" @keyup.enter="handleSearch"
        />

        <el-button type="primary" :icon="Search" @click="handleSearch">搜索</el-button>
        <el-button :icon="Refresh" @click="handleReset">重置</el-button>
        <div class="filter-spacer"></div>
        <el-button type="primary" :icon="Upload" @click="handleCreate">新建规则</el-button>
      </div>
    </div>

    <!-- ====== 三、表格 ====== -->
    <div class="table-card" v-loading="loading">
      <el-table :data="list" stripe style="width:100%">
        <el-table-column label="规则名称" min-width="200" show-overflow-tooltip>
          <template #default="{ row }">
            <span class="rule-name" @click="handleDetail(row)">
              <span class="rule-type-icon">{{ typeIcon(row.type) }}</span>
              {{ row.name }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="规则类型" width="110">
          <template #default="{ row }">
            <el-tag size="small" :type="typeTag(row.type)">{{ typeLabel(row.type) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="诈骗类型" width="110">
          <template #default="{ row }">
            <span class="fraud-type-text">{{ row.fraudType }}</span>
          </template>
        </el-table-column>
        <el-table-column label="关键词" min-width="180">
          <template #default="{ row }">
            <div class="keyword-tags">
              <el-tag v-for="(k, ki) in row.keywords.slice(0, 4)" :key="ki" size="small" type="info" class="kw-tag">{{ k }}</el-tag>
              <span v-if="row.keywords.length > 4" class="kw-more">+{{ row.keywords.length - 4 }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="风险等级" width="90">
          <template #default="{ row }">
            <el-tag size="small" :type="riskTagType(row.riskLevel)">{{ riskLabel(row.riskLevel) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="80" align="center">
          <template #default="{ row }">
            <el-switch
              :model-value="row.enabled" size="small"
              active-color="#22a56f" inactive-color="#dcdfe6"
              @change="handleToggle(row)"
            />
          </template>
        </el-table-column>
        <el-table-column label="更新时间" width="110">
          <template #default="{ row }">
            <span class="time-text">{{ row.updatedAt.slice(0, 10) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button size="small" type="primary" link :icon="View" @click="handleDetail(row)">详情</el-button>
            <el-button size="small" type="primary" link :icon="Edit" @click="handleEdit(row)">编辑</el-button>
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
    <el-dialog v-model="editVisible" :title="isCreating ? '新建规则' : '编辑规则'" width="700px" :close-on-click-modal="false" destroy-on-close>
      <el-form :model="editForm" label-position="top" class="edit-form">
        <el-form-item label="规则名称" required>
          <el-input v-model="editForm.name" placeholder="请输入规则名称" maxlength="80" show-word-limit />
        </el-form-item>

        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="规则类型" required>
              <el-select v-model="editForm.type" style="width:100%">
                <el-option label="📝 文本规则" value="text" />
                <el-option label="🖼️ 图片规则" value="image" />
                <el-option label="🎙️ 音频规则" value="audio" />
                <el-option label="🎬 视频规则" value="video" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="诈骗类型" required>
              <el-select v-model="editForm.fraudType" placeholder="选择诈骗类型" style="width:100%">
                <el-option v-for="t in RULE_FRAUD_TYPES" :key="t" :label="t" :value="t" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="风险等级" required>
              <el-radio-group v-model="editForm.riskLevel">
                <el-radio-button value="high"><span class="text-danger">高风险</span></el-radio-button>
                <el-radio-button value="medium"><span class="text-warning">中风险</span></el-radio-button>
                <el-radio-button value="low"><span class="text-success">低风险</span></el-radio-button>
              </el-radio-group>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="启用状态">
              <div class="enable-row">
                <el-switch v-model="editForm.enabled" active-color="#22a56f" />
                <span class="enable-label">{{ editForm.enabled ? '已启用' : '已禁用' }}</span>
              </div>
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="关键词" required>
          <div class="kw-manager">
            <div class="kw-tags-display">
              <el-tag
                v-for="(kw, ki) in editForm.keywords" :key="ki"
                closable size="small" type="primary"
                class="kw-edit-tag" @close="removeKeyword(ki)"
              >{{ kw }}</el-tag>
              <span v-if="editForm.keywords.length === 0" class="kw-placeholder">尚未添加关键词</span>
            </div>
            <div class="kw-input-row">
              <el-input
                v-model="keywordInput" placeholder="输入关键词后按回车添加"
                size="small" class="kw-input" maxlength="20"
                @keyup.enter="addKeyword"
              />
              <el-button size="small" :icon="Plus" @click="addKeyword">添加</el-button>
            </div>
          </div>
        </el-form-item>

        <el-form-item label="规则描述">
          <el-input v-model="editForm.description" type="textarea" :rows="4" placeholder="描述该规则的检测逻辑和触发条件" />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="editVisible = false">取消</el-button>
        <el-button type="primary" :loading="editLoading" @click="handleSave">保存</el-button>
      </template>
    </el-dialog>

    <!-- ====== 五、详情弹窗 ====== -->
    <el-dialog v-model="detailVisible" title="规则详情" width="660px" destroy-on-close>
      <template v-if="detailItem">
        <div class="detail-body">
          <div class="detail-head">
            <h2 class="detail-title">
              <span class="rule-type-icon large">{{ typeIcon(detailItem.type) }}</span>
              {{ detailItem.name }}
            </h2>
            <div class="detail-meta">
              <el-tag size="small" :type="riskTagType(detailItem.riskLevel)">{{ riskLabel(detailItem.riskLevel) }}</el-tag>
              <span class="meta-divider">|</span>
              <span>{{ typeLabel(detailItem.type) }}</span>
              <span class="meta-divider">|</span>
              <span class="meta-fraud-type">{{ detailItem.fraudType }}</span>
              <span class="meta-divider">|</span>
              <span :class="detailItem.enabled ? 'text-success' : 'text-muted'">{{ detailItem.enabled ? '● 已启用' : '○ 已禁用' }}</span>
            </div>
          </div>

          <div class="detail-section">
            <div class="section-head">🔑 关键词 ({{ detailItem.keywords.length }})</div>
            <div class="section-kw">
              <el-tag v-for="(k, ki) in detailItem.keywords" :key="ki" size="small" type="primary" class="detail-kw-tag">{{ k }}</el-tag>
            </div>
          </div>

          <div class="detail-section">
            <div class="section-head">📋 规则描述</div>
            <div class="section-content">{{ detailItem.description || '暂无描述' }}</div>
          </div>

          <div class="detail-section meta-section">
            <div class="meta-item">
              <span class="meta-label">规则 ID</span>
              <span class="meta-val">{{ detailItem.id }}</span>
            </div>
            <div class="meta-item">
              <span class="meta-label">创建时间</span>
              <span class="meta-val">{{ detailItem.createdAt }}</span>
            </div>
            <div class="meta-item">
              <span class="meta-label">更新时间</span>
              <span class="meta-val">{{ detailItem.updatedAt }}</span>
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
.rules-page { display: flex; flex-direction: column; gap: 16px; }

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
.filter-item { width: 130px; }
.filter-search { width: 220px; }
.filter-spacer { flex: 1; }

/* ====== 表格 ====== */
.table-card {
  background: var(--bg-card); border: 1px solid var(--border-light);
  border-radius: var(--radius-lg); overflow: hidden;
}
.rule-name { cursor: pointer; font-weight: 500; display: flex; align-items: center; gap: 6px; }
.rule-name:hover { color: var(--color-primary); text-decoration: underline; }
.rule-type-icon { font-size: 16px; flex-shrink: 0; }
.rule-type-icon.large { font-size: 22px; }
.fraud-type-text { font-size: 13px; color: var(--text-secondary); }
.keyword-tags { display: flex; flex-wrap: wrap; gap: 4px; align-items: center; }
.kw-tag { margin: 0; }
.kw-more { font-size: 12px; color: var(--text-secondary); margin-left: 2px; }
.time-text { font-size: 13px; color: var(--text-secondary); }
.pagination-wrap {
  display: flex; justify-content: flex-end;
  padding: 14px 20px; border-top: 1px solid var(--border-light);
}

/* ====== 编辑弹窗 ====== */
.edit-form { padding: 4px 0; }
.enable-row { display: flex; align-items: center; gap: 10px; padding-top: 6px; }
.enable-label { font-size: 14px; color: var(--text-secondary); }

/* 关键词管理 */
.kw-manager { width: 100%; }
.kw-tags-display {
  min-height: 36px; border: 1px solid var(--border-light);
  border-radius: var(--radius-sm); padding: 8px 10px; margin-bottom: 8px;
  display: flex; flex-wrap: wrap; gap: 6px; align-items: center;
  background: var(--bg-page);
}
.kw-edit-tag { margin: 0; }
.kw-placeholder { font-size: 13px; color: var(--text-placeholder); }
.kw-input-row { display: flex; gap: 8px; }
.kw-input { flex: 1; }

/* ====== 详情弹窗 ====== */
.detail-body { max-height: 62vh; overflow-y: auto; }
.detail-head { margin-bottom: 20px; padding-bottom: 16px; border-bottom: 1px solid var(--border-light); }
.detail-title { font-size: 19px; font-weight: 700; color: var(--text-primary); margin: 0 0 10px; display: flex; align-items: center; gap: 8px; }
.detail-meta { display: flex; align-items: center; gap: 8px; font-size: 13px; color: var(--text-secondary); }
.meta-divider { color: var(--border-hover); }
.meta-fraud-type { font-weight: 600; color: var(--text-primary); }

.detail-section { margin-bottom: 18px; }
.detail-section.meta-section {
  background: var(--bg-hover); border-radius: var(--radius-md); padding: 14px 16px;
  display: flex; flex-direction: column; gap: 10px;
}
.section-head { font-size: 15px; font-weight: 600; color: var(--text-primary); margin-bottom: 10px; }
.section-content { font-size: 14px; color: var(--text-regular); line-height: 1.8; white-space: pre-wrap; }

.section-kw { display: flex; flex-wrap: wrap; gap: 6px; }
.detail-kw-tag { margin: 0; }

.meta-item { display: flex; align-items: center; gap: 12px; }
.meta-label { font-size: 13px; color: var(--text-secondary); width: 70px; flex-shrink: 0; }
.meta-val { font-size: 13px; color: var(--text-primary); font-family: 'SF Mono', 'Menlo', monospace; }

/* ====== 工具色 ====== */
.text-danger { color: var(--color-danger); }
.text-warning { color: var(--color-warning); }
.text-success { color: var(--color-success); }
.text-muted { color: var(--text-secondary); }
</style>
