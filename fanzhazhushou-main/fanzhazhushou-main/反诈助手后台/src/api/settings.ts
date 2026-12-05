/* System Management API */
import { get, post, put } from './request'
import type { ApiResponse, PaginatedData } from '../types'

export function fetchAdmins(params?: Record<string, unknown>): Promise<ApiResponse<PaginatedData<unknown>>> {
  return get('/v1/admin/admins', params || {})
}

export function createAdmin(username: string, password: string, nickname: string, role: string): Promise<ApiResponse<unknown>> {
  return post('/v1/admin/admins', null, { params: { username, password, nickname, role } })
}

export function updateAdmin(id: string, params: Record<string, unknown>): Promise<ApiResponse<unknown>> {
  return put(`/v1/admin/admins/${id}`, null, { params })
}

export function fetchOperationLogs(params?: Record<string, unknown>): Promise<ApiResponse<PaginatedData<unknown>>> {
  return get('/v1/admin/operation-logs', params || {})
}

export function fetchSettings(): Promise<ApiResponse<unknown[]>> {
  return get('/v1/admin/settings')
}

export function updateSetting(key: string, value: string): Promise<ApiResponse<unknown>> {
  return put(`/v1/admin/settings/${key}`, null, { params: { configValue: value } })
}

export function fetchNotifications(params?: Record<string, unknown>): Promise<ApiResponse<PaginatedData<unknown>>> {
  return get('/v1/admin/notifications', params || {})
}

export function updateNotification(id: string, status: string): Promise<ApiResponse<unknown>> {
  return put(`/v1/admin/notifications/${id}`, null, { params: { status } })
}

export function fetchPermissions(): Promise<ApiResponse<{
  roles: { key: string; name: string; description: string; color: string; userCount: number; permissions: string[] }[]
  permModules: { key: string; label: string; children?: { key: string; label: string; description: string }[] }[]
  totalPerms: number
}>> {
  return get('/v1/admin/permissions')
}

export function updatePermissions(role: string, permKeys: string[]): Promise<ApiResponse<{ role: string; permissions: string[] }>> {
  return put(`/v1/admin/permissions/${role}`, null, { params: { permKeys } })
}
