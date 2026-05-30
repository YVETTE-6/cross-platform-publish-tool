import { api } from './client'
import type { Article, ArticleCreate, ArticleUpdate } from '../types'

export const articlesApi = {
  list: () => api.get<Article[]>('/articles'),
  get: (id: number) => api.get<Article>(`/articles/${id}`),
  create: (data: ArticleCreate) => api.post<Article>('/articles', data),
  update: (id: number, data: ArticleUpdate) => api.put<Article>(`/articles/${id}`, data),
  delete: (id: number) => api.delete<{ ok: boolean }>(`/articles/${id}`),
}
