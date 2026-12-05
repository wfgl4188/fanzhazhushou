/* Risk Center API */
import { get, post, put, del } from './request'
import type { ApiResponse, PaginatedData, DetectionRecord } from '../types'

export interface DetectionStats { today: number; highRisk: number; pending: number; reviewed: number }

export interface DetectionFilters {
  type?: string; fraudType?: string; riskLevel?: string; status?: string; keyword?: string
  page?: number; pageSize?: number
}

export function fetchDetections(filters: DetectionFilters): Promise<ApiResponse<PaginatedData<DetectionRecord>>> {
  const params: Record<string, unknown> = {}
  if (filters.type && filters.type !== 'all') params.type = filters.type
  if (filters.fraudType && filters.fraudType !== 'all') params.fraudType = filters.fraudType
  if (filters.riskLevel && filters.riskLevel !== 'all') params.riskLevel = filters.riskLevel
  if (filters.status && filters.status !== 'all') params.status = filters.status
  if (filters.keyword) params.keyword = filters.keyword
  params.page = filters.page || 1
  params.pageSize = filters.pageSize || 10
  return get('/v1/admin/detections', params)
}

export function fetchDetectionStats(): Promise<ApiResponse<DetectionStats>> {
  return get('/v1/admin/detections/stats')
}

export function fetchDetectionDetail(id: string): Promise<ApiResponse<{ record: DetectionRecord }>> {
  return get(`/v1/admin/detections/${id}`)
}

export function fetchRiskRules(params?: Record<string, unknown>): Promise<ApiResponse<PaginatedData<unknown>>> {
  return get('/v1/admin/risk-rules', params || {})
}

export function updateRiskRuleStatus(ruleId: string, status: string): Promise<ApiResponse<unknown>> {
  return put(`/v1/admin/risk-rules/${ruleId}`, null, { params: { status } })
}

export function createRiskRule(params: Record<string, unknown>): Promise<ApiResponse<Record<string, unknown>>> {
  return post('/v1/admin/risk-rules', null, { params })
}

export function updateRiskRule(ruleId: string, params: Record<string, unknown>): Promise<ApiResponse<Record<string, unknown>>> {
  return put(`/v1/admin/risk-rules/${ruleId}/full`, null, { params })
}

export function deleteRiskRule(ruleId: string): Promise<ApiResponse<null>> {
  return del(`/v1/admin/risk-rules/${ruleId}`)
}

export function fetchReports(params?: Record<string, unknown>): Promise<ApiResponse<PaginatedData<unknown>>> {
  return get('/v1/admin/reports', params || {})
}

export function handleReport(reportId: string, status: string, handleNote?: string): Promise<ApiResponse<unknown>> {
  return put(`/v1/admin/reports/${reportId}`, null, { params: { status, handleNote } })
}

export function reviewDetection(detectionId: string, status: string, reviewNote?: string): Promise<ApiResponse<{ id: string; status: string; reviewedAt: string }>> {
  const params: Record<string, unknown> = { status }
  if (reviewNote) params.reviewNote = reviewNote
  return put(`/v1/admin/detections/${detectionId}/review`, null, { params })
}
