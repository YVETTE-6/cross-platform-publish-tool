import { useState } from 'react'
import { X, Loader2, CheckCircle2, XCircle, Globe } from 'lucide-react'
import { useAuthStore } from '../stores/authStore'

export function AuthModal() {
  const { modalOpen, modalPlatform, closeAuthModal, checkOne } = useAuthStore()
  const statusMap = useAuthStore((s) => s.statusMap)

  if (!modalOpen || !modalPlatform) return null

  const status = statusMap[modalPlatform]

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40" onClick={closeAuthModal}>
      <div className="bg-white rounded-xl shadow-xl w-[400px]" onClick={(e) => e.stopPropagation()}>
        <div className="flex items-center justify-between px-5 py-4 border-b border-gray-100">
          <h2 className="text-sm font-semibold">平台登录</h2>
          <button onClick={closeAuthModal} className="p-1 hover:bg-gray-100 rounded"><X size={16} /></button>
        </div>
        <div className="p-5">
          <BrowserLogin platform={modalPlatform} onLoginSuccess={() => checkOne(modalPlatform)} />
          {status && (
            <div className={`mt-4 flex items-center gap-2 text-xs ${status.ok ? 'text-green-600' : 'text-red-500'}`}>
              {status.ok ? <CheckCircle2 size={14} /> : <XCircle size={14} />}
              {status.message}
              {status.account_name && <span className="text-gray-500">({status.account_name})</span>}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

function BrowserLogin({ platform, onLoginSuccess }: { platform: string; onLoginSuccess: () => void }) {
  const [loading, setLoading] = useState(false)
  const [message, setMessage] = useState('')
  const [polling, setPolling] = useState(false)

  const startLogin = async () => {
    setLoading(true)
    setMessage('')
    try {
      const resp = await fetch(`/api/auth/${platform}/browser-login`, { method: 'POST' })
      const data = await resp.json()
      if (resp.ok) {
        setMessage('浏览器已打开，请在浏览器中完成登录...')
        setPolling(true)
        pollStatus(data.session_id)
      } else {
        setMessage(data.detail || '启动失败')
      }
    } catch {
      setMessage('请求失败')
    } finally {
      setLoading(false)
    }
  }

  const pollStatus = async (sessionId: string) => {
    for (let i = 0; i < 90; i++) {
      await new Promise((r) => setTimeout(r, 2000))
      try {
        const resp = await fetch(`/api/auth/${platform}/browser-login/${sessionId}`)
        const data = await resp.json()
        if (data.status === 'success') {
          setMessage('登录成功！')
          setPolling(false)
          onLoginSuccess()
          return
        } else if (data.status === 'error' || data.status === 'timeout') {
          setMessage(data.message)
          setPolling(false)
          return
        } else {
          setMessage(data.message || '等待登录...')
        }
      } catch {
        break
      }
    }
    setPolling(false)
    setMessage('轮询超时')
  }

  return (
    <div className="text-center">
      <p className="text-xs text-gray-500 mb-4">点击按钮打开浏览器，在浏览器中完成登录，系统会自动保存 Cookie</p>
      <button
        onClick={startLogin}
        disabled={loading || polling}
        className="w-full py-2.5 bg-gray-900 text-white text-xs rounded-lg hover:bg-gray-800 disabled:opacity-40 flex items-center justify-center gap-2"
      >
        {loading ? <Loader2 size={14} className="animate-spin" /> : <Globe size={14} />}
        {polling ? '等待登录中...' : loading ? '启动中...' : '打开浏览器登录'}
      </button>
      {message && (
        <p className={`text-xs mt-3 ${message.includes('成功') ? 'text-green-600' : 'text-gray-500'}`}>
          {polling && <Loader2 size={12} className="inline animate-spin mr-1" />}
          {message}
        </p>
      )}
    </div>
  )
}
