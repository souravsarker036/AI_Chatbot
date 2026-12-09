export default function ChatInput({ onSend }) {
  return (
    <div className="flex gap-2 border-t p-3">
      <input
        placeholder="Ask a question..."
        className="flex-1 rounded border px-3 py-2"
      />
      <button className="rounded bg-blue-600 px-4 py-2 text-white">
        Send
      </button>
    </div>
  )
}