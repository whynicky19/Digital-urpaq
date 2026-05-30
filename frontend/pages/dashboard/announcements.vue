<template>
  <div>
    <div class="flex items-center justify-between mb-6">
      <h1 class="text-2xl font-bold text-gray-900">Объявления</h1>
      <button @click="openCreate" class="btn-primary">+ Создать</button>
    </div>

    <div v-if="pending" class="space-y-4">
      <div v-for="i in 3" :key="i" class="card animate-pulse">
        <div class="h-5 bg-gray-200 rounded w-1/3 mb-3" />
        <div class="h-4 bg-gray-200 rounded w-full" />
      </div>
    </div>

    <div v-else-if="!news.length" class="card text-center py-16">
      <MegaphoneIcon class="w-12 h-12 text-gray-300 mx-auto mb-3" />
      <p class="text-gray-500">Объявлений нет</p>
    </div>

    <div v-else class="space-y-4">
      <div v-for="item in news" :key="item.id" class="card">
        <div class="flex items-start justify-between gap-4">
          <div class="flex-1">
            <div class="flex items-center gap-2 mb-1">
              <span class="badge bg-amber-100 text-amber-700 text-xs">Объявление</span>
              <span v-if="item.is_pinned" class="badge bg-gray-100 text-gray-500 text-xs"></span>
              <span class="text-xs text-gray-400">{{ formatDate(item.published_at) }}</span>
            </div>
            <h3 class="font-semibold text-gray-900">{{ item.title }}</h3>
            <p class="text-sm text-gray-600 mt-1 line-clamp-2">{{ item.content }}</p>
          </div>
          <div class="flex gap-2 shrink-0">
            <button @click="editItem(item)" class="btn-secondary text-sm">Ред.</button>
            <button @click="deleteItem(item.id)" class="px-3 py-1.5 text-sm text-red-600 hover:bg-red-50 rounded-lg transition-colors">Удал.</button>
          </div>
        </div>
      </div>
    </div>

    <!-- Modal -->
    <AppModal v-model="showModal" :title="editing ? 'Редактировать объявление' : 'Новое объявление'">
      <form @submit.prevent="save" class="space-y-4">
        <div>
          <label class="label">Заголовок</label>
          <input v-model="form.title" type="text" class="input" required />
        </div>
        <div>
          <label class="label">Текст</label>
          <textarea v-model="form.content" rows="4" class="input resize-none" required />
        </div>
        <div class="flex items-center gap-3">
          <input v-model="form.is_pinned" type="checkbox" id="pinned" class="w-4 h-4 text-urpaq-600 rounded" />
          <label for="pinned" class="text-sm text-gray-700">Закрепить объявление</label>
        </div>
        <div class="flex gap-3 pt-2">
          <button type="submit" :disabled="saving" class="btn-primary flex-1">
            {{ saving ? 'Сохранение...' : editing ? 'Сохранить' : 'Создать' }}
          </button>
          <button type="button" @click="showModal = false" class="btn-secondary">Отмена</button>
        </div>
      </form>
    </AppModal>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ layout: 'dashboard', middleware: 'auth', meta: { roles: ['teacher', 'admin'] } })
import { useApi } from '~/composables/useApi'
import type { News } from '~/types'
import { MegaphoneIcon } from '@heroicons/vue/24/outline'

const { get, post, put, delete: del } = useApi()
const showModal = ref(false)
const editing = ref<News | null>(null)
const saving = ref(false)

const form = reactive({ title: '', content: '', is_pinned: false })

const { data, pending, refresh } = await useAsyncData('teacher-news', () =>
  get<{ items: News[] }>('/news/', { type: 'announcement', limit: 100 })
)

const news = computed(() => data.value?.items ?? [])

function openCreate() {
  editing.value = null
  Object.assign(form, { title: '', content: '', is_pinned: false })
  showModal.value = true
}

function editItem(item: News) {
  editing.value = item
  Object.assign(form, { title: item.title, content: item.content, is_pinned: item.is_pinned })
  showModal.value = true
}

async function save() {
  saving.value = true
  try {
    const payload = { ...form, type: 'announcement', published_at: new Date().toISOString() }
    if (editing.value) await put(`/news/${editing.value.id}`, payload)
    else await post('/news/', payload)
    showModal.value = false
    await refresh()
  } finally {
    saving.value = false
  }
}

async function deleteItem(id: number) {
  if (!confirm('Удалить объявление?')) return
  await del(`/news/${id}`)
  await refresh()
}

function formatDate(d: string) {
  return new Date(d).toLocaleDateString('ru-RU', { day: 'numeric', month: 'short', year: 'numeric' })
}

useHead({ title: 'Объявления — Digital Urpaq' })
</script>
