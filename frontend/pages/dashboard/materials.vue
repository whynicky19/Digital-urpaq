<template>
  <div>
    <h1 class="text-[22px] font-bold text-gray-900 tracking-tight mb-6">Учебные материалы</h1>

    <div class="flex flex-wrap gap-2 mb-5">
      <button v-for="c in circleOptions" :key="c.value"
        @click="selectedCircle = c.value"
        class="px-4 py-2 rounded-xl text-[13px] font-semibold transition-all"
        :class="selectedCircle === c.value
          ? 'bg-[#007aff] text-white'
          : 'bg-white text-gray-500 hover:bg-gray-100 border border-gray-200'">
        {{ c.label }}
      </button>
    </div>

    <div v-if="loading" class="grid grid-cols-1 md:grid-cols-2 gap-4">
      <div v-for="i in 4" :key="i" class="skeleton h-24" />
    </div>

    <div v-else-if="!filtered.length" class="card text-center py-16">
      <BookOpenIcon class="w-10 h-10 text-gray-300 mx-auto mb-3" />
      <p class="text-gray-400">Материалов пока нет</p>
    </div>

    <div v-else class="grid grid-cols-1 md:grid-cols-2 gap-4">
      <div v-for="item in filtered" :key="item.id" class="card hover:shadow-elevated transition-shadow">
        <div class="flex items-start gap-3">
          <div class="w-10 h-10 rounded-xl flex items-center justify-center shrink-0"
            :class="typeColors[item.type]?.bg ?? 'bg-gray-100'">
            <component :is="typeIconMap[item.type] ?? DocumentTextIcon" class="w-5 h-5"
              :class="typeColors[item.type]?.icon ?? 'text-gray-500'" />
          </div>
          <div class="flex-1 min-w-0">
            <div class="flex items-center gap-2 mb-1">
              <span class="badge text-[11px]" :class="typeColors[item.type]?.badge ?? 'badge-gray'">
                {{ typeLabel(item.type) }}
              </span>
              <span v-if="item.circle" class="text-[12px] text-gray-400">{{ item.circle.name }}</span>
            </div>
            <h3 class="font-semibold text-[14px] text-gray-900 truncate">{{ item.title }}</h3>
            <p v-if="item.description" class="text-[13px] text-gray-400 line-clamp-2 mt-0.5">{{ item.description }}</p>
            <div class="flex items-center gap-3 mt-2">
              <span class="text-[12px] text-gray-400">{{ formatDate(item.created_at) }}</span>
              <a v-if="item.type === 'link' && item.url" :href="item.url" target="_blank"
                class="text-[#007aff] text-[13px] font-medium hover:underline">Открыть →</a>
              <a v-else-if="item.file_url" :href="item.file_url" target="_blank"
                class="text-[#007aff] text-[13px] font-medium hover:underline">Скачать →</a>
            </div>
          </div>
        </div>
        <div v-if="item.type === 'text' && item.content"
          class="mt-3 pt-3 border-t text-[13px] text-gray-500 line-clamp-3"
          style="border-color:rgba(60,60,67,0.1)">
          {{ item.content }}
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ layout: 'dashboard', middleware: 'auth' })
import { useApi } from '~/composables/useApi'
import type { Content } from '~/types'
import {
  BookOpenIcon, DocumentTextIcon, LinkIcon, PaperClipIcon, PencilSquareIcon,
} from '@heroicons/vue/24/outline'

const { get } = useApi()
const selectedCircle = ref('all')
const items = ref<Content[]>([])
const loading = ref(true)

const typeIconMap: Record<string, any> = {
  text: DocumentTextIcon,
  link: LinkIcon,
  file: PaperClipIcon,
  homework: PencilSquareIcon,
}

const typeColors: Record<string, { bg: string; badge: string; icon: string }> = {
  text:     { bg: 'bg-blue-50',   badge: 'badge-blue',   icon: 'text-[#007aff]' },
  link:     { bg: 'bg-purple-50', badge: 'badge-purple', icon: 'text-purple-500' },
  file:     { bg: 'bg-green-50',  badge: 'badge-green',  icon: 'text-green-600' },
  homework: { bg: 'bg-amber-50',  badge: 'badge-yellow', icon: 'text-amber-600' },
}

const circleOptions = computed(() => {
  const circles = new Map<number, string>()
  items.value.forEach(i => { if (i.circle) circles.set(i.circle.id, i.circle.name) })
  return [
    { value: 'all', label: 'Все кружки' },
    ...Array.from(circles.entries()).map(([v, l]) => ({ value: String(v), label: l })),
  ]
})

const filtered = computed(() =>
  selectedCircle.value === 'all'
    ? items.value
    : items.value.filter(i => i.circle_id === Number(selectedCircle.value))
)

function typeLabel(type: string) {
  return { text: 'Текст', link: 'Ссылка', file: 'Файл', homework: 'Д/З' }[type] ?? type
}

function formatDate(d: string) {
  return new Date(d).toLocaleDateString('ru-RU', { day: 'numeric', month: 'short' })
}

onMounted(async () => {
  try {
    const data = await get<{ items: Content[] }>('/content/')
    items.value = data.items ?? []
  } catch (e) {
    console.error('Failed to load materials:', e)
  } finally {
    loading.value = false
  }
})

useHead({ title: 'Материалы — Digital Urpaq' })
</script>
