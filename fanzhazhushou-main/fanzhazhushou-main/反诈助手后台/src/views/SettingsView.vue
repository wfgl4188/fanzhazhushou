<script setup lang="ts">
/* ============================================================
   SettingsView — 系统管理 · 系统配置
   数据来源: GET/PUT /admin/settings → sys_configs
   ============================================================ */

import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Edit } from '@element-plus/icons-vue'
import { fetchSettings, updateSetting } from '../api/settings'

interface ConfigItem {
  key: string; label: string; value: string; description: string; type: 'text' | 'number' | 'switch' | 'select'
  options?: string[]; editing?: boolean; editValue?: string
}

interface ConfigGroup { group: string; icon: string; items: ConfigItem[] }

// 预设分组映射
const GROUP_MAP: Record<string, { group: string; icon: string; label: string; type: string; options?: string[] }> = {
  site_name:      { group: '基础配置', icon: '⚙️', label: '系统名称', type: 'text' },
  logo_text:      { group: '基础配置', icon: '⚙️', label: 'Logo 文字', type: 'text' },
  records_per_page: { group: '基础配置', icon: '⚙️', label: '每页记录数', type: 'number' },
  session_timeout:  { group: '基础配置', icon: '⚙️', label: '登录超时(分钟)', type: 'number' },
  mfa_required:       { group: '安全设置', icon: '🔒', label: '强制双因素认证', type: 'switch' },
  password_min_length: { group: '安全设置', icon: '🔒', label: '密码最小长度', type: 'number' },
  login_fail_lock:     { group: '安全设置', icon: '🔒', label: '登录失败锁定次数', type: 'number' },
  audit_log_retention: { group: '安全设置', icon: '🔒', label: '审计日志保留(天)', type: 'number' },
  auto_detection:        { group: 'AI 检测配置', icon: '🤖', label: '自动检测开关', type: 'switch' },
  risk_threshold_high:   { group: 'AI 检测配置', icon: '🤖', label: '高风险阈值', type: 'number' },
  risk_threshold_medium: { group: 'AI 检测配置', icon: '🤖', label: '中风险阈值', type: 'number' },
  default_model:         { group: 'AI 检测配置', icon: '🤖', label: '默认检测模型', type: 'select', options: ['fraud-detect-v3', 'fraud-detect-v2', 'multimodal-v1'] },
}

const paramGroups = ref<ConfigGroup[]>([])

async function loadSettings() {
  try {
    const res = await fetchSettings()
    const data = (res.data || []) as Record<string, unknown>[]
    const groupOrder = ['基础配置', '安全设置', 'AI 检测配置']
    const groups: Record<string, ConfigItem[]> = {}
    for (const g of groupOrder) groups[g] = []

    for (const item of data) {
      const key = item.configKey as string
      const meta = GROUP_MAP[key]
      if (!meta) continue // 跳过未映射的配置
      if (!groups[meta.group]) groups[meta.group] = []
      groups[meta.group].push({
        key,
        label: meta.label,
        value: (item.configValue as string) || '',
        description: (item.description as string) || '',
        type: meta.type as ConfigItem['type'],
        options: meta.options,
      })
    }

    paramGroups.value = groupOrder
      .filter(g => groups[g] && groups[g].length > 0)
      .map(g => ({ group: g, icon: groupOrder.indexOf(g) === 0 ? '⚙️' : groupOrder.indexOf(g) === 1 ? '🔒' : '🤖', items: groups[g] }))
  } catch { ElMessage.error('获取系统配置失败') }
}

async function handleEditParam(item: ConfigItem) {
  if (item.editing) {
    // 保存
    try {
      await updateSetting(item.key, item.editValue || item.value)
      item.value = item.editValue || item.value
      item.editing = false
      ElMessage.success(`已更新「${item.label}」`)
    } catch { ElMessage.error('保存失败') }
  } else {
    // 进入编辑
    item.editValue = item.value
    item.editing = true
  }
}

function handleCancelEdit(item: ConfigItem) {
  item.editValue = item.value
  item.editing = false
}

onMounted(() => loadSettings())
</script>

