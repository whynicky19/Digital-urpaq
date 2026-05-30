<template>
  <div>
    <h1 class="text-[22px] font-bold text-gray-900 tracking-tight mb-6">Моё расписание</h1>

    <div v-if="loading" class="space-y-4">
      <div v-for="i in 3" :key="i" class="skeleton h-32" />
    </div>

    <div v-else-if="!enrolledCircles.length" class="card text-center py-16">
      <CalendarIcon class="w-10 h-10 text-gray-300 mx-auto mb-3" />
      <p class="text-gray-400 mb-4">Вы ещё не записаны ни в один кружок</p>
      <NuxtLink to="/circles" class="btn-primary btn-sm">Найти кружок</NuxtLink>
    </div>

    <div v-else>
      <!-- Week grid -->
      <div class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3 mb-8">
        <div v-for="day in weekDays" :key="day.value" class="card p-3">
          <div class="flex items-center gap-2 mb-2">
            <span class="w-7 h-7 rounded-full bg-[#007aff]/10 text-[#007aff] flex items-center justify-center text-[11px] font-bold shrink-0">
              {{ day.short }}
            </span>
            <span class="text-[13px] font-semibold text-gray-700 truncate">{{ day.label }}</span>
          </div>
          <div v-if="scheduleByDay[day.value]?.length" class="space-y-1.5">
            <div v-for="item in scheduleByDay[day.value]" :key="item.circle.id + item.time"
              class="p-2 rounded-xl text-[12px]" style="background:rgba(0,122,255,0.06)">
              <div class="font-semibold text-[#007aff]">{{ item.time }}</div>
              <div class="text-gray-700 truncate">{{ item.circle.name }}</div>
              <div v-if="item.room" class="text-gray-400">{{ item.room }}</div>
            </div>
          </div>
          <div v-else class="text-[12px] text-gray-300 py-1">Нет занятий</div>
        </div>
      </div>

      <!-- My circles -->
      <h2 class="text-[17px] font-semibold text-gray-900 mb-4">Мои кружки</h2>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-3">
        <NuxtLink v-for="circle in enrolledCircles" :key="circle.id"
          :to="`/circles/${circle.id}`"
          class="card flex items-center gap-3 hover:shadow-elevated transition-shadow">
          <div class="w-10 h-10 rounded-xl bg-[#007aff]/10 flex items-center justify-center text-[#007aff] font-bold shrink-0">
            {{ circle.name[0] }}
          </div>
          <div class="flex-1 min-w-0">
            <div class="font-semibold text-[14px] text-gray-900">{{ circle.name }}</div>
            <div class="text-[12px] text-gray-400">{{ dirLabel(circle.direction) }}{{ circle.room ? ' · Каб. ' + circle.room : '' }}</div>
          </div>
          <ChevronRightIcon class="w-4 h-4 text-gray-300 shrink-0" />
        </NuxtLink>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ layout: 'dashboard', middleware: 'auth' })
import { useApi } from '~/composables/useApi'
import type { Circle } from '~/types'
import { CalendarIcon, ChevronRightIcon } from '@heroicons/vue/24/outline'

const { get } = useApi()
const enrolledCircles = ref<Circle[]>([])
const loading = ref(true)

const weekDays = [
  { value: 'monday',    label: 'Понедельник', short: 'Пн' },
  { value: 'tuesday',   label: 'Вторник',     short: 'Вт' },
  { value: 'wednesday', label: 'Среда',       short: 'Ср' },
  { value: 'thursday',  label: 'Четверг',     short: 'Чт' },
  { value: 'friday',    label: 'Пятница',     short: 'Пт' },
  { value: 'saturday',  label: 'Суббота',     short: 'Сб' },
]

const dirLabels: Record<string, string> = {
  technical: 'Технический', creative: 'Творческий', sports: 'Спортивный',
  science: 'Научный', languages: 'Языки', art: 'Искусство',
  music: 'Музыка', other: 'Другое',
}
function dirLabel(d: string) { return dirLabels[d] ?? d }

interface ScheduleItem { circle: Circle; time: string; room: string }

const scheduleByDay = computed(() => {
  const map: Record<string, ScheduleItem[]> = {}
  for (const circle of enrolledCircles.value) {
    if (!circle.schedule) continue
    let schedule: { day: string; time: string }[] = []
    try {
      schedule = typeof circle.schedule === 'string'
        ? JSON.parse(circle.schedule)
        : (Array.isArray(circle.schedule) ? circle.schedule : [])
    } catch {}
    for (const s of schedule) {
      if (!s.day) continue
      if (!map[s.day]) map[s.day] = []
      map[s.day].push({ circle, time: s.time ?? '', room: circle.room ?? '' })
    }
  }
  return map
})

onMounted(async () => {
  try {
    const data = await get<{ items: Circle[] }>('/circles/my')
    enrolledCircles.value = data.items ?? []
  } catch (e) {
    console.error('Failed to load schedule:', e)
  } finally {
    loading.value = false
  }
})

useHead({ title: 'Расписание — Digital Urpaq' })
</script>
