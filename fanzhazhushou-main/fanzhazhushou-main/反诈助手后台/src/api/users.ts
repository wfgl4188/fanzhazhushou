/* User Management API */
import { get, put } from './request'
import type { ApiResponse, PaginatedData, AppUser, UserDetailData } from '../types'

export interface UserFilters {
  role?: string; riskLevel?: string; status?: string; keyword?: string
  page?: number; pageSize?: number
}

export interface UserStats {
  totalUsers: number; newUsersToday: number; highRiskUsers: number; elderUsers: number
}

export function fetchUsers(filters: UserFilters): Promise<ApiResponse<PaginatedData<AppUser>>> {
  const params: Record<string, unknown> = {}
  if (filters.role && filters.role !== 'all') params.role = filters.role
  if (filters.riskLevel && filters.riskLevel !== 'all') params.riskLevel = filters.riskLevel
  if (filters.status && filters.status !== 'all') params.status = filters.status
  if (filters.keyword) params.keyword = filters.keyword
  params.page = filters.page || 1
  params.pageSize = filters.pageSize || 10
  return get('/v1/admin/users', params)
}

export function fetchUserDetail(userId: string): Promise<ApiResponse<UserDetailData>> {
  return get(`/v1/admin/users/${userId}`)
}

export function updateUser(userId: string, data: { status?: string; role?: string }): Promise<ApiResponse<unknown>> {
  return put(`/v1/admin/users/${userId}`, data)
}

export function fetchUserDetections(userId: string, page = 1, pageSize = 10): Promise<ApiResponse<PaginatedData<unknown>>> {
  return get(`/v1/admin/users/${userId}/detections`, { page, pageSize })
}

// ── 家庭守护 ──
export function fetchGuardians(params: Record<string, unknown>): Promise<ApiResponse<PaginatedData<unknown>>> {
  return get('/v1/admin/users/guardians', params)
}

// ── 守护告警 ──
export function fetchAlerts(params: Record<string, unknown>): Promise<ApiResponse<PaginatedData<unknown> & { stats: Record<string, number> }>> {
  return get('/v1/admin/alerts', params)
}

export function fetchAlertDetail(alertId: string): Promise<ApiResponse<{ alert: Record<string, unknown> }>> {
  return get(`/v1/admin/alerts/${alertId}`)
}

export function handleAlert(alertId: string, data: { action: string; note?: string }): Promise<ApiResponse<unknown>> {
  return put(`/v1/admin/alerts/${alertId}/handle`, data)
}
