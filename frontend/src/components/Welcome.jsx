import { LogoIcon } from './icons'

// Real company product er shathe mil kore ei proshno gulo bodle nio
const SUGGESTIONS = [
  'What products do you offer?',
  'What is the warranty on your products?',
  'প্রোডাক্টের দাম কত?',
]

export default function Welcome({ onPick }) {
  return (
    <div className="flex flex-1 flex-col items-center justify-center gap-6 overflow-y-auto px-4 py-8 text-center">
      <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-indigo-600 bg-linear-to-br from-indigo-500 to-violet-600 text-white shadow-lg">
        <LogoIcon className="h-7 w-7" />
      </div>
      <div>
        <h2 className="text-2xl font-semibold text-slate-900 dark:text-slate-50">
          How can I help you today?
        </h2>
        <p className="mx-auto mt-2 max-w-md text-slate-500 dark:text-slate-400">
          Ask anything about your company documents. I answer only from the
          uploaded files and show where each answer came from.
        </p>
      </div>
      <div className="flex max-w-2xl flex-wrap justify-center gap-2">
        {SUGGESTIONS.map((question) => (
          <button
            key={question}
            onClick={() => onPick(question)}
            className="rounded-full border border-slate-300 bg-white px-4 py-2 text-sm text-slate-700 transition hover:border-indigo-400 hover:bg-indigo-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200 dark:hover:border-indigo-500 dark:hover:bg-slate-700"
          >
            {question}
          </button>
        ))}
      </div>
    </div>
  )
}