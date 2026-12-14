const BASE_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

async function request(path, options = {}) {
  let res
  try {
    res = await fetch(`${BASE_URL}${path}`, options)
  } catch {
    throw new Error('Cannot reach the server. Is the backend running?')
  }

  if (!res.ok) {
    let message = `Request failed (${res.status})`
    try {
      const data = await res.json()
      if (typeof data.detail === 'string') message = data.detail
    } catch {
      // json na hole upore er default message-i thakbe
    }
    const error = new Error(message)
    error.status = res.status
    throw error
  }

  if (res.status === 204) return null
  return res.json()
}

export function sendChat(question, history, conversationId = null) {
  const body = { question, history }
  if (conversationId) body.conversation_id = conversationId
  return request('/api/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
}

export function getConversation(conversationId) {
  return request(`/api/conversations/${encodeURIComponent(conversationId)}`)
}

function adminHeaders(password) {
  return { 'X-Admin-Password': password }
}

export function checkAdmin(password) {
  return request('/api/admin/check', {
    method: 'POST',
    headers: adminHeaders(password),
  })
}

export function listDocuments(password) {
  return request('/api/documents', { headers: adminHeaders(password) })
}

export function uploadDocument(file, password) {
  const body = new FormData()
  body.append('file', file)
  return request('/api/documents/upload', {
    method: 'POST',
    headers: adminHeaders(password),
    body,
  })
}

export function deleteDocument(id, password) {
  return request(`/api/documents/${id}`, {
    method: 'DELETE',
    headers: adminHeaders(password),
  })
}