<template>
  <div>
    <!-- Greeting -->
    <div class="mb-7">
      <h1 class="text-[22px] font-bold text-gray-900 tracking-tight">
        {{ greeting }}, {{ firstName }}
      </h1>
      <p class="text-[14px] text-gray-400 mt-0.5">{{ today }}</p>
    </div>

    <!-- Stats row -->
    <div class="grid grid-cols-2 sm:grid-cols-4 gap-3 mb-6">
      <div v-for="stat in stats" :key="stat.label"
        class="card flex flex-col gap-1 p-4">
        <div class="w-9 h-9 rounded-2xl flex items-center justify-center mb-2" :class="stat.color">
          <component :is="stat.icon" class="w-5 h-5" :class="stat.iconColor" />
        </div>
        <p class="text-[22px] font-bold text-gray-900 tracking-tight leading-none">{{ stat.value }}</p>
        <p class="text-[12px] text-gray-400">{{ stat.label }}</p>
      </div>
    </div>

    <!-- Recent applications -->
    <div v-if="recentApps.length" class="card mb-5">
      <div class="flex items-center justify-between mb-4">
        <h2 class="text-[15px] font-semibold text-gray-900">Последние заявки</h2>
        <NuxtLink :to="auth.isAdmin ? '/dashboard/admin/applications' : '/dashboard/applications'"
          class="text-[13px] text-[#007aff] font-medium hover:opacity-70 transition-opacity">
          Все заявки
        </NuxtLink>
      </div>
      <div class="space-y-2">
        <div v-for="app in recentApps" :key="app.id"
          class="flex items-center gap-3 py-2.5 px-3 rounded-xl hover:bg-gray-50 transition-colors">
          <div class="w-2 h-2 rounded-full flex-shrink-0" :class="dotClass(app.status)" />
          <div class="flex-1 min-w-0">
            <p class="text-[14px] font-medium text-gray-800 truncate">{{ app.student_name }}</p>
            <p class="text-[12px] text-gray-400 truncate">{{ app.circle?.name }}</p>
          </div>
          <span class="badge text-[11px]" :class="statusClass(app.status)">{{ statusLabel(app.status) }}</span>
        </div>
      </div>
    </div>

    <!-- Quick links -->
    <div class="card">
      <h2 class="text-[15px] font-semibold text-gray-900 mb-3">Быстрые действия</h2>
      <div class="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
        <NuxtLink v-for="link in quickLinks" :key="link.to" :to="link.to"
          class="flex flex-col items-center gap-2 p-3.5 rounded-2xl text-center transition-all hover:-translate-y-0.5"
          :class="link.bg">
          <component :is="link.icon" class="w-5 h-5" :class="link.color" />
          <span class="text-[12px] font-semibold" :class="link.color">{{ link.label }}</span>
        </NuxtLink>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ layout: 'dashboard', middleware: 'auth' })
import { useAuthStore } from '~/stores/auth'
import { useApi } from '~/composables/useApi'
import {
  AcademicCapIcon, ClipboardDocumentListIcon, BookOpenIcon,
  UsersIcon, NewspaperIcon, Cog6ToothIcon, CalendarIcon, UserIcon,
} from '@heroicons/vue/24/outline'


const auth = useAuthStore()
const api = useApi()

const recentApps = ref<any[]>([])
const circleCount = ref(0)
const appCount = ref(0)

const firstName = computed(() => auth.user?.full_name?.split(' ')[0] || '')

const greeting = computed(() => {
  const h = new Date().getHours()
  if (h < 6) return 'Доброй ночи'
  if (h < 12) return 'Доброе утро'
  if (h < 17) return 'Добрый день'
  return 'Добрый вечер'
})

const today = computed(() =>
  new Date().toLocaleDateString('ru-RU', { weekday: 'long', day: 'numeric', month: 'long' })
)

const stats = computed(() => {
  const base = [
    { label: 'Кружков', value: circleCount.value, icon: AcademicCapIcon, color: 'bg-blue-50', iconColor: 'text-[#007aff]' },
    { label: 'Заявок', value: appCount.value, icon: ClipboardDocumentListIcon, color: 'bg-purple-50', iconColor: 'text-purple-500' },
  ]
  return base
})

const quickLinks = computed(() => {
  if (auth.isAdmin) return [
    { to: '/dashboard/admin/circles', label: 'Кружки', icon: AcademicCapIcon, bg: 'bg-blue-50 hover:bg-blue-100', color: 'text-[#007aff]' },
    { to: '/dashboard/admin/applications', label: 'Заявки', icon: ClipboardDocumentListIcon, bg: 'bg-purple-50 hover:bg-purple-100', color: 'text-purple-500' },
    { to: '/dashboard/admin/users', label: 'Пользователи', icon: UsersIcon, bg: 'bg-green-50 hover:bg-green-100', color: 'text-green-600' },
    { to: '/dashboard/admin/news', label: 'Новости', icon: NewspaperIcon, bg: 'bg-orange-50 hover:bg-orange-100', color: 'text-orange-500' },
  ]
  if (auth.isTeacher) return [
    { to: '/dashboard/students', label: 'Ученики', icon: UsersIcon, bg: 'bg-blue-50 hover:bg-blue-100', color: 'text-[#007aff]' },
    { to: '/dashboard/profile', label: 'Профиль', icon: UserIcon, bg: 'bg-gray-100 hover:bg-gray-200', color: 'text-gray-600' },
  ]
  return [
    { to: '/circles', label: 'Кружки', icon: AcademicCapIcon, bg: 'bg-blue-50 hover:bg-blue-100', color: 'text-[#007aff]' },
    { to: '/dashboard/applications', label: 'Заявки', icon: ClipboardDocumentListIcon, bg: 'bg-purple-50 hover:bg-purple-100', color: 'text-purple-500' },
    { to: '/dashboard/schedule', label: 'Расписание', icon: CalendarIcon, bg: 'bg-green-50 hover:bg-green-100', color: 'text-green-600' },
    { to: '/dashboard/materials', label: 'Материалы', icon: BookOpenIcon, bg: 'bg-orange-50 hover:bg-orange-100', color: 'text-orange-500' },
  ]
})

function dotClass(s: string) {
  return { new: 'bg-blue-400', pending: 'bg-amber-400', approved: 'bg-green-400', rejected: 'bg-red-400' }[s] ?? 'bg-gray-300'
}
function statusClass(s: string) {
  return { new: 'badge-blue', pending: 'badge-yellow', approved: 'badge-green', rejected: 'badge-red' }[s] ?? 'badge-gray'
}
function statusLabel(s: string) {
  return { new: 'Новая', pending: 'Ожидание', approved: 'Одобрена', rejected: 'Отклонена' }[s] ?? s
}

onMounted(async () => {
  try {
    const appsData = await api.get<any>('/applications/', { page: 1, size: 5 })
    recentApps.value = appsData.items?.slice(0, 4) ?? []
    appCount.value = appsData.total

    const circlesData = await api.get<any>('/circles/', { size: 1 })
    circleCount.value = circlesData.total
  } catch {}
})

useHead({ title: 'Личный кабинет — Digital Urpaq' })
</script>
