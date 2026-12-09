import { useState } from 'react'
import DocumentUpload from './DocumentUpload'
import DocumentList from './DocumentList'

export default function AdminPage() {
  const [documents, setDocuments] = useState([])

  const handleUpload = (file) => {
    const id = Date.now()
    setDocuments((prev) => [
      ...prev,
      { id, filename: file.name, status: 'processing' },
    ])

    // Fake processing. Pore ekhane asol backend upload boshbe.
    setTimeout(() => {
      setDocuments((prev) =>
        prev.map((d) => (d.id === id ? { ...d, status: 'ready' } : d))
      )
    }, 500)
  }

  const handleDelete = (id) => {
    setDocuments((prev) => prev.filter((d) => d.id !== id))
  }

  return (
    <div className="flex-1 space-y-4 overflow-y-auto p-4">
      <DocumentUpload onUpload={handleUpload} />
      <DocumentList documents={documents} onDelete={handleDelete} />
    </div>
  )
}