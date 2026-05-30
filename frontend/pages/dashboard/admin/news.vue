<template>
  <div>
    <div class="flex items-center justify-between mb-6">
      <h1 class="text-[22px] font-bold text-gray-900 tracking-tight">Управление новостями</h1>
      <button @click="openCreate" class="btn-primary btn-sm flex items-center gap-1.5">
        <PlusIcon class="w-4 h-4" /> Создать
      </button>
    </div>

    <div class="flex flex-wrap gap-2 mb-5">
      <button v-for="t in typeFilters" :key="t.value" @click="typeFilter = t.value"
        class="px-4 py-2 rounded-xl text-[13px] font-semibold transition-all"
        :class="typeFilter === t.value ? 'bg-[#007aff] text-white' : 'bg-white text-gray-500 hover:bg-gray-100 border border-gray-200'">
        {{ t.label }}
      </button>
    </div>

    <div v-if="pending" class="space-y-3">
      <div v-for="i in 4" :key="i" class="skeleton h-16" />
    </div>

    <div v-else-if="!filtered.length" class="card text-center py-16">
      <NewspaperIcon class="w-10 h-10 text-gray-300 mx-auto mb-3" />
      <p class="text-gray-400 text-[15px]">Новостей нет</p>
    </div>

    <div v-else class="space-y-2.5">
      <div v-for="item in filtered" :key="item.id"
        class="card flex items-center gap-4 hover:shadow-elevated transition-shadow">
        <div class="flex-1 min-w-0">
          <div class="flex items-center gap-2 mb-1">
            <span class="badge text-[11px]" :class="typeClass(item.type)">{{ typeLabel(item.type) }}</span>
            <span class="text-[12px] text-gray-400">{{ formatDate(item.published_at) }}</span>
          </div>
          <div class="font-medium text-[14px] text-gray-900 truncate">{{ item.title }}</div>
          <div class="text-[12px] text-gray-400 truncate">{{ item.content?.slice(0, 80) }}</div>
        </div>
        <div class="flex gap-1 shrink-0">
          <button @click="openEdit(item)"
            class="w-8 h-8 flex items-center justify-center rounded-xl hover:bg-gray-100 text-gray-400 hover:text-gray-700 transition-colors">
            <PencilIcon class="w-4 h-4" />
          </button>
          <button @click="deleteItem(item.id)"
            class="w-8 h-8 flex items-center justify-center rounded-xl hover:bg-red-50 text-gray-400 hover:text-red-500 transition-colors">
            <TrashIcon class="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>

    <AppModal v-model="showModal" :title="editing ? 'Редактировать' : 'Создать запись'" size="lg">
      <form @submit.prevent="save" class="space-y-4">
        <div class="grid grid-cols-2 gap-3">
          <div>
            <label class="label">Заголовок *</label>
            <input v-model="form.title" type="text" class="input" required />
          </div>
          <div>
            <label class="label">Тип</label>
            <select v-model="form.type" class="input">
              <option value="news">Новость</option>
              <option value="announcement">Объявление</option>
              <option value="banner">Баннер</option>
            </select>
          </div>
        </div>
        <div>
          <label class="label">Содержание *</label>
          <textarea v-model="form.content" rows="5" class="input resize-none" required />
        </div>
        <div>
          <label class="label">URL изображения</label>
          <input v-model="form.image_url" type="url" class="input" placeholder="https://..." />
        </div>
        <div>
          <label class="label">Дата публикации</label>
          <input v-model="form.published_at" type="datetime-local" class="input" />
        </div>
        <div class="flex items-center gap-3">
          <input v-model="form.is_pinned" type="checkbox" id="pinned2" class="w-4 h-4 rounded" />
          <label for="pinned2" class="text-[14px] text-gray-700">Закрепить</label>
        </div>
        <div class="flex gap-2.5 pt-1">
          <button type="submit" :disabled="saving" class="btn-primary flex-1">
            {{ saving ? 'Сохранение...' : editing ? 'Сохранить' : 'Создать' }}
          </button>
          <button type="button" @click="showModal = false" class="btn-ghost">Отмена</button>
        </div>
      </form>
    </AppModal>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ layout: 'dashboard', middleware: 'auth' })
import { useApi } from '~/composables/useApi'
import type { News } from '~/types'
import { PlusIcon, PencilIcon, TrashIcon, NewspaperIcon } from '@heroicons/vue/24/outline'

const { get, post, put, delete: del } = useApi()
const typeFilter = ref('all')
const showModal = ref(false)
const editing = ref<News | null>(null)
const saving = ref(false)

const typeFilters = [
  { value: 'all', label: 'Все' },
  { value: 'news', label: 'Новости' },
  { value: 'announcement', label: 'Объявления' },
  { value: 'banner', label: 'Баннеры' },
]

const form = reactive({
  title: '', type: 'news', content: '', image_url: '',
  published_at: new Date().toISOString().slice(0, 16), is_pinned: false,
})

const { data, pending, refresh } = await useAsyncData('admin-news', () =>
  get<{ items: News[]; total: number }>('/news/', { limit: 200 })
)

const items = computed(() => data.value?.items ?? [])
const filtered = computed(() =>
  typeFilter.value === 'all' ? items.value : items.value.filter(i => i.type === typeFilter.value)
)

function typeClass(type: string) {
  return { news: 'badge-blue', announcement: 'badge-yellow', banner: 'badge-purple' }[type] ?? 'badge-gray'
}
function typeLabel(type: string) {
  return { news: 'Новость', announcement: 'Объявление', banner: 'Баннер' }[type] ?? type
}
function formatDate(d: string) {
  return new Date(d).toLocaleDateString('ru-RU', { day: 'numeric', month: 'short', year: 'numeric' })
}

function openCreate() {
  editing.value = null
  Object.assign(form, {
    title: '', type: 'news', content: '', image_url: '',
    published_at: new Date().toISOString().slice(0, 16), is_pinned: false,
  })
  showModal.value = true
}

function openEdit(item: News) {
  editing.value = item
  Object.assign(form, {
    title: item.title, type: item.type, content: item.content,
    image_url: item.image_url ?? '',
    published_at: item.published_at?.slice(0, 16) ?? new Date().toISOString().slice(0, 16),
    is_pinned: item.is_pinned,
  })
  showModal.value = true
}

async function save() {
  saving.value = true
  try {
    const payload = { ...form, published_at: new Date(form.published_at).toISOString() }
    if (editing.value) await put(`/news/${editing.value.id}`, payload)
    else await post('/news/', payload)
    showModal.value = false
    await refresh()
  } finally {
    saving.value = false
  }
}

async function deleteItem(id: number) {
  if (!confirm('Удалить запись?')) return
  await del(`/news/${id}`)
  await refresh()
}

useHead({ title: 'Новости — Digital Urpaq' })
</script>
