import { useState, useEffect, useCallback, useRef } from 'react'
import MDEditor from '@uiw/react-md-editor'
import { X, Plus, Image as ImageIcon, Tag } from 'lucide-react'
import { useArticleStore } from '../stores/articleStore'
import { useAiStore } from '../stores/aiStore'
import { PLATFORMS } from '../types'
import { imagesApi } from '../api/images'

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

export function EditorPanel() {
  const { articles, currentId, createArticle, updateArticle, saving } = useArticleStore()
  const article = articles.find((a) => a.id === currentId)
  const { activeTab, polishedVersions, setActiveTab, setPolishedContent, clearPolished } = useAiStore()

  const [title, setTitle] = useState('')
  const [content, setContent] = useState('')
  const [summary, setSummary] = useState('')
  const [tags, setTags] = useState<string[]>([])
  const [images, setImages] = useState<string[]>([])
  const [tagInput, setTagInput] = useState('')
  const [saveStatus, setSaveStatus] = useState<'idle' | 'saving' | 'saved'>('idle')
  const debounceRef = useRef<ReturnType<typeof setTimeout>>(undefined)

  useEffect(() => {
    if (article) {
      setTitle(article.title)
      setContent(localPathsToApiUrls(article.content_markdown))
      setSummary(article.summary || '')
      setTags(article.tags)
      setImages(article.images)
    } else {
      setTitle('')
      setContent('')
      setSummary('')
      setTags([])
      setImages([])
    }
    clearPolished()
    setActiveTab('original')
  }, [currentId])

  useEffect(() => {
    if (activeTab === 'original') {
      if (article) {
        setTitle(article.title)
        setContent(localPathsToApiUrls(article.content_markdown))
      }
    } else {
      const polished = polishedVersions[activeTab]
      if (polished) setContent(polished)
    }
  }, [activeTab])

  const autoSave = useCallback(() => {
    if (activeTab !== 'original') return
    if (debounceRef.current) clearTimeout(debounceRef.current)
    debounceRef.current = setTimeout(async () => {
      if (!title.trim() && !content.trim()) return
      setSaveStatus('saving')
      const contentToSave = apiUrlToLocalPath(content)
      try {
        if (currentId) {
          await updateArticle(currentId, { title, content_markdown: contentToSave, summary, tags, images })
        } else {
          await createArticle({ title, content_markdown: contentToSave, summary, tags, images })
        }
        setSaveStatus('saved')
        setTimeout(() => setSaveStatus('idle'), 2000)
      } catch {
        setSaveStatus('idle')
      }
    }, 2000)
  }, [title, content, summary, tags, images, currentId, activeTab, createArticle, updateArticle])

  useEffect(() => { autoSave() }, [title, content, summary, tags, images])

  const addTag = () => {
    const t = tagInput.trim()
    if (t && !tags.includes(t) && tags.length < 10) {
      setTags([...tags, t])
      setTagInput('')
    }
  }

  const removeTag = (t: string) => setTags(tags.filter((tag) => tag !== t))

  const handleImageUpload = async (files: FileList | null) => {
    if (!files) return
    for (const file of Array.from(files)) {
      try {
        const resp = await imagesApi.upload(file)
        const localPath = resp.path
        const apiUrl = `/api/images/file?path=${encodeURIComponent(localPath)}`
        setImages((prev) => [...prev, localPath])
        setContent((prev) => prev + `\n![${file.name}](${apiUrl})\n`)
      } catch (e) {
        console.error('图片上传失败', e)
      }
    }
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    handleImageUpload(e.dataTransfer.files)
  }

  const handlePaste = (e: React.ClipboardEvent) => {
    const items = Array.from(e.clipboardData.items)
    const imageFiles = items.filter((i) => i.type.startsWith('image/')).map((i) => i.getAsFile()).filter(Boolean) as File[]
    if (imageFiles.length) {
      e.preventDefault()
      const dt = new DataTransfer()
      imageFiles.forEach((f) => dt.items.add(f))
      handleImageUpload(dt.files)
    }
  }

  return (
    <div className="flex flex-col h-full bg-white" onDrop={handleDrop} onDragOver={(e) => e.preventDefault()}>
      <div className="border-b border-gray-100">
        <div className="flex items-center justify-between px-4 py-2">
          <input
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="输入标题..."
            className="flex-1 text-lg font-semibold outline-none placeholder:text-gray-300 bg-transparent"
            maxLength={100}
          />
          <span className="text-xs text-gray-400 ml-3 whitespace-nowrap">
            {saveStatus === 'saving' ? '保存中...' : saveStatus === 'saved' ? '已保存' : saving ? '保存中...' : ''}
          </span>
        </div>
        {Object.keys(polishedVersions).length > 0 && (
          <div className="flex items-center gap-1 px-4 pb-2">
            <button
              onClick={() => setActiveTab('original')}
              className={`px-2.5 py-1 text-xs rounded-md transition-colors ${activeTab === 'original' ? 'bg-gray-900 text-white' : 'bg-gray-100 text-gray-600 hover:bg-gray-200'}`}
            >
              原文
            </button>
            {PLATFORMS.filter((p) => polishedVersions[p.id]).map((p) => (
              <button
                key={p.id}
                onClick={() => setActiveTab(p.id)}
                className={`px-2.5 py-1 text-xs rounded-md transition-colors ${activeTab === p.id ? 'bg-gray-900 text-white' : 'bg-gray-100 text-gray-600 hover:bg-gray-200'}`}
              >
                {p.name}
              </button>
            ))}
          </div>
        )}
      </div>

      <div className="flex-1 min-h-0 overflow-auto" onPaste={handlePaste}>
        <MDEditor
          value={content}
          onChange={(v) => {
            const val = v || ''
            setContent(val)
            if (activeTab !== 'original') setPolishedContent(activeTab, val)
          }}
          preview="live"
          height="100%"
          visibleDragbar={false}
          hideToolbar={false}
          data-color-mode="light"
        />
      </div>

      <div className="border-t border-gray-100 px-4 py-3 space-y-3">
        <div>
          <label className="text-xs text-gray-500 flex items-center gap-1 mb-1.5"><Tag size={12} /> 标签</label>
          <div className="flex flex-wrap gap-1.5">
            {tags.map((t) => (
              <span key={t} className="inline-flex items-center gap-1 px-2 py-0.5 bg-gray-100 text-gray-700 text-xs rounded-full">
                {t}
                <button onClick={() => removeTag(t)} className="hover:text-red-500"><X size={10} /></button>
              </span>
            ))}
            {tags.length < 10 && (
              <div className="flex items-center gap-1">
                <input
                  value={tagInput}
                  onChange={(e) => setTagInput(e.target.value)}
                  onKeyDown={(e) => e.key === 'Enter' && (e.preventDefault(), addTag())}
                  placeholder="添加标签"
                  className="w-20 text-xs outline-none bg-transparent placeholder:text-gray-300"
                />
                <button onClick={addTag} className="text-gray-400 hover:text-gray-600"><Plus size={14} /></button>
              </div>
            )}
          </div>
        </div>

        <div>
          <label className="text-xs text-gray-500 mb-1.5 block">摘要</label>
          <textarea
            value={summary}
            onChange={(e) => setSummary(e.target.value)}
            placeholder="文章摘要（可选）"
            className="w-full h-14 text-xs p-2 border border-gray-200 rounded-lg resize-none outline-none focus:ring-2 focus:ring-gray-900/10"
            maxLength={200}
          />
        </div>

        <div>
          <label className="text-xs text-gray-500 flex items-center gap-1 mb-1.5"><ImageIcon size={12} /> 图片</label>
          <div className="flex flex-wrap gap-2">
            {images.map((img, i) => (
              <div key={i} className="w-16 h-16 rounded-lg border border-gray-200 overflow-hidden relative group">
                <img src={`/api/images/file?path=${encodeURIComponent(img)}`} alt="" className="w-full h-full object-cover" />
                <button
                  onClick={() => setImages(images.filter((_, j) => j !== i))}
                  className="absolute top-0.5 right-0.5 bg-black/50 text-white rounded-full p-0.5 opacity-0 group-hover:opacity-100 transition-opacity"
                >
                  <X size={10} />
                </button>
              </div>
            ))}
            <label className="w-16 h-16 rounded-lg border-2 border-dashed border-gray-200 flex items-center justify-center cursor-pointer hover:border-gray-400 transition-colors">
              <Plus size={20} className="text-gray-400" />
              <input type="file" accept="image/*" multiple className="hidden" onChange={(e) => handleImageUpload(e.target.files)} />
            </label>
          </div>
        </div>
      </div>
    </div>
  )
}