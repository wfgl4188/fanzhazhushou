<script setup lang="ts">
/* ============================================================
   AppSidebar — 侧边导航栏 v3
   七大类：仪表盘 / 用户中心 / 风险中心 / 内容运营 /
           AI能力中心 / 数据分析 / 系统管理
   ============================================================ */

import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAppStore } from '../stores/app'
import {
  DataAnalysis,
  WarningFilled,
  UserFilled,
  Files,
  Cpu,
  PieChart,
  Setting
} from '@element-plus/icons-vue'
import type { Component } from 'vue'

/* ---- 菜单配置 ---- */
interface MenuConfig {
  path: string
  title: string
  icon: Component
  children?: { path: string; title: string }[]
  badge?: number
}

const menuItems: MenuConfig[] = [
  /* 一、仪表盘 */
  { path: '/dashboard', title: '仪表盘', icon: DataAnalysis },

  /* 二、用户中心 */
  {
    path: '/users',
    title: '用户中心',
    icon: UserFilled,
    children: [
      { path: '/users/list', title: '用户管理' },
      { path: '/users/profiles', title: '用户画像' },
      { path: '/users/tags', title: '用户标签' },
      { path: '/users/guardian', title: '家庭守护' }
    ]
  },

  /* 三、风险中心 */
  {
    path: '/risk',
    title: '风险中心',
    icon: WarningFilled,
    children: [
      { path: '/risk/events', title: '风险事件' },
      { path: '/risk/detections', title: 'AI检测记录' },
      { path: '/risk/types', title: '风险类型管理' },
      { path: '/risk/reports', title: '举报管理' }
    ]
  },

  /* 四、内容运营 */
  {
    path: '/content',
    title: '内容运营',
    icon: Files,
    children: [
      { path: '/content/news', title: '资讯管理' },
      { path: '/content/cases', title: '案例管理' },
      { path: '/content/courses', title: '学习中心' },
      { path: '/content/quiz', title: '答题题库' }
    ]
  },

  /* 五、AI 能力中心 */
  {
    path: '/ai',
    title: 'AI能力中心',
    icon: Cpu,
    children: [
      { path: '/ai/models', title: '模型管理' },
      { path: '/ai/rag', title: 'AI知识库' },
      { path: '/ai/prompts', title: 'Prompt管理' },
      { path: '/ai/chats', title: 'AI聊天管理' },
      { path: '/ai/detections', title: 'AI检测管理' },
      { path: '/ai/evaluation', title: 'AI效果评估' }
    ]
  },

  /* 六、数据分析 */
  {
    path: '/stats',
    title: '数据分析',
    icon: PieChart,
    children: [
      { path: '/stats/users', title: '用户分析' },
      { path: '/stats/risks', title: '风险分析' },
      { path: '/stats/ai', title: 'AI分析' },
      { path: '/stats/learning', title: '学习分析' }
    ]
  },

  /* 七、系统管理 */
  {
    path: '/settings',
    title: '系统管理',
    icon: Setting,
    children: [
      { path: '/settings/admins', title: '管理员管理' },
      { path: '/settings/permissions', title: '权限管理' },
      { path: '/settings/config', title: '系统配置' },
      { path: '/settings/notifications', title: '消息通知' }
    ]
  }
]

const route = useRoute()
const router = useRouter()
const appStore = useAppStore()

/* ---- 展开/活跃状态 ---- */
const expandedMap = ref<Record<string, boolean>>({})

/* 初始化展开：当前活跃的父级自动展开 */
function initExpanded() {
  menuItems.forEach((item) => {
    if (item.children) {
      const isActive = item.children.some((c) => route.path.startsWith(c.path))
      if (isActive) expandedMap.value[item.path] = true
    }
  })
}
initExpanded()

const activePath = computed(() => route.path)

function isActive(item: MenuConfig): boolean {
  if (item.path === activePath.value) return true
  if (item.children) {
    return item.children.some((c) => activePath.value === c.path)
  }
  return false
}

function hasChildrenActive(item: MenuConfig): boolean {
  if (!item.children) return false
  return item.children.some((c) => activePath.value.startsWith(c.path))
}

/* ---- 交互 ---- */
function handleParentClick(item: MenuConfig) {
  if (item.children) {
    /* 有子菜单：切换展开 */
    expandedMap.value[item.path] = !expandedMap.value[item.path]
  } else {
    /* 无子菜单：直接导航 */
    router.push(item.path)
  }
}

function handleChildClick(child: { path: string; title: string }) {
  router.push(child.path)
}
</script>

