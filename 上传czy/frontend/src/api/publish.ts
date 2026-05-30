import { api } from './client'
import type { PublishRequest, PublishResponse, PublishTask, TaskDetail } from '../types'

export const publishApi = {
  publish: (data: PublishRequest) => api.post<PublishResponse>('/publish', data),
  listTasks: () => api.get<PublishTask[]>('/publish/tasks'),
  getTask: (id: number) => api.get<TaskDetail>(`/publish/tasks/${id}`),
}
