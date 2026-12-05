/* ============================================================
   AI 反诈助手 — 管理后台 类型定义
   ============================================================ */

// ── 通用 API 响应 ──
export interface ApiResponse<T = unknown> {
  code: number
  message: string
  data: T
}

export interface PaginatedData<T> {
  list: T[]
  total: number
  page: number
  pageSize: number
}

export type PaginatedResponse<T> = ApiResponse<PaginatedData<T>>

// ── 用户 ──
export interface AdminUser {
  id: string
  username: string
  nickname: string
  avatar: string
  role: UserRole
  status: UserStatus
  lastLoginAt: string
  createdAt: string
}

export type UserRole = 'super_admin' | 'admin' | 'operator' | 'viewer'
export type UserStatus = 'active' | 'disabled'

// ── 小程序用户（被管理的终端用户） ──
export interface AppUser {
  id: string
  nickName: string
  avatarUrl: string
  role: AppUserRole
  phone?: string
  riskLevel: RiskLevel
  totalDetections: number
  status: AppUserStatus
  lastActiveAt: string
  registeredAt: string
}

export type AppUserRole = 'normal' | 'elder' | 'guardian'
export type AppUserStatus = 'active' | 'restricted'

// ── 用户详情（抽屉用） ──
export interface UserSecurityScore {
  total: number           // 0-100
  awareness: number       // 防骗意识
  behavior: number        // 行为安全
  device: number          // 设备安全
  social: number          // 社交安全
}

export interface UserDetectionHistory {
  id: string
  type: DetectionType
  content: string
  fraudType: string
  riskLevel: RiskLevel
  riskScore: number
  status: DetectionStatus
  createdAt: string
}

export interface UserRiskTimeline {
  month: string
  level: RiskLevel
  count: number
}

export interface GuardianRelation {
  id: string
  guardianName: string
  phone: string
  relation: string       // 子女 / 配偶 / 其他亲属
  status: 'bound' | 'pending'
  boundAt: string
}

export interface UserDetailData {
  user: AppUser
  securityScore: UserSecurityScore | null
  recentDetections: UserDetectionHistory[]
  riskTimeline: UserRiskTimeline[]
  guardians: GuardianRelation[]
  profile?: UserProfile | null
  loginLogs?: UserLoginLog[]
}

export interface UserProfile {
  id: string
  realName?: string
  gender: string
  birthday?: string
  region?: string
  emergencyContact?: string
  emergencyRelation?: string
  createdAt: string
}

export interface UserLoginLog {
  id: string
  loginType: string
  ipAddress?: string
  deviceInfo?: string
  success: boolean
  failReason?: string
  createdAt: string
}

// ── 风险检测 ──
export interface DetectionRecord {
  id: string
  userId: string
  userName: string
  type: DetectionType
  content: string
  thumbnail?: string
  riskLevel: RiskLevel
  riskScore: number
  fraudType: string
  fraudTypeConfidence?: number
  reason: string
  suggestion: string
  status: DetectionStatus
  modelName?: string
  reviewer?: string
  reviewNote?: string
  createdAt: string
  reviewedAt?: string
  aiAnalysisSteps?: AiAnalysisStep[]
  adminProcessRecords?: AdminProcessRecord[]
}

// AI 分析步骤（展示在风险详情中）
export interface AiAnalysisStep {
  step: number
  name: string
  description: string
  result: string
  confidence: number
  status: 'success' | 'warning' | 'processing'
}

// 管理员处理记录
export interface AdminProcessRecord {
  id: string
  detectionId: string
  action: 'reviewed' | 'dismissed' | 'escalated' | 'noted' | 'reopened'
  operator: string
  note: string
  createdAt: string
}

// 风险案例库条目（风险中心专用）
export interface RiskCaseEntry {
  id: string
  title: string
  fraudType: string
  riskLevel: RiskLevel
  summary: string
  process: string
  tactics: string
  riskPoints: string
  suggestions: string
  relatedDetections: number
  viewCount: number
  createdAt: string
}

// 风险规则配置（风险中心专用）
export interface RiskRuleConfig {
  id: string
  category: 'fraud_classification' | 'keyword' | 'risk_level'
  name: string
  description: string
  fraudType: string
  keywords: string[]
  riskLevel: RiskLevel
  weight: number
  enabled: boolean
  updatedAt: string
  createdAt: string
}

export type DetectionType = 'image' | 'audio' | 'video' | 'text'
export type DetectionStatus = 'pending' | 'reviewed' | 'dismissed'
export type RiskLevel = 'high' | 'medium' | 'low' | 'none'

// ── 内容管理 ──
export interface ContentItem {
  id: string
  title: string
  type: ContentType
  category: string
  summary: string
  content?: string        // 正文（富文本/纯文本）
  cover?: string
  tags: string[]
  status: ContentStatus
  viewCount: number
  publishedAt: string
  createdAt: string
}

export type ContentType = 'news' | 'case' | 'course' | 'quiz'
export type ContentStatus = 'draft' | 'published' | 'archived'

// ── 学习课程（独立类型，结构化字段） ──
export interface Course {
  id: string
  title: string
  type: CourseType           // course = 反诈课程, quiz = 答题训练
  difficulty: CourseDifficulty
  description: string
  cover?: string
  tags: string[]
  chapters: CourseChapter[]
  quizzes: CourseQuiz[]
  studentCount: number
  status: ContentStatus
  publishedAt: string
  createdAt: string
}

export type CourseType = 'course' | 'quiz'
export type CourseDifficulty = 'easy' | 'medium' | 'hard'

