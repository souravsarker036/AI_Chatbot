import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { vi } from 'vitest'
import DocumentList from './DocumentList'

const docs = [
  { id: 1, filename: 'catalog.xlsx', status: 'ready' },
  { id: 2, filename: 'about.pdf', status: 'processing' },
]

test('document er naam ar status dekhay', () => {
  render(<DocumentList documents={docs} onDelete={() => {}} />)

  expect(screen.getByText('catalog.xlsx')).toBeInTheDocument()
  expect(screen.getByText('about.pdf')).toBeInTheDocument()
  expect(screen.getByText('ready')).toBeInTheDocument()
  expect(screen.getByText('processing')).toBeInTheDocument()
})

test('Delete chaple onDelete id shoho call hoy', async () => {
  const user = userEvent.setup()
  const onDelete = vi.fn()
  render(<DocumentList documents={docs} onDelete={onDelete} />)

  await user.click(screen.getByRole('button', { name: /delete catalog.xlsx/i }))

  expect(onDelete).toHaveBeenCalledWith(1)
})

test('document na thakle khali message dekhay', () => {
  render(<DocumentList documents={[]} onDelete={() => {}} />)
  expect(screen.getByText(/no documents uploaded yet/i)).toBeInTheDocument()
})