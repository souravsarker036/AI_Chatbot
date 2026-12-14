import { useState } from 'react'
import ChatInput from './ChatInput'
import MessageList from './MessageList'
import { sendChat } from '../api'

const MAX_HISTORY = 6

export default function ChatPage() {
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)

  const handleSend = async (text) => {
    if (loading) return

    // shudhu ager proshno ar uttor jay, error message na
    const history = messages
      .filter((m) => m.role === 'user' || m.role === 'assistant')
      .map(({ role, content }) => ({ role, content }))
      .slice(-MAX_HISTORY)

    setMessages((prev) => [...prev, { role: 'user', content: text }])
    setLoading(true)

    try {
      const data = await sendChat(text, history)
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: data.answer, sources: data.sources },
      ])
    } catch (err) {
      setMessages((prev) => [...prev, { role: 'error', content: err.message }])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="flex min-h-0 flex-1 flex-col">
      <MessageList messages={messages} loading={loading} />
      <ChatInput onSend={handleSend} />
    </div>
  )
}