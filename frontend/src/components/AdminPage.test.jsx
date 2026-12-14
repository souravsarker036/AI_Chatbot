import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { vi } from 'vitest'
import AdminPage from './AdminPage'
import * as api from '../api'

vi.mock('../api')

beforeEach(() => {
  vi.resetAllMocks()
  api.listDocuments.mockResolvedValue([])
})

async function login(user, password = 'secret') {
  await user.type(screen.getByLabelText(/admin password/i), password)
  await user.click(screen.getByRole('button', { name: /log in/i }))
}

test('login er age upload dekhay na, shudhu password box', () => {
  render(<AdminPage />)

  expect(screen.getByLabelText(/admin password/i)).toBeInTheDocument()
  expect(screen.queryByLabelText(/upload document/i)).not.toBeInTheDocument()
})

test('vul password e error dekhay ar upload dekhay na', async () => {
  api.checkAdmin.mockRejectedValue(new Error('Invalid or missing admin password.'))
  const user = userEvent.setup()
  render(<AdminPage />)

  await login(user, 'wrong')

  expect(await screen.findByRole('alert')).toHaveTextContent(/invalid/i)
  expect(screen.queryByLabelText(/upload document/i)).not.toBeInTheDocument()
})

test('sothik password e upload ar document list dekhay', async () => {
  api.checkAdmin.mockResolvedValue({ ok: true })
  api.listDocuments.mockResolvedValue([
    { id: 1, filename: 'catalog.xlsx', processing_status: 'ready' },
  ])
  const user = userEvent.setup()
  render(<AdminPage />)

  await login(user)

  expect(await screen.findByText('catalog.xlsx')).toBeInTheDocument()
  expect(screen.getByLabelText(/upload document/i)).toBeInTheDocument()
  expect(api.listDocuments).toHaveBeenCalledWith('secret')
})

test('file upload korle api call hoy ar list refresh hoy', async () => {
  api.checkAdmin.mockResolvedValue({ ok: true })
  api.listDocuments
    .mockResolvedValueOnce([])
    .mockResolvedValueOnce([
      { id: 1, filename: 'catalog.xlsx', processing_status: 'ready' },
    ])
  api.uploadDocument.mockResolvedValue({ id: 1 })
  const user = userEvent.setup()
  render(<AdminPage />)
  await login(user)

  const file = new File(['x'], 'catalog.xlsx', { type: 'application/octet-stream' })
  await user.upload(await screen.findByLabelText(/upload document/i), file)

  expect(await screen.findByText('catalog.xlsx')).toBeInTheDocument()
  expect(api.uploadDocument).toHaveBeenCalledWith(file, 'secret')
})

test('upload fail hole backend er message dekhay', async () => {
  api.checkAdmin.mockResolvedValue({ ok: true })
  api.uploadDocument.mockRejectedValue(new Error('This file was already uploaded'))
  const user = userEvent.setup()
  render(<AdminPage />)
  await login(user)

  const file = new File(['x'], 'catalog.xlsx', { type: 'application/octet-stream' })
  await user.upload(await screen.findByLabelText(/upload document/i), file)

  expect(await screen.findByRole('alert')).toHaveTextContent(/already uploaded/i)
})

test('delete korle api call hoy ar list refresh hoy', async () => {
  api.checkAdmin.mockResolvedValue({ ok: true })
  api.listDocuments
    .mockResolvedValueOnce([
      { id: 1, filename: 'catalog.xlsx', processing_status: 'ready' },
    ])
    .mockResolvedValueOnce([])
  api.deleteDocument.mockResolvedValue(null)
  vi.spyOn(window, 'confirm').mockReturnValue(true)
  const user = userEvent.setup()
  render(<AdminPage />)
  await login(user)

  await user.click(await screen.findByRole('button', { name: /delete catalog.xlsx/i }))

  expect(api.deleteDocument).toHaveBeenCalledWith(1, 'secret')
  expect(await screen.findByText(/no documents uploaded yet/i)).toBeInTheDocument()
})