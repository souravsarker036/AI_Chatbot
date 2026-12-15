import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { vi } from 'vitest'
import ChatInput from './ChatInput'

test('chat input ar send button render hoy', () => {
  render(<ChatInput onSend={() => {}} />)
  expect(screen.getByPlaceholderText(/ask a question/i)).toBeInTheDocument()
  expect(screen.getByRole('button', { name: /send/i })).toBeInTheDocument()
})

test('Send chaple onSend call hoy ar input khali hoy', async () => {
  const user = userEvent.setup()
  const onSend = vi.fn()
  render(<ChatInput onSend={onSend} />)

  const input = screen.getByPlaceholderText(/ask a question/i)
  await user.type(input, 'Hello')
  await user.click(screen.getByRole('button', { name: /send/i }))

  expect(onSend).toHaveBeenCalledWith('Hello')
  expect(input).toHaveValue('')
})

test('Enter chaple o message jay', async () => {
  const user = userEvent.setup()
  const onSend = vi.fn()
  render(<ChatInput onSend={onSend} />)

  await user.type(screen.getByPlaceholderText(/ask a question/i), 'Hi{Enter}')

  expect(onSend).toHaveBeenCalledWith('Hi')
})

test('khali ba shudhu space er message pathano jay na', async () => {
  const user = userEvent.setup()
  const onSend = vi.fn()
  render(<ChatInput onSend={onSend} />)

  const button = screen.getByRole('button', { name: /send/i })
  await user.click(button)
  await user.type(screen.getByPlaceholderText(/ask a question/i), '   ')
  await user.click(button)

  expect(onSend).not.toHaveBeenCalled()
})

test('Shift+Enter e message jay na, notun line hoy', async () => {
  const user = userEvent.setup()
  const onSend = vi.fn()
  render(<ChatInput onSend={onSend} />)
  const input = screen.getByPlaceholderText(/ask a question/i)

  await user.type(input, 'a{Shift>}{Enter}{/Shift}b')

  expect(onSend).not.toHaveBeenCalled()
  expect(input).toHaveValue('a\nb')
})

test('khali thakle Send button bondho thake', () => {
  render(<ChatInput onSend={() => {}} />)

  expect(screen.getByRole('button', { name: /send/i })).toBeDisabled()
})