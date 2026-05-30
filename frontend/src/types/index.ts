export interface Article {
  id: number
  title: string
  content_markdown: string
  content_html: string | null
  cover_image: string | null
  summary: string | null
  tags: string[]
  images: string[]
  created_at: string
  updated_at: string
}

export interface ArticleCreate {
  title: string
  content_markdown: string
  cover_image?: string | null
  summary?: string | null
  tags?: string[]
  images?: string[]
}

export interface ArticleUpdate {
  title?: string
  content_markdown?: string
  cover_image?: string | null
  summary?: string | null
  tags?: string[]
  images?: string[]
}

export interface PublishRequest {
  article_id: number
  platforms: string[]
  draft: boolean
  scheduled_at?: string | null
  content_markdown?: string | null
}

export interface PublishResult {
  platform: string
  success: boolean
  post_url?: string
  error?: string
}

export interface PublishResponse {
  results: PublishResult[]
}

export interface PublishTask {
  id: number
  article_id: number
  platform: string
  status: 'pending' | 'running' | 'success' | 'failed'
  is_draft: boolean
  platform_post_id: string | null
  platform_post_url: string | null
  error_message: string | null
  scheduled_at: string | null
  created_at: string
  completed_at: string | null
}

export interface TaskLog {
  level: string
  message: string
  created_at: string
}

export interface TaskDetail extends PublishTask {
  logs: TaskLog[]
}

export interface AuthStatus {
  ok: boolean
  message: string
  account_name?: string
}

export interface Platform {
  id: string
  name: string
}

export const PLATFORMS: Platform[] = [
  { id: 'zhihu', name: '知乎' },
  { id: 'bilibili', name: 'B站' },
  { id: 'weixin', name: '微信公众号' },
  { id: 'xiaohongshu', name: '小红书' },
]
