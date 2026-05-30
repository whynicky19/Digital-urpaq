<template>
  <div>
    <h1 class="text-2xl font-bold text-gray-900 mb-6">Мои ученики</h1>

    <!-- Circle filter -->
    <div class="flex flex-wrap gap-2 mb-6">
      <button
        v-for="c in circleOptions" :key="c.value"
        @click="selectedCircle = c.value"
        class="px-4 py-2 rounded-full text-sm font-medium transition-all"
        :class="selectedCircle === c.value
          ? 'bg-urpaq-600 text-white'
          : 'bg-white text-gray-600 hover:bg-gray-100 border border-gray-200'"
      >{{ c.label }}</button>
    </div>

    <!-- Search -->
    <div class="relative mb-6 max-w-sm">
      <svg class="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/></svg>
      <input v-model="search" type="text" class="input pl-10" placeholder="Поиск по имени..." />
    </div>

    <div v-if="pending" class="space-y-3">
      <div v-for="i in 5" :key="i" class="card flex items-center gap-4 animate-pulse">
        <div class="w-12 h-12 rounded-full bg-gray-200 shrink-0" />
        <div class="flex-1">
          <div class="h-4 bg-gray-200 rounded w-1/3 mb-2" />
          <div class="h-3 bg-gray-200 rounded w-1/4" />
        </div>
      </div>
    </div>

    <div v-else-if="!filteredStudents.length" class="card text-center py-16">
      <AcademicCapIcon class="w-12 h-12 text-gray-300 mx-auto mb-3" />
      <p class="text-gray-500">Учеников не найдено</p>
    </div>

    <div v-else class="space-y-3">
      <div
        v-for="student in filteredStudents" :key="student.id"
        class="card flex items-center gap-4 hover:shadow-md transition-shadow"
      >
        <div class="w-12 h-12 rounded-full bg-gradient-to-br from-urpaq-400 to-urpaq-600 flex items-center justify-center text-white font-bold shrink-0">
          {{ initials(student.full_name) }}
        </div>
        <div class="flex-1 min-w-0">
          <div class="font-semibold text-gray-900">{{ student.full_name }}</div>
          <div class="text-sm text-gray-500">{{ student.age ? student.age + ' лет · ' : '' }}{{ student.email }}</div>
          <div class="flex flex-wrap gap-1 mt-1">
            <span
              v-for="circle in student.circles" :key="circle.id"
              class="badge bg-urpaq-100 text-urpaq-700 text-xs"
            >{{ circle.name }}</span>
          </div>
        </div>
        <div class="text-right shrink-0">
          <div class="text-sm text-gray-500">{{ student.phone ?? '—' }}</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ layout: 'dashboard', middleware: 'auth', meta: { roles: ['teacher', 'admin'] } })
import { useApi } from '~/composables/useApi'
import { AcademicCapIcon } from '@heroicons/vue/24/outline'

const { get } = useApi()
const selectedCircle = ref('all')
const search = ref('')

// Get teacher's circles
const { data: circlesData } = await useAsyncData('teacher-circles', () =>
  get<{ items: any[] }>('/circles/my')
)

const circles = computed(() => circlesData.value?.items ?? [])
const circleOptions = computed(() => [
  { value: 'all', label: 'Все кружки' },
  ...circles.value.map((c: any) => ({ value: String(c.id), label: c.name }))
])

// Get enrollments for selected circle
const { data: studentsData, pending } = await useAsyncData(
  () => `students-${selectedCircle.value}`,
  () => get<{ items: any[] }>('/users/', {
    role: 'student',
    circle_id: selectedCircle.value !== 'all' ? selectedCircle.value : undefined
  })
)

const students = computed(() => studentsData.value?.items ?? [])

const filteredStudents = computed(() => {
  if (!search.value) return students.value
  const q = search.value.toLowerCase()
  return students.value.filter((s: any) =>
    s.full_name?.toLowerCase().includes(q) || s.email?.toLowerCase().includes(q)
  )
})

function initials(name: string) {
  return name?.split(' ').slice(0, 2).map((p: string) => p[0]?.toUpperCase() ?? '').join('') ?? '?'
}

watch(selectedCircle, () => refreshNuxtData(`students-${selectedCircle.value}`))

useHead({ title: 'Мои ученики — Digital Urpaq' })
</script>
