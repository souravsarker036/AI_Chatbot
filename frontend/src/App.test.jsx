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