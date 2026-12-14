import { useState } from 'react'
import DocumentUpload from './DocumentUpload'
import DocumentList from './DocumentList'
import {
  checkAdmin,
  deleteDocument,
  listDocuments,
  uploadDocument,
} from '../api'

export default function AdminPage() {
  const [adminPassword, setAdminPassword] = useState(null)
  const [typed, setTyped] = useState('')
  const [documents, setDocuments] = useState([])
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const refresh = async (password) => {
    const docs = await listDocuments(password)
    setDocuments(
      docs.map((d) => ({
        id: d.id,
        filename: d.filename,
        status: d.processing_status,
      }))
    )
  }

  const handleLogin = async (e) => {
    e.preventDefault()
    setBusy(true)
    setError('')
    try {
      await checkAdmin(typed)
      await refresh(typed)
      setAdminPassword(typed)
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  const handleUpload = async (file) => {
    setBusy(true)
    setError('')
    try {
      await uploadDocument(file, adminPassword)
    } catch (err) {
      setError(err.message)
    }
    // fail holeo list refresh kori, kemon failed record dekha jay
    try {
      await refresh(adminPassword)
    } catch (err) {
      setError(err.message)
    }
    setBusy(false)
  }

  const handleDelete = async (id) => {
    if (!window.confirm('Delete this document? The chatbot will stop using it.')) {
      return
    }
    setBusy(true)
    setError('')
    try {
      await deleteDocument(id, adminPassword)
      await refresh(adminPassword)
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  if (adminPassword === null) {
    return (
      <form
        onSubmit={handleLogin}
        className="flex flex-1 flex-col items-center justify-center gap-3 p-4"
      >
        <label htmlFor="admin-password" className="font-medium">
          Admin password
        </label>
        <input
          id="admin-password"
          type="password"
          value={typed}
          onChange={(e) => setTyped(e.target.value)}
          className="w-64 rounded border px-3 py-2"
        />
        <button
          type="submit"
          disabled={busy || !typed}
          className="rounded bg-blue-600 px-4 py-2 text-white disabled:opacity-50"
        >
          Log in
        </button>
        {error && (
          <p role="alert" className="text-sm text-red-600">
            {error}
          </p>
        )}
      </form>
    )
  }

  return (
    <div className="flex-1 space-y-4 overflow-y-auto p-4">
      <div className="flex justify-end">
        <button
          onClick={() => {
            setAdminPassword(null)
            setTyped('')
            setDocuments([])
          }}
          className="text-sm text-slate-600 hover:underline"
        >
          Log out
        </button>
      </div>
      <DocumentUpload onUpload={handleUpload} />
      {busy && (
        <p role="status" className="text-sm text-slate-500">
          Working... the first upload can take up to a minute.
        </p>
      )}
      {error && (
        <p role="alert" className="text-sm text-red-600">
          {error}
        </p>
      )}
      <DocumentList documents={documents} onDelete={handleDelete} />
    </div>
  )
}