<template>
  <div class="page">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2 class="page-title">系统配置</h2>
      <p class="page-desc">管理系统基础参数、安全策略和AI检测阈值</p>
    </div>

    <!-- 参数分组卡片 -->
    <div class="params-grid">
      <div class="param-group-card" v-for="group in paramGroups" :key="group.group">
        <div class="param-group-header">
          <span class="param-group-icon">{{ group.icon }}</span>
          <span class="param-group-title">{{ group.group }}</span>
        </div>
        <div class="param-group-divider"></div>
        <div class="param-items">
          <div class="param-item" v-for="item in group.items" :key="item.key">
            <div class="param-item-left">
              <div class="param-item-label">{{ item.label }}</div>
              <div class="param-item-desc">{{ item.description }}</div>
            </div>
            <div class="param-item-right">
              <template v-if="item.type === 'text'">
                <el-input :model-value="item.editing ? item.editValue : item.value" size="default" class="param-input" :disabled="!item.editing" @update:model-value="v => item.editValue = v" />
              </template>
              <template v-else-if="item.type === 'number'">
                <el-input-number :model-value="Number(item.editing ? item.editValue : item.value)" size="default" class="param-input-num" :disabled="!item.editing" @update:model-value="v => item.editValue = String(v)" />
              </template>
              <template v-else-if="item.type === 'switch'">
                <el-switch :model-value="(item.editing ? item.editValue : item.value) === 'true'" :disabled="!item.editing" @update:model-value="v => item.editValue = String(v)" />
              </template>
              <template v-else-if="item.type === 'select'">
                <el-select :model-value="item.editing ? item.editValue : item.value" size="default" class="param-select" :disabled="!item.editing" @update:model-value="v => item.editValue = v as string">
                  <el-option v-for="opt in item.options" :key="opt" :label="opt" :value="opt" />
                </el-select>
              </template>
              <template v-if="item.editing">
                <el-button size="small" type="primary" @click="handleEditParam(item)">保存</el-button>
                <el-button size="small" @click="handleCancelEdit(item)">取消</el-button>
              </template>
              <template v-else>
                <el-button size="small" :icon="Edit" round @click="handleEditParam(item)">编辑</el-button>
              </template>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 提示 -->
    <div class="params-hint" v-if="paramGroups.length === 0">
      ⚠️ 暂未配置系统参数。请先在数据库 sys_configs 表中添加配置项。
    </div>
  </div>
</template>

<style scoped>
.page { display: flex; flex-direction: column; gap: 20px; }

.page-header { margin-bottom: 0; }
.page-title { font-size: 18px; font-weight: 700; color: var(--text-primary); margin: 0 0 4px; }
.page-desc { font-size: 13px; color: var(--text-secondary); margin: 0; }

.params-grid { display: flex; flex-direction: column; gap: 16px; }

.param-group-card {
  background: var(--bg-card);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-lg);
  overflow: hidden;
}

.param-group-header {
  display: flex; align-items: center; gap: 10px;
  padding: 18px 22px;
}

.param-group-icon { font-size: 18px; }
.param-group-title { font-size: 16px; font-weight: 600; color: var(--text-primary); }

.param-group-divider { height: 1px; background: var(--border-light); margin: 0 22px; }

.param-items { padding: 8px 0; }

.param-item {
  display: flex; align-items: center; justify-content: space-between;
  padding: 14px 22px;
  transition: background 0.15s ease;
}
.param-item:hover { background: var(--bg-hover); }
.param-item + .param-item { border-top: 1px solid var(--border-light); }

.param-item-left { flex: 1; min-width: 0; padding-right: 24px; }
.param-item-label { font-size: 14px; font-weight: 500; color: var(--text-primary); margin-bottom: 3px; }
.param-item-desc { font-size: 12px; color: var(--text-placeholder); line-height: 1.5; }

.param-item-right { display: flex; align-items: center; gap: 10px; flex-shrink: 0; }
.param-input { width: 260px; }
.param-input-num { width: 160px; }
.param-select { width: 200px; }

.params-hint {
  background: #fff8ed;
  border: 1px solid #f0a040;
  border-radius: var(--radius-md);
  padding: 12px 16px;
  font-size: 13px;
  color: #b07020;
  line-height: 1.6;
}

@media (max-width: 768px) {
  .param-item { flex-direction: column; align-items: flex-start; gap: 10px; }
  .param-item-right { width: 100%; }
  .param-input { width: 100%; }
}
</style>
