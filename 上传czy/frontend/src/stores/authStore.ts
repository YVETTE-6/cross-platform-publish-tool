import { create } from 'zustand'
import type { AuthStatus } from '../types'
import { authApi } from '../api/auth'
import { PLATFORMS } from '../types'

interface AuthStore {
  statusMap: Record<string, AuthStatus>
  loading: boolean
  modalOpen: boolean
  modalPlatform: string | null
  openAuthModal: (platform: string) => void
  closeAuthModal: () => void
  checkAll: () => Promise<void>
  checkOne: (platform: string) => Promise<void>
  importCookies: (platform: string, cookies: object[]) => Promise<void>
}

export const useAuthStore = create<AuthStore>((set, _get) => ({
  statusMap: {},
  loading: false,
  modalOpen: false,
  modalPlatform: null,

  openAuthModal: (platform) => set({ modalOpen: true, modalPlatform: platform }),
  closeAuthModal: () => set({ modalOpen: false, modalPlatform: null }),

  checkAll: async () => {
    set({ loading: true })
    try {
      const entries = await Promise.all(
        PLATFORMS.map(async (p) => {
          try {
            const s = await authApi.status(p.id)
            return [p.id, s] as const
          } catch {
            return [p.id, { ok: false, message: '检查失败' }] as const
          }
        })
      )
      set({ statusMap: Object.fromEntries(entries) })
    } finally {
      set({ loading: false })
    }
  },

  checkOne: async (platform) => {
    try {
      const s = await authApi.status(platform)
      set((prev) => ({ statusMap: { ...prev.statusMap, [platform]: s } }))
    } catch {
      set((prev) => ({
        statusMap: { ...prev.statusMap, [platform]: { ok: false, message: '检查失败' } },
      }))
    }
  },

  importCookies: async (platform, cookies) => {
    const s = await authApi.importCookies(platform, cookies)
    set((prev) => ({ statusMap: { ...prev.statusMap, [platform]: s } }))
  },
}))