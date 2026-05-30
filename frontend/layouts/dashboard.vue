<template>
  <div class="min-h-screen" style="background:#f2f2f7">
    <!-- Top bar -->
    <header class="sticky top-0 z-50 glass border-b" style="border-color:rgba(60,60,67,0.1)">
      <div class="flex items-center justify-between h-[52px] px-4 sm:px-6">
        <div class="flex items-center gap-3">
          <button @click="sidebarOpen = !sidebarOpen"
            class="lg:hidden p-2 rounded-xl text-gray-600 hover:bg-black/5 transition-colors">
            <Bars3Icon class="w-5 h-5" />
          </button>
          <NuxtLink to="/" class="flex items-center gap-2">
            <div class="w-7 h-7 rounded-[9px] bg-[#007aff] flex items-center justify-center">
              <span class="text-white font-bold text-[11px]">U</span>
            </div>
            <span class="font-bold text-gray-900 text-[14px] tracking-tight hidden sm:block">
              Digital <span class="text-[#007aff]">Urpaq</span>
            </span>
          </NuxtLink>
        </div>

        <div class="flex items-center gap-2.5">
          <div class="text-right hidden sm:block">
            <p class="text-[13px] font-semibold text-gray-900 leading-tight">{{ auth.user?.full_name }}</p>
            <p class="text-[11px] text-gray-400">{{ roleLabel }}</p>
          </div>
          <div class="w-8 h-8 bg-[#007aff] rounded-full flex items-center justify-center">
            <span class="text-white text-[12px] font-bold">{{ initials }}</span>
          </div>
        </div>
      </div>
    </header>

    <div class="flex">
      <!-- Overlay -->
      <Transition name="fade">
        <div v-if="sidebarOpen" class="fixed inset-0 z-40 bg-black/30 lg:hidden"
          @click="sidebarOpen = false" />
      </Transition>

      <!-- Sidebar -->
      <aside :class="[
        'fixed lg:sticky top-[52px] z-50 lg:z-auto h-[calc(100vh-52px)] w-60 bg-white flex flex-col',
        'border-r transition-transform duration-300 ease-in-out',
        sidebarOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'
      ]" style="border-color:rgba(60,60,67,0.1)">
        <nav class="flex-1 overflow-y-auto p-2.5 space-y-0.5">
          <template v-for="item in navItems" :key="item.to">
            <NuxtLink :to="item.to" class="nav-item" active-class="nav-item-active"
              exact-active-class="nav-item-active" @click="sidebarOpen = false">
              <component :is="item.icon" class="w-[18px] h-[18px] flex-shrink-0" />
              <span>{{ item.label }}</span>
            </NuxtLink>
          </template>
        </nav>

        <div class="p-2.5 border-t" style="border-color:rgba(60,60,67,0.1)">
          <button @click="handleLogout"
            class="w-full flex items-center gap-2.5 px-3 py-2.5 rounded-xl text-[14px] font-medium text-red-500 hover:bg-red-50 transition-colors">
            <ArrowRightOnRectangleIcon class="w-4 h-4" />
            Выйти
          </button>
        </div>
      </aside>

      <!-- Main -->
      <main class="flex-1 min-w-0 p-4 sm:p-6 lg:p-8 max-w-5xl">
        <slot />
      </main>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useAuthStore } from '~/stores/auth'
import {
  HomeIcon, UserIcon, BookOpenIcon, CalendarIcon,
  UsersIcon, AcademicCapIcon, ClipboardDocumentListIcon,
  NewspaperIcon, Cog6ToothIcon, ArrowRightOnRectangleIcon,
  Bars3Icon, MegaphoneIcon, Square3Stack3DIcon,
  DocumentTextIcon,
} from '@heroicons/vue/24/outline'

definePageMeta({ middleware: 'auth' })

const auth = useAuthStore()
const router = useRouter()
const sidebarOpen = ref(false)

const initials = computed(() => {
  if (!auth.user) return '?'
  return auth.user.full_name.split(' ').slice(0, 2).map(n => n[0]).join('').toUpperCase()
})

const roleLabel = computed(() => ({
  admin: 'Администратор', teacher: 'Преподаватель', student: 'Учащийся',
}[auth.user?.role || ''] || ''))

const studentNav = [
  { to: '/dashboard', label: 'Обзор', icon: HomeIcon },
  { to: '/dashboard/profile', label: 'Мой профиль', icon: UserIcon },
  { to: '/dashboard/applications', label: 'Мои заявки', icon: ClipboardDocumentListIcon },
  { to: '/dashboard/schedule', label: 'Расписание', icon: CalendarIcon },
  { to: '/dashboard/materials', label: 'Материалы', icon: BookOpenIcon },
]

const teacherNav = [
  { to: '/dashboard', label: 'Обзор', icon: HomeIcon },
  { to: '/dashboard/profile', label: 'Мой профиль', icon: UserIcon },
  { to: '/dashboard/students', label: 'Ученики', icon: UsersIcon },
  { to: '/dashboard/announcements', label: 'Объявления', icon: MegaphoneIcon },
]

const adminNav = [
  { to: '/dashboard', label: 'Обзор', icon: HomeIcon },
  { to: '/dashboard/profile', label: 'Мой профиль', icon: UserIcon },
  { to: '/dashboard/admin/circles', label: 'Кружки', icon: AcademicCapIcon },
  { to: '/dashboard/admin/applications', label: 'Заявки', icon: ClipboardDocumentListIcon },
  { to: '/dashboard/admin/users', label: 'Пользователи', icon: UsersIcon },
  { to: '/dashboard/admin/content', label: 'Контент', icon: DocumentTextIcon },
  { to: '/dashboard/admin/news', label: 'Новости', icon: NewspaperIcon },
]

const navItems = computed(() => {
  if (auth.isAdmin) return adminNav
  if (auth.isTeacher) return teacherNav
  return studentNav
})

async function handleLogout() {
  auth.logout()
  await router.push('/')
}

watch(() => router.currentRoute.value.path, () => { sidebarOpen.value = false })
</script>

<style scoped>
.fade-enter-active, .fade-leave-active { transition: opacity 0.2s; }
.fade-enter-from, .fade-leave-to { opacity: 0; }
</style>
