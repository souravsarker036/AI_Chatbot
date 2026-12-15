import { useState } from 'react'
import { SendIcon } from './icons'

export default function ChatInput({ onSend }) {
  const [text, setText] = useState('')
  const canSend = text.trim().length > 0

  const handleSend = () => {
    const message = text.trim()
    if (!message) return
    onSend(message)
    setText('')
  }

  const handleKeyDown = (e) => {
    // Bengali moto IME diye type korar shomoy Enter e message pathabe na
    if (e.nativeEvent.isComposing) return
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  return (
    <div className="border-t border-slate-200 bg-white p-3 dark:border-slate-800 dark:bg-slate-900 sm:p-4">
      <div className="mx-auto flex max-w-3xl items-end gap-2 rounded-2xl border border-slate-300 bg-white p-2 shadow-sm transition focus-within:border-indigo-500 focus-within:ring-2 focus-within:ring-indigo-500/20 dark:border-slate-700 dark:bg-slate-800">
        <textarea
          rows={1}
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask a question..."
          className="max-h-40 min-h-10 flex-1 resize-none bg-transparent px-2 py-2 text-slate-900 outline-none placeholder:text-slate-400 [field-sizing:content] dark:text-slate-100"
        />
        <button
          onClick={handleSend}
          disabled={!canSend}
          aria-label="Send"
          className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-indigo-600 text-white transition hover:bg-indigo-700 disabled:cursor-not-allowed disabled:opacity-40"
        >
          <SendIcon className="h-5 w-5" />
        </button>
      </div>
      <p className="mx-auto mt-2 max-w-3xl text-center text-xs text-slate-400">
        Enter to send, Shift+Enter for a new line
      </p>
    </div>
  )
}