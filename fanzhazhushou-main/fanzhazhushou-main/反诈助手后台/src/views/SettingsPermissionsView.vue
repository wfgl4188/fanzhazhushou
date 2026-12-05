<script setup lang="ts">
/* ============================================================
   SettingsPermissionsView — 系统管理 · 权限管理
   数据来源: GET/PUT /admin/permissions
   ============================================================ */

import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { fetchPermissions, updatePermissions } from '../api/settings'

interface RoleItem {
  key: string; name: string; description: string; color: string; userCount: number; permissions: string[]
}
interface PermDef {
  key: string; label: string; children?: { key: string; label: string; description: string }[]
}

const loading = ref(true)

/* ---- 后端数据 ---- */
const roles = ref<RoleItem[]>([])
const permModules = ref<PermDef[]>([])
const totalPerms = ref(0)

/* ---- 权限矩阵 (本地可编辑副本) ---- */
const permissionMatrix = ref<Record<string, Set<string>>>({})
const activeRole = ref('admin')

const activeRoleMeta = computed(() => roles.value.find(r => r.key === activeRole.value))

async function loadData() {
  loading.value = true
  try {
    const res = await fetchPermissions()
    if (res.data) {
      roles.value = res.data.roles
      permModules.value = res.data.permModules
      totalPerms.value = res.data.totalPerms
      // 构建 Set 矩阵
      const matrix: Record<string, Set<string>> = {}
      for (const r of res.data.roles) {
        matrix[r.key] = new Set(r.permissions)
      }
      permissionMatrix.value = matrix
    }
  } catch { ElMessage.error('获取权限配置失败') }
  finally { loading.value = false }
}

function hasPerm(role: string, perm: string): boolean {
  return permissionMatrix.value[role]?.has(perm) ?? false
}

async function togglePerm(role: string, perm: string) {
  const set = permissionMatrix.value[role]
  if (!set) return
  if (set.has(perm)) {
    set.delete(perm)
  } else {
    set.add(perm)
  }
  try {
    await updatePermissions(role, [...set])
    ElMessage.success(`已更新「${roles.value.find(r => r.key === role)?.name}」的权限`)
    // 刷新数据以同步
    await loadData()
  } catch {
    // 回滚本地修改
    if (set.has(perm)) { set.delete(perm) } else { set.add(perm) }
    ElMessage.error('保存权限失败')
  }
}

function getPermCount(role: string): number {
  return permissionMatrix.value[role]?.size ?? 0
}

onMounted(() => loadData())
</script>

<template>
  <div class="page" v-loading="loading">
    <!-- 角色卡片 -->
    <div class="role-cards">
      <div class="role-card" v-for="role in roles" :key="role.key" :class="{ active: activeRole === role.key }" @click="activeRole = role.key">
        <div class="rc-header">
          <div class="rc-dot" :style="{ background: role.color }"></div>
          <div class="rc-name">{{ role.name }}</div>
        </div>
        <div class="rc-desc">{{ role.description }}</div>
        <div class="rc-meta">
          <span>{{ role.userCount }} 人</span>
          <span class="sep">|</span>
          <span>{{ getPermCount(role.key) }}/{{ totalPerms }} 权限</span>
        </div>
      </div>
    </div>

    <!-- 权限矩阵 -->
    <div class="perm-matrix">
      <div class="perm-section" v-for="mod in permModules" :key="mod.key">
        <div class="perm-section-title">{{ mod.label }}</div>
        <div class="perm-list">
          <label class="perm-item" v-for="perm in mod.children" :key="perm.key" :title="perm.description">
            <el-checkbox
              :model-value="hasPerm(activeRole, perm.key)"
              @change="togglePerm(activeRole, perm.key)"
              :disabled="activeRole === 'super_admin'"
            />
            <span class="perm-label">{{ perm.label }}</span>
            <span class="perm-desc">{{ perm.description }}</span>
          </label>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.page { display: flex; flex-direction: column; gap: 16px; }

.role-cards { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; }
.role-card { background: var(--bg-card); border: 2px solid var(--border-light); border-radius: var(--radius-lg); padding: 16px; cursor: pointer; transition: all 0.2s ease; }
.role-card:hover { border-color: var(--border-hover); box-shadow: var(--shadow-sm); }
.role-card.active { border-color: var(--color-primary); background: #f8faff; }
.rc-header { display: flex; align-items: center; gap: 8px; margin-bottom: 8px; }
.rc-dot { width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0; }
.rc-name { font-size: 15px; font-weight: 700; color: var(--text-primary); }
.rc-desc { font-size: 12px; color: var(--text-secondary); margin-bottom: 8px; line-height: 1.5; }
.rc-meta { font-size: 12px; color: var(--text-placeholder); }

.perm-matrix { display: flex; flex-direction: column; gap: 0; background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); overflow: hidden; }
.perm-section { padding: 16px 20px; border-bottom: 1px solid var(--border-light); }
.perm-section:last-child { border-bottom: none; }
.perm-section-title { font-size: 14px; font-weight: 700; color: var(--text-primary); margin-bottom: 10px; }
.perm-list { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px 24px; }
.perm-item { display: flex; align-items: center; gap: 8px; cursor: pointer; }
.perm-label { font-size: 13px; color: var(--text-primary); white-space: nowrap; }
.perm-desc { font-size: 11px; color: var(--text-placeholder); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

.sep { color: var(--border-hover); margin: 0 4px; }
</style>
