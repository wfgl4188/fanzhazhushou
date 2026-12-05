/* Dashboard API */
import { get } from './request'
import type { ApiResponse, PaginatedData, DetectionRecord } from '../types'

export interface DashboardStats {
  totalUsers: number; activeUsers: number; restrictedUsers: number
  totalDetections: number; highRiskDetections: number; pendingDetections: number
  totalContents: number; publishedContents: number; totalQuizzes: number
}

export interface TrendItem { date: string; newUsers: number; detections: number; highRisk: number; contents: number }

export interface FraudRankItem { name: string; count: number }

export function fetchDashboardStats(): Promise<ApiResponse<DashboardStats>> {
  return get('/v1/admin/dashboard/stats')
}

export function fetchDashboardTrends(range: string = '30d'): Promise<ApiResponse<{ list: TrendItem[] }>> {
  return get('/v1/admin/dashboard/trends', { range })
}

export function fetchFraudRanking(limit: number = 10): Promise<ApiResponse<{ list: FraudRankItem[] }>> {
  return get('/v1/admin/dashboard/fraud-ranking', { limit })
}

export function fetchRecentDetections(pageSize: number = 10): Promise<ApiResponse<PaginatedData<DetectionRecord>>> {
  return get('/v1/admin/detections', { pageSize, page: 1 })
}
