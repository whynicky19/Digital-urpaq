<template>
  <div class="min-h-screen flex flex-col" style="background:#f2f2f7">
    <header class="sticky top-0 z-50 glass border-b" style="border-color:rgba(60,60,67,0.1)">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex items-center justify-between h-[52px]">

          <NuxtLink to="/" class="flex items-center gap-2.5">
            <div class="w-8 h-8 rounded-[10px] bg-[#007aff] flex items-center justify-center">
              <span class="text-white font-bold text-[13px] tracking-tight">U</span>
            </div>
            <span class="font-bold text-gray-900 text-[15px] tracking-tight hidden sm:block">
              Digital <span class="text-[#007aff]">Urpaq</span>
            </span>
          </NuxtLink>

          <nav class="hidden md:flex items-center gap-0.5">
            <NuxtLink to="/" class="nav-item text-[14px]" active-class="nav-item-active">Главная</NuxtLink>
            <NuxtLink to="/circles" class="nav-item text-[14px]" active-class="nav-item-active">Кружки</NuxtLink>
            <NuxtLink to="/news" class="nav-item text-[14px]" active-class="nav-item-active">Новости</NuxtLink>
            <NuxtLink v-if="isAuth" to="/dashboard" class="nav-item text-[14px]" active-class="nav-item-active">Кабинет</NuxtLink>
          </nav>

          <div class="flex items-center gap-2">
            <ClientOnly>
              <template v-if="isAuth && user">
                <div ref="dropdownRef" class="relative">
                  <button @click="dropdownOpen = !dropdownOpen"
                    class="flex items-center gap-2 px-2.5 py-1.5 rounded-xl hover:bg-black/5 transition-colors">
                    <div class="w-7 h-7 bg-[#007aff] rounded-full flex items-center justify-center">
                      <span class="text-white text-[11px] font-bold">{{ initials }}</span>
                    </div>
                    <span class="text-[14px] font-medium text-gray-800 hidden sm:block max-w-[120px] truncate">
                      {{ user.full_name.split(' ')[0] }}
                    </span>
                    <ChevronDownIcon class="w-3.5 h-3.5 text-gray-400 hidden sm:block transition-transform duration-200"
                      :class="{ 'rotate-180': dropdownOpen }" />
                  </button>

                  <Transition name="dropdown">
                    <div v-if="dropdownOpen"
                      class="absolute right-0 top-full mt-2 w-52 bg-white rounded-2xl overflow-hidden"
                      style="box-shadow:0 20px 60px rgba(0,0,0,0.15),0 4px 16px rgba(0,0,0,0.08)">
                      <div class="px-4 py-3 border-b" style="border-color:rgba(60,60,67,0.1)">
                        <p class="text-[14px] font-semibold text-gray-900 truncate">{{ user.full_name }}</p>
                        <p class="text-[12px] text-gray-500 truncate mt-0.5">{{ user.email }}</p>
                      </div>
                      <div class="p-1.5">
                        <NuxtLink to="/dashboard" @click="dropdownOpen = false"
                          class="flex items-center gap-2.5 px-3 py-2 rounded-xl text-[14px] text-gray-700 hover:bg-gray-50 transition-colors">
                          <RectangleGroupIcon class="w-4 h-4 text-gray-400" /> Личный кабинет
                        </NuxtLink>
                        <NuxtLink to="/dashboard/profile" @click="dropdownOpen = false"
                          class="flex items-center gap-2.5 px-3 py-2 rounded-xl text-[14px] text-gray-700 hover:bg-gray-50 transition-colors">
                          <Cog6ToothIcon class="w-4 h-4 text-gray-400" /> Настройки
                        </NuxtLink>
                      </div>
                      <div class="p-1.5 border-t" style="border-color:rgba(60,60,67,0.1)">
                        <button @click="handleLogout"
                          class="w-full flex items-center gap-2.5 px-3 py-2 rounded-xl text-[14px] text-red-500 hover:bg-red-50 transition-colors">
                          <ArrowRightOnRectangleIcon class="w-4 h-4" /> Выйти
                        </button>
                      </div>
                    </div>
                  </Transition>
                </div>
              </template>
              <template v-else>
                <NuxtLink to="/auth/login" class="btn-ghost btn-sm">Войти</NuxtLink>
                <NuxtLink to="/auth/register" class="btn-primary btn-sm">Регистрация</NuxtLink>
              </template>
            </ClientOnly>

            <button @click="mobileMenu = !mobileMenu"
              class="md:hidden p-2 rounded-xl text-gray-600 hover:bg-black/5 transition-colors">
              <Bars3Icon v-if="!mobileMenu" class="w-5 h-5" />
              <XMarkIcon v-else class="w-5 h-5" />
            </button>
          </div>
        </div>
      </div>

      <Transition name="slide-down">
        <div v-if="mobileMenu" class="md:hidden border-t bg-white" style="border-color:rgba(60,60,67,0.1)">
          <nav class="p-2 space-y-0.5">
            <NuxtLink to="/" class="nav-item" active-class="nav-item-active" @click="mobileMenu=false">Главная</NuxtLink>
            <NuxtLink to="/circles" class="nav-item" active-class="nav-item-active" @click="mobileMenu=false">Кружки</NuxtLink>
            <NuxtLink to="/news" class="nav-item" active-class="nav-item-active" @click="mobileMenu=false">Новости</NuxtLink>
            <NuxtLink v-if="isAuth" to="/dashboard" class="nav-item" active-class="nav-item-active" @click="mobileMenu=false">Личный кабинет</NuxtLink>
          </nav>
        </div>
      </Transition>
    </header>

    <main class="flex-1"><slot /></main>

    <footer class="bg-white border-t mt-20" style="border-color:rgba(60,60,67,0.1)">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div class="flex flex-col sm:flex-row items-center justify-between gap-4">
          <div class="flex items-center gap-2.5">
            <div class="w-7 h-7 rounded-[9px] bg-[#007aff] flex items-center justify-center">
              <span class="text-white font-bold text-[11px]">U</span>
            </div>
            <div>
              <p class="font-bold text-gray-900 text-[13px] tracking-tight">Digital Urpaq</p>
              <p class="text-[11px] text-gray-400">Дворец школьников</p>
            </div>
          </div>
          <p class="text-[12px] text-gray-400">© {{ new Date().getFullYear() }} Digital Urpaq</p>
        </div>
      </div>
    </footer>
  </div>
