import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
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

test('assistant message er sources collapse kore dekhay', () => {
  const messages = [
    {
      role: 'assistant',
      content: 'Price is 5000',
      sources: [{ label: 'catalog.xlsx, sheet Products', text: 'Price: 5000' }],
    },
  ]
  render(<MessageList messages={messages} />)

  expect(screen.getByText(/sources \(1\)/i)).toBeInTheDocument()
  expect(screen.getByText('catalog.xlsx, sheet Products')).toBeInTheDocument()
})

test('error message alert hishebe dekhay', () => {
  render(<MessageList messages={[{ role: 'error', content: 'Cannot reach' }]} />)

  expect(screen.getByRole('alert')).toHaveTextContent('Cannot reach')
})

test('assistant er uttor copy kora jay', async () => {
  const user = userEvent.setup()
  render(
    <MessageList messages={[{ role: 'assistant', content: 'Price is 5000' }]} />
  )

  await user.click(screen.getByRole('button', { name: /copy/i }))

  expect(await navigator.clipboard.readText()).toBe('Price is 5000')
  expect(await screen.findByRole('button', { name: /copied/i })).toBeInTheDocument()
})

test('user er message e copy button thake na', () => {
  render(<MessageList messages={[{ role: 'user', content: 'Hello' }]} />)

  expect(screen.queryByRole('button', { name: /copy/i })).not.toBeInTheDocument()
})