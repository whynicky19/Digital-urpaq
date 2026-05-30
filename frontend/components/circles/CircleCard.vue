<template>
  <NuxtLink :to="`/circles/${circle.id}`" class="card-hover block p-0 overflow-hidden group">
    <!-- Image / color header -->
    <div class="h-36 relative overflow-hidden" :class="directionBg">
      <img v-if="circle.image_url" :src="circle.image_url" :alt="circle.name"
        class="w-full h-full object-cover" />
      <div v-else class="w-full h-full flex items-center justify-center">
        <component :is="directionIcon" class="w-12 h-12 opacity-25 text-white" />
      </div>
      <!-- Status badge -->
      <div class="absolute top-3 right-3">
        <span class="badge text-[11px]" :class="statusClass">{{ statusLabel }}</span>
      </div>
    </div>

    <!-- Body -->
    <div class="p-4">
      <div class="flex items-start justify-between gap-2 mb-2">
        <h3 class="font-semibold text-[15px] text-gray-900 leading-snug line-clamp-2">{{ circle.name }}</h3>
      </div>
      <span class="badge text-[11px] mb-3 block w-fit" :class="`direction-${circle.direction}`">
        {{ directionLabel }}
      </span>

      <p v-if="circle.description" class="text-[13px] text-gray-400 line-clamp-2 mb-3 leading-snug">
        {{ circle.description }}
      </p>

      <!-- Meta row -->
      <div class="flex items-center justify-between text-[12px] text-gray-400 pt-3 border-t" style="border-color:rgba(60,60,67,0.1)">
        <div class="flex items-center gap-1">
          <UserGroupIcon class="w-3.5 h-3.5" />
          <span>{{ circle.enrolled_count }}/{{ circle.total_slots }}</span>
        </div>
        <div v-if="circle.age_min || circle.age_max" class="flex items-center gap-1">
          <span>{{ circle.age_min || '?' }}–{{ circle.age_max || '?' }} лет</span>
        </div>
        <div v-if="circle.teacher" class="flex items-center gap-1 min-w-0">
          <AcademicCapIcon class="w-3.5 h-3.5 flex-shrink-0" />
          <span class="truncate max-w-[80px]">{{ circle.teacher.full_name.split(' ')[0] }}</span>
        </div>
      </div>
    </div>
  </NuxtLink>
</template>

<script setup lang="ts">
import {
  UserGroupIcon, AcademicCapIcon, ComputerDesktopIcon, SparklesIcon,
  MusicalNoteIcon, BeakerIcon, PaintBrushIcon, LanguageIcon,
  BoltIcon, GlobeAltIcon,
} from '@heroicons/vue/24/outline'
import type { Circle } from '~/types'

const props = defineProps<{ circle: Circle }>()

const directionMeta: Record<string, { label: string; bg: string; icon: any }> = {
  technical:  { label: 'Технический',  bg: 'bg-blue-500',  icon: ComputerDesktopIcon },
  creative:   { label: 'Творческий',   bg: 'bg-purple-500',icon: SparklesIcon },
  sports:     { label: 'Спортивный',   bg: 'bg-green-500', icon: BoltIcon },
  science:    { label: 'Научный',      bg: 'bg-cyan-500',  icon: BeakerIcon },
  languages:  { label: 'Языки',        bg: 'bg-orange-400',icon: LanguageIcon },
  art:        { label: 'Искусство',    bg: 'bg-pink-500',  icon: PaintBrushIcon },
  music:      { label: 'Музыка',       bg: 'bg-violet-500',icon: MusicalNoteIcon },
  other:      { label: 'Другое',       bg: 'bg-gray-400',  icon: GlobeAltIcon },
}

const meta = computed(() => directionMeta[props.circle.direction] ?? directionMeta.other)
const directionLabel = computed(() => meta.value.label)
const directionBg = computed(() => meta.value.bg)
const directionIcon = computed(() => meta.value.icon)

const statusClass = computed(() => ({
  open:   'badge-green',
  closed: 'badge-red',
  paused: 'badge-yellow',
}[props.circle.status] ?? 'badge-gray'))

const statusLabel = computed(() => ({
  open: 'Набор открыт', closed: 'Закрыт', paused: 'Приостановлен',
}[props.circle.status] ?? props.circle.status))
</script>
