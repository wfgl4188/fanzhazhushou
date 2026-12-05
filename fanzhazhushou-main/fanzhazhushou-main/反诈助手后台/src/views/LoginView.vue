<script setup lang="ts">
/* ============================================================
   LoginView — 管理员登录页
   现代 SaaS 风格 · 白色基调 · 简洁专业
   ============================================================ */

import { ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '../stores/user'
import { ElMessage } from 'element-plus'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const form = ref({
  username: '',
  password: ''
})
const loading = ref(false)
const remember = ref(false)

async function handleLogin() {
  if (!form.value.username || !form.value.password) {
    ElMessage.warning('请输入账号和密码')
    return
  }
  loading.value = true
  try {
    const ok = await userStore.login(form.value.username, form.value.password)
    if (ok) {
      ElMessage.success('登录成功')
      const redirect = (route.query.redirect as string) || '/dashboard'
      router.push(redirect)
    } else {
      ElMessage.error('账号或密码错误，请检查后重试')
    }
  } catch (err: any) {
    ElMessage.error(err?.message || '登录请求失败，请检查网络连接')
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="login-page">
    <div class="login-container">
      <!-- 左侧品牌区 -->
      <div class="login-brand">
        <div class="brand-icon">
          <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
            <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
            <path d="M9 12l2 2 4-4"/>
          </svg>
        </div>
        <h1 class="brand-name">AI 反诈助手</h1>
        <p class="brand-desc">运营管理平台</p>
        <div class="brand-features">
          <div class="feature-item">
            <span class="feature-dot"></span>
            <span>用户安全数据管理</span>
          </div>
          <div class="feature-item">
            <span class="feature-dot"></span>
            <span>风险事件审核处理</span>
          </div>
          <div class="feature-item">
            <span class="feature-dot"></span>
            <span>AI 规则配置运维</span>
          </div>
        </div>
      </div>

      <!-- 右侧登录表单 -->
      <div class="login-form-wrap">
        <div class="form-header">
          <h2 class="form-title">管理员登录</h2>
          <p class="form-subtitle">输入您的账号信息以访问后台</p>
        </div>

        <div class="form-body">
          <div class="input-group">
            <label class="input-label">账号</label>
            <div class="input-wrap">
              <svg class="input-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
                <circle cx="12" cy="7" r="4"/>
              </svg>
              <input
                v-model="form.username"
                class="input-field"
                type="text"
                placeholder="请输入管理员账号"
                @keyup.enter="handleLogin"
              />
            </div>
          </div>

          <div class="input-group">
            <label class="input-label">密码</label>
            <div class="input-wrap">
              <svg class="input-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>
                <path d="M7 11V7a5 5 0 0 1 10 0v4"/>
              </svg>
              <input
                v-model="form.password"
                class="input-field"
                type="password"
                placeholder="请输入密码"
                @keyup.enter="handleLogin"
              />
            </div>
          </div>

          <div class="form-options">
            <label class="remember-row">
              <input v-model="remember" type="checkbox" class="remember-check" />
              <span>记住登录状态</span>
            </label>
            <RouterLink class="option-link" to="/forgot-password">忘记密码？</RouterLink>
          </div>

          <button
            class="login-btn"
            :class="{ loading }"
            :disabled="loading"
            @click="handleLogin"
          >
            <span v-if="loading" class="btn-loading"></span>
            {{ loading ? '登录中...' : '登 录' }}
          </button>

          <p class="form-notice">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/></svg>
            没有账号？<RouterLink class="notice-link" to="/register">立即注册</RouterLink>
          </p>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.login-page {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 100vh;
  background: #f6f8fc;
  padding: var(--spacing-lg);
}

.login-container {
  display: flex;
  width: 880px;
  max-width: 100%;
  min-height: 520px;
  background: var(--bg-white);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-lg);
  overflow: hidden;
}

/* ---- 左侧品牌区 ---- */
.login-brand {
  width: 380px;
  flex-shrink: 0;
  padding: var(--spacing-2xl) var(--spacing-xl);
  background: linear-gradient(155deg, #1a1f2e 0%, #1e2844 100%);
  color: #fff;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.brand-icon {
  color: var(--color-primary);
  margin-bottom: var(--spacing-lg);
}

.brand-name {
  font-size: 28px;
  font-weight: 700;
  letter-spacing: -0.5px;
  margin: 0 0 6px;
  color: #fff;
}

.brand-desc {
  font-size: 14px;
  color: rgba(255, 255, 255, 0.55);
  margin: 0 0 32px;
}

.brand-features {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.feature-item {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 14px;
  color: rgba(255, 255, 255, 0.72);
}

.feature-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--color-primary);
  flex-shrink: 0;
}

/* ---- 右侧表单 ---- */
.login-form-wrap {
  flex: 1;
  padding: var(--spacing-2xl) var(--spacing-xl);
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.form-header {
  margin-bottom: 32px;
}

.form-title {
  font-size: 22px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 6px;
}

.form-subtitle {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0;
}

.form-body {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.input-group {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.input-label {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-regular);
}

.input-wrap {
  position: relative;
}

.input-icon {
  position: absolute;
  left: 12px;
  top: 50%;
  transform: translateY(-50%);
  color: var(--text-placeholder);
  pointer-events: none;
}

.input-field {
  width: 100%;
  height: 44px;
  padding: 0 12px 0 38px;
  border: 1px solid var(--border-base);
  border-radius: var(--radius-md);
  font-size: var(--font-size-base);
  color: var(--text-primary);
  background: var(--bg-white);
  outline: none;
  transition: border-color var(--transition-fast);
}

.input-field:focus {
  border-color: var(--color-primary);
  box-shadow: 0 0 0 3px rgba(40, 104, 216, 0.08);
}

.input-field::placeholder {
  color: var(--text-placeholder);
}

.form-options {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.remember-row {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: var(--text-secondary);
  cursor: pointer;
}

.remember-check {
  accent-color: var(--color-primary);
}

.option-link,
.notice-link {
  color: var(--color-primary);
  text-decoration: none;
}

.option-link:hover,
.notice-link:hover {
  text-decoration: underline;
}

.login-btn {
  width: 100%;
  height: 44px;
  border: none;
  border-radius: var(--radius-md);
  background: var(--color-primary);
  color: #fff;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  transition: background var(--transition-fast);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}

.login-btn:hover {
  background: var(--color-primary-hover);
}

.login-btn:disabled {
  opacity: 0.65;
  cursor: not-allowed;
}

.btn-loading {
  width: 16px;
  height: 16px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: #fff;
  border-radius: 50%;
  animation: spin 0.6s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.form-notice {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: var(--text-placeholder);
  margin: 0;
  padding: 10px 12px;
  background: var(--bg-hover);
  border-radius: var(--radius-sm);
}

@media (max-width: 768px) {
  .login-container {
    flex-direction: column;
  }
  .login-brand {
    width: 100%;
    padding: var(--spacing-lg);
  }
  .login-form-wrap {
    padding: var(--spacing-lg);
  }
}
</style>
