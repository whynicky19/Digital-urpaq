<template>
  <div class="min-h-screen bg-gray-50 py-10">
    <div class="container mx-auto px-4 max-w-3xl">
      <NuxtLink to="/news" class="inline-flex items-center gap-2 text-urpaq-600 hover:text-urpaq-700 font-medium mb-6 transition-colors">
        <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"/></svg>
        Назад к новостям
      </NuxtLink>

      <div v-if="pending" class="card animate-pulse">
        <div class="h-64 bg-gray-200 rounded-xl mb-6" />
        <div class="h-8 bg-gray-200 rounded w-2/3 mb-4" />
        <div class="space-y-3">
          <div v-for="i in 6" :key="i" class="h-4 bg-gray-200 rounded" :class="i === 6 ? 'w-1/2' : 'w-full'" />
        </div>
      </div>

      <article v-else-if="news" class="card">
        <!-- Cover image -->
        <div v-if="news.image_url" class="h-64 rounded-xl overflow-hidden mb-6 -mx-0">
          <img :src="news.image_url" :alt="news.title" class="w-full h-full object-cover" />
        </div>

        <!-- Meta -->
        <div class="flex flex-wrap items-center gap-3 mb-4">
          <span
            class="badge text-xs"
            :class="{
              'bg-blue-100 text-blue-700': news.type === 'news',
              'bg-amber-100 text-amber-700': news.type === 'announcement',
              'bg-purple-100 text-purple-700': news.type === 'banner',
            }"
          >
            {{ typeLabel(news.type) }}
          </span>
          <span v-if="news.is_pinned" class="badge bg-gray-100 text-gray-600 text-xs">Закреплено</span>
          <span class="text-gray-400 text-sm">{{ formatDate(news.published_at) }}</span>
        </div>

        <h1 class="text-3xl font-bold text-gray-900 mb-6">{{ news.title }}</h1>

        <div class="prose prose-gray max-w-none text-gray-700 leading-relaxed whitespace-pre-wrap">
          {{ news.content }}
        </div>
      </article>

      <div v-else class="text-center py-20">
        <MagnifyingGlassIcon class="w-12 h-12 text-gray-300 mx-auto mb-3" />
        <p class="text-gray-500">Новость не найдена</p>
        <NuxtLink to="/news" class="btn-primary mt-4 inline-block">Все новости</NuxtLink>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useApi } from '~/composables/useApi'
import type { News } from '~/types'
import { MagnifyingGlassIcon } from '@heroicons/vue/24/outline'
const route = useRoute()
const { get } = useApi()

const { data: news, pending } = await useAsyncData(`news-${route.params.id}`, () =>
  get<News>(`/news/${route.params.id}`)
)

function formatDate(d: string) {
  return new Date(d).toLocaleDateString('ru-RU', { day: 'numeric', month: 'long', year: 'numeric' })
}

function typeLabel(type: string) {
  return { news: 'Новость', announcement: 'Объявление', banner: 'Баннер' }[type] ?? type
}

useHead({ title: computed(() => `${news.value?.title ?? 'Новость'} — Digital Urpaq`) })
</script>
