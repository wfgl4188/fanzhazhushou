/**
 * 接口统一管理
 *
 * 按模块分组，所有函数返回 Promise。
 *
 * 用法：
 *   import { authApi, userApi, detectionApi, contentApi, learnApi } from '@/common/api.js'
 *
 *   // 登录
 *   const data = await authApi.wechatLogin({ code: 'xxx', userInfo: {...} })
 *   // token 存储请在调用方处理，见 data.token
 *
 *   // 获取用户信息
 *   const { user } = await userApi.profile()
 */

import { get, post, put, del } from './request.js'
import { BASE_URL, FRAUD_BASE_URL, TOKEN_STORAGE_KEY, USER_STORAGE_KEY } from './config.js'

/* ==============================
   工具函数
   ============================== */

/** 存储 token */
function saveToken(token) {
  try {
    uni.setStorageSync(TOKEN_STORAGE_KEY, token)
  } catch (_e) {
    /* 忽略 */
  }
}

/** 存储用户信息（与 auth.js 共用同一 key） */
function saveUser(user) {
  try {
    uni.setStorageSync(USER_STORAGE_KEY, user)
  } catch (_e) {
    /* 忽略 */
  }
}

/** 读取本地存储的登录 token */
function getToken() {
  try {
    return uni.getStorageSync(TOKEN_STORAGE_KEY) || ''
  } catch (_e) {
    return ''
  }
}

/** 清除登录态 */
function clearAuth() {
  try {
    uni.removeStorageSync(TOKEN_STORAGE_KEY)
    uni.removeStorageSync(USER_STORAGE_KEY)
  } catch (_e) {
    /* 忽略 */
  }
}

/**
 * 上传媒体文件（图片/音频/视频），返回后端可访问的 URL
 * @param {object} opts
 *   - filePath: string  本地临时文件路径（uni.chooseImage / chooseVideo / chooseMessageFile 得到）
 *   - type: 'image' | 'audio' | 'video'
 *   - name?: string     原始文件名（用于展示）
 * @returns {Promise<{url: string, path: string, type: string, fileName: string, size: number}>}
 */
function uploadMedia({ filePath, type, name = '' }) {
  if (!filePath) {
    return Promise.reject(new Error('缺少待上传文件路径'))
  }
  const token = getToken()
  const header = token ? { Authorization: `Bearer ${token}` } : {}
  return new Promise((resolve, reject) => {
    uni.uploadFile({
      url: BASE_URL + '/detection/upload',
      filePath,
      name: 'file',
      formData: { type },
      header,
      success(res) {
        let body = null
        try {
          body = typeof res.data === 'string' ? JSON.parse(res.data) : res.data
        } catch (_e) {
          body = null
        }
        if (body && typeof body.code === 'number' && body.code === 0 && body.data && body.data.url) {
          resolve(body.data)
          return
        }
        const message = (body && body.message) || `上传失败 (${res.statusCode})`
        uni.showToast({ title: message, icon: 'none', duration: 2500 })
        reject(new Error(message))
      },
      fail(err) {
        const errMsg = (err && err.errMsg) || ''
        const message = /timeout/i.test(errMsg) ? '上传超时，请重试' : '上传失败，请检查网络后重试'
        uni.showToast({ title: message, icon: 'none', duration: 2500 })
        reject(err)
      }
    })
  })
}

/* ==============================
   认证模块  /auth
   ============================== */
const authApi = {
  /**
   * 微信登录
   * @param {object} payload  - { code, userInfo?: { nickname, avatarUrl, phone, email } }
   * @returns {Promise<{token: string, user: object}>}
   */
  async wechatLogin(payload) {
    const data = await post('/auth/wechat-login', payload)
    if (data && data.token) {
      saveToken(data.token)
    }
    if (data && data.user) {
      saveUser(data.user)
    }
    return data
  },

  /**
   * 开发环境账号登录（与 wechatLogin 共用后端接口）
   * @param {object} payload - { code, userInfo?: { nickname, ... } }
   * @returns {Promise<{token: string, user: object}>}
   */
  async login(payload) {
    const data = await post('/auth/login', payload)
    if (data && data.token) {
      saveToken(data.token)
    }
    if (data && data.user) {
      saveUser(data.user)
    }
    return data
  },

  /**
   * 获取当前登录用户信息
   * @returns {Promise<{user: object}>}
   */
  me() {
    return get('/auth/me')
  },

  /** 退出登录 */
  logout() {
    clearAuth()
  }
}

/* ==============================
   用户模块  /user
   ============================== */
