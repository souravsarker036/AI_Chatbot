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
      <div className="flex flex-1 items-center justify-center p-4">
        <form
          onSubmit={handleLogin}
          className="flex w-full max-w-sm flex-col gap-4 rounded-2xl border border-slate-200 p-6 shadow-sm dark:border-slate-800 dark:bg-slate-800/40"
        >
          <div>
            <h2 className="text-xl font-semibold">Admin login</h2>
            <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
              Enter the admin password to manage documents.
            </p>
          </div>
          <div className="flex flex-col gap-1.5">
            <label htmlFor="admin-password" className="text-sm font-medium">
              Admin password
            </label>
            <input
              id="admin-password"
              type="password"
              value={typed}
              onChange={(e) => setTyped(e.target.value)}
              className="rounded-lg border border-slate-300 bg-white px-3 py-2 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/20 dark:border-slate-700 dark:bg-slate-800"
            />
          </div>
          <button
            type="submit"
            disabled={busy || !typed}
            className="rounded-lg bg-indigo-600 px-4 py-2 font-medium text-white transition hover:bg-indigo-700 disabled:opacity-50"
          >
            Log in
          </button>
          {error && (
            <p role="alert" className="text-sm text-red-600 dark:text-red-400">
              {error}
            </p>
          )}
        </form>
      </div>
    )
  }

  return (
    <div className="flex-1 overflow-y-auto">
      <div className="mx-auto max-w-3xl space-y-4 p-4">
        <div className="flex items-center justify-between">
          <h2 className="text-xl font-semibold">Documents</h2>
          <button
            onClick={() => {
              setAdminPassword(null)
              setTyped('')
              setDocuments([])
            }}
            className="text-sm text-slate-600 hover:underline dark:text-slate-400"
          >
            Log out
          </button>
        </div>
        <DocumentUpload onUpload={handleUpload} />
        {busy && (
          <p role="status" className="text-sm text-slate-500 dark:text-slate-400">
            Working... the first upload can take up to a minute.
          </p>
        )}
        {error && (
          <p role="alert" className="text-sm text-red-600 dark:text-red-400">
            {error}
          </p>
        )}
        <DocumentList documents={documents} onDelete={handleDelete} />
      </div>
    </div>
  )
}