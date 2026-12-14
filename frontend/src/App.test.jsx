import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { vi } from 'vitest'
import App from './App'
import * as api from './api'

vi.mock('./api')

test('message pathale list e dekhay ar uttor ashe', async () => {
  api.sendChat.mockResolvedValue({ answer: 'Real answer', sources: [] })
  const user = userEvent.setup()
  render(<App />)

  await user.type(screen.getByPlaceholderText(/ask a question/i), 'Hello{Enter}')

  expect(screen.getByText('Hello')).toBeInTheDocument()
  expect(await screen.findByText('Real answer')).toBeInTheDocument()
})

test('Admin tab e gele upload dekhay, Chat e fire gele input dekhay', async () => {
  const user = userEvent.setup()
  render(<App />)

  await user.click(screen.getByRole('button', { name: /admin/i }))
  expect(screen.getByLabelText(/upload document/i)).toBeInTheDocument()

  await user.click(screen.getByRole('button', { name: /^chat$/i }))
  expect(screen.getByPlaceholderText(/ask a question/i)).toBeInTheDocument()
})