import { render, screen } from '@testing-library/react'
import MessageList from './MessageList'

test('user ar assistant duitor message dekhay', () => {
  const messages = [
    { role: 'user', content: 'Hello' },
    { role: 'assistant', content: 'Hi there' },
  ]
  render(<MessageList messages={messages} />)

  expect(screen.getByText('Hello')).toBeInTheDocument()
  expect(screen.getByText('Hi there')).toBeInTheDocument()
})

test('loading true hole Thinking dekhay', () => {
  render(<MessageList messages={[]} loading={true} />)
  expect(screen.getByText(/thinking/i)).toBeInTheDocument()
})

test('loading false hole Thinking dekhay na', () => {
  render(<MessageList messages={[]} loading={false} />)
  expect(screen.queryByText(/thinking/i)).not.toBeInTheDocument()
})