/* Data Analysis API */
import { get } from './request'
import type { ApiResponse } from '../types'

export function fetchUserOverview(): Promise<ApiResponse<Record<string, unknown>>> {
  return get('/v1/admin/stats/users/overview')
}

export function fetchUserTrends(range: string = '30d'): Promise<ApiResponse<{ list: unknown[] }>> {
  return get('/v1/admin/stats/users/trends', { range })
}

export function fetchRiskOverview(): Promise<ApiResponse<Record<string, unknown>>> {
  return get('/v1/admin/stats/risks/overview')
}

export function fetchRiskTrends(range: string = '30d'): Promise<ApiResponse<{ list: unknown[] }>> {
  return get('/v1/admin/stats/risks/trends', { range })
}

export function fetchAiOverview(): Promise<ApiResponse<Record<string, unknown>>> {
  return get('/v1/admin/stats/ai/overview')
}

export function fetchLearningOverview(): Promise<ApiResponse<Record<string, unknown>>> {
  return get('/v1/admin/stats/learning/overview')
}

// ── 用户分析补充 ──
export function fetchUserAgeGroups(): Promise<ApiResponse<{ list: { group: string; count: number; percentage: number }[] }>> {
  return get('/v1/admin/stats/users/age-groups')
}

export function fetchUserHourly(): Promise<ApiResponse<{ list: { hour: string; count: number }[] }>> {
  return get('/v1/admin/stats/users/hourly')
}

// ── 风险分析补充 ──
export function fetchRiskHourly(): Promise<ApiResponse<{ list: { hour: string; count: number; highCount: number }[] }>> {
  return get('/v1/admin/stats/risks/hourly')
}

export function fetchRiskScoreBuckets(): Promise<ApiResponse<{ list: { range: string; count: number }[] }>> {
  return get('/v1/admin/stats/risks/score-buckets')
}

// ── AI 分析补充 ──
export function fetchAiTrends(range: string = '30d'): Promise<ApiResponse<{ list: { date: string; textModel: number; imageModel: number; audioModel: number; videoModel: number }[] }>> {
  return get('/v1/admin/stats/ai/trends', { range })
}

export function fetchAiLatency(): Promise<ApiResponse<{ list: { model: string; calls: number; avgLatency: number; minLatency: number; maxLatency: number }[] }>> {
  return get('/v1/admin/stats/ai/latency')
}

// ── 学习分析补充 ──
export function fetchLearningTrends(range: string = '12m'): Promise<ApiResponse<{ list: { date: string; courseCompletions: number; quizAttempts: number; avgScore: number }[] }>> {
  return get('/v1/admin/stats/learning/trends', { range })
}

export function fetchLearningQuizScores(): Promise<ApiResponse<{ list: { range: string; count: number }[] }>> {
  return get('/v1/admin/stats/learning/quiz-scores')
}

export function fetchLearningDaily(range: string = '30d'): Promise<ApiResponse<{ list: { date: string; activeLearners: number; completedCourses: number; quizTaken: number; totalMinutes: number }[] }>> {
  return get('/v1/admin/stats/learning/daily', { range })
}

// ── 用户画像 ──
export function fetchUserSecurityScores(): Promise<ApiResponse<{ list: { range: string; count: number }[] }>> {
  return get('/v1/admin/stats/users/security-scores')
}

export function fetchUserMonthlyActive(): Promise<ApiResponse<{ list: { month: string; newUsers: number; activeUsers: number; detectionUsers: number }[] }>> {
  return get('/v1/admin/stats/users/monthly-active')
}

// ── AI 评估 ──
export function fetchAiEvaluationStats(): Promise<ApiResponse<{
  totalCalls: number; successRate: number; avgLatency: number
  modelAccuracy: Record<string, { accuracy: number; modelCount: number }>
  monthlyTrend: { month: string; totalCalls: number; successRate: number }[]
}>> {
  return get('/v1/admin/stats/ai/evaluation')
}