</template>

<script setup lang="ts">
import { useAuthStore } from '~/stores/auth'
import {
  ChevronDownIcon, Cog6ToothIcon, ArrowRightOnRectangleIcon,
  Bars3Icon, XMarkIcon, RectangleGroupIcon,
} from '@heroicons/vue/24/outline'

const auth = useAuthStore()
const router = useRouter()
const dropdownOpen = ref(false)
const mobileMenu = ref(false)
const dropdownRef = ref<HTMLElement | null>(null)

// Read auth state safely — storeToRefs avoids SSR reactivity issues
const { user, isAuthenticated } = storeToRefs(auth)
const isAuth = isAuthenticated

// Close dropdown on outside click — client only
onMounted(() => {
  document.addEventListener('click', (e) => {
    if (dropdownRef.value && !dropdownRef.value.contains(e.target as Node)) {
      dropdownOpen.value = false
    }
  })
})

const initials = computed(() => {
  if (!user.value) return '?'
  return user.value.full_name.split(' ').slice(0, 2).map(n => n[0]).join('').toUpperCase()
})

async function handleLogout() {
  dropdownOpen.value = false
  auth.logout()
  await router.push('/')
}

watch(() => router.currentRoute.value.path, () => {
  mobileMenu.value = false
  dropdownOpen.value = false
})
</script>

<style scoped>
.dropdown-enter-active, .dropdown-leave-active { transition: all 0.18s ease; }
.dropdown-enter-from, .dropdown-leave-to { opacity: 0; transform: translateY(-6px) scale(0.97); }
.slide-down-enter-active, .slide-down-leave-active { transition: all 0.22s ease; }
.slide-down-enter-from, .slide-down-leave-to { opacity: 0; transform: translateY(-8px); }
</style>