export interface CourseChapter {
  id: string
  title: string
  content: string
  order: number
}

export interface CourseQuiz {
  id: string
  question: string
  options: string[]          // 4 选项
  correctIndex: number       // 0-3 正确答案索引
  explanation: string        // 答案解析
  order: number
}

// ── 诈骗案例（独立类型，结构化字段） ──
export interface FraudCase {
  id: string
  title: string
  fraudType: string        // 诈骗类型
  riskLevel: RiskLevel
  cover?: string
  tags: string[]
  status: ContentStatus
  viewCount: number
  process: string          // 诈骗过程
  tactics: string          // 诈骗套路
  riskPoints: string       // 风险点
  suggestions: string      // 防范建议
  publishedAt: string
  createdAt: string
}

// ── 数据统计 ──
export interface DashboardStats {
  totalUsers: number
  activeUsersToday: number
  totalDetections: number
  detectionsToday: number
  pendingReviews: number
  highRiskToday: number

  userTrend: TrendPoint[]
  detectionTrend: TrendPoint[]
  fraudTypeDistribution: FraudTypeItem[]
  riskLevelDistribution: RiskLevelItem[]
}

export interface TrendPoint {
  date: string
  value: number
}

export interface FraudTypeItem {
  name: string
  count: number
}

export interface RiskLevelItem {
  level: RiskLevel
  count: number
}

// ── AI 风险规则配置 ──
export interface AiRuleConfig {
  id: string
  name: string
  type: RuleType           // 规则类型
  fraudType: string
  keywords: string[]
  riskLevel: RiskLevel
  description: string
  enabled: boolean
  updatedAt: string
  createdAt: string
}

export type RuleType = 'text' | 'image' | 'audio' | 'video'

// ── AI 模型管理 ──
export interface AiModel {
  id: string
  name: string
  type: RuleType
  version: string
  provider: string
  accuracy: number          // 准确率 0-100
  avgLatency: number        // ms
  qps: number               // 每秒查询数
  status: ServiceStatus
  description: string
  lastTrained: string
  createdAt: string
}

// ── AI 检测任务 ──
export interface AiDetectionTask {
  id: string
  type: DetectionType
  modelName: string
  inputPreview: string      // 输入内容摘要
  riskLevel: RiskLevel
  riskScore: number
  fraudType: string
  result: string            // 检测结论
  status: 'running' | 'completed' | 'failed'
  startedAt: string
  completedAt: string
}

// ── 模型调用记录 ──
export interface ModelCallLog {
  id: string
  modelName: string
  type: RuleType
  caller: string            // 调用来源
  inputTokens: number
  outputTokens: number
  latency: number           // ms
  success: boolean
  errorMsg?: string
  createdAt: string
}

// ── AI 聊天记录 ──
export interface AiChatRecord {
  id: string
  userId: string
  userName: string
  question: string
  answer: string
  fraudType?: string
  feedback: 'positive' | 'negative' | 'none'
  rating: number            // 1-5
  createdAt: string
}

// ── 热门问题 ──
export interface HotQuestion {
  id: string
  question: string
  category: string
  askCount: number
  lastAsked: string
}

// ── 回复质量统计 ──
export interface ReplyQuality {
  date: string
  totalReplies: number
  accurateReplies: number
  inaccurateReplies: number
  accuracyRate: number
}

// ── RAG 知识库 ──
export interface RagKnowledgeBase {
  id: string
  name: string
  description: string
  docCount: number
  chunkCount: number
  vectorDim: number
  embeddingModel: string
  status: 'indexing' | 'ready' | 'error'
  lastIndexed: string
  createdAt: string
}

// ── RAG 文档 ──
export interface RagDocument {
  id: string
  kbId: string
  kbName: string
  fileName: string
  fileType: string
  fileSize: number          // KB
  chunkCount: number
  status: 'parsing' | 'indexed' | 'failed'
  uploadedAt: string
}

// ── RAG 索引状态 ──
export interface RagIndexStatus {
  id: string
  kbId: string
  kbName: string
  totalDocs: number
  indexedDocs: number
  pendingDocs: number
  failedDocs: number
  status: 'idle' | 'indexing' | 'completed' | 'error'
  lastIndexed: string
}

// ── Prompt 配置 ──
export interface AiPrompt {
  id: string
  name: string
  type: 'detection' | 'chat' | 'explanation'
  fraudType?: string
  systemPrompt: string
  userPromptTemplate: string
  version: string
  status: ContentStatus
  results?: number          // 检测次数(仅detection类型)
  updatedAt: string
  createdAt: string
}

// ── 指标卡片 ──
export interface MetricItem {
  key: string
  label: string
  value: number
  unit?: string
  trend?: number          // 正数=上涨, 负数=下降
  trendLabel?: string     // 如 "较昨日"
  icon: string            // emoji 图标
  iconBg: string          // 图标底色
  iconColor: string       // 图标文字色
}

// ── 诈骗排行 ──
export interface FraudRankItem {
  name: string
  count: number
  percentage: number
}

// ── AI 能力状态 ──
export type AiCapabilityType = 'text' | 'image' | 'audio' | 'video' | 'rag'
export type ServiceStatus = 'online' | 'degraded' | 'offline'

export interface AiCapabilityStatus {
  name: string
  type: AiCapabilityType
  status: ServiceStatus
  successRate: number
  dailyCalls: number
  avgLatency: number      // ms
  lastCheckAt: string
}

// ── 导航 / 菜单 ──
export interface MenuItem {
  path: string
  title: string
  icon?: string
  children?: MenuItem[]
  permission?: UserRole[]
}
