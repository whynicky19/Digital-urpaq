<template>
  <div>
    <div class="flex items-center justify-between mb-6">
      <h1 class="text-[22px] font-bold text-gray-900 tracking-tight">Управление контентом</h1>
      <button @click="openCreate" class="btn-primary btn-sm flex items-center gap-1.5">
        <PlusIcon class="w-4 h-4" /> Добавить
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
      <BookOpenIcon class="w-10 h-10 text-gray-300 mx-auto mb-3" />
      <p class="text-gray-400 text-[15px]">Материалов нет</p>
    </div>

    <div v-else class="space-y-2.5">
      <div v-for="item in filtered" :key="item.id"
        class="card flex items-center gap-4 hover:shadow-elevated transition-shadow">
        <div class="w-10 h-10 rounded-xl flex items-center justify-center shrink-0"
          :class="typeColors[item.type]?.bg ?? 'bg-gray-100'">
          <component :is="typeIconMap[item.type] ?? DocumentTextIcon" class="w-5 h-5"
            :class="typeColors[item.type]?.icon ?? 'text-gray-500'" />
        </div>
        <div class="flex-1 min-w-0">
          <div class="flex items-center gap-2 mb-0.5">
            <span class="badge text-[11px]" :class="typeColors[item.type]?.badge ?? 'badge-gray'">
              {{ typeLabel(item.type) }}
            </span>
            <span v-if="item.circle" class="text-[12px] text-gray-400">{{ item.circle.name }}</span>
          </div>
          <div class="font-medium text-[14px] text-gray-900 truncate">{{ item.title }}</div>
          <div v-if="item.description" class="text-[12px] text-gray-400 truncate">{{ item.description }}</div>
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

    <AppModal v-model="showModal" :title="editing ? 'Редактировать материал' : 'Новый материал'" size="lg">
      <form @submit.prevent="save" class="space-y-4">
        <div class="grid grid-cols-2 gap-3">
          <div>
            <label class="label">Заголовок *</label>
            <input v-model="form.title" type="text" class="input" required />
          </div>
          <div>
            <label class="label">Тип</label>
            <select v-model="form.type" class="input">
              <option value="text">Текст</option>
              <option value="link">Ссылка</option>
              <option value="file">Файл</option>
              <option value="homework">Домашнее задание</option>
            </select>
          </div>
        </div>
        <div>
          <label class="label">Кружок</label>
          <select v-model.number="form.circle_id" class="input">
            <option :value="null">Без кружка</option>
            <option v-for="c in circles" :key="c.id" :value="c.id">{{ c.name }}</option>
          </select>
        </div>
        <div>
          <label class="label">Описание</label>
          <input v-model="form.description" type="text" class="input" />
        </div>
        <div v-if="form.type === 'text' || form.type === 'homework'">
          <label class="label">Содержимое</label>
          <textarea v-model="form.content" rows="5" class="input resize-none" />
        </div>
        <div v-if="form.type === 'link'">
          <label class="label">URL</label>
          <input v-model="form.url" type="url" class="input" placeholder="https://..." />
        </div>
        <div v-if="form.type === 'file'">
          <label class="label">Файл</label>
          <input type="file" class="input" @change="handleFile" />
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
import type { Content } from '~/types'
import {
  PlusIcon, PencilIcon, TrashIcon, BookOpenIcon,
  DocumentTextIcon, LinkIcon, PaperClipIcon, PencilSquareIcon,
} from '@heroicons/vue/24/outline'

const { get, post, put, delete: del, upload } = useApi()
const typeFilter = ref('all')
const showModal = ref(false)
const editing = ref<Content | null>(null)
const saving = ref(false)
let fileToUpload: File | null = null

const typeFilters = [
  { value: 'all', label: 'Все' },
  { value: 'text', label: 'Текст' },
  { value: 'link', label: 'Ссылки' },
  { value: 'file', label: 'Файлы' },
  { value: 'homework', label: 'Д/З' },
]

const form = reactive({
  title: '', type: 'text', description: '', content: '', url: '',
  circle_id: null as number | null,
})

const { data, pending, refresh } = await useAsyncData('content-list', () =>
  get<{ items: Content[]; total: number }>('/content/', { limit: 200 })
)
const { data: circlesData } = await useAsyncData('circles-for-content', () =>
  get<{ items: any[] }>('/circles/', { limit: 200 })
)

const items = computed(() => data.value?.items ?? [])
const circles = computed(() => circlesData.value?.items ?? [])
const filtered = computed(() =>
  typeFilter.value === 'all' ? items.value : items.value.filter(i => i.type === typeFilter.value)
)

const typeIconMap: Record<string, any> = {
  text: DocumentTextIcon, link: LinkIcon, file: PaperClipIcon, homework: PencilSquareIcon,
}

const typeColors: Record<string, { bg: string; badge: string; icon: string }> = {
  text:     { bg: 'bg-blue-50',   badge: 'badge-blue',   icon: 'text-[#007aff]' },
  link:     { bg: 'bg-purple-50', badge: 'badge-purple', icon: 'text-purple-500' },
  file:     { bg: 'bg-green-50',  badge: 'badge-green',  icon: 'text-green-600' },
  homework: { bg: 'bg-amber-50',  badge: 'badge-yellow', icon: 'text-amber-600' },
}

function typeLabel(type: string) {
  return { text: 'Текст', link: 'Ссылка', file: 'Файл', homework: 'Д/З' }[type] ?? type
}

function openCreate() {
  editing.value = null
  Object.assign(form, { title: '', type: 'text', description: '', content: '', url: '', circle_id: null })
  showModal.value = true
}

function openEdit(item: Content) {
  editing.value = item
  Object.assign(form, {
    title: item.title, type: item.type, description: item.description ?? '',
    content: item.content ?? '', url: item.url ?? '', circle_id: item.circle_id ?? null,
  })
  showModal.value = true
}

function handleFile(e: Event) {
  fileToUpload = (e.target as HTMLInputElement).files?.[0] ?? null
}

async function save() {
  saving.value = true
  try {
    let fileUrl: string | undefined
    if (fileToUpload) {
      const fd = new FormData()
      fd.append('file', fileToUpload)
      const res = await upload('/content/upload', fd) as any
      fileUrl = res.url
    }
    const payload = { ...form, ...(fileUrl ? { file_url: fileUrl } : {}) }
    if (editing.value) await put(`/content/${editing.value.id}`, payload)
    else await post('/content/', payload)
    showModal.value = false
    await refresh()
  } finally {
    saving.value = false
  }
}

async function deleteItem(id: number) {
  if (!confirm('Удалить материал?')) return
  await del(`/content/${id}`)
  await refresh()
}

useHead({ title: 'Контент — Digital Urpaq' })
</script>
