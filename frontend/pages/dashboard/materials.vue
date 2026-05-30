<template>
  <div>
    <h1 class="text-2xl font-bold text-gray-900 mb-6">Учебные материалы</h1>

    <!-- Circle filter -->
    <div class="flex flex-wrap gap-2 mb-6">
      <button
        v-for="c in circleOptions" :key="c.value"
        @click="selectedCircle = c.value"
        class="px-4 py-2 rounded-full text-sm font-medium transition-all"
        :class="selectedCircle === c.value
          ? 'bg-urpaq-600 text-white'
          : 'bg-white text-gray-600 hover:bg-gray-100 border border-gray-200'"
      >{{ c.label }}</button>
    </div>

    <div v-if="pending" class="grid grid-cols-1 md:grid-cols-2 gap-4">
      <div v-for="i in 4" :key="i" class="card animate-pulse">
        <div class="h-5 bg-gray-200 rounded w-2/3 mb-3" />
        <div class="h-4 bg-gray-200 rounded w-1/2" />
      </div>
    </div>

    <div v-else-if="!filtered.length" class="card text-center py-16">
      <BookOpenIcon class="w-12 h-12 text-gray-300 mx-auto mb-3" />
      <p class="text-gray-500">Материалов пока нет</p>
    </div>

    <div v-else class="grid grid-cols-1 md:grid-cols-2 gap-4">
      <div
        v-for="item in filtered" :key="item.id"
        class="card hover:shadow-md transition-shadow"
      >
        <div class="flex items-start gap-4">
          <div class="w-12 h-12 rounded-xl flex items-center justify-center text-2xl shrink-0"
            :class="typeColors[item.type]?.bg ?? 'bg-gray-100'">
            <component :is="typeIcon(item.type)" class="w-6 h-6" />
          </div>
          <div class="flex-1 min-w-0">
            <div class="flex items-center gap-2 mb-1">
              <span class="badge text-xs" :class="typeColors[item.type]?.badge ?? 'bg-gray-100 text-gray-600'">
                {{ typeLabel(item.type) }}
              </span>
              <span v-if="item.circle" class="text-xs text-gray-400">{{ item.circle.name }}</span>
            </div>
            <h3 class="font-semibold text-gray-900 truncate">{{ item.title }}</h3>
            <p v-if="item.description" class="text-sm text-gray-500 line-clamp-2 mt-1">{{ item.description }}</p>
            <div class="flex items-center gap-3 mt-3">
              <span class="text-xs text-gray-400">{{ formatDate(item.created_at) }}</span>
              <a
                v-if="item.type === 'link' && item.url"
                :href="item.url" target="_blank"
                class="text-urpaq-600 text-sm font-medium hover:underline"
              >Открыть ссылку →</a>
              <a
                v-else-if="item.file_url"
                :href="item.file_url" target="_blank"
                class="text-urpaq-600 text-sm font-medium hover:underline"
              >Скачать файл →</a>
            </div>
          </div>
        </div>
        <div v-if="item.type === 'text' && item.content" class="mt-4 pt-4 border-t border-gray-100 text-sm text-gray-600 line-clamp-3">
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
import { BookOpenIcon } from '@heroicons/vue/24/outline'

const { get } = useApi()
const selectedCircle = ref('all')

const { data, pending } = await useAsyncData('my-materials', () =>
  get<{ items: Content[]; total: number }>('/content/')
)

const items = computed(() => data.value?.items ?? [])

const circleOptions = computed(() => {
  const circles = new Map<number, string>()
  items.value.forEach(i => { if (i.circle) circles.set(i.circle.id, i.circle.name) })
  return [{ value: 'all', label: 'Все кружки' }, ...Array.from(circles.entries()).map(([v, l]) => ({ value: String(v), label: l }))]
})

const filtered = computed(() =>
  selectedCircle.value === 'all'
    ? items.value
    : items.value.filter(i => i.circle_id === Number(selectedCircle.value))
)

const typeColors: Record<string, { bg: string; badge: string }> = {
  text: { bg: 'bg-blue-50', badge: 'bg-blue-100 text-blue-700' },
  link: { bg: 'bg-purple-50', badge: 'bg-purple-100 text-purple-700' },
  file: { bg: 'bg-green-50', badge: 'bg-green-100 text-green-700' },
  homework: { bg: 'bg-amber-50', badge: 'bg-amber-100 text-amber-700' },
}

function typeIcon(type: string) {
  const iconMap: Record<string, any> = { text: DocumentTextIcon, link: LinkIcon, file: PaperClipIcon, homework: PencilSquareIcon }
  return iconMap[type] ?? DocumentTextIcon
}

function typeLabel(type: string) {
  return { text: 'Текст', link: 'Ссылка', file: 'Файл', homework: 'Д/З' }[type] ?? type
}

function formatDate(d: string) {
  return new Date(d).toLocaleDateString('ru-RU', { day: 'numeric', month: 'short' })
}

useHead({ title: 'Материалы — Digital Urpaq' })
</script>
