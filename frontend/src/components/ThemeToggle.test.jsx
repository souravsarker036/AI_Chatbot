import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import ThemeToggle from './ThemeToggle'

beforeEach(() => {
  localStorage.clear()
  document.documentElement.classList.remove('dark')
})

test('click korle dark theme chalu hoy ar save hoy, abar click e light', async () => {
  const user = userEvent.setup()
  render(<ThemeToggle />)

  await user.click(screen.getByRole('button', { name: /dark theme/i }))

  expect(document.documentElement).toHaveClass('dark')
  expect(localStorage.getItem('theme')).toBe('dark')

  await user.click(screen.getByRole('button', { name: /light theme/i }))

  expect(document.documentElement).not.toHaveClass('dark')
  expect(localStorage.getItem('theme')).toBe('light')
})

test('save kora dark theme page khulle-i lage', () => {
  localStorage.setItem('theme', 'dark')

  render(<ThemeToggle />)

  expect(document.documentElement).toHaveClass('dark')
})