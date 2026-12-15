import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { vi } from 'vitest'
import ChatPage from './ChatPage'
import * as api from '../api'

vi.mock('../api')

const KEY = 'chat_conversation_id'

beforeEach(() => {
  vi.resetAllMocks()
  localStorage.clear()
})

test('proshno pathale uttor dekhay', async () => {
  api.sendChat.mockResolvedValue({
    answer: 'Gamma costs 12000 BDT',
    sources: [{ label: 'catalog.xlsx', text: 'Price: 12000 BDT' }],
    conversation_id: 'abc',
  })
  const user = userEvent.setup()
  render(<ChatPage />)

  await user.type(screen.getByPlaceholderText(/ask a question/i), 'Gamma price?{Enter}')

  expect(screen.getByText('Gamma price?')).toBeInTheDocument()
  expect(await screen.findByText('Gamma costs 12000 BDT')).toBeInTheDocument()
  expect(api.sendChat).toHaveBeenCalledWith('Gamma price?', [], null)
})

test('doyitiyo proshne ager kotha history ar conversation id hishebe jay', async () => {
  api.sendChat
    .mockResolvedValueOnce({ answer: 'Answer one', sources: [], conversation_id: 'abc' })
    .mockResolvedValueOnce({ answer: 'Answer two', sources: [], conversation_id: 'abc' })
  const user = userEvent.setup()
  render(<ChatPage />)
  const input = screen.getByPlaceholderText(/ask a question/i)

  await user.type(input, 'First?{Enter}')
  await screen.findByText('Answer one')
  await user.type(input, 'Second?{Enter}')
  await screen.findByText('Answer two')

  expect(api.sendChat).toHaveBeenLastCalledWith(
    'Second?',
    [
      { role: 'user', content: 'First?' },
      { role: 'assistant', content: 'Answer one' },
    ],
    'abc'
  )
})

test('error hole error message dekhay', async () => {
  api.sendChat.mockRejectedValue(new Error('AI service is down'))
  const user = userEvent.setup()
  render(<ChatPage />)

  await user.type(screen.getByPlaceholderText(/ask a question/i), 'Hello?{Enter}')

  expect(await screen.findByRole('alert')).toHaveTextContent('AI service is down')
})

test('conversation id browser e save hoy', async () => {
  api.sendChat.mockResolvedValue({ answer: 'Hi', sources: [], conversation_id: 'abc' })
  const user = userEvent.setup()
  render(<ChatPage />)

  await user.type(screen.getByPlaceholderText(/ask a question/i), 'Hello{Enter}')
  await screen.findByText('Hi')

  expect(localStorage.getItem(KEY)).toBe('abc')
})

test('page khulle save kora conversation er purono message ashe', async () => {
  localStorage.setItem(KEY, 'abc')
  api.getConversation.mockResolvedValue({
    id: 'abc',
    messages: [
      { role: 'user', content: 'Old question', sources: null },
      {
        role: 'assistant',
        content: 'Old answer',
        sources: [{ label: 'f', text: 't' }],
      },
    ],
  })
  api.sendChat.mockResolvedValue({ answer: 'New answer', sources: [], conversation_id: 'abc' })
  const user = userEvent.setup()
  render(<ChatPage />)

  expect(await screen.findByText('Old answer')).toBeInTheDocument()
  expect(screen.getByText('Old question')).toBeInTheDocument()
  expect(api.getConversation).toHaveBeenCalledWith('abc')

  await user.type(screen.getByPlaceholderText(/ask a question/i), 'Next?{Enter}')
  await screen.findByText('New answer')

  expect(api.sendChat).toHaveBeenCalledWith(
    'Next?',
    [
      { role: 'user', content: 'Old question' },
      { role: 'assistant', content: 'Old answer' },
    ],
    'abc'
  )
})

test('save kora conversation backend e na thakle id muche notun kore shuru', async () => {
  localStorage.setItem(KEY, 'gone')
  api.getConversation.mockRejectedValue(
    Object.assign(new Error('Conversation not found.'), { status: 404 })
  )

  render(<ChatPage />)

  await waitFor(() => expect(localStorage.getItem(KEY)).toBeNull())
  expect(screen.queryByRole('alert')).not.toBeInTheDocument()
})

test('New chat chat muche dey ar notun conversation shuru kore', async () => {
  api.sendChat
    .mockResolvedValueOnce({ answer: 'A1', sources: [], conversation_id: 'abc' })
    .mockResolvedValueOnce({ answer: 'A2', sources: [], conversation_id: 'def' })
  const user = userEvent.setup()
  render(<ChatPage />)
  const input = screen.getByPlaceholderText(/ask a question/i)
  await user.type(input, 'Q1{Enter}')
  await screen.findByText('A1')

  await user.click(screen.getByRole('button', { name: /new chat/i }))

  expect(screen.queryByText('A1')).not.toBeInTheDocument()
  expect(localStorage.getItem(KEY)).toBeNull()

  await user.type(input, 'Q2{Enter}')
  await screen.findByText('A2')
  expect(api.sendChat).toHaveBeenLastCalledWith('Q2', [], null)
})

test('khali chat e welcome ar suggestion dekhay', () => {
  render(<ChatPage />)

  expect(
    screen.getByRole('heading', { name: /how can i help you/i })
  ).toBeInTheDocument()
  expect(
    screen.getByRole('button', { name: 'What products do you offer?' })
  ).toBeInTheDocument()
})

test('suggestion e click korle oi proshno jay ar welcome chole jay', async () => {
  api.sendChat.mockResolvedValue({
    answer: 'We sell routers',
    sources: [],
    conversation_id: 'abc',
  })
  const user = userEvent.setup()
  render(<ChatPage />)

  await user.click(screen.getByRole('button', { name: 'What products do you offer?' }))

  expect(await screen.findByText('We sell routers')).toBeInTheDocument()
  expect(api.sendChat).toHaveBeenCalledWith('What products do you offer?', [], null)
  expect(
    screen.queryByRole('heading', { name: /how can i help you/i })
  ).not.toBeInTheDocument()
})