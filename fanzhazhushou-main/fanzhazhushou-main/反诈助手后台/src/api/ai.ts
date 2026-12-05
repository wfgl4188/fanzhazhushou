/* AI Capability Center API */
import { get, post, put, del } from './request'
import type { ApiResponse, PaginatedData } from '../types'

export function fetchModels(params?: Record<string, unknown>): Promise<ApiResponse<PaginatedData<unknown>>> {
  return get('/v1/admin/ai/models', params || {})
}

export function fetchModelStatus(): Promise<ApiResponse<Record<string, unknown>>> {
  return get('/v1/admin/ai/models/status')
}

export function fetchModelDetail(id: string): Promise<ApiResponse<Record<string, unknown>>> {
  return get(`/v1/admin/ai/models/${id}`)
}

export function fetchAiTasks(params?: Record<string, unknown>): Promise<ApiResponse<PaginatedData<unknown>>> {
  return get('/v1/admin/ai/tasks', params || {})
}

export function fetchCallLogs(params?: Record<string, unknown>): Promise<ApiResponse<PaginatedData<unknown>>> {
  return get('/v1/admin/ai/call-logs', params || {})
}

export function fetchAiEvaluation(): Promise<ApiResponse<Record<string, unknown>>> {
  return get('/v1/admin/ai/evaluation')
}

export function fetchKnowledgeBases(): Promise<ApiResponse<unknown[]>> {
  return get('/v1/admin/ai/knowledge-bases')
}

export function fetchKnowledgeDocs(kbId: string): Promise<ApiResponse<unknown[]>> {
  return get(`/v1/admin/ai/knowledge-bases/${kbId}/docs`)
}

export function fetchPrompts(params?: Record<string, unknown>): Promise<ApiResponse<PaginatedData<unknown>>> {
  return get('/v1/admin/ai/prompts', params || {})
}

export function createPrompt(params: Record<string, unknown>): Promise<ApiResponse<Record<string, unknown>>> {
  return post('/v1/admin/ai/prompts', null, { params })
}

export function updatePrompt(id: string, params: Record<string, unknown>): Promise<ApiResponse<Record<string, unknown>>> {
  return put(`/v1/admin/ai/prompts/${id}`, null, { params })
}

export function deletePrompt(id: string): Promise<ApiResponse<null>> {
  return del(`/v1/admin/ai/prompts/${id}`)
}
