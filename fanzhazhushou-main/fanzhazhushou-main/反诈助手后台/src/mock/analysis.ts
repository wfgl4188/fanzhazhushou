/* ============================================================
   数据分析模块 — Mock 数据
   用户分析 · 风险分析 · AI分析 · 学习分析
   ============================================================ */

// ── 通用 ──
export interface TrendPoint {
  date: string
  value: number
  value2?: number
}

// ═══════════════════════════════════════════════════════════════
// 一、用户分析 Mock
// ═══════════════════════════════════════════════════════════════

export interface UserAgeGroup {
  group: string
  count: number
  percentage: number
}

export interface UserRegion {
  name: string
  count: number
  percentage: number
}

export interface UserGrowthPoint {
  date: string
  newUsers: number
  activeUsers: number
  totalUsers: number
}

export interface UserActivityPoint {
  hour: string
  count: number
}

export interface UserRoleDist {
  role: string
  label: string
  count: number
}

export interface UserDeviceDist {
  device: string
  label: string
  count: number
}

/** 用户年龄分布 */
export function getUserAgeGroups(): UserAgeGroup[] {
  return [
    { group: '18岁以下', count: 243, percentage: 3.2 },
    { group: '18-25岁', count: 1287, percentage: 17.1 },
    { group: '26-35岁', count: 2156, percentage: 28.6 },
    { group: '36-45岁', count: 1634, percentage: 21.7 },
    { group: '46-55岁', count: 1120, percentage: 14.8 },
    { group: '56-65岁', count: 756, percentage: 10.0 },
    { group: '65岁以上', count: 345, percentage: 4.6 }
  ]
}

/** 用户地区分布 Top10 */
export function getUserRegions(): UserRegion[] {
  return [
    { name: '广东', count: 1245, percentage: 16.5 },
    { name: '江苏', count: 987, percentage: 13.1 },
    { name: '浙江', count: 876, percentage: 11.6 },
    { name: '山东', count: 765, percentage: 10.1 },
    { name: '河南', count: 654, percentage: 8.7 },
    { name: '四川', count: 598, percentage: 7.9 },
    { name: '湖北', count: 487, percentage: 6.5 },
    { name: '湖南', count: 432, percentage: 5.7 },
    { name: '福建', count: 398, percentage: 5.3 },
    { name: '河北', count: 365, percentage: 4.8 }
  ]
}

/** 用户增长趋势(近12个月) */
export function getUserGrowthTrend(): UserGrowthPoint[] {
  return [
    { date: '2025-09', newUsers: 423, activeUsers: 2156, totalUsers: 4230 },
    { date: '2025-10', newUsers: 512, activeUsers: 2432, totalUsers: 4742 },
    { date: '2025-11', newUsers: 487, activeUsers: 2678, totalUsers: 5229 },
    { date: '2025-12', newUsers: 634, activeUsers: 2987, totalUsers: 5863 },
    { date: '2026-01', newUsers: 723, activeUsers: 3345, totalUsers: 6586 },
    { date: '2026-02', newUsers: 556, activeUsers: 3123, totalUsers: 7142 },
    { date: '2026-03', newUsers: 689, activeUsers: 3567, totalUsers: 7831 },
    { date: '2026-04', newUsers: 812, activeUsers: 3987, totalUsers: 8643 },
    { date: '2026-05', newUsers: 745, activeUsers: 4234, totalUsers: 9388 },
    { date: '2026-06', newUsers: 891, activeUsers: 4654, totalUsers: 10279 },
    { date: '2026-07', newUsers: 967, activeUsers: 5123, totalUsers: 11246 },
    { date: '2026-08', newUsers: 523, activeUsers: 4987, totalUsers: 11769 }
  ]
}

