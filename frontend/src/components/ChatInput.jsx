import { useState } from 'react'

export default function ChatInput({ onSend }) {
  const [text, setText] = useState('')

  const handleSend = () => {
    const message = text.trim()
    if (!message) return
    onSend(message)
    setText('')
  }

  return (
    <div className="flex gap-2 border-t p-3">
      <input
        value={text}
        onChange={(e) => setText(e.target.value)}
        onKeyDown={(e) => {
          if (e.key === 'Enter') handleSend()
        }}
        placeholder="Ask a question..."
        className="flex-1 rounded border px-3 py-2"
      />
      <button
        onClick={handleSend}
        className="rounded bg-blue-600 px-4 py-2 text-white"
      >
        Send
      </button>
    </div>
  )
}