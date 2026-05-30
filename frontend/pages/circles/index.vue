<template>
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
    <!-- Header -->
    <div class="mb-8">
      <h1 class="text-[32px] font-bold text-gray-900 tracking-tight">Кружки и секции</h1>
      <p class="text-[16px] text-gray-400 mt-1.5">Найди занятие по душе — от технологий до искусства</p>
    </div>

    <!-- Direction chips -->
    <div class="flex gap-2 flex-wrap mb-6">
      <button v-for="d in directionChips" :key="d.value"
        @click="toggleDirection(d.value)"
        class="flex items-center gap-1.5 badge text-[13px] cursor-pointer transition-all duration-150"
        :class="filters.direction === d.value ? 'bg-[#007aff] text-white' : 'badge-gray hover:bg-gray-200'">
        <component :is="d.icon" class="w-3.5 h-3.5" />
        {{ d.label }}
      </button>
    </div>

    <!-- Search + filters -->
    <div class="card p-4 mb-6">
      <div class="flex flex-wrap gap-3">
        <div class="flex-1 min-w-[200px] relative">
          <MagnifyingGlassIcon class="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
          <input v-model="filters.search" class="input pl-9 text-[14px]"
            placeholder="Поиск..." @input="debouncedFetch" />
        </div>
        <select v-model="filters.status" class="input text-[14px] w-44" @change="filters.page=1; fetchData()">
          <option value="">Все статусы</option>
          <option value="open">Набор открыт</option>
          <option value="closed">Набор закрыт</option>
          <option value="paused">Приостановлен</option>
        </select>
        <div class="relative">
          <input v-model.number="filters.age" class="input text-[14px] w-32"
            type="number" placeholder="Возраст" min="4" max="25" @change="filters.page=1; fetchData()" />
        </div>
        <button v-if="hasFilters" @click="clearFilters"
          class="btn-ghost btn-sm flex items-center gap-1.5 text-gray-400">
          <XMarkIcon class="w-3.5 h-3.5" /> Сбросить
        </button>
      </div>
    </div>

    <!-- Info -->
    <div class="flex items-center justify-between mb-5">
      <p class="text-[13px] text-gray-400">
        Найдено: <span class="font-semibold text-gray-700">{{ total }}</span>
      </p>
    </div>

    <!-- Skeleton -->
    <div v-if="loading" class="grid sm:grid-cols-2 lg:grid-cols-3 gap-5">
      <div v-for="i in 9" :key="i" class="skeleton h-[260px]" />
    </div>

    <!-- Empty -->
    <div v-else-if="!circles.length" class="card text-center py-20">
      <MagnifyingGlassIcon class="w-10 h-10 text-gray-300 mx-auto mb-3" />
      <h3 class="text-[17px] font-semibold text-gray-900 mb-1">Ничего не найдено</h3>
      <p class="text-gray-400 text-[14px]">Попробуй другие параметры поиска</p>
      <button @click="clearFilters" class="btn-secondary btn-sm mt-4">Сбросить фильтры</button>
    </div>

    <!-- Grid -->
    <div v-else class="grid sm:grid-cols-2 lg:grid-cols-3 gap-5">
      <CircleCard v-for="circle in circles" :key="circle.id" :circle="circle" />
    </div>

    <!-- Pagination -->
    <div v-if="totalPages > 1" class="flex items-center justify-center gap-1.5 mt-10">
      <button @click="changePage(filters.page - 1)" :disabled="filters.page <= 1"
        class="btn-ghost btn-sm disabled:opacity-30">
        <ChevronLeftIcon class="w-4 h-4" />
      </button>
      <button v-for="p in visiblePages" :key="p" @click="changePage(p)"
        class="w-9 h-9 rounded-xl text-[13px] font-semibold transition-all"
        :class="p === filters.page
          ? 'bg-[#007aff] text-white shadow-blue'
          : 'text-gray-600 hover:bg-gray-100'">
        {{ p }}
      </button>
      <button @click="changePage(filters.page + 1)" :disabled="filters.page >= totalPages"
        class="btn-ghost btn-sm disabled:opacity-30">
        <ChevronRightIcon class="w-4 h-4" />
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useApi } from '~/composables/useApi'
import {
  MagnifyingGlassIcon, XMarkIcon, ChevronLeftIcon, ChevronRightIcon,
  ComputerDesktopIcon, SparklesIcon, BoltIcon, BeakerIcon,
  LanguageIcon, PaintBrushIcon, MusicalNoteIcon, GlobeAltIcon,
} from '@heroicons/vue/24/outline'
import type { Circle } from '~/types'

const route = useRoute()
const router = useRouter()
const api = useApi()

const circles = ref<Circle[]>([])
const total = ref(0)
const totalPages = ref(1)
const loading = ref(true)

const filters = reactive({
  search: (route.query.search as string) || '',
  direction: (route.query.direction as string) || '',
  status: (route.query.status as string) || '',
  age: route.query.age ? Number(route.query.age) : ('' as any),
  page: route.query.page ? Number(route.query.page) : 1,
})

const directionChips = [
  { value: 'technical', label: 'Технический', icon: ComputerDesktopIcon },
  { value: 'creative',  label: 'Творческий',  icon: SparklesIcon },
  { value: 'sports',    label: 'Спортивный',   icon: BoltIcon },
  { value: 'science',   label: 'Научный',      icon: BeakerIcon },
  { value: 'languages', label: 'Языки',        icon: LanguageIcon },
  { value: 'art',       label: 'Искусство',    icon: PaintBrushIcon },
  { value: 'music',     label: 'Музыка',       icon: MusicalNoteIcon },
]

const hasFilters = computed(() => filters.search || filters.direction || filters.status || filters.age)

const visiblePages = computed(() => {
  const pages: number[] = []
  const start = Math.max(1, filters.page - 2)
  const end = Math.min(totalPages.value, start + 4)
  for (let i = start; i <= end; i++) pages.push(i)
  return pages
})

function toggleDirection(val: string) {
  filters.direction = filters.direction === val ? '' : val
  filters.page = 1
  fetchData()
}

async function fetchData() {
  loading.value = true
  try {
    const data = await api.get<any>('/circles/', {
      page: filters.page,
      size: 12,
      search: filters.search || undefined,
      direction: filters.direction || undefined,
      status: filters.status || undefined,
      age: filters.age || undefined,
    })
    circles.value = data.items
    total.value = data.total
    totalPages.value = data.pages

    await router.replace({
      query: {
        ...(filters.search && { search: filters.search }),
        ...(filters.direction && { direction: filters.direction }),
        ...(filters.status && { status: filters.status }),
        ...(filters.age && { age: String(filters.age) }),
        ...(filters.page > 1 && { page: String(filters.page) }),
      },
    })
  } finally {
    loading.value = false
  }
}

function changePage(p: number) {
  filters.page = p
  fetchData()
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

function clearFilters() {
  filters.search = ''
  filters.direction = ''
  filters.status = ''
  filters.age = ''
  filters.page = 1
  fetchData()
}

let debounceTimer: any
function debouncedFetch() {
  clearTimeout(debounceTimer)
  debounceTimer = setTimeout(() => { filters.page = 1; fetchData() }, 380)
}

onMounted(fetchData)
useHead({ title: 'Кружки — Digital Urpaq' })
</script>
