const STATUS_STYLE = {
  ready: 'bg-green-100 text-green-700',
  processing: 'bg-yellow-100 text-yellow-700',
  failed: 'bg-red-100 text-red-700',
}

export default function DocumentList({ documents, onDelete }) {
  if (documents.length === 0) {
    return <p className="text-slate-500">No documents uploaded yet.</p>
  }

  return (
    <ul className="divide-y rounded-lg border">
      {documents.map((doc) => (
        <li key={doc.id} className="flex items-center justify-between p-3">
          <div className="flex items-center gap-3">
            <span>{doc.filename}</span>
            <span
              className={`rounded px-2 py-0.5 text-xs ${STATUS_STYLE[doc.status] ?? ''}`}
            >
              {doc.status}
            </span>
          </div>
          <button
            aria-label={`Delete ${doc.filename}`}
            onClick={() => onDelete(doc.id)}
            className="text-sm text-red-600 hover:underline"
          >
            Delete
          </button>
        </li>
      ))}
    </ul>
  )
}