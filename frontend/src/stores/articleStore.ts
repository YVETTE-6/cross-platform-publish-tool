import { create } from 'zustand'
import type { Article, ArticleCreate, ArticleUpdate } from '../types'
import { articlesApi } from '../api/articles'

interface ArticleStore {
  articles: Article[]
  currentId: number | null
  loading: boolean
  saving: boolean
  fetchArticles: () => Promise<void>
  selectArticle: (id: number | null) => void
  createArticle: (data: ArticleCreate) => Promise<Article>
  updateArticle: (id: number, data: ArticleUpdate) => Promise<void>
  deleteArticle: (id: number) => Promise<void>
}

export const useArticleStore = create<ArticleStore>((set, _get) => ({
  articles: [],
  currentId: null,
  loading: false,
  saving: false,

  fetchArticles: async () => {
    set({ loading: true })
    try {
      const articles = await articlesApi.list()
      set({ articles })
    } finally {
      set({ loading: false })
    }
  },

  selectArticle: (id) => set({ currentId: id }),

  createArticle: async (data) => {
    set({ saving: true })
    try {
      const article = await articlesApi.create(data)
      set((s) => ({ articles: [article, ...s.articles], currentId: article.id }))
      return article
    } finally {
      set({ saving: false })
    }
  },

  updateArticle: async (id, data) => {
    set({ saving: true })
    try {
      const updated = await articlesApi.update(id, data)
      set((s) => ({
        articles: s.articles.map((a) => (a.id === id ? updated : a)),
      }))
    } finally {
      set({ saving: false })
    }
  },

  deleteArticle: async (id) => {
    await articlesApi.delete(id)
    set((s) => {
      const articles = s.articles.filter((a) => a.id !== id)
      return {
        articles,
        currentId: s.currentId === id ? (articles[0]?.id ?? null) : s.currentId,
      }
    })
  },
}))