<template>
  <aside class="sidebar" :class="{ collapsed: appStore.sidebarCollapsed }">
    <!-- Logo 区 -->
    <div class="sidebar-logo">
      <div class="logo-icon">
        <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
          <path d="M9 12l2 2 4-4"/>
        </svg>
      </div>
      <transition name="fade">
        <span v-show="!appStore.sidebarCollapsed" class="logo-text">反诈助手</span>
      </transition>
    </div>

    <!-- 导航菜单 -->
    <nav class="sidebar-nav">
      <div class="nav-section-label" v-show="!appStore.sidebarCollapsed">主菜单</div>

      <ul class="nav-list">
        <li
          v-for="item in menuItems"
          :key="item.path"
          class="nav-group"
          :class="{
            active: isActive(item),
            expanded: expandedMap[item.path]
          }"
        >
          <!-- 一级菜单 -->
          <div class="nav-item" @click="handleParentClick(item)">
            <component :is="item.icon" class="nav-icon-svg" />
            <span v-show="!appStore.sidebarCollapsed" class="nav-title">{{ item.title }}</span>

            <!-- 子菜单箭头 -->
            <svg
              v-if="item.children && !appStore.sidebarCollapsed"
              class="nav-arrow"
              :class="{ rotated: expandedMap[item.path] }"
              width="12"
              height="12"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2.5"
            >
              <polyline points="6 9 12 15 18 9" />
            </svg>

            <!-- 徽标 -->
            <span
              v-if="item.badge && appStore.sidebarCollapsed"
              class="nav-badge-dot"
            ></span>
          </div>

          <!-- 二级菜单 -->
          <transition name="sub-slide">
            <ul
              v-if="item.children && expandedMap[item.path] && !appStore.sidebarCollapsed"
              class="nav-sub"
            >
              <li
                v-for="child in item.children"
                :key="child.path"
                class="nav-sub-item"
                :class="{ active: activePath === child.path }"
                @click="handleChildClick(child)"
              >
                <span class="sub-dot"></span>
                {{ child.title }}
              </li>
            </ul>
          </transition>
        </li>
      </ul>
    </nav>

    <!-- 底部区 -->
    <div class="sidebar-footer">
      <button class="collapse-btn" @click="appStore.toggleSidebar()" :title="appStore.sidebarCollapsed ? '展开菜单' : '收起菜单'">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <polyline :points="appStore.sidebarCollapsed ? '9 18 15 12 9 6' : '15 18 9 12 15 6'" />
        </svg>
      </button>
    </div>
  </aside>
</template>

<style scoped>
.sidebar {
  position: fixed;
  left: 0;
  top: 0;
  bottom: 0;
  width: var(--sidebar-width);
  background: var(--bg-white);
  border-right: 1px solid var(--border-light);
  display: flex;
  flex-direction: column;
  z-index: 100;
  transition: width 0.2s ease;
  user-select: none;
}

.sidebar.collapsed {
  width: var(--sidebar-collapsed-width);
}

/* ---- Logo ---- */
.sidebar-logo {
  display: flex;
  align-items: center;
  gap: 8px;
  height: var(--header-height);
  padding: 0 18px;
  border-bottom: 1px solid var(--border-light);
  flex-shrink: 0;
  overflow: hidden;
}

.sidebar.collapsed .sidebar-logo {
  justify-content: center;
  padding: 0;
}

.logo-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  flex-shrink: 0;
  color: var(--color-primary);
}

.logo-text {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
  white-space: nowrap;
  letter-spacing: -0.3px;
}

/* ---- Nav ---- */
.sidebar-nav {
  flex: 1;
  overflow-y: auto;
  padding: 4px 0 8px;
}

.nav-list {
  list-style: none;
  padding: 0 10px;
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

/* ---- 一级菜单项 ---- */
.nav-item {
  display: flex;
  align-items: center;
  gap: 10px;
  height: 42px;
  padding: 0 12px;
  border-radius: var(--radius-md);
  cursor: pointer;
  color: var(--text-secondary);
  transition: all 0.15s ease;
}

.nav-item:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.nav-group.active > .nav-item {
  background: var(--color-primary-light);
  color: var(--color-primary);
  font-weight: 600;
}

.sidebar.collapsed .nav-item {
  justify-content: center;
  padding: 0;
}

/* ---- 图标 ---- */
.nav-icon-svg {
  width: 18px;
  height: 18px;
  flex-shrink: 0;
  color: inherit;
}

/* ---- 标题 ---- */
.nav-title {
  flex: 1;
  font-size: 13.5px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* ---- 箭头 ---- */
.nav-arrow {
  flex-shrink: 0;
  color: var(--text-placeholder);
  transition: transform 0.2s ease;
}

.nav-arrow.rotated {
  transform: rotate(180deg);
}

/* ---- 角标 ---- */
.nav-badge-dot {
  position: absolute;
  right: 6px;
  top: 6px;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--color-danger);
}

.sidebar.collapsed .nav-group .nav-item {
  position: relative;
}

/* ---- 二级菜单 ---- */
.nav-sub {
  list-style: none;
  padding: 2px 0 4px 44px;
  margin: 0;
  overflow: hidden;
}

.nav-sub-item {
  display: flex;
  align-items: center;
  gap: 8px;
  height: 34px;
  padding: 0 10px;
  border-radius: var(--radius-sm);
  font-size: 13px;
  color: var(--text-secondary);
  cursor: pointer;
  transition: all 0.15s ease;
}

.nav-sub-item:hover {
  color: var(--text-primary);
  background: var(--bg-hover);
}

.nav-sub-item.active {
  color: var(--color-primary);
  background: var(--color-primary-light);
  font-weight: 600;
}

.sub-dot {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: var(--border-hover);
  flex-shrink: 0;
  transition: background 0.15s ease;
}

.nav-sub-item.active .sub-dot {
  background: var(--color-primary);
}

/* ---- 展开/收起动画 ---- */
.sub-slide-enter-active,
.sub-slide-leave-active {
  transition: all 0.2s ease;
}

.sub-slide-enter-from,
.sub-slide-leave-to {
  opacity: 0;
  transform: translateY(-6px);
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.15s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

/* ---- Footer ---- */
.sidebar-footer {
  padding: 10px 12px;
  border-top: 1px solid var(--border-light);
  display: flex;
}

.sidebar.collapsed .sidebar-footer {
  justify-content: center;
}

.collapse-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 30px;
  height: 30px;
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
</style>
