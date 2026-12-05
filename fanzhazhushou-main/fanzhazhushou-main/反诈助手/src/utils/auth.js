/**
 * 用户认证模块（接入真实后端）
 *
 * 认证流程：
 *   微信登录 → wx.login() 获取 code → 后端 /auth/login → 返回 token + user
 *   后端自动判断新用户（创建）还是老用户（更新登录时间）
 *
 * Storage 职责：
 *   ai_fraud_token — JWT token（请求拦截器自动携带）
 *   ai_fraud_user  — 用户信息缓存（仅用于 UI 快速展示，真实数据来自后端）
 *   ai_fraud_role  — 用户选择的身份模式（normal / elder / guardian）
 */

import { authApi } from '../common/api.js'
import { TOKEN_STORAGE_KEY } from '../common/config.js'

/* ==============================
   Storage Key 常量
   ============================== */

export const USER_STORAGE_KEY = 'ai_fraud_user'
export const ROLE_STORAGE_KEY = 'ai_fraud_role'

/* ==============================
   身份模式选项
   ============================== */

export const ROLE_OPTIONS = [
  {
    key: 'normal',
    title: '普通用户',
    desc: '默认模式，适合日常风险识别与咨询。',
    tag: '默认模式',
    icon: '👤'
  },
  {
    key: 'elder',
    title: '老年用户',
    desc: '更大字体、更大按钮、更少文字，并增加语音入口。',
    tag: '适老化',
    icon: '👵'
  },
  {
    key: 'guardian',
    title: '监护人',
    desc: '增加家庭成员管理、风险提醒和家人风险记录。',
    tag: '家庭守护',
    icon: '🛡️'
  }
]

/* ==============================
   Token 存取
   ============================== */

export function getStoredToken() {
  try {
    return uni.getStorageSync(TOKEN_STORAGE_KEY) || ''
  } catch (_e) {
    return ''
  }
}

export function setStoredToken(token) {
  try {
    uni.setStorageSync(TOKEN_STORAGE_KEY, token)
  } catch (_e) {
    /* 忽略 */
  }
}

export function clearStoredToken() {
  try {
    uni.removeStorageSync(TOKEN_STORAGE_KEY)
  } catch (_e) {
    /* 忽略 */
  }
}

/* ==============================
   用户缓存存取（UI 快速展示用）
   ============================== */

export function getStoredUser() {
  try {
    return uni.getStorageSync(USER_STORAGE_KEY) || null
  } catch (_e) {
    return null
  }
}

export function setStoredUser(user) {
  try {
    uni.setStorageSync(USER_STORAGE_KEY, user)
  } catch (_e) {
    /* 忽略 */
  }
}

export function clearStoredUser() {
  try {
    uni.removeStorageSync(USER_STORAGE_KEY)
  } catch (_e) {
    /* 忽略 */
  }
}

/* ==============================
   角色存取
   ============================== */

export function getStoredRole() {
  try {
    return uni.getStorageSync(ROLE_STORAGE_KEY) || ''
  } catch (_e) {
    return ''
  }
}

export function setStoredRole(role) {
  try {
    uni.setStorageSync(ROLE_STORAGE_KEY, role)
  } catch (_e) {
    /* 忽略 */
  }
}

/* ==============================
   登录状态判断
   ============================== */

export function isLoggedIn() {
  return Boolean(getStoredToken())
}

export function isAuthReady() {
  return Boolean(getStoredUser() && getStoredRole())
}

/* ==============================
   API 认证操作
   ============================== */

/**
 * 微信登录 / 开发登录
 *
 * 调用 wx.login() 获取 code，发送到后端 /auth/login。
 * 后端通过 code 生成 openid → 自动创建或匹配已有用户 → 返回 JWT token + user。
 *
 * @param {object} [userInfo] - { nickname?, avatarUrl?, phone?, email? }
 * @returns {Promise<{token: string, user: object}>}
 */
export async function doLogin(userInfo = null) {
  // 1. 获取微信 code
  const loginRes = await new Promise((resolve, reject) => {
    uni.login({
      success: resolve,
      fail: reject
    })
  })

  if (!loginRes.code) {
    throw new Error('获取微信登录 code 失败')
  }

  // 2. 构建请求参数
  const payload = { code: loginRes.code }
  if (userInfo && (userInfo.nickname || userInfo.avatarUrl || userInfo.phone || userInfo.email)) {
    payload.userInfo = {
      nickname: userInfo.nickname || undefined,
      avatarUrl: userInfo.avatarUrl || undefined,
      phone: userInfo.phone || undefined,
      email: userInfo.email || undefined
    }
  }

  // 3. 调用后端登录（authApi.login 内置 token+user 自动存储）
  return authApi.login(payload)
}

/**
 * 开发环境固定账号登录（不依赖 wx.login，用于反复测试同一账号）
 *
 * @param {string} code - 固定标识（如邮箱/手机号），相同值对应同一用户
 * @param {object} [userInfo] - { nickname?, avatarUrl?, phone?, email? }
 * @returns {Promise<{token: string, user: object}>}
 */
export async function doDevLogin(code, userInfo = null) {
  if (!code || !code.trim()) {
    throw new Error('请输入账号标识')
  }

  const payload = { code: 'dev_' + code.trim() }
  if (userInfo && (userInfo.nickname || userInfo.avatarUrl || userInfo.phone || userInfo.email)) {
    payload.userInfo = {
      nickname: userInfo.nickname || userInfo.nickname || undefined,
      avatarUrl: userInfo.avatarUrl || undefined,
      phone: userInfo.phone || undefined,
      email: userInfo.email || undefined
    }
  }

  return authApi.login(payload)
}

/**
 * 从后端刷新当前用户信息
 *
 * 使用已保存的 token 调用 /auth/me，更新本地缓存。
 * 适合 App.vue onLaunch 时校验登录态。
 *
 * @returns {Promise<object|null>} 最新用户信息，失败返回 null
 */
export async function fetchUserInfo() {
  try {
    const data = await authApi.me()
    if (data && data.user) {
      setStoredUser(data.user)
      return data.user
    }
    return null
  } catch (_e) {
    // token 过期或网络异常—不清除本地缓存，页面可继续用缓存数据展示
    return null
  }
}

/**
 * 退出登录
 *
 * 清除 token + 用户缓存，跳转到登录页。
 */
export function logout() {
  authApi.logout() // 清除 token + user storage
  uni.reLaunch({ url: '/pages/login/login' })
}

/* ==============================
   表单校验工具（保留，供登录/注册页面使用）
   ============================== */

export function validateContact(contact = '') {
  const normalizedContact = contact.trim()
  const isEmail = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(normalizedContact)
  const isPhone = /^1[3-9]\d{9}$/.test(normalizedContact)
  return isEmail || isPhone
}

export function normalizeAccount(account = '') {
  return account.trim().toLowerCase()
}
