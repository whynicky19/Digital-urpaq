<template>
  <div>
    <div class="flex items-center justify-between mb-6">
      <h1 class="text-2xl font-bold text-gray-900">Управление пользователями</h1>
      <div class="text-sm text-gray-500">Всего: {{ total }}</div>
    </div>

    <!-- Filters -->
    <div class="card mb-6">
      <div class="flex flex-wrap gap-4">
        <div class="flex-1 min-w-[200px]">
          <div class="relative">
            <svg class="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/></svg>
            <input v-model="search" type="text" class="input pl-10" placeholder="Поиск по имени, email..." />
          </div>
        </div>
        <select v-model="roleFilter" class="input w-44">
          <option value="">Все роли</option>
          <option value="student">Учащийся</option>
          <option value="teacher">Преподаватель</option>
          <option value="admin">Администратор</option>
        </select>
        <select v-model="activeFilter" class="input w-44">
          <option value="">Любой статус</option>
          <option value="true">Активные</option>
          <option value="false">Заблокированные</option>
        </select>
      </div>
    </div>

    <div v-if="pending" class="space-y-3">
      <div v-for="i in 5" :key="i" class="card flex items-center gap-4 animate-pulse">
        <div class="w-10 h-10 rounded-full bg-gray-200 shrink-0" />
        <div class="flex-1"><div class="h-4 bg-gray-200 rounded w-1/3 mb-2" /><div class="h-3 bg-gray-200 rounded w-1/4" /></div>
      </div>
    </div>

    <div v-else-if="!users.length" class="card text-center py-16">
      <UsersIcon class="w-12 h-12 text-gray-300 mx-auto mb-3" />
      <p class="text-gray-500">Пользователи не найдены</p>
    </div>

    <div v-else class="space-y-2">
      <div
        v-for="u in users" :key="u.id"
        class="card flex items-center gap-4 hover:shadow-sm transition-shadow"
      >
        <div class="w-10 h-10 rounded-full bg-gradient-to-br from-urpaq-400 to-urpaq-600 flex items-center justify-center text-white text-sm font-bold shrink-0">
          {{ initials(u.full_name) }}
        </div>
        <div class="flex-1 min-w-0">
          <div class="font-medium text-gray-900">{{ u.full_name }}</div>
          <div class="text-sm text-gray-500">{{ u.email }} {{ u.phone ? '· ' + u.phone : '' }}</div>
        </div>
        <div class="flex items-center gap-3 shrink-0">
          <span class="badge text-xs" :class="roleClass(u.role)">{{ roleLabel(u.role) }}</span>
          <span class="badge text-xs" :class="u.is_active ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'">
            {{ u.is_active ? 'Активен' : 'Заблокирован' }}
          </span>
          <div class="flex gap-1">
            <button @click="openEdit(u)" class="p-2 text-gray-400 hover:text-urpaq-600 hover:bg-urpaq-50 rounded-lg transition-colors" title="Редактировать">
              <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z"/></svg>
            </button>
            <button @click="toggleActive(u)" class="p-2 rounded-lg transition-colors"
              :class="u.is_active ? 'text-red-400 hover:bg-red-50' : 'text-green-500 hover:bg-green-50'"
              :title="u.is_active ? 'Заблокировать' : 'Активировать'"
            >
              <svg v-if="u.is_active" class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M18.364 18.364A9 9 0 005.636 5.636m12.728 12.728A9 9 0 015.636 5.636m12.728 12.728L5.636 5.636"/></svg>
              <svg v-else class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"/></svg>
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Pagination -->
    <div v-if="totalPages > 1" class="flex justify-center gap-2 mt-6">
      <button v-for="p in totalPages" :key="p" @click="page = p"
        class="w-10 h-10 rounded-full text-sm font-medium transition-all"
        :class="page === p ? 'bg-urpaq-600 text-white' : 'bg-white text-gray-600 hover:bg-gray-100 border border-gray-200'"
      >{{ p }}</button>
    </div>

    <!-- Edit modal -->
    <AppModal v-model="showModal" title="Редактировать пользователя" size="md">
      <form v-if="editUser" @submit.prevent="saveUser" class="space-y-4">
        <div>
          <label class="label">ФИО</label>
          <input v-model="editForm.full_name" type="text" class="input" required />
        </div>
        <div>
          <label class="label">Email</label>
          <input v-model="editForm.email" type="email" class="input" required />
        </div>
        <div>
          <label class="label">Роль</label>
          <select v-model="editForm.role" class="input">
            <option value="student">Учащийся</option>
            <option value="teacher">Преподаватель</option>
            <option value="admin">Администратор</option>
          </select>
        </div>
        <div class="flex gap-3 pt-2">
          <button type="submit" :disabled="saving" class="btn-primary flex-1">{{ saving ? 'Сохранение...' : 'Сохранить' }}</button>
          <button type="button" @click="showModal = false" class="btn-secondary">Отмена</button>
        </div>
      </form>
    </AppModal>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ layout: 'dashboard', middleware: 'auth', meta: { roles: ['admin'] } })
import { useApi } from '~/composables/useApi'
import { UsersIcon } from '@heroicons/vue/24/outline'

const { get, put, patch } = useApi()

const search = ref('')
const roleFilter = ref('')
const activeFilter = ref('')
const page = ref(1)
const pageSize = 20

const showModal = ref(false)
const editUser = ref<any>(null)
const editForm = reactive({ full_name: '', email: '', role: 'student' })
const saving = ref(false)

const queryKey = computed(() => `users-${page.value}-${search.value}-${roleFilter.value}-${activeFilter.value}`)

const { data, pending, refresh } = await useAsyncData(queryKey, () =>
  get<{ items: any[]; total: number }>('/users/', {
    skip: (page.value - 1) * pageSize,
    limit: pageSize,
    search: search.value || undefined,
    role: roleFilter.value || undefined,
    is_active: activeFilter.value !== '' ? activeFilter.value : undefined,
  })
)

const users = computed(() => data.value?.items ?? [])
const total = computed(() => data.value?.total ?? 0)
const totalPages = computed(() => Math.ceil(total.value / pageSize))

watch([search, roleFilter, activeFilter], () => { page.value = 1 })

function initials(name: string) {
  return name?.split(' ').slice(0, 2).map((p: string) => p[0]?.toUpperCase() ?? '').join('') ?? '?'
}

function roleLabel(role: string) {
  return { student: 'Учащийся', teacher: 'Преподаватель', admin: 'Администратор', guest: 'Гость' }[role] ?? role
}

function roleClass(role: string) {
  return {
    admin: 'bg-purple-100 text-purple-700',
    teacher: 'bg-blue-100 text-blue-700',
    student: 'bg-green-100 text-green-700',
    guest: 'bg-gray-100 text-gray-600',
  }[role] ?? 'bg-gray-100 text-gray-600'
}

function openEdit(u: any) {
  editUser.value = u
  Object.assign(editForm, { full_name: u.full_name, email: u.email, role: u.role })
  showModal.value = true
}

async function saveUser() {
  saving.value = true
  try {
    await put(`/users/${editUser.value.id}`, editForm)
    showModal.value = false
    await refresh()
  } finally {
    saving.value = false
  }
}

async function toggleActive(u: any) {
  await patch(`/users/${u.id}/toggle-active`)
  await refresh()
}

useHead({ title: 'Пользователи — Digital Urpaq' })
</script>
