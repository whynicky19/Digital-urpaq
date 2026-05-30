<template>
  <div class="min-h-screen bg-gradient-to-br from-urpaq-50 to-white flex items-center justify-center p-4">
    <div class="w-full max-w-md">
      <!-- Logo -->
      <div class="text-center mb-8">
        <NuxtLink to="/" class="inline-flex flex-col items-center gap-3">
          <div class="w-14 h-14 bg-hero-gradient rounded-3xl flex items-center justify-center shadow-glow">
            <span class="text-white font-display font-bold text-xl">U</span>
          </div>
          <p class="font-display font-bold text-gray-900">Digital Urpaq</p>
        </NuxtLink>
      </div>

      <div class="card p-8 sm:p-10 animate-scale-in">
        <h1 class="text-2xl font-display font-bold text-gray-900 mb-2">Добро пожаловать</h1>
        <p class="text-gray-500 text-sm mb-8">Войди в свой аккаунт Дворца школьников</p>

        <form @submit.prevent="handleLogin" class="space-y-5">
          <div>
            <label class="label">Email</label>
            <input v-model="form.email" type="email" class="input" :class="{ 'input-error': errors.email }"
              placeholder="example@email.com" required autocomplete="email" />
            <p v-if="errors.email" class="text-red-500 text-xs mt-1">{{ errors.email }}</p>
          </div>

          <div>
            <label class="label">Пароль</label>
            <div class="relative">
              <input v-model="form.password" :type="showPassword ? 'text' : 'password'"
                class="input pr-12" :class="{ 'input-error': errors.password }"
                placeholder="Введи пароль" required autocomplete="current-password" />
              <button type="button" @click="showPassword = !showPassword"
                class="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600 p-1">
                <EyeIcon v-if="!showPassword" class="w-5 h-5" />
                <EyeSlashIcon v-else class="w-5 h-5" />
              </button>
            </div>
            <p v-if="errors.password" class="text-red-500 text-xs mt-1">{{ errors.password }}</p>
          </div>

          <div v-if="authError"
            class="bg-red-50 border border-red-200 rounded-2xl px-4 py-3 text-sm text-red-700">
            {{ authError }}
          </div>

          <button type="submit" class="btn-primary w-full btn-lg" :disabled="loading">
            <span v-if="loading" class="flex items-center gap-2">
              <svg class="animate-spin w-4 h-4" viewBox="0 0 24 24" fill="none">
                <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4" />
                <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
              </svg>
              Входим...
            </span>
            <span v-else>Войти</span>
          </button>
        </form>

        <p class="text-center text-sm text-gray-500 mt-6">
          Нет аккаунта?
          <NuxtLink to="/auth/register" class="text-urpaq-600 font-semibold hover:underline">
            Зарегистрироваться
          </NuxtLink>
        </p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ layout: false })
import { useAuthStore } from '~/stores/auth'
import { EyeIcon, EyeSlashIcon } from '@heroicons/vue/24/outline'


const auth = useAuthStore()
const router = useRouter()
const route = useRoute()

const form = reactive({ email: '', password: '' })
const errors = reactive({ email: '', password: '' })
const authError = ref('')
const showPassword = ref(false)
const loading = ref(false)

async function handleLogin() {
  // Validate
  errors.email = ''
  errors.password = ''
  authError.value = ''

  if (!form.email) { errors.email = 'Введи email'; return }
  if (!form.password) { errors.password = 'Введи пароль'; return }

  loading.value = true
  try {
    await auth.login({ email: form.email, password: form.password })
    const redirect = route.query.redirect as string
    await router.push(redirect || '/dashboard')
  } catch (e: any) {
    authError.value = e.message || 'Неверный email или пароль'
  } finally {
    loading.value = false
  }
}
</script>