const userApi = {
  /**
   * 获取用户信息 + 安全分 + 统计
   * @returns {Promise<{user: object, scores: object, stats: object}>}
   */
  profile(options = {}) {
    return get('/user/profile', {}, options)
  },

  /**
   * 更新用户资料
   * @param {object} payload - { nickname?, email?, phone?, avatarUrl? }
   * @returns {Promise<{user: object}>}
   */
  updateProfile(payload) {
    return put('/user/profile', payload, { loading: true })
  },

  /**
   * 切换用户角色
   * @param {object} payload - { role: 'normal' | 'elder' | 'guardian' }
   * @returns {Promise<{user: object}>}
   */
  updateRole(payload) {
    return put('/user/role', payload, { loading: true })
  },

  /**
   * 查询订阅消息额度池（守护页额度条）
   * @returns {Promise<{sub_msg_quota: {risk_alert: number}}>}
   */
  subscribeQuota(options = {}) {
    return get('/user/subscribe-quota', {}, options)
  },

  /**
   * 上报一次订阅消息授权结果（wx.requestSubscribeMessage 成功后调用，额度 +N）
   * @param {object} payload - { templates: string[] }
   * @returns {Promise<{sub_msg_quota: {risk_alert: number}}>}
   */
  reportQuota(payload) {
    return post('/user/subscribe-quota', payload)
  },

  /**
   * 我的预警（被守护人视角，数据源 alert_records；与监护人 /guardian/alerts 分属两侧）
   * @param {object} [params] - { status?, page?, pageSize? }
   * @returns {Promise<{list: object[], total: number, unread: number}>}
   */
  myAlerts(params = {}, options = {}) {
    return get('/user/alerts', params, options)
  }
}

/* ==============================
   检测模块  /detection
   ============================== */
const detectionApi = {
  /**
   * 提交检测内容
   * @param {object} payload
   *   - type: 'text' | 'image' | 'audio' | 'video'
   *   - content?: string          (type=text 时必填)
   *   - mediaUrl?: string         (type≠text 时必填)
   *   - mediaThumb?: string
   *   - extension?: string
   * @returns {Promise<{record: object, aiTask?: object, aiPending: boolean}>}
   */
  submit(payload) {
    return post('/detection/submit', payload, { loading: true })
  },

  /**
   * 上传媒体文件（图片/音频/视频），先上传拿到 URL 再提交检测
   * @param {object} opts - { filePath, type, name? }
   * @returns {Promise<{url: string, path: string, type: string, fileName: string, size: number}>}
   */
  upload(opts) {
    return uploadMedia(opts)
  },

  /**
   * 查询检测历史
   * @param {object} [params] - { type?, page?, pageSize? }
   * @returns {Promise<{list: object[], total: number, page: number, pageSize: number}>}
   */
  records(params = {}) {
    return get('/detection/records', params)
  },

  /**
   * 获取单条检测详情
   * @param {number} recordId
   * @returns {Promise<{record: object}>}
   */
  recordDetail(recordId) {
    return get(`/detection/records/${recordId}`)
  }
}

/* ==============================
   内容模块  /content
   ============================== */
const contentApi = {
  /**
   * 文章列表
   * @param {object} [params] - { type?, category?, keyword?, page?, pageSize? }
   * @returns {Promise<{list: object[], total: number, page: number, pageSize: number}>}
   */
  articles(params = {}, options = {}) {
    return get('/content/articles', params, options)
  },

  /**
   * 文章详情
   * @param {number} articleId
   * @returns {Promise<{article: object}>}
   */
  articleDetail(articleId) {
    return get(`/content/articles/${articleId}`)
  },

  /**
   * 闯关题库列表
   * @param {object} [params] - { difficulty?, page?, pageSize? }
   * @returns {Promise<{list: object[], total: number, page: number, pageSize: number}>}
   */
  quizzes(params = {}) {
    return get('/content/quizzes', params)
  }
}

/* ==============================
   学习模块  /learn
   ============================== */
const learnApi = {
  /**
   * 课程/题库列表
   * @param {object} [params] - { type?, difficulty?, page?, pageSize? }
   * @returns {Promise<{list: object[], total: number, page: number, pageSize: number}>}
   */
  courses(params = {}) {
    return get('/learn/courses', params)
  },

  /**
   * 获取课程下的题目
   * @param {number} courseId
   * @returns {Promise<{quizzes: object[], userRecords: object[]}>}
   */
  courseQuizzes(courseId) {
    return get(`/learn/courses/${courseId}/quizzes`)
  },

  /**
   * 提交答题
   * @param {object} payload - { courseId, quizId, selectedIndex }
   * @returns {Promise<{isCorrect: boolean, explanation: string}>}
   */
  submitQuiz(payload) {
    return post('/learn/submit-quiz', payload)
  },

  /**
   * 保存学习进度
   * @param {number} courseId
   * @param {object} payload - { completedChapters?, totalChapters?, progress?, completed? }
   * @returns {Promise<{progress: object}>}
   */
  saveProgress(courseId, payload) {
    return post(`/learn/courses/${courseId}/progress`, payload)
  },

  /**
   * 查询学习进度汇总
   * @returns {Promise<{totalCourses, completedCourses, quizAccuracy, answeredCount, list}>}
   */
  progress() {
    return get('/learn/progress')
  }
}

