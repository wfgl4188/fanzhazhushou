<script setup lang="ts">
/* ============================================================
   AppHeader — 顶部导航栏
   折叠按钮 · 面包屑 · 通知 · 用户区
   ============================================================ */

import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'
import { useAppStore } from '../stores/app'
import { Bell } from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const appStore = useAppStore()

/* ---- 面包屑 ---- */
const breadcrumbs = computed(() => {
  return route.matched
    .filter((r) => r.meta?.title)
    .map((r) => ({
      title: r.meta.title as string,
      path: r.path
    }))
})

const notificationCount = 3

function handleLogout() {
  userStore.logout()
  router.push({ name: 'Login' })
}
</script>

<template>
  <header class="app-header">
    <div class="header-left">
      <!-- 侧边栏折叠按钮 -->
      <button class="collapse-btn" @click="appStore.toggleSidebar()" :title="appStore.sidebarCollapsed ? '展开菜单' : '收起菜单'">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <line x1="3" y1="6" x2="21" y2="6" />
          <line x1="3" y1="12" x2="21" y2="12" />
          <line x1="3" y1="18" x2="21" y2="18" />
        </svg>
      </button>

      <!-- 面包屑 -->
      <nav class="breadcrumb" v-if="breadcrumbs.length > 1">
        <template v-for="(item, idx) in breadcrumbs" :key="item.path">
          <span v-if="idx > 0" class="breadcrumb-sep">/</span>
          <span
            class="breadcrumb-text"
            :class="{ current: idx === breadcrumbs.length - 1 }"
          >
            {{ item.title }}
          </span>
        </template>
      </nav>
    </div>

    <div class="header-right">
      <!-- 通知 -->
      <button class="header-icon-btn" title="通知">
        <el-badge :value="notificationCount" :max="99" class="notification-badge">
          <component :is="Bell" class="icon-svg" />
        </el-badge>
      </button>

      <!-- 分隔 -->
      <div class="header-divider"></div>

      <!-- 用户区域 -->
      <div class="user-area">
        <div class="user-avatar">{{ userStore.userName.charAt(0) }}</div>
        <span class="user-name">{{ userStore.userName }}</span>

        <button class="logout-btn" @click="handleLogout" title="退出登录">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/>
            <polyline points="16 17 21 12 16 7"/>
            <line x1="21" y1="12" x2="9" y2="12"/>
          </svg>
        </button>
      </div>
    </div>
  </header>
</template>

<style scoped>
.app-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: var(--header-height);
  padding: 0 var(--spacing-lg);
  background: var(--bg-white);
  border-bottom: 1px solid var(--border-light);
  flex-shrink: 0;
  gap: var(--spacing-md);
}

/* ---- 左侧 ---- */
.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
  min-width: 0;
}

.collapse-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 34px;
  height: 34px;
  flex-shrink: 0;
  border: none;
  border-radius: var(--radius-sm);
  background: transparent;
  color: var(--text-secondary);
  cursor: pointer;
  transition: all 0.15s ease;
}

.collapse-btn:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

/* ---- 面包屑 ---- */
.breadcrumb {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  min-width: 0;
  overflow: hidden;
}

.breadcrumb-sep {
  color: var(--border-hover);
  flex-shrink: 0;
  font-weight: 300;
}

.breadcrumb-text {
  color: var(--text-placeholder);
  white-space: nowrap;
}

.breadcrumb-text.current {
  color: var(--text-primary);
  font-weight: 600;
}

/* ---- 右侧 ---- */
.header-right {
  display: flex;
  align-items: center;
  gap: 4px;
  flex-shrink: 0;
}

.header-icon-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  border: none;
  border-radius: var(--radius-sm);
  background: transparent;
  color: var(--text-secondary);
  cursor: pointer;
  transition: all 0.15s ease;
}

.header-icon-btn:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.icon-svg {
  width: 18px;
  height: 18px;
  display: block;
}

.notification-badge {
  display: flex;
  align-items: center;
}

.header-divider {
  width: 1px;
  height: 22px;
  background: var(--border-light);
  margin: 0 6px;
}

/* ---- 用户区 ---- */
.user-area {
  display: flex;
  align-items: center;
  gap: 8px;
  padding-left: 4px;
}

.user-avatar {
  width: 30px;
  height: 30px;
  border-radius: 50%;
  background: var(--color-primary);
  color: #fff;
  font-size: 12px;
  font-weight: 600;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.user-name {
  font-size: 13px;
  color: var(--text-primary);
  font-weight: 500;
  white-space: nowrap;
}

.logout-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  border: none;
  border-radius: var(--radius-sm);
  background: transparent;
  color: var(--text-placeholder);
  cursor: pointer;
  transition: all 0.15s ease;
  flex-shrink: 0;
}

.logout-btn:hover {
  background: var(--bg-hover);
  color: var(--color-danger);
}
</style>
