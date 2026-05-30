import { useEffect } from 'react'
import { Settings, FileText, History, Wifi, WifiOff } from 'lucide-react'
import { useAuthStore } from '../stores/authStore'
import { PLATFORMS } from '../types'

export function TopBar({ onTabChange, activeTab }: { onTabChange: (tab: string) => void; activeTab: string }) {
  const { statusMap, checkAll, openAuthModal } = useAuthStore()

  useEffect(() => { checkAll() }, [checkAll])

  return (
    <header className="h-12 bg-white border-b border-gray-200 flex items-center px-4 gap-4 shrink-0">
      <h1 className="text-base font-semibold text-gray-800 whitespace-nowrap">多平台发布</h1>

      <div className="flex items-center gap-2 ml-4">
        {PLATFORMS.map((p) => {
          const s = statusMap[p.id]
          const ok = s?.ok
          return (
            <button
              key={p.id}
              onClick={() => openAuthModal(p.id)}
              className="flex items-center gap-1.5 px-2 py-1 rounded-md hover:bg-gray-100 text-xs transition-colors"
              title={s?.message || '未检查'}
            >
              <span className={`status-dot ${ok ? 'status-dot-success' : 'status-dot-muted'}`} />
              <span className="text-gray-600">{p.name}</span>
              {ok ? <Wifi size={12} className="text-green-500" /> : <WifiOff size={12} className="text-gray-400" />}
            </button>
          )
        })}
      </div>

      <div className="flex-1" />

      <nav className="flex items-center gap-1">
        <button
          onClick={() => onTabChange('editor')}
          className={`flex items-center gap-1.5 px-3 py-1.5 rounded-md text-xs transition-colors ${activeTab === 'editor' ? 'bg-gray-900 text-white' : 'text-gray-600 hover:bg-gray-100'}`}
        >
          <FileText size={14} />
          编辑
        </button>
        <button
          onClick={() => onTabChange('history')}
          className={`flex items-center gap-1.5 px-3 py-1.5 rounded-md text-xs transition-colors ${activeTab === 'history' ? 'bg-gray-900 text-white' : 'text-gray-600 hover:bg-gray-100'}`}
        >
          <History size={14} />
          历史
        </button>
        <button
          onClick={() => onTabChange('settings')}
          className={`flex items-center gap-1.5 px-3 py-1.5 rounded-md text-xs transition-colors ${activeTab === 'settings' ? 'bg-gray-900 text-white' : 'text-gray-600 hover:bg-gray-100'}`}
        >
          <Settings size={14} />
          设置
        </button>
      </nav>
    </header>
  )
}