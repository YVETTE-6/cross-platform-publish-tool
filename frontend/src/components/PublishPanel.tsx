import { useEffect, useState } from 'react'
import { Send, Loader2, CheckCircle2, XCircle, ExternalLink, Eye, Sparkles, Key } from 'lucide-react'
import { usePublishStore } from '../stores/publishStore'
import { useArticleStore } from '../stores/articleStore'
import { useAuthStore } from '../stores/authStore'
import { useAiStore } from '../stores/aiStore'
import { PLATFORMS } from '../types'

function localPathsToApiUrls(md: string): string {
  return md.replace(/(!\[[^\]]*]\()([a-zA-Z]:[^)]+)(\))/g, (_, prefix, path, suffix) => {
    return `${prefix}/api/images/file?path=${encodeURIComponent(path)}${suffix}`
  })
}

function apiUrlToLocalPath(md: string): string {
  return md.replace(/(!\[[^\]]*]\()\/api\/images\/file\?path=([^)]+)(\))/g, (_, prefix, encoded, suffix) => {
    return `${prefix}${decodeURIComponent(encoded)}${suffix}`
  })
}

export function PublishPanel() {
  const { selectedPlatforms, isDraft, publishing, results, togglePlatform, setDraft, publish, fetchTasks, clearResults } = usePublishStore()
  const statusMap = useAuthStore((s) => s.statusMap)
  const currentId = useArticleStore((s) => s.currentId)
  const articles = useArticleStore((s) => s.articles)
  const { apiKeyConfigured, polishing, polishedVersions, checkConfig, saveApiKey, polish, clearPolished } = useAiStore()
  const [showKeyInput, setShowKeyInput] = useState(false)
  const [keyInput, setKeyInput] = useState('')
  const [previewUrl, setPreviewUrl] = useState<string | null>(null)
  const [previewLoading, setPreviewLoading] = useState(false)

  useEffect(() => { fetchTasks() }, [fetchTasks])
  useEffect(() => { checkConfig() }, [checkConfig])

  const handlePublish = async () => {
    if (!currentId) return
    const article = articles.find((a) => a.id === currentId)
    if (!article) return

    const hasPolished = Object.keys(polishedVersions).length > 0
    if (hasPolished) {
      for (let i = 0; i < selectedPlatforms.length; i++) {
        const platform = selectedPlatforms[i]
        const content = polishedVersions[platform] || article.content_markdown
        const localPathContent = apiUrlToLocalPath(content)
        await publish(currentId, localPathContent, [platform], i > 0)
      }
    } else {
      await publish(currentId)
    }
  }

  const handlePolish = async () => {
    const article = articles.find((a) => a.id === currentId)
    if (!article) return
    const contentWithApiUrls = localPathsToApiUrls(article.content_markdown)
    await polish(contentWithApiUrls, selectedPlatforms)
  }

  const handlePreview = async (platform: string) => {
    const article = articles.find((a) => a.id === currentId)
    if (!article) return
    setPreviewLoading(true)
    try {
      const resp = await fetch('/api/mock-preview', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ platform, article }),
      })
      const data = await resp.json()
      if (data.ok) setPreviewUrl(data.url)
    } finally {
      setPreviewLoading(false)
    }
  }

  return (
    <div className="flex flex-col h-full bg-white border-l border-gray-200">
      <div className="px-4 py-3 border-b border-gray-100">
        <h2 className="text-sm font-semibold text-gray-800">发布</h2>
      </div>

      <div className="flex-1 overflow-auto p-4 space-y-5">
        <div>
          <label className="text-xs text-gray-500 mb-2 block">目标平台</label>
          <div className="space-y-1.5">
            {PLATFORMS.map((p) => {
              const selected = selectedPlatforms.includes(p.id)
              const authed = statusMap[p.id]?.ok
              return (
                <button
                  key={p.id}
                  onClick={() => togglePlatform(p.id)}
                  className={`w-full flex items-center gap-3 px-3 py-2 rounded-lg text-xs transition-all border ${selected ? 'border-gray-900 bg-gray-50' : 'border-gray-100 hover:border-gray-200'} ${!authed ? 'opacity-50' : ''}`}
                >
                  <span className={`w-4 h-4 rounded border-2 flex items-center justify-center transition-colors ${selected ? 'border-gray-900 bg-gray-900' : 'border-gray-300'}`}>
                    {selected && <CheckCircle2 size={12} className="text-white" />}
                  </span>
                  <span className="flex-1 text-left">{p.name}</span>
                  <span className={`status-dot ${authed ? 'status-dot-success' : 'status-dot-muted'}`} />
                </button>
              )
            })}
          </div>
        </div>

        <div>
          <label className="text-xs text-gray-500 mb-2 block">发布模式</label>
          <div className="flex gap-2">
            <button
              onClick={() => setDraft(true)}
              className={`flex-1 py-2 text-xs rounded-lg border transition-colors ${isDraft ? 'border-gray-900 bg-gray-900 text-white' : 'border-gray-200 text-gray-600 hover:border-gray-300'}`}
            >
              草稿
            </button>
            <button
              onClick={() => setDraft(false)}
              className={`flex-1 py-2 text-xs rounded-lg border transition-colors ${!isDraft ? 'border-gray-900 bg-gray-900 text-white' : 'border-gray-200 text-gray-600 hover:border-gray-300'}`}
            >
              正式发布
            </button>
          </div>
        </div>

        <div>
          <label className="text-xs text-gray-500 mb-2 block">AI 润色</label>
          <div className="space-y-2">
            {!apiKeyConfigured ? (
              <div>
                <button
                  onClick={() => setShowKeyInput(!showKeyInput)}
                  className="w-full py-2 bg-gray-100 text-gray-700 text-xs rounded-lg hover:bg-gray-200 flex items-center justify-center gap-2"
                >
                  <Key size={14} />
                  配置 DeepSeek API Key
                </button>
                {showKeyInput && (
                  <div className="mt-2 flex gap-1">
                    <input
                      type="password"
                      value={keyInput}
                      onChange={(e) => setKeyInput(e.target.value)}
                      placeholder="sk-..."
                      className="flex-1 px-2 py-1.5 text-xs border border-gray-200 rounded-lg outline-none focus:ring-2 focus:ring-gray-900/10"
                    />
                    <button
                      onClick={async () => { await saveApiKey(keyInput); setKeyInput(''); setShowKeyInput(false) }}
                      className="px-3 py-1.5 bg-gray-900 text-white text-xs rounded-lg"
                    >
                      保存
                    </button>
                  </div>
                )}
              </div>
            ) : (
              <div className="flex gap-2">
                <button
                  onClick={handlePolish}
                  disabled={polishing || !currentId || !selectedPlatforms.length}
                  className="flex-1 py-2 bg-gray-900 text-white text-xs rounded-lg hover:bg-gray-800 disabled:opacity-40 flex items-center justify-center gap-2"
                >
                  {polishing ? <Loader2 size={14} className="animate-spin" /> : <Sparkles size={14} />}
                  {polishing ? '润色中...' : 'AI 润色'}
                </button>
                {Object.keys(polishedVersions).length > 0 && (
                  <button
                    onClick={clearPolished}
                    className="px-3 py-2 text-xs text-gray-500 hover:text-gray-700 border border-gray-200 rounded-lg"
                  >
                    清除
                  </button>
                )}
              </div>
            )}
          </div>
        </div>

        <button
          onClick={handlePublish}
          disabled={publishing || !currentId || !selectedPlatforms.length}
          className="w-full py-2.5 bg-gray-900 text-white text-xs rounded-lg hover:bg-gray-800 disabled:opacity-40 flex items-center justify-center gap-2 transition-colors"
        >
          {publishing ? <Loader2 size={14} className="animate-spin" /> : <Send size={14} />}
          {publishing ? '发布中...' : isDraft ? '保存草稿' : '一键发布'}
        </button>

        {selectedPlatforms.includes('xiaohongshu') && currentId && (
          <button
            onClick={() => handlePreview('xiaohongshu')}
            disabled={previewLoading}
            className="w-full py-2 bg-gray-100 text-gray-700 text-xs rounded-lg hover:bg-gray-200 disabled:opacity-40 flex items-center justify-center gap-2 transition-colors"
          >
            {previewLoading ? <Loader2 size={14} className="animate-spin" /> : <Eye size={14} />}
            小红书预览
          </button>
        )}

        {results.length > 0 && (
          <div className="space-y-2">
            <div className="flex items-center justify-between">
              <label className="text-xs text-gray-500">发布结果</label>
              <button onClick={clearResults} className="text-xs text-gray-400 hover:text-gray-600">清除</button>
            </div>
            {results.map((r) => (
              <div key={r.platform} className={`flex items-center gap-2 px-3 py-2 rounded-lg text-xs ${r.success ? 'bg-green-50 text-green-700' : 'bg-red-50 text-red-600'}`}>
                {r.success ? <CheckCircle2 size={14} /> : <XCircle size={14} />}
                <span className="flex-1">{PLATFORMS.find((p) => p.id === r.platform)?.name || r.platform}</span>
                {r.post_url && (
                  <a href={r.post_url} target="_blank" rel="noopener" className="flex items-center gap-1 hover:underline">
                    查看 <ExternalLink size={10} />
                  </a>
                )}
                {r.error && <span className="truncate max-w-[120px]" title={r.error}>{r.error}</span>}
              </div>
            ))}
          </div>
        )}
      </div>

      {previewUrl && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40" onClick={() => setPreviewUrl(null)}>
          <div className="bg-white rounded-xl shadow-xl overflow-hidden" style={{ width: 500, height: '90vh' }} onClick={(e) => e.stopPropagation()}>
            <div className="flex items-center justify-between px-4 py-3 border-b border-gray-100">
              <span className="text-sm font-semibold text-gray-800">小红书预览</span>
              <button onClick={() => setPreviewUrl(null)} className="text-gray-400 hover:text-gray-600 text-lg">&times;</button>
            </div>
            <iframe src={previewUrl} className="w-full" style={{ height: 'calc(100% - 45px)' }} title="小红书预览" />
          </div>
        </div>
      )}
    </div>
  )
}