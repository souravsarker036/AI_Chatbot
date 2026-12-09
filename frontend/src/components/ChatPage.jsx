import { useState } from 'react'
import ChatInput from './ChatInput'
import MessageList from './MessageList'

export default function ChatPage() {
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)

  const handleSend = (text) => {
    setMessages((prev) => [...prev, { role: 'user', content: text }])
    setLoading(true)

    // Fake reply. Pore ekhane asol backend call boshbe.
    setTimeout(() => {
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: 'Demo reply: backend ekhono jora hoyni.' },
      ])
      setLoading(false)
    }, 600)
  }

  return (
    <div className="flex min-h-0 flex-1 flex-col">
      <MessageList messages={messages} loading={loading} />
      <ChatInput onSend={handleSend} />
    </div>
  )
}