import { create } from 'zustand'

interface AiStore {
  apiKeyConfigured: boolean
  polishing: boolean
  polishedVersions: Record<string, string>
  activeTab: string
  checkConfig: () => Promise<void>
  saveApiKey: (key: string) => Promise<void>
  polish: (content: string, platforms: string[]) => Promise<void>
  setActiveTab: (tab: string) => void
  setPolishedContent: (platform: string, content: string) => void
  clearPolished: () => void
  getContentForPlatform: (platform: string, original: string) => string
}

export const useAiStore = create<AiStore>((set, get) => ({
  apiKeyConfigured: false,
  polishing: false,
  polishedVersions: {},
  activeTab: 'original',

  checkConfig: async () => {
    try {
      const resp = await fetch('/api/ai/config')
      const data = await resp.json()
      set({ apiKeyConfigured: data.configured })
    } catch {
      set({ apiKeyConfigured: false })
    }
  },

  saveApiKey: async (key: string) => {
    const resp = await fetch('/api/ai/config', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ api_key: key }),
    })
    if (resp.ok) set({ apiKeyConfigured: true })
  },

  polish: async (content: string, platforms: string[]) => {
    set({ polishing: true })
    const results: Record<string, string> = {}
    try {
      await Promise.all(
        platforms.map(async (platform) => {
          try {
            const resp = await fetch('/api/ai/polish', {
              method: 'POST',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({ content, platform }),
            })
            const data = await resp.json()
            if (data.ok) results[platform] = data.content
          } catch {
            // skip failed platform
          }
        })
      )
      set((s) => ({ polishedVersions: { ...s.polishedVersions, ...results } }))
    } finally {
      set({ polishing: false })
    }
  },

  setActiveTab: (tab) => set({ activeTab: tab }),

  setPolishedContent: (platform, content) =>
    set((s) => ({ polishedVersions: { ...s.polishedVersions, [platform]: content } })),

  clearPolished: () => set({ polishedVersions: {}, activeTab: 'original' }),

  getContentForPlatform: (platform, original) => {
    const { polishedVersions } = get()
    return polishedVersions[platform] || original
  },
}))
