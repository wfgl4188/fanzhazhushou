/**
 * 小程序全局配置
 *
 * 环境切换方式：
 *   修改下方 CURRENT_ENV 的值即可切换环境
 *   - 'dev'     开发环境 → 微信开发者工具本地调试（localhost 指向开发者工具所在电脑）
 *   - 'dev_lan' 局域网环境 → 真机预览/真机调试（BASE_URL 需改为电脑的真实局域网 IP）
 *   - 'prod'    生产环境 → 连接线上服务器
 *
 *   ⚠️ 切换说明：
 *     · 微信开发者工具：用 'dev'，localhost 即可连通本机后端。
 *     · 真机预览/真机调试：必须切到 'dev_lan'，并把下方 BASE_URL_MAP['dev_lan']
 *       中的 IP 改成电脑实际局域网 IP（电脑 cmd 里执行 ipconfig 查看 IPv4 地址，
 *       如 192.168.x.x）。手机与电脑需在同一局域网（同一 WiFi / 热点），
 *       且开发者工具需勾选「不校验合法域名、web-view…」。后端须监听 0.0.0.0。
 */

const ENV_DEV = 'dev'
const ENV_DEV_LAN = 'dev_lan'
const ENV_PROD = 'prod'

/** 当前环境：开发（开发者工具）/ 局域网（真机预览）/ 生产 */
const CURRENT_ENV = ENV_DEV

/** 各环境对应的后端 API 基础地址 */
const BASE_URL_MAP = {
  // 开发者工具本地调试：localhost 指向开发者工具所在电脑
  // 注：8001 为当前后端统一端口（8000 已弃用）
  [ENV_DEV]: 'http://localhost:8001/api/v1',
  // 真机预览：↓ 改为本机实际局域网 IP（ipconfig 查看 IPv4）
  [ENV_DEV_LAN]: 'http://10.24.64.7:8001/api/v1',
  [ENV_PROD]: 'https://your-server.com/api/v1', // TODO 上线前替换为真实域名
}

/** 当前生效的 API 基础地址 */
const BASE_URL = BASE_URL_MAP[CURRENT_ENV]

/** 采集端/主动预警 API 基础地址（挂在 /api 而非 /api/v1，无登录态） */
const FRAUD_BASE_URL_MAP = {
  [ENV_DEV]: 'http://localhost:8001/api',
  [ENV_DEV_LAN]: 'http://10.24.64.7:8001/api', // 真机预览时与上方 dev_lan 同步改为本机局域网 IP
  [ENV_PROD]: 'https://your-server.com/api', // TODO 上线前替换为真实域名
}

/** 当前生效的采集端 API 基础地址 */
const FRAUD_BASE_URL = FRAUD_BASE_URL_MAP[CURRENT_ENV]

/** Token 在本地存储中的 key */
const TOKEN_STORAGE_KEY = 'ai_fraud_token'

/** 登录用户信息在本地存储中的 key（与 auth.js 中的 USER_STORAGE_KEY 保持一致） */
const USER_STORAGE_KEY = 'ai_fraud_user'

export { ENV_DEV, ENV_DEV_LAN, ENV_PROD, CURRENT_ENV, BASE_URL, FRAUD_BASE_URL, TOKEN_STORAGE_KEY, USER_STORAGE_KEY }
