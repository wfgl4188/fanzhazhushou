/* Content Management API */
import { get, post, put, del } from './request'
import type { ApiResponse, PaginatedData, ContentItem } from '../types'

export interface ContentStats { total: number; published: number; draft: number; archived: number }

export function fetchContents(params: Record<string, unknown>): Promise<ApiResponse<PaginatedData<ContentItem>>> {
  return get('/v1/admin/contents', params)
}

export function fetchContentDetail(id: string): Promise<ApiResponse<{ content: ContentItem }>> {
  return get(`/v1/admin/contents/${id}`)
}

export function createContent(data: Record<string, unknown>): Promise<ApiResponse<{ content: ContentItem }>> {
  return post('/v1/admin/contents', data)
}

export function updateContent(id: string, data: Record<string, unknown>): Promise<ApiResponse<{ content: ContentItem }>> {
  return put(`/v1/admin/contents/${id}`, data)
}

export function deleteContent(id: string): Promise<ApiResponse<unknown>> {
  return del(`/v1/admin/contents/${id}`)
}

export function publishContent(id: string): Promise<ApiResponse<{ content: ContentItem }>> {
  return post(`/v1/admin/contents/${id}/publish`)
}

export function archiveContent(id: string): Promise<ApiResponse<{ content: ContentItem }>> {
  return post(`/v1/admin/contents/${id}/archive`)
}

// ── 题库管理 ──

export function fetchQuizzes(params: Record<string, unknown>): Promise<ApiResponse<PaginatedData<unknown>>> {
  return get('/v1/admin/quizzes', params)
}

export function createQuiz(data: Record<string, unknown>): Promise<ApiResponse<{ quiz: unknown }>> {
  return post('/v1/admin/quizzes', data)
}

export function updateQuiz(id: string, data: Record<string, unknown>): Promise<ApiResponse<{ quiz: unknown }>> {
  return put(`/v1/admin/quizzes/${id}`, data)
}

export function deleteQuiz(id: string): Promise<ApiResponse<unknown>> {
  return del(`/v1/admin/quizzes/${id}`)
}
