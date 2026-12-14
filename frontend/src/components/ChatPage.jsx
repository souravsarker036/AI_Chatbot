import { useEffect, useState } from 'react'
import ChatInput from './ChatInput'
import MessageList from './MessageList'
import { getConversation, sendChat } from '../api'

const MAX_HISTORY = 6
const STORAGE_KEY = 'chat_conversation_id'

function readSavedId() {
  try {
    return localStorage.getItem(STORAGE_KEY)
  } catch {
    return null
  }
}

function saveId(id) {
  try {
    if (id) localStorage.setItem(STORAGE_KEY, id)
    else localStorage.removeItem(STORAGE_KEY)
  } catch {
    // storage bondho thakle shudhu refresh e chat hariye jabe
  }
}

export default function ChatPage() {
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)
  const [restoring, setRestoring] = useState(() => readSavedId() !== null)
  const [conversationId, setConversationId] = useState(readSavedId)

  // page khulle save kora conversation er purono message anbe
  useEffect(() => {
    const savedId = readSavedId()
    if (!savedId) return
    let cancelled = false

    getConversation(savedId)
      .then((data) => {
        if (cancelled) return
        setMessages(
          data.messages.map(({ role, content, sources }) => ({
            role,
            content,
            sources,
          }))
        )
      })
      .catch((err) => {
        if (cancelled) return
        if (err.status === 404) {
          // conversation muche geche, notun kore shuru
          setConversationId(null)
          saveId(null)
        } else {
          setMessages([{ role: 'error', content: err.message }])
        }
      })
      .finally(() => {
        if (!cancelled) setRestoring(false)
      })

    return () => {
      cancelled = true
    }
  }, [])

  const handleSend = async (text) => {
    if (loading || restoring) return

    // shudhu ager proshno ar uttor jay, error message na
    const history = messages
      .filter((m) => m.role === 'user' || m.role === 'assistant')
      .map(({ role, content }) => ({ role, content }))
      .slice(-MAX_HISTORY)

    setMessages((prev) => [...prev, { role: 'user', content: text }])
    setLoading(true)

    try {
      const data = await sendChat(text, history, conversationId)
      if (data.conversation_id && data.conversation_id !== conversationId) {
        setConversationId(data.conversation_id)
        saveId(data.conversation_id)
      }
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: data.answer, sources: data.sources },
      ])
    } catch (err) {
      let content = err.message
      if (err.status === 404) {
        setConversationId(null)
        saveId(null)
        content = 'This conversation was removed. Please send your message again.'
      }
      setMessages((prev) => [...prev, { role: 'error', content }])
    } finally {
      setLoading(false)
    }
  }

  const handleNewChat = () => {
    setMessages([])
    setConversationId(null)
    saveId(null)
  }

  return (
    <div className="flex min-h-0 flex-1 flex-col">
      <div className="flex justify-end border-b px-4 py-2">
        <button
          onClick={handleNewChat}
          disabled={loading}
          className="text-sm text-blue-600 hover:underline disabled:opacity-50"
        >
          New chat
        </button>
      </div>
      <MessageList messages={messages} loading={loading} />
      <ChatInput onSend={handleSend} />
    </div>
  )
}