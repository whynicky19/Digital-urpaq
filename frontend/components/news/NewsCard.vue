<template>
  <NuxtLink :to="`/news/${news.id}`" class="card-hover block p-5 group">
    <div v-if="news.image_url" class="h-40 rounded-2xl overflow-hidden mb-4 -mx-0">
      <img :src="news.image_url" :alt="news.title" class="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500" />
    </div>
    <div class="flex items-center gap-2 mb-2.5 flex-wrap">
      <span class="badge text-[11px]" :class="typeClass">{{ typeLabel }}</span>
      <span v-if="news.is_pinned"
        class="flex items-center gap-1 badge badge-yellow text-[11px]">
        <BookmarkIcon class="w-3 h-3" /> Закреплено
      </span>
      <span class="text-[12px] text-gray-400">{{ formatDate(news.published_at) }}</span>
    </div>
    <h3 class="font-semibold text-[15px] text-gray-900 leading-snug mb-1.5 group-hover:text-[#007aff] transition-colors line-clamp-2">
      {{ news.title }}
    </h3>
    <p class="text-[13px] text-gray-400 line-clamp-2 leading-snug">{{ news.content }}</p>
  </NuxtLink>
</template>

<script setup lang="ts">
import { BookmarkIcon } from '@heroicons/vue/24/solid'
import type { News } from '~/types'

const props = defineProps<{ news: News }>()

const typeClass = computed(() => ({
  news: 'badge-blue', announcement: 'badge-yellow', banner: 'badge-purple',
}[props.news.type] ?? 'badge-gray'))

const typeLabel = computed(() => ({
  news: 'Новость', announcement: 'Объявление', banner: 'Баннер',
}[props.news.type] ?? props.news.type))

function formatDate(d: string) {
  return new Date(d).toLocaleDateString('ru-RU', { day: 'numeric', month: 'short' })
}
</script>
