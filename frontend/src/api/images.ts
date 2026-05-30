import { api } from './client'

export const imagesApi = {
  upload: (file: File) => api.upload<{ path: string; filename: string }>('/images/upload', file),
}
