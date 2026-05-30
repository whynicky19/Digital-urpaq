import type { ApiError } from '~/types'

export const useApi = () => {
  const token = useCookie('access_token')

  // Всегда /api/v1 — через Nuxt proxy (dev) или nginx (prod)
  const BASE = '/api/v1'

  const authHeaders = () => {
    const h: Record<string, string> = { 'Content-Type': 'application/json' }
    if (token.value) h['Authorization'] = `Bearer ${token.value}`
    return h
  }

  async function request<T>(
    path: string,
    options: RequestInit & { params?: Record<string, any> } = {}
  ): Promise<T> {
    let url = `${BASE}${path}`

    if (options.params) {
      const params = new URLSearchParams()
      for (const [k, v] of Object.entries(options.params)) {
        if (v !== undefined && v !== null && v !== '') params.set(k, String(v))
      }
      const qs = params.toString()
      if (qs) url += `?${qs}`
    }

    const res = await fetch(url, {
      ...options,
      headers: { ...authHeaders(), ...(options.headers as Record<string, string> || {}) },
    })

    if (res.status === 204) return undefined as T

    const data = await res.json()

    if (!res.ok) {
      const err = data as ApiError
      const msg = typeof err.detail === 'string'
        ? err.detail
        : Array.isArray(err.detail)
          ? err.detail.map((e: any) => e.msg).join(', ')
          : `HTTP ${res.status}`
      throw new Error(msg)
    }

    return data as T
  }

  return {
    get:    <T>(path: string, params?: Record<string, any>) => request<T>(path, { method: 'GET', params }),
    post:   <T>(path: string, body?: any) => request<T>(path, { method: 'POST', body: body ? JSON.stringify(body) : undefined }),
    put:    <T>(path: string, body?: any) => request<T>(path, { method: 'PUT',  body: body ? JSON.stringify(body) : undefined }),
    patch:  <T>(path: string, body?: any) => request<T>(path, { method: 'PATCH',body: body ? JSON.stringify(body) : undefined }),
    delete: <T>(path: string)             => request<T>(path, { method: 'DELETE' }),

    upload: async <T>(path: string, formData: FormData): Promise<T> => {
      const h: Record<string, string> = {}
      if (token.value) h['Authorization'] = `Bearer ${token.value}`
      const res = await fetch(`${BASE}${path}`, { method: 'POST', headers: h, body: formData })
      if (!res.ok) {
        const err = await res.json()
        throw new Error(err.detail || `HTTP ${res.status}`)
      }
      return res.json()
    },
  }
}
