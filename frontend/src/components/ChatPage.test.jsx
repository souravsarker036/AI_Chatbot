import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { vi } from 'vitest'
import ChatPage from './ChatPage'
import * as api from '../api'

vi.mock('../api')

beforeEach(() => vi.resetAllMocks())

test('proshno pathale uttor dekhay', async () => {
  api.sendChat.mockResolvedValue({
    answer: 'Gamma costs 12000 BDT',
    sources: [{ label: 'catalog.xlsx', text: 'Price: 12000 BDT' }],
  })
  const user = userEvent.setup()
  render(<ChatPage />)

  await user.type(screen.getByPlaceholderText(/ask a question/i), 'Gamma price?{Enter}')

  expect(screen.getByText('Gamma price?')).toBeInTheDocument()
  expect(await screen.findByText('Gamma costs 12000 BDT')).toBeInTheDocument()
  expect(api.sendChat).toHaveBeenCalledWith('Gamma price?', [])
})

test('doyitiyo proshne ager kotha history hishebe jay', async () => {
  api.sendChat
    .mockResolvedValueOnce({ answer: 'Answer one', sources: [] })
    .mockResolvedValueOnce({ answer: 'Answer two', sources: [] })
  const user = userEvent.setup()
  render(<ChatPage />)
  const input = screen.getByPlaceholderText(/ask a question/i)

  await user.type(input, 'First?{Enter}')
  await screen.findByText('Answer one')
  await user.type(input, 'Second?{Enter}')
  await screen.findByText('Answer two')

  expect(api.sendChat).toHaveBeenLastCalledWith('Second?', [
    { role: 'user', content: 'First?' },
    { role: 'assistant', content: 'Answer one' },
  ])
})

test('error hole error message dekhay', async () => {
  api.sendChat.mockRejectedValue(new Error('AI service is down'))
  const user = userEvent.setup()
  render(<ChatPage />)

  await user.type(screen.getByPlaceholderText(/ask a question/i), 'Hello?{Enter}')

  expect(await screen.findByRole('alert')).toHaveTextContent('AI service is down')
})