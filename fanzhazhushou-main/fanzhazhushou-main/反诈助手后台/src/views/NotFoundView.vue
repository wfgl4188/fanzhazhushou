<script setup lang="ts">
import { useRouter } from 'vue-router'
const router = useRouter()
</script>

<template>
  <div class="not-found">
    <div class="nf-code">404</div>
    <h2 class="nf-title">页面未找到</h2>
    <p class="nf-desc">您访问的页面不存在或已被移除</p>
    <button class="nf-btn" @click="router.push('/dashboard')">返回驾驶舱</button>
  </div>
</template>

<style scoped>
.not-found {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 60vh;
  text-align: center;
}
.nf-code {
  font-size: 80px;
  font-weight: 800;
  color: var(--border-base);
  line-height: 1;
}
.nf-title {
  font-size: var(--font-size-xl);
  color: var(--text-primary);
  margin: 16px 0 8px;
}
.nf-desc {
  color: var(--text-secondary);
  margin-bottom: 24px;
}
.nf-btn {
  padding: 10px 24px;
  border: none;
  border-radius: var(--radius-md);
  background: var(--color-primary);
  color: #fff;
  font-size: var(--font-size-base);
  cursor: pointer;
}
.nf-btn:hover { background: var(--color-primary-hover); }
</style>
