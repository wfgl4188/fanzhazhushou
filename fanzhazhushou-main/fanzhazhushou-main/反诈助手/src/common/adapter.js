/**
 * 数据适配层 — 将后端字段转换为前端组件期望的格式
 *
 * 后端返回英文字段名（type: "image", riskLevel: "high"），
 * 前端 UI 使用中文展示（type: "图片", risk: "高风险"）。
 * 所有页面统一通过此模块做转换，避免各页面分散写映射逻辑。
 *
 * 用法：
 *   import { adaptDetectionRecord, adaptDetectionList, TYPE_LABEL, RISK_LABEL } from '@/common/adapter.js'
 *   const record = adaptDetectionRecord(backendItem)
 */

/* ==============================
   枚举映射
   ============================== */

/** 检测类型：后端 → 前端中文 */
const TYPE_MAP = {
  image: '图片',
  audio: '音频',
  video: '视频',
  text: '文本'
}

/** 检测类型：前端中文 → 后端 */
const TYPE_REVERSE_MAP = {
  '图片': 'image',
  '音频': 'audio',
  '视频': 'video',
  '文本': 'text'
}

/** 风险等级：后端 → 前端中文 */
const RISK_MAP = {
  high: '高风险',
  medium: '中风险',
  low: '低风险',
  none: '安全'
}

/** 风险等级 → 主题色（UI 样式类名） */
const THEME_MAP = {
  high: 'danger',
  medium: 'warning',
  low: 'safe',
  none: 'safe'
}

/* ==============================
   工具函数
   ============================== */

/**
 * 格式化 ISO 时间字符串为前端展示格式
 * @param {string} isoString - 如 "2026-08-07T10:15:00"
 * @returns {string} 如 "2026-08-07 10:15"
 */
