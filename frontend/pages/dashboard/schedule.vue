<template>
  <div>
    <h1 class="text-2xl font-bold text-gray-900 mb-6">Моё расписание</h1>

    <div v-if="pending" class="space-y-4">
      <div v-for="i in 3" :key="i" class="card animate-pulse">
        <div class="h-5 bg-gray-200 rounded w-1/3 mb-4" />
        <div class="space-y-2">
          <div v-for="j in 2" :key="j" class="h-12 bg-gray-200 rounded" />
        </div>
      </div>
    </div>

    <div v-else-if="!enrolledCircles.length" class="card text-center py-16">
      <CalendarIcon class="w-12 h-12 text-gray-300 mx-auto mb-3" />
      <p class="text-gray-500 mb-4">Вы ещё не записаны ни в один кружок</p>
      <NuxtLink to="/circles" class="btn-primary">Найти кружок</NuxtLink>
    </div>

    <div v-else>
      <!-- Week view -->
      <div class="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
        <div v-for="day in weekDays" :key="day.value" class="card">
          <h3 class="font-semibold text-gray-700 mb-3 flex items-center gap-2">
            <span class="w-8 h-8 rounded-full bg-urpaq-50 text-urpaq-600 flex items-center justify-center text-sm font-bold">
              {{ day.short }}
            </span>
            {{ day.label }}
          </h3>
          <div v-if="scheduleByDay[day.value]?.length" class="space-y-2">
            <div
              v-for="item in scheduleByDay[day.value]"
              :key="item.circle.id + item.time"
              class="flex items-center gap-3 p-3 bg-urpaq-50 rounded-xl"
            >
              <div class="text-center shrink-0">
                <div class="text-urpaq-700 font-bold text-sm">{{ item.time }}</div>
              </div>
              <div>
                <div class="font-medium text-gray-900 text-sm">{{ item.circle.name }}</div>
                <div class="text-gray-500 text-xs">{{ item.room }}</div>
              </div>
            </div>
          </div>
          <div v-else class="text-gray-400 text-sm py-2">Нет занятий</div>
        </div>
      </div>

      <!-- Circle list -->
      <div class="mt-8">
        <h2 class="text-lg font-semibold text-gray-900 mb-4">Мои кружки</h2>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <NuxtLink
            v-for="circle in enrolledCircles"
            :key="circle.id"
            :to="`/circles/${circle.id}`"
            class="card hover:shadow-md transition-shadow flex items-center gap-4"
          >
            <div class="w-12 h-12 rounded-xl bg-urpaq-100 flex items-center justify-center text-urpaq-600 font-bold text-lg shrink-0">
              {{ circle.name[0] }}
            </div>
            <div>
              <div class="font-semibold text-gray-900">{{ circle.name }}</div>
              <div class="text-sm text-gray-500">{{ circle.direction }} · Каб. {{ circle.room }}</div>
            </div>
            <svg class="w-4 h-4 text-gray-400 ml-auto" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7"/></svg>
          </NuxtLink>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ layout: 'dashboard', middleware: 'auth' })
import { useApi } from '~/composables/useApi'
import type { Circle } from '~/types'
import { CalendarIcon } from '@heroicons/vue/24/outline'

const { get } = useApi()

const weekDays = [
  { value: 'monday', label: 'Понедельник', short: 'Пн' },
  { value: 'tuesday', label: 'Вторник', short: 'Вт' },
  { value: 'wednesday', label: 'Среда', short: 'Ср' },
  { value: 'thursday', label: 'Четверг', short: 'Чт' },
  { value: 'friday', label: 'Пятница', short: 'Пт' },
  { value: 'saturday', label: 'Суббота', short: 'Сб' },
]

const { data, pending } = await useAsyncData('my-schedule', () =>
  get<{ items: Circle[] }>('/circles/my')
)

const enrolledCircles = computed(() => data.value?.items ?? [])

interface ScheduleItem { circle: Circle; time: string; room: string }

const scheduleByDay = computed(() => {
  const map: Record<string, ScheduleItem[]> = {}
  for (const circle of enrolledCircles.value) {
    if (!circle.schedule) continue
    // schedule is array of { day, time }
    let schedule: { day: string; time: string }[] = []
    try { schedule = typeof circle.schedule === 'string' ? JSON.parse(circle.schedule) : circle.schedule } catch {}
    for (const s of schedule) {
      if (!map[s.day]) map[s.day] = []
      map[s.day].push({ circle, time: s.time, room: circle.room ?? '' })
    }
  }
  return map
})

useHead({ title: 'Расписание — Digital Urpaq' })
</script>
