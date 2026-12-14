import { vi } from 'vitest'
import {
  checkAdmin,
  deleteDocument,
  getConversation,
  listDocuments,
  sendChat,
  uploadDocument,
} from './api'

afterEach(() => vi.unstubAllGlobals())

test('sothik request pathay ar json ferot dey', async () => {
  const fetchMock = vi.fn().mockResolvedValue({
    ok: true,
    status: 200,
    json: async () => ({ answer: 'hi', sources: [] }),
  })
  vi.stubGlobal('fetch', fetchMock)

  const data = await sendChat('Q?', [{ role: 'user', content: 'a' }])

  expect(data.answer).toBe('hi')
  const [url, options] = fetchMock.mock.calls[0]
  expect(url).toMatch(/\/api\/chat$/)
  expect(JSON.parse(options.body)).toEqual({
    question: 'Q?',
    history: [{ role: 'user', content: 'a' }],
  })
})

test('server error er detail message hishebe throw kore', async () => {
  vi.stubGlobal(
    'fetch',
    vi.fn().mockResolvedValue({
      ok: false,
      status: 502,
      json: async () => ({ detail: 'AI down' }),
    })
  )

  await expect(sendChat('Q?', [])).rejects.toThrow('AI down')
})

test('network na thakle bujhano message dey', async () => {
  vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('Failed to fetch')))

  await expect(sendChat('Q?', [])).rejects.toThrow(/cannot reach/i)
})


test('admin password header e pathay', async () => {
  const fetchMock = vi.fn().mockResolvedValue({
    ok: true,
    status: 200,
    json: async () => [],
  })
  vi.stubGlobal('fetch', fetchMock)

  await listDocuments('pw123')

  const [url, options] = fetchMock.mock.calls[0]
  expect(url).toMatch(/\/api\/documents$/)
  expect(options.headers['X-Admin-Password']).toBe('pw123')
})

test('upload FormData diye jay', async () => {
  const fetchMock = vi.fn().mockResolvedValue({
    ok: true,
    status: 201,
    json: async () => ({ id: 1 }),
  })
  vi.stubGlobal('fetch', fetchMock)
  const file = new File(['x'], 'a.xlsx')

  await uploadDocument(file, 'pw123')

  const [url, options] = fetchMock.mock.calls[0]
  expect(url).toMatch(/\/api\/documents\/upload$/)
  expect(options.method).toBe('POST')
  expect(options.body).toBeInstanceOf(FormData)
  expect(options.body.get('file')).toBe(file)
  expect(options.headers['X-Admin-Password']).toBe('pw123')
})

test('delete 204 e null dey', async () => {
  const fetchMock = vi.fn().mockResolvedValue({ ok: true, status: 204 })
  vi.stubGlobal('fetch', fetchMock)

  const result = await deleteDocument(5, 'pw123')

  expect(result).toBeNull()
  const [url, options] = fetchMock.mock.calls[0]
  expect(url).toMatch(/\/api\/documents\/5$/)
  expect(options.method).toBe('DELETE')
})

test('checkAdmin POST kore', async () => {
  const fetchMock = vi.fn().mockResolvedValue({
    ok: true,
    status: 200,
    json: async () => ({ ok: true }),
  })
  vi.stubGlobal('fetch', fetchMock)

  await checkAdmin('pw123')

  expect(fetchMock.mock.calls[0][0]).toMatch(/\/api\/admin\/check$/)
  expect(fetchMock.mock.calls[0][1].method).toBe('POST')
})


test('conversation_id thakle request body te pathay', async () => {
  const fetchMock = vi.fn().mockResolvedValue({
    ok: true,
    status: 200,
    json: async () => ({ answer: 'hi', sources: [] }),
  })
  vi.stubGlobal('fetch', fetchMock)

  await sendChat('Q?', [], 'abc123')

  expect(JSON.parse(fetchMock.mock.calls[0][1].body).conversation_id).toBe('abc123')
})

test('conversation_id na thakle body te oi field thake na', async () => {
  const fetchMock = vi.fn().mockResolvedValue({
    ok: true,
    status: 200,
    json: async () => ({ answer: 'hi', sources: [] }),
  })
  vi.stubGlobal('fetch', fetchMock)

  await sendChat('Q?', [])

  expect(JSON.parse(fetchMock.mock.calls[0][1].body)).not.toHaveProperty(
    'conversation_id'
  )
})

test('getConversation sothik url e jay', async () => {
  const fetchMock = vi.fn().mockResolvedValue({
    ok: true,
    status: 200,
    json: async () => ({ messages: [] }),
  })
  vi.stubGlobal('fetch', fetchMock)

  await getConversation('abc123')

  expect(fetchMock.mock.calls[0][0]).toMatch(/\/api\/conversations\/abc123$/)
})

test('error e HTTP status thake', async () => {
  vi.stubGlobal(
    'fetch',
    vi.fn().mockResolvedValue({
      ok: false,
      status: 404,
      json: async () => ({ detail: 'Conversation not found.' }),
    })
  )

  await expect(getConversation('x')).rejects.toMatchObject({ status: 404 })
})