export default function MessageList({ messages, loading = false }) {
  return (
    <div className="flex flex-1 flex-col gap-3 overflow-y-auto p-4">
      {messages.map((m, i) => {
        if (m.role === 'error') {
          return (
            <div
              key={i}
              role="alert"
              className="max-w-[80%] self-start rounded-lg bg-red-100 px-4 py-2 text-red-700"
            >
              {m.content}
            </div>
          )
        }

        const isUser = m.role === 'user'
        return (
          <div
            key={i}
            className={`max-w-[80%] rounded-lg px-4 py-2 ${
              isUser
                ? 'self-end bg-blue-600 text-white'
                : 'self-start bg-slate-200 text-slate-900'
            }`}
          >
            <div className="whitespace-pre-wrap">{m.content}</div>
            {m.sources?.length > 0 && (
              <details className="mt-2 text-sm text-slate-600">
                <summary className="cursor-pointer">
                  Sources ({m.sources.length})
                </summary>
                <ul className="mt-1 space-y-2">
                  {m.sources.map((s, j) => (
                    <li key={j}>
                      <div className="font-medium">{s.label}</div>
                      <div className="whitespace-pre-wrap text-xs">{s.text}</div>
                    </li>
                  ))}
                </ul>
              </details>
            )}
          </div>
        )
      })}
      {loading && <div className="self-start text-slate-500">Thinking...</div>}
    </div>
  )
}