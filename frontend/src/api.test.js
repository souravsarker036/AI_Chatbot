import { vi } from 'vitest'
import { sendChat } from './api'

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