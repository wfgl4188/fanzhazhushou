/**
 * 网络请求封装（基于 uni.request）
 *
 * 功能：
 *   - 自动拼接 baseURL
 *   - 自动携带 Authorization token
 *   - 统一错误处理（网络错误 / 业务错误 / 登录失效）
 *   - 支持 GET / POST / PUT / DELETE
 *
 * 用法：
 *   import { get, post, put, del } from '@/common/request.js'
 *   const res = await get('/auth/me')
 *   const res = await post('/detection/submit', { type: 'text', content: '...' })
 */

import { BASE_URL, TOKEN_STORAGE_KEY } from './config.js'

/** 读取本地存储的 token */
function getToken() {
  try {
    return uni.getStorageSync(TOKEN_STORAGE_KEY) || ''
  } catch (_e) {
    return ''
  }
}

/** 清除登录态并跳转登录页 */
function handleUnauthorized() {
  try {
    uni.removeStorageSync(TOKEN_STORAGE_KEY)
  } catch (_e) {
    /* 忽略 */
  }
  uni.showToast({ title: '登录已失效，请重新登录', icon: 'none', duration: 2000 })
  setTimeout(() => {
    uni.reLaunch({ url: '/pages/login/login' })
  }, 1500)
}

function getNetworkErrorMessage(err = {}) {
  const errMsg = err.errMsg || ''
  if (/ERR_CONNECTION_REFUSED|connection refused|fail/i.test(errMsg)) {
    return '后端服务未连接，请确认本地 8001 端口已启动'
  }
  if (/timeout/i.test(errMsg)) {
    return '请求超时，请检查网络或后端服务'
  }
  return errMsg || '网络异常，请检查网络连接'
}

/**
 * 通用请求
 * @param {object} options
 * @param {string}  options.url      - 接口路径（不含 baseURL，如 '/auth/login'）
 * @param {string}  options.method   - GET | POST | PUT | DELETE
 * @param {object}  [options.data]   - 请求参数 / body
 * @param {boolean} [options.loading] - 是否显示 loading，默认 false
 * @param {boolean} [options.auth]    - 是否携带 token，默认 true
 * @param {number}  [options.timeout] - 超时时间(ms)，默认 15000
 * @param {boolean} [options.silent]  - 是否静默错误提示，默认 false
 * @returns {Promise<any>} 后端返回的 data 字段
 */
function request({ url, method = 'GET', data = {}, loading = false, auth = true, timeout = 15000, silent = false }) {
  if (loading) {
    uni.showLoading({ title: '加载中', mask: true })
  }

  const header = { 'Content-Type': 'application/json' }

  if (auth) {
    const token = getToken()
    if (token) {
      header['Authorization'] = `Bearer ${token}`
    }
  }

  return new Promise((resolve, reject) => {
    uni.request({
      url: BASE_URL + url,
      method,
      data,
      header,
      timeout,
      success(res) {
        if (loading) uni.hideLoading()

        const statusCode = res.statusCode
        const body = res.data

        // 401 / 403 → 登录失效
        if (statusCode === 401 || statusCode === 403) {
          handleUnauthorized()
          reject(new Error('登录已失效'))
          return
        }

        // 2xx 正常响应
        if (statusCode >= 200 && statusCode < 300) {
          // 后端统一返回 { code, message, data, requestId }
          if (body && typeof body.code === 'number' && body.code === 0) {
            resolve(body.data)
          } else if (body && body.data !== undefined) {
            // 兼容 data 直接在顶层的情况
            resolve(body.data !== undefined ? body.data : body)
          } else {
            resolve(body)
          }
          return
        }

        // 4xx / 5xx 业务错误
        const message = (body && body.message) || `请求失败 (${statusCode})`
        if (!silent) {
          uni.showToast({ title: message, icon: 'none', duration: 2500 })
        }
        reject(new Error(message))
      },
      fail(err) {
        if (loading) uni.hideLoading()
        const message = getNetworkErrorMessage(err)
        if (!silent) {
          uni.showToast({ title: message, icon: 'none', duration: 2500 })
        }
        reject(err)
      }
    })
  })
}

/** GET 请求 */
function get(url, params = {}, options = {}) {
  return request({ ...options, url, method: 'GET', data: params })
}

/** POST 请求 */
function post(url, data = {}, options = {}) {
  return request({ ...options, url, method: 'POST', data })
}

/** PUT 请求 */
function put(url, data = {}, options = {}) {
  return request({ ...options, url, method: 'PUT', data })
}

/** DELETE 请求 */
function del(url, params = {}, options = {}) {
  return request({ ...options, url, method: 'DELETE', data: params })
}

export { request, get, post, put, del }
