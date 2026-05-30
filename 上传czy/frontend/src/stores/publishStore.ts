import { create } from 'zustand'
import type { PublishResult, PublishTask } from '../types'
import { publishApi } from '../api/publish'

interface PublishStore {
  selectedPlatforms: string[]
  isDraft: boolean
  publishing: boolean
  results: PublishResult[]
  tasks: PublishTask[]
  togglePlatform: (id: string) => void
  setDraft: (v: boolean) => void
  publish: (articleId: number, contentMarkdown?: string | null, platforms?: string[], append?: boolean) => Promise<void>
  fetchTasks: () => Promise<void>
  clearResults: () => void
}

export const usePublishStore = create<PublishStore>((set, get) => ({
  selectedPlatforms: ['zhihu', 'bilibili', 'weixin', 'xiaohongshu'],
  isDraft: true,
  publishing: false,
  results: [],
  tasks: [],

  togglePlatform: (id) =>
    set((s) => ({
      selectedPlatforms: s.selectedPlatforms.includes(id)
        ? s.selectedPlatforms.filter((p) => p !== id)
        : [...s.selectedPlatforms, id],
    })),

  setDraft: (v) => set({ isDraft: v }),

  publish: async (articleId, contentMarkdown, platforms, append = false) => {
    const { selectedPlatforms, isDraft } = get()
    const targetPlatforms = platforms || selectedPlatforms
    if (!targetPlatforms.length) return
    if (!append) set({ publishing: true, results: [] })
    try {
      const resp = await publishApi.publish({
        article_id: articleId,
        platforms: targetPlatforms,
        draft: isDraft,
        content_markdown: contentMarkdown,
      })
      set((s) => ({ results: append ? [...s.results, ...resp.results] : resp.results }))
      await get().fetchTasks()
    } finally {
      if (!append) set({ publishing: false })
    }
  },

  fetchTasks: async () => {
    const tasks = await publishApi.listTasks()
    set({ tasks })
  },

  clearResults: () => set({ results: [] }),
}))