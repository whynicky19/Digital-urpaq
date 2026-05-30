import { defineStore } from 'pinia'
import type { NewsItem, Application, ApplicationForm, PaginatedResponse, ApplicationStatus } from '~/types'

export const useNewsStore = defineStore('news', () => {
  const api = useApi()
  const news = ref<NewsItem[]>([])
  const total = ref(0)
  const loading = ref(false)

  async function fetchNews(params: { page?: number; news_type?: string } = {}) {
    loading.value = true
    try {
      const data = await api.get<PaginatedResponse<NewsItem>>('/news', params)
      news.value = data.items
      total.value = data.total
      return data
    } finally {
      loading.value = false
    }
  }

  async function fetchOne(id: number) {
    return api.get<NewsItem>(`/news/${id}`)
  }

  async function createNews(form: any) {
    return api.post<NewsItem>('/news', form)
  }

  async function updateNews(id: number, form: any) {
    return api.put<NewsItem>(`/news/${id}`, form)
  }

  async function deleteNews(id: number) {
    await api.delete(`/news/${id}`)
    news.value = news.value.filter(n => n.id !== id)
  }

  return { news, total, loading, fetchNews, fetchOne, createNews, updateNews, deleteNews }
})

export const useApplicationsStore = defineStore('applications', () => {
  const api = useApi()
  const applications = ref<Application[]>([])
  const total = ref(0)
  const loading = ref(false)

  async function fetchApplications(params: { page?: number; status?: ApplicationStatus; circle_id?: number } = {}) {
    loading.value = true
    try {
      const data = await api.get<PaginatedResponse<Application>>('/applications', params)
      applications.value = data.items
      total.value = data.total
      return data
    } finally {
      loading.value = false
    }
  }

  async function createApplication(form: ApplicationForm) {
    return api.post<Application>('/applications', form)
  }

  async function updateStatus(id: number, status: ApplicationStatus, admin_comment?: string) {
    const updated = await api.patch<Application>(`/applications/${id}/status`, { status, admin_comment })
    const idx = applications.value.findIndex(a => a.id === id)
    if (idx !== -1) applications.value[idx] = updated
    return updated
  }

  return { applications, total, loading, fetchApplications, createApplication, updateStatus }
})