/** 用户活跃时段分布(24h) */
export function getUserActivityHours(): UserActivityPoint[] {
  return [
    { hour: '00:00', count: 87 }, { hour: '01:00', count: 54 }, { hour: '02:00', count: 32 },
    { hour: '03:00', count: 21 }, { hour: '04:00', count: 18 }, { hour: '05:00', count: 43 },
    { hour: '06:00', count: 156 }, { hour: '07:00', count: 423 }, { hour: '08:00', count: 876 },
    { hour: '09:00', count: 1234 }, { hour: '10:00', count: 1567 }, { hour: '11:00', count: 1678 },
    { hour: '12:00', count: 1345 }, { hour: '13:00', count: 1456 }, { hour: '14:00', count: 1678 },
    { hour: '15:00', count: 1789 }, { hour: '16:00', count: 1654 }, { hour: '17:00', count: 1432 },
    { hour: '18:00', count: 1876 }, { hour: '19:00', count: 2234 }, { hour: '20:00', count: 2567 },
    { hour: '21:00', count: 2345 }, { hour: '22:00', count: 1567 }, { hour: '23:00', count: 654 }
  ]
}

/** 用户角色分布 */
export function getUserRoleDist(): UserRoleDist[] {
  return [
    { role: 'normal', label: '普通用户', count: 7543 },
    { role: 'elder', label: '老年用户', count: 3124 },
    { role: 'guardian', label: '监护人', count: 1102 }
  ]
}

/** 用户设备分布 */
export function getUserDeviceDist(): UserDeviceDist[] {
  return [
    { device: 'ios', label: 'iPhone', count: 4234 },
    { device: 'android_huawei', label: '华为', count: 2876 },
    { device: 'android_xiaomi', label: '小米', count: 1987 },
    { device: 'android_oppo', label: 'OPPO', count: 1543 },
    { device: 'android_vivo', label: 'vivo', count: 1129 }
  ]
}

// ═══════════════════════════════════════════════════════════════
// 二、风险分析 Mock
// ═══════════════════════════════════════════════════════════════

export interface RiskLevelDist {
  level: string
  label: string
  count: number
}

export interface FraudTypeStat {
  name: string
  count: number
  percentage: number
  avgScore: number
}

export interface RiskTrendPoint {
  date: string
  high: number
  medium: number
  low: number
}

export interface DetectionTypeDist {
  type: string
  label: string
  count: number
  riskRate: number
}

export interface HourlyRiskPoint {
  hour: string
  count: number
  highCount: number
}

export interface RiskScoreBucket {
  range: string
  count: number
}

/** 风险等级分布 */
export function getRiskLevelDist(): RiskLevelDist[] {
  return [
    { level: 'high', label: '高风险', count: 856 },
    { level: 'medium', label: '中风险', count: 2341 },
    { level: 'low', label: '低风险', count: 4123 },
    { level: 'none', label: '安全', count: 12456 }
  ]
}

/** 诈骗类型统计 Top10 */
export function getFraudTypeStats(): FraudTypeStat[] {
  return [
    { name: '刷单诈骗', count: 2341, percentage: 19.8, avgScore: 78 },
    { name: '冒充客服', count: 1987, percentage: 16.8, avgScore: 72 },
    { name: '虚假投资', count: 1654, percentage: 14.0, avgScore: 85 },
    { name: 'AI换脸诈骗', count: 1345, percentage: 11.4, avgScore: 91 },
    { name: '网络贷款', count: 1123, percentage: 9.5, avgScore: 68 },
    { name: '杀猪盘', count: 987, percentage: 8.3, avgScore: 82 },
    { name: '冒充公检法', count: 765, percentage: 6.5, avgScore: 76 },
    { name: '虚假中奖', count: 654, percentage: 5.5, avgScore: 54 },
    { name: '保健品诈骗', count: 543, percentage: 4.6, avgScore: 45 },
    { name: '其他诈骗', count: 432, percentage: 3.6, avgScore: 60 }
  ]
}

/** 风险趋势(近30天) */
export function getRiskTrend30Days(): RiskTrendPoint[] {
  const points: RiskTrendPoint[] = []
  for (let i = 29; i >= 0; i--) {
    const d = new Date(2026, 7, 10 - i)
    const date = `${d.getMonth() + 1}/${d.getDate()}`
    points.push({
      date,
      high: Math.floor(Math.random() * 20) + 25,
      medium: Math.floor(Math.random() * 30) + 55,
      low: Math.floor(Math.random() * 40) + 100
    })
  }
  return points
}

