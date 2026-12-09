import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { vi } from 'vitest'
import DocumentUpload from './DocumentUpload'

test('valid PDF dile onUpload call hoy', async () => {
  const user = userEvent.setup()
  const onUpload = vi.fn()
  render(<DocumentUpload onUpload={onUpload} />)

  const file = new File(['x'], 'catalog.pdf', { type: 'application/pdf' })
  await user.upload(screen.getByLabelText(/upload document/i), file)

  expect(onUpload).toHaveBeenCalledWith(file)
})

test('invalid file dile error dekhay ar onUpload call hoy na', async () => {
  const user = userEvent.setup({ applyAccept: false })
  const onUpload = vi.fn()
  render(<DocumentUpload onUpload={onUpload} />)

  const file = new File(['x'], 'photo.png', { type: 'image/png' })
  await user.upload(screen.getByLabelText(/upload document/i), file)

  expect(onUpload).not.toHaveBeenCalled()
  expect(screen.getByText(/only pdf, docx, xlsx/i)).toBeInTheDocument()
})