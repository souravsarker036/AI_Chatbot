import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import AdminPage from './AdminPage'

test('file upload korle list e dekhay ar pore ready hoy', async () => {
  const user = userEvent.setup()
  render(<AdminPage />)

  const file = new File(['x'], 'catalog.pdf', { type: 'application/pdf' })
  await user.upload(screen.getByLabelText(/upload document/i), file)

  expect(screen.getByText('catalog.pdf')).toBeInTheDocument()
  expect(screen.getByText('processing')).toBeInTheDocument()
  expect(await screen.findByText('ready')).toBeInTheDocument()
})

test('Delete chaple document list theke chole jay', async () => {
  const user = userEvent.setup()
  render(<AdminPage />)

  const file = new File(['x'], 'catalog.pdf', { type: 'application/pdf' })
  await user.upload(screen.getByLabelText(/upload document/i), file)
  await user.click(screen.getByRole('button', { name: /delete catalog.pdf/i }))

  expect(screen.queryByText('catalog.pdf')).not.toBeInTheDocument()
})