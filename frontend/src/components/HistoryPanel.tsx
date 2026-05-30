import { useEffect } from 'react'
import { CheckCircle2, XCircle, Clock, Loader2, ExternalLink, RotateCcw } from 'lucide-react'
import { usePublishStore } from '../stores/publishStore'
import { PLATFORMS } from '../types'

export function HistoryPanel() {
  const { tasks, fetchTasks } = usePublishStore()

  useEffect(() => { fetchTasks() }, [fetchTasks])

  const statusIcon = (s: string) => {
    switch (s) {
      case 'success': return <CheckCircle2 size={14} className="text-green-500" />
      case 'failed': return <XCircle size={14} className="text-red-500" />
      case 'running': return <Loader2 size={14} className="text-yellow-500 animate-spin" />
      default: return <Clock size={14} className="text-gray-400" />
    }
  }

  const platformName = (id: string) => PLATFORMS.find((p) => p.id === id)?.name || id

  return (
    <div className="h-full flex flex-col bg-white">
      <div className="px-4 py-3 border-b border-gray-100 flex items-center justify-between">
        <h2 className="text-sm font-semibold text-gray-800">发布历史</h2>
        <button onClick={fetchTasks} className="p-1 hover:bg-gray-100 rounded"><RotateCcw size={14} className="text-gray-400" /></button>
      </div>
      <div className="flex-1 overflow-auto">
        {tasks.length === 0 && <p className="text-xs text-gray-400 p-6 text-center">暂无发布记录</p>}
        {tasks.map((t) => (
          <div key={t.id} className="px-4 py-3 border-b border-gray-50 hover:bg-gray-50 transition-colors">
            <div className="flex items-center gap-2">
              {statusIcon(t.status)}
              <span className="text-xs font-medium text-gray-700">{platformName(t.platform)}</span>
              <span className="text-[10px] text-gray-400 ml-auto">
                {new Date(t.created_at).toLocaleString('zh-CN', { month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' })}
              </span>
            </div>
            <div className="flex items-center gap-2 mt-1">
              {t.is_draft && <span className="text-[10px] px-1.5 py-0.5 bg-gray-100 text-gray-500 rounded">草稿</span>}
              {t.platform_post_url && (
                <a href={t.platform_post_url} target="_blank" rel="noopener" className="text-[10px] text-blue-500 hover:underline flex items-center gap-0.5">
                  查看 <ExternalLink size={8} />
                </a>
              )}
              {t.error_message && <span className="text-[10px] text-red-400 truncate max-w-[200px]" title={t.error_message}>{t.error_message}</span>}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
