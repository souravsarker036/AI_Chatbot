import { render, screen } from '@testing-library/react'
import ChatInput from './ChatInput'

test('chat input ar send button render hoy', () => {
  render(<ChatInput onSend={() => {}} />)
  expect(screen.getByPlaceholderText(/ask a question/i)).toBeInTheDocument()
  expect(screen.getByRole('button', { name: /send/i })).toBeInTheDocument()
})