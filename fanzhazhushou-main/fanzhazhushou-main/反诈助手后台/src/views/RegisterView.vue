<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { registerAdmin } from '../api/auth'
import { useUserStore } from '../stores/user'

const router = useRouter()
const userStore = useUserStore()
const loading = ref(false)

const form = reactive({
  username: '',
  nickname: '',
  password: '',
  confirmPassword: ''
})

function validateForm(): boolean {
  if (!form.username.trim() || !form.nickname.trim() || !form.password || !form.confirmPassword) {
    ElMessage.warning('请填写完整注册信息')
    return false
  }
  if (!/^[A-Za-z0-9_]{3,64}$/.test(form.username.trim())) {
    ElMessage.warning('账号需为 3-64 位字母、数字或下划线')
    return false
  }
  if (form.password.length < 6) {
    ElMessage.warning('密码至少 6 位')
    return false
  }
  if (form.password !== form.confirmPassword) {
    ElMessage.warning('两次输入的密码不一致')
    return false
  }
  return true
}

async function handleRegister() {
  if (!validateForm()) return
  loading.value = true
  try {
    const res = await registerAdmin({
      username: form.username.trim(),
      nickname: form.nickname.trim(),
      password: form.password
    })
    if (res.data?.token && res.data.user) {
      userStore.setToken(res.data.token)
      userStore.setUser(res.data.user)
      ElMessage.success('注册成功，已自动登录')
      router.push('/dashboard')
    } else {
      ElMessage.error(res.message || '注册失败，请稍后重试')
    }
  } catch (err: any) {
    const msg = err?.response?.data?.message || err?.message || '注册请求失败，请检查网络连接'
    ElMessage.error(msg)
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="auth-page">
    <div class="auth-card">
      <div class="brand-pane">
        <div class="brand-icon">🛡️</div>
        <h1>AI 反诈助手</h1>
        <p>创建后台账号后默认获得查看权限，可由超级管理员在系统管理中调整角色。</p>
        <div class="tips">
          <span>最小权限注册</span>
          <span>自动登录后台</span>
          <span>统一账号体系</span>
        </div>
      </div>

      <div class="form-pane">
        <div class="form-header">
          <h2>管理员注册</h2>
          <p>填写账号信息，创建新的后台访问账号</p>
        </div>

        <div class="form-body">
          <label class="field">
            <span>账号</span>
            <input v-model="form.username" autocomplete="username" placeholder="3-64 位字母/数字/下划线" @keyup.enter="handleRegister" />
          </label>
          <label class="field">
            <span>昵称</span>
            <input v-model="form.nickname" autocomplete="name" placeholder="请输入显示昵称" @keyup.enter="handleRegister" />
          </label>
          <label class="field">
            <span>密码</span>
            <input v-model="form.password" type="password" autocomplete="new-password" placeholder="至少 6 位" @keyup.enter="handleRegister" />
          </label>
          <label class="field">
            <span>确认密码</span>
            <input v-model="form.confirmPassword" type="password" autocomplete="new-password" placeholder="再次输入密码" @keyup.enter="handleRegister" />
          </label>

          <button class="primary-btn" :disabled="loading" @click="handleRegister">
            {{ loading ? '注册中...' : '注册并登录' }}
          </button>

          <div class="auth-links">
            <RouterLink to="/login">已有账号，返回登录</RouterLink>
            <RouterLink to="/forgot-password">忘记密码</RouterLink>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.auth-page { min-height: 100vh; display: flex; align-items: center; justify-content: center; padding: 24px; background: #f6f8fc; }
.auth-card { width: 920px; max-width: 100%; min-height: 560px; display: grid; grid-template-columns: 380px 1fr; background: var(--bg-white); border-radius: var(--radius-xl); box-shadow: var(--shadow-lg); overflow: hidden; }
.brand-pane { padding: 48px 36px; background: linear-gradient(155deg, #1a1f2e 0%, #1e2844 100%); color: #fff; display: flex; flex-direction: column; justify-content: center; }
.brand-icon { font-size: 44px; margin-bottom: 18px; }
.brand-pane h1 { margin: 0 0 10px; font-size: 28px; }
.brand-pane p { margin: 0; color: rgba(255,255,255,.68); line-height: 1.8; }
.tips { display: flex; flex-direction: column; gap: 12px; margin-top: 32px; color: rgba(255,255,255,.76); font-size: 14px; }
.tips span::before { content: ''; display: inline-block; width: 6px; height: 6px; margin-right: 10px; border-radius: 50%; background: var(--color-primary); vertical-align: middle; }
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
