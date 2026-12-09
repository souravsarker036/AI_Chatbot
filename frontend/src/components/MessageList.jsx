export default function MessageList({ messages, loading = false }) {
  return (
    <div className="flex flex-1 flex-col gap-3 overflow-y-auto p-4">
      {messages.map((m, i) => (
        <div
          key={i}
          className={`max-w-[80%] rounded-lg px-4 py-2 ${
            m.role === 'user'
              ? 'self-end bg-blue-600 text-white'
              : 'self-start bg-slate-200 text-slate-900'
          }`}
        >
          {m.content}
        </div>
      ))}
      {loading && <div className="self-start text-slate-500">Thinking...</div>}
    </div>
  )
}