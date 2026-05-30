import { api } from './client'
import type { AuthStatus } from '../types'

export const authApi = {
  status: (platform: string) => api.get<AuthStatus>(`/auth/${platform}/status`),
  importCookies: (platform: string, cookies: object[]) =>
    api.post<AuthStatus>(`/auth/${platform}/login`, { cookies }),
  startXhsLogin: () =>
    api.post<{ success: boolean; qrcode_data_url: string; session_id: number }>(
      '/auth/xiaohongshu/qrcode'
    ),
  pollXhsLogin: (sessionId: number) =>
    api.post<{ success: boolean; message: string }>(
      `/auth/xiaohongshu/poll/${sessionId}`
    ),
}