/** 检测类型分布 */
export function getDetectionTypeDist(): DetectionTypeDist[] {
  return [
    { type: 'text', label: '文本', count: 8543, riskRate: 18.5 },
    { type: 'image', label: '图片', count: 5234, riskRate: 32.1 },
    { type: 'audio', label: '音频', count: 3124, riskRate: 28.7 },
    { type: 'video', label: '视频', count: 2876, riskRate: 41.2 }
  ]
}

/** 风险时段分布 */
export function getHourlyRiskData(): HourlyRiskPoint[] {
  return [
    { hour: '00:00', count: 45, highCount: 8 },
    { hour: '02:00', count: 32, highCount: 5 },
    { hour: '04:00', count: 28, highCount: 3 },
    { hour: '06:00', count: 67, highCount: 12 },
    { hour: '08:00', count: 234, highCount: 45 },
    { hour: '10:00', count: 456, highCount: 89 },
    { hour: '12:00', count: 387, highCount: 67 },
    { hour: '14:00', count: 534, highCount: 112 },
    { hour: '16:00', count: 498, highCount: 98 },
    { hour: '18:00', count: 623, highCount: 134 },
    { hour: '20:00', count: 712, highCount: 156 },
    { hour: '22:00', count: 345, highCount: 72 }
  ]
}

/** 风险评分分布(直方图) */
export function getRiskScoreBuckets(): RiskScoreBucket[] {
  return [
    { range: '0-10', count: 2345 },
    { range: '10-20', count: 3124 },
    { range: '20-30', count: 2876 },
    { range: '30-40', count: 2456 },
    { range: '40-50', count: 2134 },
    { range: '50-60', count: 1654 },
    { range: '60-70', count: 1234 },
    { range: '70-80', count: 876 },
    { range: '80-90', count: 543 },
    { range: '90-100', count: 312 }
  ]
}

// ═══════════════════════════════════════════════════════════════
// 三、AI分析 Mock
// ═══════════════════════════════════════════════════════════════

export interface ModelAccuracy {
  model: string
  text: number
  image: number
  audio: number
  video: number
}

export interface ModelCallTrend {
  date: string
  textModel: number
  imageModel: number
  audioModel: number
  videoModel: number
}

export interface ModelLatency {
  model: string
  avgLatency: number
  p50: number
  p95: number
  p99: number
}

export interface AiVsHuman {
  category: string
  aiCount: number
  humanCount: number
}

export interface DetectionSuccess {
  type: string
  label: string
  successRate: number
  falsePositiveRate: number
}

/** 各模型准确率对比 */
export function getModelAccuracy(): ModelAccuracy[] {
  return [
    { model: 'fraud-detect-v3', text: 94.2, image: 91.8, audio: 88.5, video: 85.3 },
    { model: 'fraud-detect-v2', text: 90.5, image: 87.3, audio: 84.1, video: 80.6 },
    { model: 'multimodal-v1', text: 88.7, image: 89.4, audio: 86.2, video: 87.8 },
    { model: 'text-guard-v2', text: 92.1, image: 0, audio: 0, video: 0 },
    { model: 'vision-scan-v1', text: 0, image: 86.5, audio: 0, video: 82.1 }
  ]
}

/** 模型调用趋势(近30天) */
export function getModelCallTrend(): ModelCallTrend[] {
  const points: ModelCallTrend[] = []
  for (let i = 29; i >= 0; i--) {
    const d = new Date(2026, 7, 10 - i)
    const date = `${d.getMonth() + 1}/${d.getDate()}`
    points.push({
      date,
      textModel: Math.floor(Math.random() * 2000) + 4000,
      imageModel: Math.floor(Math.random() * 1000) + 2000,
      audioModel: Math.floor(Math.random() * 600) + 1200,
      videoModel: Math.floor(Math.random() * 400) + 800
    })
  }
  return points
}

/** 模型延迟对比(ms) */
export function getModelLatency(): ModelLatency[] {
  return [
    { model: 'fraud-detect-v3', avgLatency: 145, p50: 120, p95: 320, p99: 580 },
    { model: 'fraud-detect-v2', avgLatency: 210, p50: 180, p95: 450, p99: 780 },
    { model: 'multimodal-v1', avgLatency: 320, p50: 260, p95: 680, p99: 1200 },
    { model: 'text-guard-v2', avgLatency: 85, p50: 72, p95: 180, p99: 340 },
    { model: 'vision-scan-v1', avgLatency: 280, p50: 230, p95: 550, p99: 980 }
  ]
}

