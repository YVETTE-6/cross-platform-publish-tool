import { useState } from 'react'
import { TopBar } from './components/TopBar'
import { ArticleList } from './components/ArticleList'
import { EditorPanel } from './components/EditorPanel'
import { PublishPanel } from './components/PublishPanel'
import { HistoryPanel } from './components/HistoryPanel'
import { AuthModal } from './components/AuthModal'

export default function App() {
  const [activeTab, setActiveTab] = useState('editor')

  return (
    <div className="h-screen flex flex-col overflow-hidden">
      <TopBar activeTab={activeTab} onTabChange={setActiveTab} />
      <div className="flex-1 flex min-h-0">
        <aside className="w-56 shrink-0">
          <ArticleList />
        </aside>
        <main className="flex-1 min-w-0 flex">
          {activeTab === 'editor' && (
            <>
              <div className="flex-1 min-w-0">
                <EditorPanel />
              </div>
              <aside className="w-72 shrink-0">
                <PublishPanel />
              </aside>
            </>
          )}
          {activeTab === 'history' && (
            <div className="flex-1">
              <HistoryPanel />
            </div>
          )}
          {activeTab === 'settings' && (
            <div className="flex-1 p-6">
              <h2 className="text-sm font-semibold mb-4">设置</h2>
              <p className="text-xs text-gray-500">设置功能开发中...</p>
            </div>
          )}
        </main>
      </div>
      <AuthModal />
    </div>
  )
}
