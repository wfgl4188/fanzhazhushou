import { post } from './request'
import type { AdminUser, ApiResponse } from '../types'

export interface AdminRegisterPayload {
  username: string
  nickname: string
  password: string
}

export interface AdminAuthResult {
  token: string
  user: AdminUser
}

export interface AdminForgotPasswordPayload {
  username: string
  nickname: string
  newPassword: string
}

export function registerAdmin(payload: AdminRegisterPayload): Promise<ApiResponse<AdminAuthResult>> {
  return post('/v1/admin/auth/register', payload)
}

export function resetAdminPassword(payload: AdminForgotPasswordPayload): Promise<ApiResponse<{ success: boolean }>> {
  return post('/v1/admin/auth/forgot-password', payload)
}
