<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { resetAdminPassword } from '../api/auth'

const router = useRouter()
const loading = ref(false)

const form = reactive({
  username: '',
  nickname: '',
  newPassword: '',
  confirmPassword: ''
})

function validateForm(): boolean {
  if (!form.username.trim() || !form.nickname.trim() || !form.newPassword || !form.confirmPassword) {
    ElMessage.warning('请填写完整信息')
    return false
  }
  if (form.newPassword.length < 6) {
    ElMessage.warning('新密码至少 6 位')
    return false
  }
  if (form.newPassword !== form.confirmPassword) {
    ElMessage.warning('两次输入的新密码不一致')
    return false
  }
  return true
}

async function handleReset() {
  if (!validateForm()) return
  loading.value = true
  try {
    await resetAdminPassword({
      username: form.username.trim(),
      nickname: form.nickname.trim(),
      newPassword: form.newPassword
    })
    ElMessage.success('密码已重置，请使用新密码登录')
    router.push('/login')
  } catch (err: any) {
    const msg = err?.response?.data?.message || err?.message || '重置请求失败，请检查网络连接'
    ElMessage.error(msg)
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="auth-page">
    <div class="auth-card compact">
      <div class="brand-pane">
        <div class="brand-icon">🔐</div>
        <h1>找回密码</h1>
        <p>通过账号与昵称校验身份，重置管理后台登录密码。</p>
        <div class="notice-box">如昵称遗忘或账号被禁用，请联系超级管理员在“系统管理 / 管理员账号”中处理。</div>
      </div>

      <div class="form-pane">
        <div class="form-header">
          <h2>重置管理员密码</h2>
          <p>验证通过后，新密码会立即生效</p>
        </div>

        <div class="form-body">
          <label class="field">
            <span>账号</span>
            <input v-model="form.username" autocomplete="username" placeholder="请输入管理员账号" @keyup.enter="handleReset" />
          </label>
          <label class="field">
            <span>昵称</span>
            <input v-model="form.nickname" autocomplete="name" placeholder="请输入注册时填写的昵称" @keyup.enter="handleReset" />
          </label>
          <label class="field">
            <span>新密码</span>
            <input v-model="form.newPassword" type="password" autocomplete="new-password" placeholder="至少 6 位" @keyup.enter="handleReset" />
          </label>
          <label class="field">
            <span>确认新密码</span>
            <input v-model="form.confirmPassword" type="password" autocomplete="new-password" placeholder="再次输入新密码" @keyup.enter="handleReset" />
          </label>

          <button class="primary-btn" :disabled="loading" @click="handleReset">
            {{ loading ? '重置中...' : '重置密码' }}
          </button>

          <div class="auth-links">
            <RouterLink to="/login">返回登录</RouterLink>
            <RouterLink to="/register">注册新账号</RouterLink>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.auth-page { min-height: 100vh; display: flex; align-items: center; justify-content: center; padding: 24px; background: #f6f8fc; }
.auth-card { width: 900px; max-width: 100%; min-height: 520px; display: grid; grid-template-columns: 360px 1fr; background: var(--bg-white); border-radius: var(--radius-xl); box-shadow: var(--shadow-lg); overflow: hidden; }
.brand-pane { padding: 48px 34px; background: linear-gradient(155deg, #1a1f2e 0%, #1e2844 100%); color: #fff; display: flex; flex-direction: column; justify-content: center; }
.brand-icon { font-size: 44px; margin-bottom: 18px; }
.brand-pane h1 { margin: 0 0 10px; font-size: 28px; }
.brand-pane p { margin: 0; color: rgba(255,255,255,.68); line-height: 1.8; }
.notice-box { margin-top: 28px; padding: 14px; border: 1px solid rgba(255,255,255,.12); border-radius: var(--radius-md); background: rgba(255,255,255,.06); color: rgba(255,255,255,.76); font-size: 13px; line-height: 1.7; }
.form-pane { padding: 48px 40px; display: flex; flex-direction: column; justify-content: center; }
.form-header { margin-bottom: 28px; }
.form-header h2 { margin: 0 0 8px; font-size: 24px; color: var(--text-primary); }
.form-header p { margin: 0; font-size: 14px; color: var(--text-secondary); }
.form-body { display: flex; flex-direction: column; gap: 18px; }
.field { display: flex; flex-direction: column; gap: 7px; }
.field span { font-size: 13px; font-weight: 600; color: var(--text-regular); }
.field input { height: 44px; padding: 0 13px; border: 1px solid var(--border-base); border-radius: var(--radius-md); font-size: 14px; outline: none; transition: all var(--transition-fast); }
.field input:focus { border-color: var(--color-primary); box-shadow: 0 0 0 3px rgba(40,104,216,.08); }
.primary-btn { height: 44px; border: none; border-radius: var(--radius-md); background: var(--color-primary); color: #fff; font-size: 15px; font-weight: 600; cursor: pointer; }
.primary-btn:hover { background: var(--color-primary-hover); }
.primary-btn:disabled { opacity: .65; cursor: not-allowed; }
.auth-links { display: flex; justify-content: space-between; font-size: 13px; }
.auth-links a { color: var(--color-primary); text-decoration: none; }
.auth-links a:hover { text-decoration: underline; }
@media (max-width: 768px) { .auth-card { grid-template-columns: 1fr; } .brand-pane { padding: 28px; } .form-pane { padding: 32px 24px; } }
</style>
