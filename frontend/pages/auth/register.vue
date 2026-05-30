<template>
  <div class="min-h-screen bg-gradient-to-br from-urpaq-50 to-white flex items-center justify-center p-4 py-10">
    <div class="w-full max-w-md">
      <div class="text-center mb-8">
        <NuxtLink to="/" class="inline-flex flex-col items-center gap-3">
          <div class="w-14 h-14 bg-hero-gradient rounded-3xl flex items-center justify-center shadow-glow">
            <span class="text-white font-display font-bold text-xl">U</span>
          </div>
          <p class="font-display font-bold text-gray-900">Digital Urpaq</p>
        </NuxtLink>
      </div>

      <div class="card p-8 sm:p-10 animate-scale-in">
        <h1 class="text-2xl font-display font-bold text-gray-900 mb-2">Создай аккаунт</h1>
        <p class="text-gray-500 text-sm mb-8">Зарегистрируйся и открой доступ к кружкам</p>

        <form @submit.prevent="handleRegister" class="space-y-5">
          <div>
            <label class="label">ФИО *</label>
            <input v-model="form.full_name" class="input" placeholder="Иванов Иван Иванович" required />
          </div>

          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="label">Возраст</label>
              <input v-model.number="form.age" class="input" type="number" min="5" max="100" placeholder="14" />
            </div>
            <div>
              <label class="label">Телефон</label>
              <input v-model="form.phone" class="input" placeholder="+7 777..." />
            </div>
          </div>

          <div>
            <label class="label">Email *</label>
            <input v-model="form.email" class="input" type="email" placeholder="example@email.com" required />
          </div>

          <div>
            <label class="label">Пароль *</label>
            <div class="relative">
              <input v-model="form.password" :type="showPass ? 'text' : 'password'"
                class="input pr-12" placeholder="Минимум 6 символов" required minlength="6" />
              <button type="button" @click="showPass = !showPass"
                class="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 p-1">
                <EyeIcon v-if="!showPass" class="w-5 h-5" />
                <EyeSlashIcon v-else class="w-5 h-5" />
              </button>
            </div>
            <!-- Password strength -->
            <div class="mt-2 flex gap-1">
              <div v-for="i in 4" :key="i" class="h-1 flex-1 rounded-full transition-colors"
                :class="passwordStrength >= i ? strengthColor : 'bg-gray-200'" />
            </div>
            <p class="text-xs text-gray-400 mt-1">{{ strengthLabel }}</p>
          </div>

          <div v-if="authError" class="bg-red-50 border border-red-200 rounded-2xl px-4 py-3 text-sm text-red-700">
            {{ authError }}
          </div>

          <!-- Terms -->
          <label class="flex items-start gap-3 cursor-pointer">
            <input v-model="agreed" type="checkbox" class="mt-0.5 w-4 h-4 rounded text-urpaq-600" />
            <span class="text-sm text-gray-600">
              Я принимаю <a href="#" class="text-urpaq-600 hover:underline">условия использования</a>
              и <a href="#" class="text-urpaq-600 hover:underline">политику конфиденциальности</a>
            </span>
          </label>

          <button type="submit" class="btn-primary w-full btn-lg" :disabled="loading || !agreed">
            <span v-if="loading" class="flex items-center gap-2">
              <svg class="animate-spin w-4 h-4" viewBox="0 0 24 24" fill="none">
                <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4" />
                <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
              </svg>
              Регистрируем...
            </span>
            <span v-else>Зарегистрироваться</span>
          </button>
        </form>

        <p class="text-center text-sm text-gray-500 mt-6">
          Уже есть аккаунт?
          <NuxtLink to="/auth/login" class="text-urpaq-600 font-semibold hover:underline">Войти</NuxtLink>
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

const form = reactive({ full_name: '', email: '', phone: '', age: undefined as number | undefined, password: '' })
const authError = ref('')
const showPass = ref(false)
const loading = ref(false)
const agreed = ref(false)

const passwordStrength = computed(() => {
  const p = form.password
  let s = 0
  if (p.length >= 6) s++
  if (p.length >= 10) s++
  if (/[A-Z]/.test(p) || /[0-9]/.test(p)) s++
  if (/[^a-zA-Z0-9]/.test(p)) s++
  return s
})

const strengthColor = computed(() => ['bg-red-400', 'bg-orange-400', 'bg-yellow-400', 'bg-green-400'][passwordStrength.value - 1] || 'bg-gray-200')
const strengthLabel = computed(() => ['', 'Слабый', 'Средний', 'Хороший', 'Надёжный'][passwordStrength.value] || '')

async function handleRegister() {
  authError.value = ''
  loading.value = true
  try {
    await auth.register({
      full_name: form.full_name,
      email: form.email,
      phone: form.phone || undefined,
      age: form.age || undefined,
      password: form.password,
    })
    await router.push('/dashboard')
  } catch (e: any) {
    authError.value = e.message
  } finally {
    loading.value = false
  }
}
</script>
