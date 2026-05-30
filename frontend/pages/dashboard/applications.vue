<template>
  <div>
    <h1 class="text-2xl font-bold text-gray-900 mb-6">Мои заявки</h1>

    <!-- Status tabs -->
    <div class="flex gap-2 mb-6 flex-wrap">
      <button
        v-for="tab in tabs" :key="tab.value"
        @click="activeTab = tab.value"
        class="px-4 py-2 rounded-full text-sm font-medium transition-all"
        :class="activeTab === tab.value
          ? 'bg-urpaq-600 text-white'
          : 'bg-white text-gray-600 hover:bg-gray-100 border border-gray-200'"
      >
        {{ tab.label }}
        <span v-if="countByStatus(tab.value)" class="ml-1.5 bg-current/10 px-1.5 py-0.5 rounded-full text-xs">
          {{ countByStatus(tab.value) }}
        </span>
      </button>
    </div>

    <div v-if="pending" class="space-y-4">
      <div v-for="i in 3" :key="i" class="card animate-pulse">
        <div class="h-5 bg-gray-200 rounded w-1/3 mb-3" />
        <div class="h-4 bg-gray-200 rounded w-1/2" />
      </div>
    </div>

    <div v-else-if="!filtered.length" class="card text-center py-16">
      <ClipboardDocumentListIcon class="w-12 h-12 text-gray-300 mx-auto mb-3" />
      <p class="text-gray-500 mb-4">Заявок нет</p>
      <NuxtLink to="/circles" class="btn-primary">Найти кружок</NuxtLink>
    </div>

    <div v-else class="space-y-4">
      <div
        v-for="app in filtered" :key="app.id"
        class="card hover:shadow-md transition-shadow"
      >
        <div class="flex items-start justify-between gap-4">
          <div class="flex-1">
            <div class="flex items-center gap-3 mb-2">
              <h3 class="font-semibold text-gray-900">{{ app.circle?.name ?? 'Кружок #' + app.circle_id }}</h3>
              <span class="badge text-xs" :class="statusClass(app.status)">{{ statusLabel(app.status) }}</span>
            </div>
            <p class="text-sm text-gray-500">Ученик: <strong>{{ app.student_name }}</strong>, {{ app.student_age }} лет</p>
            <p v-if="app.comment" class="text-sm text-gray-500 mt-1">{{ app.comment }}</p>
            <p class="text-xs text-gray-400 mt-2">Подана: {{ formatDate(app.created_at) }}</p>
          </div>
          <NuxtLink :to="`/circles/${app.circle_id}`" class="btn-secondary text-sm shrink-0">
            О кружке
          </NuxtLink>
        </div>

        <!-- Timeline -->
        <div v-if="app.status !== 'new'" class="mt-4 pt-4 border-t border-gray-100">
          <div class="flex items-center gap-6 text-xs text-gray-500">
            <div class="flex items-center gap-1.5">
              <div class="w-2 h-2 rounded-full bg-blue-400" />
              Новая
            </div>
            <div class="h-px flex-1 bg-gray-200" />
            <div class="flex items-center gap-1.5">
              <div class="w-2 h-2 rounded-full" :class="['pending','approved','rejected'].includes(app.status) ? 'bg-amber-400' : 'bg-gray-200'" />
              В ожидании
            </div>
            <div class="h-px flex-1 bg-gray-200" />
            <div class="flex items-center gap-1.5">
              <div class="w-2 h-2 rounded-full" :class="app.status === 'approved' ? 'bg-green-400' : app.status === 'rejected' ? 'bg-red-400' : 'bg-gray-200'" />
              {{ app.status === 'rejected' ? 'Отклонена' : 'Одобрена' }}
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ layout: 'dashboard', middleware: 'auth' })
import { useApi } from '~/composables/useApi'
import type { Application } from '~/types'
import { ClipboardDocumentListIcon } from '@heroicons/vue/24/outline'

const { get } = useApi()
const activeTab = ref('all')

const tabs = [
  { value: 'all', label: 'Все' },
  { value: 'new', label: 'Новые' },
  { value: 'pending', label: 'В ожидании' },
  { value: 'approved', label: 'Одобренные' },
  { value: 'rejected', label: 'Отклонённые' },
]

const { data, pending } = await useAsyncData('my-applications', () =>
  get<{ items: Application[]; total: number }>('/applications/my')
)

const apps = computed(() => data.value?.items ?? [])
const filtered = computed(() =>
  activeTab.value === 'all' ? apps.value : apps.value.filter(a => a.status === activeTab.value)
)

function countByStatus(status: string) {
  if (status === 'all') return 0
  return apps.value.filter(a => a.status === status).length
}

function statusClass(status: string) {
  return {
    new: 'bg-blue-100 text-blue-700',
    pending: 'bg-amber-100 text-amber-700',
    approved: 'bg-green-100 text-green-700',
    rejected: 'bg-red-100 text-red-700',
  }[status] ?? 'bg-gray-100 text-gray-700'
}

function statusLabel(status: string) {
  return { new: 'Новая', pending: 'В ожидании', approved: 'Одобрена', rejected: 'Отклонена' }[status] ?? status
}

function formatDate(d: string) {
  return new Date(d).toLocaleDateString('ru-RU', { day: 'numeric', month: 'short', year: 'numeric' })
}

useHead({ title: 'Мои заявки — Digital Urpaq' })
</script>