function formatTime(isoString) {
  if (!isoString) return ''
  try {
    const d = new Date(isoString)
    if (isNaN(d.getTime())) return isoString
    const pad = (n) => String(n).padStart(2, '0')
    return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`
  } catch (_e) {
    return isoString
  }
}

/**
 * 将后端单段文本拆分为数组，供前端列表展示
 * 优先按换行拆分，其次按中文标点拆分，兜底单元素数组
 * @param {string} text
 * @returns {string[]}
 */
function splitToArray(text) {
  if (!text || typeof text !== 'string') return []
  const trimmed = text.trim()
  if (!trimmed) return []

  // 按换行拆分
  const lines = trimmed.split(/\r?\n/).map((s) => s.trim()).filter(Boolean)
  if (lines.length > 1) return lines

  // 按中文句号/感叹号/问号/分号拆分
  const parts = trimmed.split(/[。！？；]/).map((s) => s.trim()).filter(Boolean)
  if (parts.length > 1) return parts

  return [trimmed]
}

/* ==============================
   核心适配函数
   ============================== */

/**
 * 将后端检测记录转换为前端 RecordItem + 详情弹窗期望的格式
 *
 * 后端 detection_to_dict 返回：
 *   { id, type, content, mediaUrl, riskLevel, riskScore, fraudType,
 *     reason, suggestion, status, createdAt, analysisSteps?, mediaFiles? }
 *
 * 前端期望：
 *   { id, type, title, time, risk, fraudType, theme,
 *     result: { reasons[], advices[], analysisSteps?, ... } }
 *
 * @param {object} record - 后端返回的单条检测记录
 * @returns {object} 前端格式
 */
function adaptDetectionRecord(record) {
  if (!record) return null

  const riskLevel = record.riskLevel || 'none'
  const typeLabel = TYPE_MAP[record.type] || record.type || '未知'

  // 生成标题：优先用 content 前 30 字，否则用类型名
  let title = typeLabel + '分析'
  if (record.content) {
    title = record.content.slice(0, 30)
    if (record.content.length > 30) title += '…'
  }

  return {
    id: record.id,
    type: typeLabel,
    title,
    time: formatTime(record.createdAt),
    risk: RISK_MAP[riskLevel] || riskLevel,
    fraudType: record.fraudType || '未分类',
    theme: THEME_MAP[riskLevel] || 'safe',
    // 保留原始后端字段，供详情页使用
    _raw: record,
    result: {
      reasons: splitToArray(record.reason),
      advices: splitToArray(record.suggestion),
      summary: record.reason ? record.reason.slice(0, 100) : '',
      level: RISK_MAP[riskLevel],
      theme: THEME_MAP[riskLevel],
      fraudType: record.fraudType || '未分类',
      riskScore: record.riskScore,
      analysisSteps: record.analysisSteps || [],
      mediaFiles: record.mediaFiles || [],
      aiTasks: record.aiTasks || []
    }
  }
}

/**
 * 批量适配检测记录列表
 * @param {object[]} list - 后端返回的记录数组
 * @returns {object[]}
 */
function adaptDetectionList(list) {
  if (!Array.isArray(list)) return []
  return list.map(adaptDetectionRecord).filter(Boolean)
}

/**
 * 格式化浏览/学习人数
 * @param {number} count
 * @returns {string} 如 "1.2万人已学习"
 */
function formatCount(count) {
  if (count == null) return '0人'
  const n = Number(count)
  if (n >= 10000) {
    return (n / 10000).toFixed(1).replace(/\.0$/, '') + '万人'
  }
  return n + '人'
}

/**
 * 将后端文章数据适配为前端案例卡片 + 详情格式
 *
 * 后端 article_to_dict 返回：
 *   { id, title, type, category, summary, coverUrl, thumb, viewCount,
 *     publishedAt, createdAt, time, source, content? }
 *
 * 前端 cases.vue 期望：
 *   列表: { id, title, thumb, summary, source, time, category }
 *   详情: { id, title, summary, source, time, category,
 *           image, body, process, risks[], advice[] }
 *
 * @param {object} article - 后端返回的文章数据
 * @param {boolean} [includeBody=false] - 是否包含正文（详情页需要）
 * @returns {object}
 */
function adaptArticle(article, includeBody = false) {
  if (!article) return null

  const adapted = {
    id: article.id,
    title: article.title,
    category: article.category || article.type || '资讯',
    type: article.type,
    source: article.source || 'AI反诈助手',
    time: formatTime(article.publishedAt || article.createdAt || article.time),
    image: article.coverUrl || article.thumb || '',
    thumb: article.thumb || article.coverUrl || '',
    summary: article.summary || '',
    // 详情页字段
    body: '',
    process: article.summary || '',
    risks: [],
    advice: [],
    // 附加元数据
    viewCount: article.viewCount,
    tag: article.category || article.type,
    people: formatCount(article.viewCount) + '已学习',
    coverUrl: article.coverUrl || article.thumb || ''
  }

  if (includeBody && article.content) {
    adapted.body = article.content
  }

  return adapted
}

/**
 * 将后端课程数据适配为前端课程卡片格式
 * @param {object} course - 后端 course_to_dict 返回
 * @returns {object}
 */
function adaptCourse(course) {
  if (!course) return null
  // duration: 后端无时长字段，按章节数估算
  let duration = '03:00'
  if (course.chapterCount) {
    const mins = Math.min(course.chapterCount * 3, 60)
    duration = `${String(mins).padStart(2, '0')}:00`
  }
  return {
    id: course.id,
    title: course.title,
    type: course.type || 'course',
    desc: course.description || '',
    tag: (course.tags && course.tags.length) ? course.tags[0] : '',
    learners: formatCount(course.studentCount) + '已学习',
    duration,
    progress: course.progress || 0,
    difficulty: course.difficulty,
    chapterCount: course.chapterCount,
    quizCount: course.quizCount,
    coverUrl: course.coverUrl || course.cover || '',
    chapters: course.chapters || [],
    quizzes: course.quizzes || []
  }
}

/**
 * 将后端守护关系中的 ward 数据适配为 FamilyMemberStatus 组件格式
 * 后端 _ward_info 已返回大部分前端字段，此处做兜底和规范化
 * @param {object} ward - 后端返回的 ward 对象
 * @returns {object}
 */
function adaptWardMember(ward) {
  if (!ward) return null
  return {
    id: ward.id,
    name: ward.name || '家人',
    avatar: ward.avatar || '家',
    status: ward.status || '当前安全',
    statusLevel: ward.statusLevel || 'safe',
    score: ward.score || 100,
    relation: ward.relation || '',
    relationLabel: ward.relationLabel || '',
    bindStatus: ward.bindStatus || 'active',
    relationId: ward.relationId,
    records: (ward.records || []).map((r) => ({
      time: r.time || '',
      type: r.type || '',
      risk: r.risk || '',
      advice: r.advice || ''
    }))
  }
}

/**
 * 从 wards 列表中生成家庭风险提醒（取第一个有高危记录的 ward）
 * @param {object[]} wards - 已适配的 ward 列表
 * @returns {object|null}
 */
function buildFamilyAlert(wards) {
  if (!wards || !wards.length) return null
  // 优先找有高危记录的 ward
  for (const w of wards) {
    const dangerRecords = (w.records || []).filter((r) => r.risk === '高风险' || r.risk === '中风险')
    if (dangerRecords.length > 0) {
      const latest = dangerRecords[0]
      return {
        member: w.name,
        title: `${w.name}收到疑似诈骗${latest.type}`,
        level: latest.risk === '高风险' ? '高' : '中',
        fraudType: latest.type || '未知类型',
        reasons: [latest.advice || '建议核实后再操作'],
        advice: `建议立即提醒${w.name}暂停操作，并通过官方客服核实。`
      }
    }
  }
  return null
}

export {
  TYPE_MAP,
  TYPE_REVERSE_MAP,
  RISK_MAP,
  THEME_MAP,
  formatTime,
  splitToArray,
  formatCount,
  adaptDetectionRecord,
  adaptDetectionList,
  adaptArticle,
  adaptCourse,
  adaptWardMember,
  buildFamilyAlert
}
