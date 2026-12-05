/* User Tags API */
import { get, post, put, del } from './request'
import type { ApiResponse, PaginatedData } from '../types'

export interface UserTagItem {
  id: string; name: string; color: string
  category: 'system' | 'manual' | 'auto'
  status: 'active' | 'disabled'
  description?: string; userCount: number
  createdAt: string; updatedAt: string
}

export function fetchTags(params?: Record<string, unknown>): Promise<ApiResponse<PaginatedData<UserTagItem>>> {
  return get('/v1/admin/users/tags', params || {})
}

export function createTag(params: Record<string, unknown>): Promise<ApiResponse<UserTagItem>> {
  return post('/v1/admin/users/tags', null, { params })
}

export function updateTag(id: string, params: Record<string, unknown>): Promise<ApiResponse<UserTagItem>> {
  return put(`/v1/admin/users/tags/${id}`, null, { params })
}

export function deleteTag(id: string): Promise<ApiResponse<null>> {
  return del(`/v1/admin/users/tags/${id}`)
}
