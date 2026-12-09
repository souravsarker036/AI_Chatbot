import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import App from './App'

test('message pathale list e dekhay ar demo reply ashe', async () => {
  const user = userEvent.setup()
  render(<App />)

  await user.type(screen.getByPlaceholderText(/ask a question/i), 'Hello{Enter}')

  expect(screen.getByText('Hello')).toBeInTheDocument()
  expect(await screen.findByText(/demo reply/i)).toBeInTheDocument()
})

test('Admin tab e gele upload dekhay, Chat e fire gele input dekhay', async () => {
  const user = userEvent.setup()
  render(<App />)

  await user.click(screen.getByRole('button', { name: /admin/i }))
  expect(screen.getByLabelText(/upload document/i)).toBeInTheDocument()

  await user.click(screen.getByRole('button', { name: /^chat$/i }))
  expect(screen.getByPlaceholderText(/ask a question/i)).toBeInTheDocument()
})