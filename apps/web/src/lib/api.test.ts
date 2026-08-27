/**
 * @jest-environment jsdom
 */
import { api } from './api'

describe('APIClient', () => {
  beforeEach(() => {
    localStorage.clear()
    api.clearToken()
    global.fetch = jest.fn()
  })

  it('sends a GET request without a body', async () => {
    ;(global.fetch as jest.Mock).mockResolvedValueOnce({
      ok: true,
      json: async () => ({ hello: 'world' }),
    })

    const result = await api.get('/api/v1/ping')

    expect(result).toEqual({ hello: 'world' })
    const [, options] = (global.fetch as jest.Mock).mock.calls[0]
    expect(options.method).toBe('GET')
  })

  it('attaches the Authorization header once a token is set', async () => {
    api.setToken('test-token')
    ;(global.fetch as jest.Mock).mockResolvedValueOnce({
      ok: true,
      json: async () => ({}),
    })

    await api.get('/api/v1/me')

    const [, options] = (global.fetch as jest.Mock).mock.calls[0]
    expect(options.headers.Authorization).toBe('Bearer test-token')
  })

  it('throws with the server error message on a failed request', async () => {
    ;(global.fetch as jest.Mock).mockResolvedValueOnce({
      ok: false,
      json: async () => ({ error: { message: 'Invalid credentials' } }),
    })

    await expect(api.post('/api/v1/auth/login', {})).rejects.toThrow('Invalid credentials')
  })
})
