import { defineStore } from 'pinia'
import type { User, TokenResponse, LoginForm, RegisterForm } from '~/types'

export const useAuthStore = defineStore('auth', () => {
  const user = ref<User | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)

  const accessToken = useCookie('access_token', { maxAge: 3600, sameSite: 'lax' })
  const refreshToken = useCookie('refresh_token', { maxAge: 2592000, sameSite: 'lax' })

  const isAuthenticated = computed(() => !!user.value && !!accessToken.value)
  const isAdmin = computed(() => user.value?.role === 'admin')
  const isTeacher = computed(() => user.value?.role === 'teacher' || user.value?.role === 'admin')
  const isStudent = computed(() => ['student', 'teacher', 'admin'].includes(user.value?.role || ''))

  // API base: всегда /api/v1 (через Nuxt proxy в dev, через nginx в prod)
  const API_BASE = '/api/v1'

  async function apiFetch<T>(path: string, options: RequestInit = {}): Promise<T> {
    const headers: Record<string, string> = { 'Content-Type': 'application/json' }
    if (accessToken.value) headers['Authorization'] = `Bearer ${accessToken.value}`

    const res = await fetch(`${API_BASE}${path}`, {
      ...options,
      headers: { ...headers, ...(options.headers as Record<string, string> || {}) },
    })

    if (res.status === 204) return undefined as T

    const data = await res.json()
    if (!res.ok) {
      const message = data.detail
        ? (typeof data.detail === 'string' ? data.detail : JSON.stringify(data.detail))
        : 'Ошибка запроса'
      throw new Error(message)
    }
    return data
  }

  function setTokens(tokens: TokenResponse) {
    accessToken.value = tokens.access_token
    refreshToken.value = tokens.refresh_token
    user.value = tokens.user
  }

  async function register(form: RegisterForm) {
    loading.value = true; error.value = null
    try {
      const tokens = await apiFetch<TokenResponse>('/auth/register', {
        method: 'POST', body: JSON.stringify(form),
      })
      setTokens(tokens)
      return tokens
    } catch (e: any) {
      error.value = e.message; throw e
    } finally { loading.value = false }
  }

  async function login(form: LoginForm) {
    loading.value = true; error.value = null
    try {
      const tokens = await apiFetch<TokenResponse>('/auth/login', {
        method: 'POST', body: JSON.stringify(form),
      })
      setTokens(tokens)
      return tokens
    } catch (e: any) {
      error.value = e.message; throw e
    } finally { loading.value = false }
  }

  async function fetchMe() {
    if (!accessToken.value) return
    try {
      user.value = await apiFetch<User>('/auth/me')
    } catch { logout() }
  }

  async function refresh() {
    if (!refreshToken.value) return false
    try {
      const tokens = await apiFetch<TokenResponse>('/auth/refresh', {
        method: 'POST', body: JSON.stringify({ refresh_token: refreshToken.value }),
      })
      setTokens(tokens)
      return true
    } catch { logout(); return false }
  }

  function logout() {
    user.value = null
    accessToken.value = null
    refreshToken.value = null
  }

  return {
    user, loading, error,
    isAuthenticated, isAdmin, isTeacher, isStudent,
    apiFetch, register, login, fetchMe, refresh, logout,
  }
})
