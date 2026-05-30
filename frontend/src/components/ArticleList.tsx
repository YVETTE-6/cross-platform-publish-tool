import { useEffect } from 'react'
import { Plus, Trash2, FileText } from 'lucide-react'
import { useArticleStore } from '../stores/articleStore'

export function ArticleList() {
  const { articles, currentId, loading, fetchArticles, selectArticle, deleteArticle, createArticle } = useArticleStore()

  useEffect(() => { fetchArticles() }, [fetchArticles])

  const handleNew = async () => {
    await createArticle({ title: '新文章', content_markdown: '' })
  }

  const handleDelete = async (e: React.MouseEvent, id: number) => {
    e.stopPropagation()
    if (confirm('确认删除？')) await deleteArticle(id)
  }

  return (
    <div className="h-full flex flex-col bg-gray-50 border-r border-gray-200">
      <div className="flex items-center justify-between px-3 py-2.5 border-b border-gray-200">
        <span className="text-xs font-semibold text-gray-600">文章列表</span>
        <button onClick={handleNew} className="p-1 hover:bg-gray-200 rounded transition-colors">
          <Plus size={14} className="text-gray-500" />
        </button>
      </div>
      <div className="flex-1 overflow-auto">
        {loading && <p className="text-xs text-gray-400 p-3">加载中...</p>}
        {!loading && articles.length === 0 && (
          <div className="p-4 text-center">
            <FileText size={24} className="mx-auto text-gray-300 mb-2" />
            <p className="text-xs text-gray-400">暂无文章，点击 + 创建</p>
          </div>
        )}
        {articles.map((a) => (
          <div
            key={a.id}
            onClick={() => selectArticle(a.id)}
            className={`w-full text-left px-3 py-2.5 border-b border-gray-100 hover:bg-white transition-colors group cursor-pointer ${currentId === a.id ? 'bg-white border-l-2 border-l-gray-900' : ''}`}
          >
            <div className="flex items-center justify-between">
              <span className="text-xs font-medium text-gray-800 truncate flex-1">{a.title || '无标题'}</span>
              <span
                onClick={(e) => { e.stopPropagation(); handleDelete(e, a.id) }}
                className="opacity-0 group-hover:opacity-100 p-0.5 hover:text-red-500 transition-all cursor-pointer"
              >
                <Trash2 size={12} />
              </span>
            </div>
            <p className="text-[10px] text-gray-400 mt-0.5">
              {new Date(a.updated_at).toLocaleString('zh-CN', { month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' })}
              {a.tags.length > 0 && ` · ${a.tags.slice(0, 3).join(' ')}`}
            </p>
          </div>
        ))}
      </div>
    </div>
  )
}