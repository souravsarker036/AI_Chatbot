import { useState } from 'react'
import ChatPage from './components/ChatPage'
import AdminPage from './components/AdminPage'

function App() {
  const [page, setPage] = useState('chat')

  const tabClass = (name) =>
    `rounded px-3 py-1 ${
      page === name ? 'bg-blue-600 text-white' : 'text-slate-600 hover:bg-slate-100'
    }`

  return (
    <div className="mx-auto flex h-screen max-w-2xl flex-col">
      <header className="flex items-center justify-between border-b p-4">
        <span className="text-lg font-semibold">Company Chatbot</span>
        <nav className="flex gap-2">
          <button className={tabClass('chat')} onClick={() => setPage('chat')}>
            Chat
          </button>
          <button className={tabClass('admin')} onClick={() => setPage('admin')}>
            Admin
          </button>
        </nav>
      </header>
      {page === 'chat' ? <ChatPage /> : <AdminPage />}
    </div>
  )
}

export default App