/* ==============================
   守护模块  /guardian
   ============================== */
const guardianApi = {
  /**
   * 发起守护绑定
   * @param {object} payload - { wardId: number, relation?: string }
   * @returns {Promise<{relationId: string, status: string}>}
   */
  bind(payload) {
    return post('/guardian/bind', payload, { loading: true })
  },

  /**
   * 查询所有守护关系
   * @returns {Promise<{wards: object[], guardians: object[], pendingRequests: object[], wardCount: number, guardianCount: number}>}
   */
  relations() {
    return get('/guardian/relations')
  },

  /**
   * 响应绑定请求
   * @param {number} relationId
   * @param {object} payload - { action: 'accept' | 'reject' }
   * @returns {Promise<{relationId: string, status: string}>}
   */
  respond(relationId, payload) {
    return put(`/guardian/relations/${relationId}/respond`, payload, { loading: true })
  },

  /**
   * 解除守护关系
   * @param {number} relationId
   * @returns {Promise<{deleted: boolean}>}
   */
  remove(relationId) {
    return del(`/guardian/relations/${relationId}`, {}, { loading: true })
  },

  /**
   * 查询我作为监护人收到的告警列表（数据源 guardian_alerts）
   * @param {object} [params] - { status?, page?, pageSize? }
   * @returns {Promise<{list: object[], unread: number, total: number}>}
   */
  alerts(params = {}) {
    return get('/guardian/alerts', params)
  },

  /**
   * 告警详情（含关联检测记录）
   * @param {number|string} alertId
   * @returns {Promise<{alert: object}>}
   */
  alertDetail(alertId) {
    return get(`/guardian/alerts/${alertId}`)
  },

  /**
   * 标记告警已读
   * @param {number|string} alertId
   */
  readAlert(alertId) {
    return post(`/guardian/alerts/${alertId}/read`)
  },

  /**
   * 处理告警
   * @param {number|string} alertId
   * @param {object} payload - { action: 'handled' | 'ignored', note?: string }
   */
  handleAlert(alertId, payload = {}) {
    return put(`/guardian/alerts/${alertId}/handle`, payload, { loading: true })
  },

  /**
   * 告警内容一键再检测
   * @param {number|string} alertId
   */
  reanalyzeAlert(alertId) {
    return post(`/guardian/alerts/${alertId}/reanalyze`, {}, { loading: true })
  }
}

/* ==============================
   聊天模块  /chat
   ============================== */
const chatApi = {
  /**
   * 发送消息给 AI 反诈助手
   * @param {object} payload
   *   - messages: [{role: 'user'|'ai', content: string}]  — 对话历史（含最新用户消息）
   *   - context?: object  — 扩展口：可注入页面上下文、选中内容等
   * @returns {Promise<{reply: string, risk?: object, suggestions: string[], provider: string}>}
   */
  send(payload) {
    return post('/chat/send', payload, { loading: false })
  },

  /**
   * 获取快捷提问建议
   * @returns {Promise<{suggestions: string[]}>}
   */
  suggestions(options = {}) {
    return get('/chat/suggestions', {}, options)
  }
}

/* ==============================
   主动监控预警  /fraud/alert（挂在 /api 前缀，无登录态，轮询静默失败）
   ============================== */
const monitorApi = {
  /**
   * 拉取最新主动预警（演示端/测试端报警 → 后端 → 小程序）
   * @param {object} query - { afterId?: number, minRisk?: 'high'|'medium'|'low', limit?: number }
   *   afterId 传 0 表示仅初始化游标（不返回历史预警）
   * @returns {Promise<{items: Array, max_id: number}>}
   */
  latestAlerts(query = {}) {
    const { afterId = 0, minRisk = 'medium', limit = 10 } = query
    return new Promise((resolve, reject) => {
      uni.request({
        url: `${FRAUD_BASE_URL}/fraud/alert/latest?after_id=${afterId}&min_risk=${minRisk}&limit=${limit}`,
        method: 'GET',
        timeout: 8000,
        success(res) {
          const body = res.data
          if (res.statusCode >= 200 && res.statusCode < 300 && body && body.code === 0) {
            resolve(body.data || { items: [], max_id: afterId })
          } else {
            reject(new Error((body && body.message) || `预警拉取失败 (${res.statusCode})`))
          }
        },
        fail(err) {
          reject(err)
        }
      })
    })
  }
}

export { authApi, userApi, detectionApi, contentApi, learnApi, guardianApi, chatApi, monitorApi, saveToken, saveUser, clearAuth }
