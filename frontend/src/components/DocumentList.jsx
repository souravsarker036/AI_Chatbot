import { FileIcon } from './icons'

const STATUS_STYLE = {
  ready: 'bg-green-100 text-green-700 dark:bg-green-900/40 dark:text-green-300',
  processing:
    'bg-yellow-100 text-yellow-700 dark:bg-yellow-900/40 dark:text-yellow-300',
  failed: 'bg-red-100 text-red-700 dark:bg-red-900/40 dark:text-red-300',
}

export default function DocumentList({ documents, onDelete }) {
  if (documents.length === 0) {
    return <p className="text-slate-500 dark:text-slate-400">No documents uploaded yet.</p>
  }

  return (
    <ul className="divide-y divide-slate-200 rounded-xl border border-slate-200 dark:divide-slate-800 dark:border-slate-800">
      {documents.map((doc) => (
        <li key={doc.id} className="flex items-center justify-between gap-3 p-3">
          <div className="flex min-w-0 items-center gap-3">
            <FileIcon className="h-5 w-5 shrink-0 text-slate-400" />
            <span className="truncate">{doc.filename}</span>
            <span
              className={`shrink-0 rounded-full px-2 py-0.5 text-xs ${STATUS_STYLE[doc.status] ?? ''}`}
            >
              {doc.status}
            </span>
          </div>
          <button
            aria-label={`Delete ${doc.filename}`}
            onClick={() => onDelete(doc.id)}
            className="shrink-0 text-sm text-red-600 hover:underline dark:text-red-400"
          >
            Delete
          </button>
        </li>
      ))}
    </ul>
  )
}