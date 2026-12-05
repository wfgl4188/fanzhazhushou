/* ============================================================
   Pinia — 用户状态 (对接真实后端 API)
   ============================================================ */

import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { AdminUser, UserRole } from '../types'
import { post, get } from '../api/request'

export const useUserStore = defineStore('user', () => {
  const token = ref<string>(localStorage.getItem('admin_token') || '')
  const user = ref<AdminUser | null>(null)
  const permissions = ref<UserRole[]>([])

  const isLoggedIn = computed(() => !!token.value)
  const userName = computed(() => user.value?.nickname || user.value?.username || '管理员')
  const userAvatar = computed(() => user.value?.avatar || '')

  function setToken(val: string) {
    token.value = val
    localStorage.setItem('admin_token', val)
  }

  function setUser(val: AdminUser) {
    user.value = val
    permissions.value = [val.role]
  }

  function hasPermission(requiredRoles: UserRole[]): boolean {
    if (requiredRoles.length === 0) return true
    return requiredRoles.some((r) => permissions.value.includes(r))
  }

  async function login(username: string, password: string): Promise<boolean> {
    try {
      const res = await post<{ token: string; user: AdminUser }>('/v1/admin/auth/login', { username, password })
      const { token: tk, user: u } = res.data!
      setToken(tk)
      setUser(u)
      return true
    } catch {
      return false
    }
  }

  async function fetchMe(): Promise<boolean> {
    try {
      const res = await get<AdminUser>('/v1/admin/auth/me')
      if (res.data) setUser(res.data)
      return true
    } catch {
      return false
    }
  }

  function logout() {
    token.value = ''
    user.value = null
    permissions.value = []
    localStorage.removeItem('admin_token')
  }

  return {
    token, user, permissions, isLoggedIn, userName, userAvatar,
    setToken, setUser, hasPermission, login, fetchMe, logout
  }
})
