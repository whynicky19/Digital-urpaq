<template>
  <div>
    <h1 class="text-2xl font-bold text-gray-900 mb-6">Мой профиль</h1>

    <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <!-- Avatar / info card -->
      <div class="card text-center">
        <div class="w-24 h-24 rounded-full bg-gradient-to-br from-urpaq-400 to-urpaq-600 flex items-center justify-center text-white text-3xl font-bold mx-auto mb-4">
          {{ initials }}
        </div>
        <h2 class="text-xl font-semibold text-gray-900">{{ user?.full_name }}</h2>
        <p class="text-urpaq-600 text-sm font-medium mt-1">{{ roleLabel }}</p>
        <p class="text-gray-500 text-sm mt-1">{{ user?.email }}</p>
        <div class="mt-4 pt-4 border-t border-gray-100">
          <span :class="user?.is_active ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'" class="badge text-xs">
            {{ user?.is_active ? 'Активный' : 'Неактивный' }}
          </span>
        </div>
      </div>

      <!-- Edit form -->
      <div class="card lg:col-span-2">
        <h3 class="text-lg font-semibold text-gray-900 mb-5">Редактировать профиль</h3>

        <form @submit.prevent="saveProfile" class="space-y-4">
          <div>
            <label class="label">ФИО</label>
            <input v-model="form.full_name" type="text" class="input" placeholder="Иванов Иван Иванович" required />
          </div>
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label class="label">Email</label>
              <input v-model="form.email" type="email" class="input" placeholder="email@example.com" required />
            </div>
            <div>
              <label class="label">Телефон</label>
              <input v-model="form.phone" type="tel" class="input" placeholder="+7 (777) 000-00-00" />
            </div>
          </div>
          <div>
            <label class="label">Возраст</label>
            <input v-model.number="form.age" type="number" class="input w-32" min="5" max="99" />
          </div>

          <div class="pt-2">
            <button type="submit" :disabled="saving" class="btn-primary">
              <span v-if="saving">Сохранение...</span>
              <span v-else>Сохранить изменения</span>
            </button>
          </div>
        </form>

        <div v-if="saved" class="mt-4 p-3 bg-green-50 text-green-700 rounded-xl text-sm font-medium">
          Профиль успешно обновлён
        </div>
        <div v-if="error" class="mt-4 p-3 bg-red-50 text-red-700 rounded-xl text-sm">
          {{ error }}
        </div>
      </div>

      <!-- Change password -->
      <div class="card lg:col-span-3">
        <h3 class="text-lg font-semibold text-gray-900 mb-5">Изменить пароль</h3>
        <form @submit.prevent="changePassword" class="flex flex-wrap gap-4 items-end">
          <div class="flex-1 min-w-[200px]">
            <label class="label">Новый пароль</label>
            <input v-model="pwd.password" type="password" class="input" placeholder="Минимум 8 символов" minlength="8" />
          </div>
          <div class="flex-1 min-w-[200px]">
            <label class="label">Подтвердить пароль</label>
            <input v-model="pwd.confirm" type="password" class="input" placeholder="Повторите пароль" />
          </div>
          <button type="submit" :disabled="savingPwd || !pwd.password || pwd.password !== pwd.confirm" class="btn-secondary">
            {{ savingPwd ? 'Сохранение...' : 'Изменить пароль' }}
          </button>
        </form>
        <p v-if="pwd.password && pwd.password !== pwd.confirm" class="text-red-500 text-sm mt-2">Пароли не совпадают</p>
        <div v-if="pwdSaved" class="mt-4 p-3 bg-green-50 text-green-700 rounded-xl text-sm font-medium">Пароль изменён</div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ layout: 'dashboard', middleware: 'auth' })
import { useAuthStore } from '~/stores/auth'
import { useApi } from '~/composables/useApi'

const { user, fetchMe } = useAuthStore()
const { put } = useApi()

const form = reactive({
  full_name: user?.full_name ?? '',
  email: user?.email ?? '',
  phone: user?.phone ?? '',
  age: user?.age ?? null,
})
const saving = ref(false)
const saved = ref(false)
const error = ref('')

const pwd = reactive({ password: '', confirm: '' })
const savingPwd = ref(false)
const pwdSaved = ref(false)

const initials = computed(() => {
  const parts = (user?.full_name ?? '').split(' ')
  return parts.slice(0, 2).map(p => p[0]?.toUpperCase() ?? '').join('')
})

const roleLabel = computed(() => ({
  admin: 'Администратор', teacher: 'Преподаватель', student: 'Учащийся', guest: 'Гость'
})[user?.role ?? 'guest'] ?? '')

async function saveProfile() {
  saving.value = true; error.value = ''; saved.value = false
  try {
    await put(`/users/${user!.id}`, form)
    await fetchMe()
    saved.value = true
    setTimeout(() => { saved.value = false }, 3000)
  } catch (e: any) {
    error.value = e?.message ?? 'Ошибка сохранения'
  } finally {
    saving.value = false
  }
}

async function changePassword() {
  savingPwd.value = true
  try {
    await put(`/users/${user!.id}`, { password: pwd.password })
    pwd.password = ''; pwd.confirm = ''
    pwdSaved.value = true
    setTimeout(() => { pwdSaved.value = false }, 3000)
  } finally {
    savingPwd.value = false
  }
}

useHead({ title: 'Мой профиль — Digital Urpaq' })
</script>
