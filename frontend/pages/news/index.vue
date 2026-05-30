<template>
  <div class="min-h-screen bg-gray-50 py-10">
    <div class="container mx-auto px-4 max-w-6xl">
      <!-- Header -->
      <div class="mb-8">
        <h1 class="text-3xl font-bold text-gray-900 mb-2">Новости и объявления</h1>
        <p class="text-gray-500">Последние события Дворца школьников Digital Urpaq</p>
      </div>

      <!-- Tabs -->
      <div class="flex gap-2 mb-6 flex-wrap">
        <button
          v-for="tab in tabs"
          :key="tab.value"
          @click="activeTab = tab.value"
          class="px-4 py-2 rounded-full text-sm font-medium transition-all"
          :class="activeTab === tab.value
            ? 'bg-urpaq-600 text-white shadow-sm'
            : 'bg-white text-gray-600 hover:bg-gray-100 border border-gray-200'"
        >
          {{ tab.label }}
        </button>
      </div>

      <!-- Pinned Banner -->
      <div v-if="pinnedNews.length" class="mb-8">
        <div
          v-for="item in pinnedNews"
          :key="item.id"
          class="relative rounded-2xl overflow-hidden bg-gradient-to-br from-urpaq-600 to-urpaq-800 text-white p-8 mb-4"
        >
          <div class="absolute top-4 right-4">
            <span class="badge bg-white/20 text-white text-xs">Закреплено</span>
          </div>
          <div class="max-w-2xl">
            <span class="text-urpaq-200 text-sm mb-2 block">{{ formatDate(item.published_at) }}</span>
            <h2 class="text-2xl font-bold mb-3">{{ item.title }}</h2>
            <p class="text-urpaq-100 line-clamp-2">{{ item.excerpt || item.content }}</p>
            <NuxtLink :to="`/news/${item.id}`" class="mt-4 inline-flex items-center gap-2 text-white font-medium hover:gap-3 transition-all">
              Читать далее
              <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7"/></svg>
            </NuxtLink>
          </div>
        </div>
      </div>

      <!-- News grid -->
      <div v-if="pending" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        <div v-for="i in 6" :key="i" class="card animate-pulse">
          <div class="h-48 bg-gray-200 rounded-xl mb-4" />
          <div class="h-4 bg-gray-200 rounded w-1/3 mb-3" />
          <div class="h-6 bg-gray-200 rounded w-3/4 mb-2" />
          <div class="h-4 bg-gray-200 rounded w-full" />
        </div>
      </div>

      <div v-else-if="!filteredNews.length" class="text-center py-20">
        <NewspaperIcon class="w-12 h-12 text-gray-300 mx-auto mb-3" />
        <p class="text-gray-500">Новостей пока нет</p>
      </div>

      <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        <NewsCard
          v-for="item in filteredNews"
          :key="item.id"
          :news="item"
        />
      </div>

      <!-- Pagination -->
      <div v-if="totalPages > 1" class="flex justify-center gap-2 mt-10">
        <button
          v-for="p in totalPages"
          :key="p"
          @click="page = p"
          class="w-10 h-10 rounded-full text-sm font-medium transition-all"
          :class="page === p ? 'bg-urpaq-600 text-white' : 'bg-white text-gray-600 hover:bg-gray-100 border border-gray-200'"
        >{{ p }}</button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useApi } from '~/composables/useApi'
import type { News } from '~/types'
import { NewspaperIcon } from '@heroicons/vue/24/outline'
const { get } = useApi()

const activeTab = ref<'all' | 'news' | 'announcement' | 'banner'>('all')
const page = ref(1)
const pageSize = 9

const tabs = [
  { value: 'all', label: 'Все' },
  { value: 'news', label: 'Новости' },
  { value: 'announcement', label: 'Объявления' },
  { value: 'banner', label: 'Баннеры' },
]

const { data, pending } = await useAsyncData('news-list', () =>
  get<{ items: News[]; total: number }>('/news/', { limit: 100 })
)

const allNews = computed(() => data.value?.items ?? [])
const pinnedNews = computed(() => allNews.value.filter(n => n.is_pinned && n.type === 'banner').slice(0, 1))
const filteredNews = computed(() => {
  let items = allNews.value.filter(n => !n.is_pinned || n.type !== 'banner')
  if (activeTab.value !== 'all') items = items.filter(n => n.type === activeTab.value)
  const start = (page.value - 1) * pageSize
  return items.slice(start, start + pageSize)
})
const totalPages = computed(() => {
  let items = allNews.value.filter(n => !n.is_pinned || n.type !== 'banner')
  if (activeTab.value !== 'all') items = items.filter(n => n.type === activeTab.value)
  return Math.ceil(items.length / pageSize)
})

function formatDate(d: string) {
  return new Date(d).toLocaleDateString('ru-RU', { day: 'numeric', month: 'long', year: 'numeric' })
}

watch(activeTab, () => { page.value = 1 })

useHead({ title: 'Новости — Digital Urpaq' })
</script>
