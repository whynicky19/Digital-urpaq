import { defineStore } from 'pinia'
import type { Circle, CircleForm, PaginatedResponse, CircleDirection, CircleStatus } from '~/types'

export const useCirclesStore = defineStore('circles', () => {
  const api = useApi()

  const circles = ref<Circle[]>([])
  const currentCircle = ref<Circle | null>(null)
  const total = ref(0)
  const loading = ref(false)

  interface Filters {
    page?: number
    size?: number
    search?: string
    direction?: CircleDirection | ''
    status?: CircleStatus | ''
    age?: number | ''
  }

  async function fetchCircles(filters: Filters = {}) {
    loading.value = true
    try {
      const data = await api.get<PaginatedResponse<Circle>>('/circles', {
        page: filters.page || 1,
        size: filters.size || 12,
        search: filters.search || '',
        direction: filters.direction || undefined,
        status: filters.status || undefined,
        age: filters.age || undefined,
      })
      circles.value = data.items
      total.value = data.total
      return data
    } finally {
      loading.value = false
    }
  }

  async function fetchCircle(id: number) {
    loading.value = true
    try {
      currentCircle.value = await api.get<Circle>(`/circles/${id}`)
      return currentCircle.value
    } finally {
      loading.value = false
    }
  }

  async function createCircle(form: CircleForm) {
    return api.post<Circle>('/circles', form)
  }

  async function updateCircle(id: number, form: Partial<CircleForm>) {
    const updated = await api.put<Circle>(`/circles/${id}`, form)
    if (currentCircle.value?.id === id) currentCircle.value = updated
    return updated
  }

  async function deleteCircle(id: number) {
    await api.delete(`/circles/${id}`)
    circles.value = circles.value.filter(c => c.id !== id)
  }

  return { circles, currentCircle, total, loading, fetchCircles, fetchCircle, createCircle, updateCircle, deleteCircle }
})
