import { useEffect, useRef, useState } from 'react'
import { CheckIcon, CopyIcon, FileIcon, LogoIcon } from './icons'

function Avatar() {
  return (
    <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-indigo-600 bg-linear-to-br from-indigo-500 to-violet-600 text-white">
      <LogoIcon className="h-4 w-4" />
    </div>
  )
}

function CopyButton({ text }) {
  const [copied, setCopied] = useState(false)
  const timer = useRef(null)

  useEffect(() => () => clearTimeout(timer.current), [])

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(text)
      setCopied(true)
      clearTimeout(timer.current)
      timer.current = setTimeout(() => setCopied(false), 2000)
    } catch {
      // clipboard bondho thakle (jemon http te) kichu korar nei
    }
  }

  return (
    <button
      onClick={handleCopy}
      aria-label={copied ? 'Copied' : 'Copy answer'}
      className="flex items-center gap-1 rounded-md px-1.5 py-1 text-xs text-slate-500 transition hover:bg-slate-100 hover:text-slate-700 dark:text-slate-400 dark:hover:bg-slate-800 dark:hover:text-slate-200"
    >
      {copied ? <CheckIcon className="h-3.5 w-3.5" /> : <CopyIcon className="h-3.5 w-3.5" />}
      <span>{copied ? 'Copied' : 'Copy'}</span>
    </button>
  )
}

function Sources({ sources }) {
  return (
    <details className="mt-1 px-1 text-sm">
      <summary className="flex cursor-pointer select-none items-center gap-1.5 text-slate-500 hover:text-slate-700 dark:text-slate-400 dark:hover:text-slate-200">
        <FileIcon className="h-4 w-4" />
        Sources ({sources.length})
      </summary>
      <ul className="mt-2 space-y-2">
        {sources.map((s, i) => (
          <li
            key={i}
            className="rounded-lg border border-slate-200 bg-slate-50 p-3 dark:border-slate-700 dark:bg-slate-800/60"
          >
            <div className="text-xs font-semibold text-indigo-600 dark:text-indigo-400">
              {s.label}
            </div>
            <div className="mt-1 whitespace-pre-wrap break-words text-xs text-slate-600 dark:text-slate-300">
              {s.text}
            </div>
          </li>
        ))}
      </ul>
    </details>
  )
}

export default function MessageList({ messages, loading = false }) {
  const bottomRef = useRef(null)

  // notun message ashle nicher dike scroll kore
  useEffect(() => {
    bottomRef.current?.scrollIntoView?.({ behavior: 'smooth', block: 'end' })
  }, [messages, loading])

  return (
    <div className="flex-1 overflow-y-auto">
      <div className="mx-auto flex max-w-3xl flex-col gap-6 px-4 py-6">
        {messages.map((m, i) => {
          if (m.role === 'error') {
            return (
              <div
                key={i}
                role="alert"
                className="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700 dark:border-red-900 dark:bg-red-950/40 dark:text-red-300"
              >
                {m.content}
              </div>
            )
          }

          if (m.role === 'user') {
            return (
              <div key={i} className="flex justify-end">
                <div className="max-w-[85%] whitespace-pre-wrap break-words rounded-2xl rounded-br-md bg-indigo-600 px-4 py-3 text-white shadow-sm">
                  {m.content}
                </div>
              </div>
            )
          }

          return (
            <div key={i} className="flex items-start gap-3">
              <Avatar />
              <div className="min-w-0 max-w-[85%]">
                <div className="whitespace-pre-wrap break-words rounded-2xl rounded-tl-md border border-slate-200 bg-slate-100 px-4 py-3 text-slate-900 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-100">
                  {m.content}
                </div>
                <div className="mt-1 px-1">
                  <CopyButton text={m.content} />
                </div>
                {m.sources?.length > 0 && <Sources sources={m.sources} />}
              </div>
            </div>
          )
        })}

        {loading && (
          <div className="flex items-center gap-3">
            <Avatar />
            <div className="flex items-center gap-1.5 rounded-2xl rounded-tl-md bg-slate-100 px-4 py-4 dark:bg-slate-800">
              <span className="sr-only">Thinking...</span>
              <span className="h-2 w-2 animate-bounce rounded-full bg-slate-400 [animation-delay:-0.3s]" />
              <span className="h-2 w-2 animate-bounce rounded-full bg-slate-400 [animation-delay:-0.15s]" />
              <span className="h-2 w-2 animate-bounce rounded-full bg-slate-400" />
            </div>
          </div>
        )}

        <div ref={bottomRef} />
      </div>
    </div>
  )
}