/** AI vs 人工审核量对比(近12个月) */
export function getAiVsHumanTrend(): AiVsHuman[] {
  return [
    { category: '2025-09', aiCount: 3456, humanCount: 1234 },
    { category: '2025-10', aiCount: 3876, humanCount: 1345 },
    { category: '2025-11', aiCount: 4123, humanCount: 1456 },
    { category: '2025-12', aiCount: 4567, humanCount: 1234 },
    { category: '2026-01', aiCount: 5234, humanCount: 1123 },
    { category: '2026-02', aiCount: 4876, humanCount: 1345 },
    { category: '2026-03', aiCount: 5432, humanCount: 1456 },
    { category: '2026-04', aiCount: 6123, humanCount: 1234 },
    { category: '2026-05', aiCount: 6543, humanCount: 1123 },
    { category: '2026-06', aiCount: 7234, humanCount: 987 },
    { category: '2026-07', aiCount: 7876, humanCount: 876 },
    { category: '2026-08', aiCount: 5234, humanCount: 543 }
  ]
}

/** 各类型检测成功率 */
export function getDetectionSuccessRates(): DetectionSuccess[] {
  return [
    { type: 'text', label: '文本', successRate: 94.2, falsePositiveRate: 3.5 },
    { type: 'image', label: '图片', successRate: 89.7, falsePositiveRate: 6.8 },
    { type: 'audio', label: '音频', successRate: 85.3, falsePositiveRate: 9.2 },
    { type: 'video', label: '视频', successRate: 82.1, falsePositiveRate: 11.5 }
  ]
}

/** AI 每日处理量统计 */
export function getDailyAiStats() {
  return {
    totalCallsToday: 12456,
    avgAccuracy: 91.5,
    avgLatency: 187,
    activeModels: 5,
    callsTrend: 12.3, // 较昨日增长
    accuracyTrend: 1.2,
    latencyTrend: -5.6  // 延迟降低
  }
}

// ═══════════════════════════════════════════════════════════════
// 四、学习分析 Mock
// ═══════════════════════════════════════════════════════════════

export interface CourseStat {
  id: string
  name: string
  category: string
  studentCount: number
  completionRate: number
  avgScore: number
  avgDuration: number  // 分钟
}

export interface QuizScoreDist {
  range: string
  count: number
}

export interface LearningProgressTrend {
  date: string
  courseCompletions: number
  quizAttempts: number
  avgScore: number
}

export interface KnowledgePoint {
  name: string
  mastery: number  // 0-100
  target: number   // 0-100
}

export interface LearningTimeDist {
  duration: string
  count: number
}

export interface DailyLearningStat {
  date: string
  activeLearners: number
  completedCourses: number
  quizTaken: number
  totalMinutes: number
}

/** 课程统计 Top8 */
export function getCourseStats(): CourseStat[] {
  return [
    { id: 'C01', name: '常见诈骗手法识别', category: '基础防骗', studentCount: 8543, completionRate: 78.5, avgScore: 82, avgDuration: 25 },
    { id: 'C02', name: 'AI换脸诈骗防范', category: '新型诈骗', studentCount: 7234, completionRate: 65.2, avgScore: 76, avgDuration: 32 },
    { id: 'C03', name: '老年人防骗指南', category: '老年关怀', studentCount: 6543, completionRate: 71.8, avgScore: 88, avgDuration: 28 },
    { id: 'C04', name: '网络购物安全', category: '生活防骗', studentCount: 5987, completionRate: 82.3, avgScore: 85, avgDuration: 20 },
    { id: 'C05', name: '电信诈骗防范', category: '基础防骗', studentCount: 5678, completionRate: 74.6, avgScore: 79, avgDuration: 30 },
    { id: 'C06', name: '投资理财防骗', category: '金融防骗', studentCount: 4876, completionRate: 58.9, avgScore: 72, avgDuration: 35 },
    { id: 'C07', name: '社交软件安全', category: '生活防骗', studentCount: 4234, completionRate: 86.7, avgScore: 90, avgDuration: 18 },
    { id: 'C08', name: '个人信息保护', category: '基础防骗', studentCount: 3987, completionRate: 80.4, avgScore: 84, avgDuration: 22 }
  ]
}

