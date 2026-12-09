import { useState } from 'react'
import ChatInput from './components/ChatInput'
import MessageList from './components/MessageList'

function App() {
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)

  const handleSend = (text) => {
    setMessages((prev) => [...prev, { role: 'user', content: text }])
    setLoading(true)

    // Fake reply
    setTimeout(() => {
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: 'Demo reply: backend ekhono jora hoyni.' },
      ])
      setLoading(false)
    }, 600)
  }

  return (
    <div className="mx-auto flex h-screen max-w-2xl flex-col">
      <header className="border-b p-4 text-lg font-semibold">
        Company Chatbot
      </header>
      <MessageList messages={messages} loading={loading} />
      <ChatInput onSend={handleSend} />
    </div>
  )
}

export default App