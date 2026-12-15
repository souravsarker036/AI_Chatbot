import { useState } from 'react'
import { UploadIcon } from './icons'

const ALLOWED = ['pdf', 'docx', 'xlsx']

export default function DocumentUpload({ onUpload }) {
  const [error, setError] = useState('')

  const handleChange = (e) => {
    const file = e.target.files[0]
    if (!file) return

    const ext = file.name.split('.').pop().toLowerCase()
    if (!ALLOWED.includes(ext)) {
      setError('Only PDF, DOCX, XLSX files are allowed.')
      return
    }

    setError('')
    onUpload(file)
  }

  return (
    <div>
      <label className="flex cursor-pointer flex-col items-center justify-center gap-2 rounded-xl border-2 border-dashed border-slate-300 bg-slate-50 p-8 text-center transition hover:border-indigo-400 hover:bg-indigo-50/50 dark:border-slate-700 dark:bg-slate-800/40 dark:hover:border-indigo-500 dark:hover:bg-slate-800">
        <UploadIcon className="h-8 w-8 text-indigo-500" />
        <span className="font-medium">Click to choose a document</span>
        <span className="text-sm text-slate-500 dark:text-slate-400">
          PDF, DOCX or XLSX, up to 10 MB
        </span>
        <input
          type="file"
          accept=".pdf,.docx,.xlsx"
          aria-label="Upload document"
          onChange={handleChange}
          className="hidden"
        />
      </label>
      {error && <p className="mt-2 text-sm text-red-600 dark:text-red-400">{error}</p>}
    </div>
  )
}