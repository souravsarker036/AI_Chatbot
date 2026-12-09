import { useState } from 'react'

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
      <label className="flex cursor-pointer flex-col items-center justify-center rounded-lg border-2 border-dashed border-slate-300 p-8 text-center hover:bg-slate-50">
        <span className="font-medium">Click to choose a document</span>
        <span className="text-sm text-slate-500">PDF, DOCX or XLSX</span>
        <input
          type="file"
          accept=".pdf,.docx,.xlsx"
          aria-label="Upload document"
          onChange={handleChange}
          className="hidden"
        />
      </label>
      {error && <p className="mt-2 text-sm text-red-600">{error}</p>}
    </div>
  )
}