/** 答题分数分布 */
export function getQuizScoreDist(): QuizScoreDist[] {
  return [
    { range: '0-10', count: 45 },
    { range: '10-20', count: 78 },
    { range: '20-30', count: 134 },
    { range: '30-40', count: 234 },
    { range: '40-50', count: 456 },
    { range: '50-60', count: 876 },
    { range: '60-70', count: 1654 },
    { range: '70-80', count: 2345 },
    { range: '80-90', count: 3124 },
    { range: '90-100', count: 2876 }
  ]
}

/** 学习进度趋势(近12个月) */
export function getLearningProgressTrend(): LearningProgressTrend[] {
  return [
    { date: '2025-09', courseCompletions: 1234, quizAttempts: 3456, avgScore: 72 },
    { date: '2025-10', courseCompletions: 1456, quizAttempts: 3876, avgScore: 74 },
    { date: '2025-11', courseCompletions: 1678, quizAttempts: 4234, avgScore: 75 },
    { date: '2025-12', courseCompletions: 1890, quizAttempts: 4567, avgScore: 76 },
    { date: '2026-01', courseCompletions: 2134, quizAttempts: 5234, avgScore: 78 },
    { date: '2026-02', courseCompletions: 1987, quizAttempts: 4876, avgScore: 79 },
    { date: '2026-03', courseCompletions: 2345, quizAttempts: 5432, avgScore: 80 },
    { date: '2026-04', courseCompletions: 2678, quizAttempts: 6123, avgScore: 81 },
    { date: '2026-05', courseCompletions: 2890, quizAttempts: 6543, avgScore: 82 },
    { date: '2026-06', courseCompletions: 3124, quizAttempts: 7234, avgScore: 83 },
    { date: '2026-07', courseCompletions: 3456, quizAttempts: 7876, avgScore: 84 },
    { date: '2026-08', courseCompletions: 1876, quizAttempts: 4123, avgScore: 85 }
  ]
}

/** 知识点掌握度(雷达图) */
export function getKnowledgePoints(): KnowledgePoint[] {
  return [
    { name: '诈骗类型识别', mastery: 82, target: 85 },
    { name: '验证码安全', mastery: 78, target: 80 },
    { name: '转账风险判断', mastery: 85, target: 85 },
    { name: '个人信息保护', mastery: 88, target: 85 },
    { name: 'AI诈骗辨别', mastery: 65, target: 80 },
    { name: '紧急应对措施', mastery: 72, target: 80 }
  ]
}

/** 学习时段分布 */
export function getLearningTimeDist(): LearningTimeDist[] {
  return [
    { duration: '0-10分钟', count: 2345 },
    { duration: '10-20分钟', count: 3456 },
    { duration: '20-30分钟', count: 4123 },
    { duration: '30-45分钟', count: 2876 },
    { duration: '45-60分钟', count: 1654 },
    { duration: '60分钟以上', count: 876 }
  ]
}

/** 每日学习活跃统计(近30天) */
export function getDailyLearningStats(): DailyLearningStat[] {
  const stats: DailyLearningStat[] = []
  for (let i = 29; i >= 0; i--) {
    const d = new Date(2026, 7, 10 - i)
    const date = `${d.getMonth() + 1}/${d.getDate()}`
    stats.push({
      date,
      activeLearners: Math.floor(Math.random() * 800) + 1200,
      completedCourses: Math.floor(Math.random() * 200) + 300,
      quizTaken: Math.floor(Math.random() * 400) + 800,
      totalMinutes: Math.floor(Math.random() * 3000) + 8000
    })
  }
  return stats
}

/** 学习总览统计 */
export function getLearningOverview() {
  return {
    totalStudents: 11769,
    totalCoursesCompleted: 45678,
    totalQuizAttempts: 89234,
    avgScore: 82.5,
    totalLearningMinutes: 1234567,
    activeLearnersToday: 2134
  }
}
