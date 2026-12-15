import { useState } from 'react'
import ChatPage from './components/ChatPage'
import AdminPage from './components/AdminPage'
import ThemeToggle from './components/ThemeToggle'
import { LogoIcon } from './components/icons'

function App() {
  const [page, setPage] = useState('chat')

  const tabClass = (name) =>
    `rounded-md px-3 py-1.5 text-sm font-medium transition ${
      page === name
        ? 'bg-white text-indigo-700 shadow-sm dark:bg-slate-700 dark:text-white'
        : 'text-slate-600 hover:text-slate-900 dark:text-slate-400 dark:hover:text-white'
    }`

  return (
    <div className="flex h-dvh flex-col bg-white text-slate-900 dark:bg-slate-900 dark:text-slate-100">
      <header className="flex items-center justify-between gap-3 border-b border-slate-200 px-4 py-3 dark:border-slate-800">
        <div className="flex items-center gap-2">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-indigo-600 bg-linear-to-br from-indigo-500 to-violet-600 text-white">
            <LogoIcon className="h-5 w-5" />
          </div>
          <span className="hidden text-lg font-semibold sm:inline">
            Company Chatbot
          </span>
        </div>
        <div className="flex items-center gap-2">
          <nav className="flex rounded-lg bg-slate-100 p-1 dark:bg-slate-800">
            <button className={tabClass('chat')} onClick={() => setPage('chat')}>
              Chat
            </button>
            <button className={tabClass('admin')} onClick={() => setPage('admin')}>
              Admin
            </button>
          </nav>
          <ThemeToggle />
        </div>
      </header>
      {page === 'chat' ? <ChatPage /> : <AdminPage />}
    </div>
  )
}

export default App