<script setup lang="ts">
/* ============================================================
   DefaultLayout — 管理后台主布局
   侧边栏 + 顶栏(含面包屑) + 内容区
   ============================================================ */

import { useAppStore } from '../stores/app'
import AppSidebar from '../components/AppSidebar.vue'
import AppHeader from '../components/AppHeader.vue'

const appStore = useAppStore()
</script>

<template>
  <div class="admin-layout">
    <AppSidebar />
    <div class="layout-main" :class="{ collapsed: appStore.sidebarCollapsed }">
      <AppHeader />
      <div class="layout-content">
        <router-view />
      </div>
    </div>
  </div>
</template>

<style scoped>
.admin-layout {
  display: flex;
  height: 100vh;
  overflow: hidden;
}

.layout-main {
  flex: 1;
  margin-left: var(--sidebar-width);
  display: flex;
  flex-direction: column;
  min-width: 0;
  transition: margin-left 0.2s ease;
}

.layout-main.collapsed {
  margin-left: var(--sidebar-collapsed-width);
}

.layout-content {
  flex: 1;
  overflow-y: auto;
  padding: var(--spacing-lg);
  background: var(--bg-page);
}
</style>
