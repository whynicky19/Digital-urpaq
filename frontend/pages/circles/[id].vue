<template>
  <div class="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
    <NuxtLink to="/circles"
      class="inline-flex items-center gap-1.5 text-[14px] text-gray-400 hover:text-gray-700 mb-6 transition-colors">
      <ChevronLeftIcon class="w-4 h-4" /> Назад к кружкам
    </NuxtLink>

    <div v-if="loading" class="space-y-5">
      <div class="skeleton h-72 rounded-3xl" />
      <div class="skeleton h-40 rounded-2xl" />
    </div>

    <template v-else-if="circle">
      <div class="grid lg:grid-cols-3 gap-6">
        <!-- Main -->
        <div class="lg:col-span-2 space-y-5">
          <!-- Hero -->
          <div class="relative h-64 sm:h-80 rounded-3xl overflow-hidden" :class="heroBg">
            <img v-if="circle.image_url" :src="circle.image_url" :alt="circle.name"
              class="w-full h-full object-cover" />
            <div v-else class="w-full h-full flex items-center justify-center">
              <component :is="dirIcon" class="w-20 h-20 text-white opacity-20" />
            </div>
            <div class="absolute inset-0 bg-gradient-to-t from-black/50 via-transparent to-transparent" />
            <div class="absolute bottom-5 left-5 text-white">
              <span class="badge bg-white/20 text-white border border-white/30 text-[12px] mb-2 block w-fit backdrop-blur-sm">
                {{ dirLabel }}
              </span>
              <h1 class="text-[24px] sm:text-[28px] font-bold leading-tight tracking-tight">{{ circle.name }}</h1>
            </div>
          </div>

          <!-- About -->
          <div class="card">
            <h2 class="text-[17px] font-semibold text-gray-900 mb-3">О кружке</h2>
            <p class="text-[15px] text-gray-500 leading-relaxed whitespace-pre-wrap">
              {{ circle.description || 'Описание не указано' }}
            </p>
          </div>

          <!-- Schedule -->
          <div v-if="schedule.length" class="card">
            <h2 class="text-[17px] font-semibold text-gray-900 mb-3 flex items-center gap-2">
              <CalendarIcon class="w-5 h-5 text-[#007aff]" /> Расписание
            </h2>
            <div class="space-y-2">
              <div v-for="s in schedule" :key="s.day + s.time"
                class="flex items-center justify-between py-2.5 px-3 rounded-xl"
                style="background:rgba(0,122,255,0.05)">
                <span class="font-medium text-[14px] text-gray-800">{{ dayLabel(s.day) }}</span>
                <span class="text-[14px] text-gray-500 font-mono">{{ s.time }}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- Sidebar -->
        <div class="space-y-4">
          <!-- Info card -->
          <div class="card space-y-3">
            <!-- Spots -->
            <div>
              <div class="flex justify-between text-[13px] text-gray-400 mb-1.5">
                <span>Мест занято</span>
                <span class="font-semibold text-gray-700">{{ circle.enrolled_count }}/{{ circle.total_slots }}</span>
              </div>
              <div class="h-1.5 bg-gray-100 rounded-full overflow-hidden">
                <div class="h-full rounded-full transition-all duration-500"
                  :class="spotsPercent > 80 ? 'bg-red-400' : 'bg-[#007aff]'"
                  :style="{ width: `${spotsPercent}%` }" />
              </div>
            </div>
            <div class="divider" />

            <div v-if="circle.age_min || circle.age_max" class="flex justify-between text-[14px]">
              <span class="text-gray-400 flex items-center gap-1.5">
                <UserIcon class="w-4 h-4" /> Возраст
              </span>
              <span class="font-medium text-gray-800">{{ circle.age_min || '?' }}–{{ circle.age_max || '?' }} лет</span>
            </div>

            <div v-if="circle.room" class="flex justify-between text-[14px]">
              <span class="text-gray-400 flex items-center gap-1.5">
                <MapPinIcon class="w-4 h-4" /> Кабинет
              </span>
              <span class="font-medium text-gray-800">{{ circle.room }}</span>
            </div>

            <div v-if="circle.teacher" class="flex justify-between text-[14px]">
              <span class="text-gray-400 flex items-center gap-1.5">
                <AcademicCapIcon class="w-4 h-4" /> Педагог
              </span>
              <span class="font-medium text-gray-800 text-right">{{ circle.teacher.full_name }}</span>
            </div>

            <div class="flex justify-between text-[14px]">
              <span class="text-gray-400">Набор</span>
              <span class="badge text-[11px]" :class="statusClass">{{ statusLabel }}</span>
            </div>
          </div>

          <!-- Apply -->
          <template v-if="auth.isAuthenticated">
            <div v-if="hasApplication" class="card text-center py-4">
              <CheckCircleIcon class="w-8 h-8 text-green-500 mx-auto mb-2" />
              <p class="text-[14px] font-medium text-gray-800">Заявка подана</p>
              <p class="text-[12px] text-gray-400 mt-0.5">Ожидайте рассмотрения</p>
            </div>
            <div v-else-if="circle.status === 'open' && !isFull">
              <button @click="applyModal = true" class="btn-primary w-full">
                Подать заявку
              </button>
            </div>
            <div v-else class="card text-center py-3">
              <p class="text-[13px] text-gray-400">{{ isFull ? 'Мест нет' : 'Набор закрыт' }}</p>
            </div>
          </template>
          <template v-else>
            <NuxtLink to="/auth/login" class="btn-primary w-full text-center block">
              Войти для записи
            </NuxtLink>
          </template>
        </div>
      </div>
    </template>

    <div v-else class="card text-center py-20">
      <p class="text-gray-400 text-[15px]">Кружок не найден</p>
      <NuxtLink to="/circles" class="btn-primary btn-sm mt-4 inline-block">К списку</NuxtLink>
    </div>

    <!-- Apply modal -->
    <Teleport to="body">
      <Transition name="modal">
        <div v-if="applyModal"
          class="fixed inset-0 z-50 flex items-end sm:items-center justify-center p-4"
          style="background:rgba(0,0,0,0.35);backdrop-filter:blur(6px)"
          @click.self="applyModal = false">
          <div class="bg-white rounded-3xl w-full max-w-md shadow-modal animate-scale-in">
            <div class="flex items-center justify-between px-6 py-4 border-b" style="border-color:rgba(60,60,67,0.1)">
              <h3 class="text-[17px] font-semibold text-gray-900">Запись в кружок</h3>
              <button @click="applyModal = false"
                class="w-8 h-8 flex items-center justify-center rounded-full hover:bg-gray-100 text-gray-400">
                <XMarkIcon class="w-4 h-4" />
              </button>
            </div>
            <form @submit.prevent="submitApplication" class="px-6 py-5 space-y-4">
              <div>
                <label class="label">Имя ребёнка *</label>
                <input v-model="applyForm.student_name" class="input" required placeholder="Иванов Иван" />
              </div>
              <div>
                <label class="label">Возраст *</label>
                <input v-model.number="applyForm.student_age" class="input" type="number" required min="4" max="25" />
              </div>
              <div>
                <label class="label">Телефон для связи</label>
                <input v-model="applyForm.contact_phone" class="input" placeholder="+7 (777) 000-00-00" />
              </div>
              <div>
                <label class="label">Комментарий</label>
                <textarea v-model="applyForm.comment" class="input resize-none" rows="2"
                  placeholder="Дополнительная информация..." />
              </div>
              <p v-if="applyError" class="text-[13px] text-red-500 bg-red-50 rounded-xl px-3 py-2">{{ applyError }}</p>
              <div class="flex gap-2.5 pt-1">
                <button type="button" @click="applyModal = false" class="btn-ghost flex-1">Отмена</button>
                <button type="submit" :disabled="applying" class="btn-primary flex-1">
                  {{ applying ? 'Отправка...' : 'Подать заявку' }}
                </button>
              </div>
            </form>
          </div>
        </div>
      </Transition>
    </Teleport>
  </div>
</template>

<script setup lang="ts">
import { useAuthStore } from '~/stores/auth'
import { useApi } from '~/composables/useApi'
import {
  ChevronLeftIcon, CalendarIcon, UserIcon, MapPinIcon,
  AcademicCapIcon, CheckCircleIcon, XMarkIcon,
  ComputerDesktopIcon, SparklesIcon, BoltIcon, BeakerIcon,
  LanguageIcon, PaintBrushIcon, MusicalNoteIcon, GlobeAltIcon,
} from '@heroicons/vue/24/outline'
import type { Circle } from '~/types'

const route = useRoute()
const api = useApi()
const auth = useAuthStore()

const circle = ref<Circle | null>(null)
const loading = ref(true)
const applyModal = ref(false)
const applying = ref(false)
const applyError = ref('')
const hasApplication = ref(false)

const applyForm = reactive({
  student_name: '',
  student_age: undefined as number | undefined,
  contact_phone: '',
  comment: '',
})

const dirMeta: Record<string, { label: string; bg: string; icon: any }> = {
  technical:  { label: 'Технический',  bg: 'bg-blue-500',   icon: ComputerDesktopIcon },
  creative:   { label: 'Творческий',   bg: 'bg-purple-500', icon: SparklesIcon },
  sports:     { label: 'Спортивный',   bg: 'bg-green-500',  icon: BoltIcon },
  science:    { label: 'Научный',      bg: 'bg-cyan-500',   icon: BeakerIcon },
  languages:  { label: 'Языки',        bg: 'bg-orange-400', icon: LanguageIcon },
  art:        { label: 'Искусство',    bg: 'bg-pink-500',   icon: PaintBrushIcon },
  music:      { label: 'Музыка',       bg: 'bg-violet-500', icon: MusicalNoteIcon },
  other:      { label: 'Другое',       bg: 'bg-gray-400',   icon: GlobeAltIcon },
}

const heroBg  = computed(() => dirMeta[circle.value?.direction ?? '']?.bg ?? 'bg-gray-400')
const dirIcon = computed(() => dirMeta[circle.value?.direction ?? '']?.icon ?? GlobeAltIcon)
const dirLabel = computed(() => dirMeta[circle.value?.direction ?? '']?.label ?? '')

const statusClass = computed(() => ({
  open: 'badge-green', closed: 'badge-red', paused: 'badge-yellow',
}[circle.value?.status ?? ''] ?? 'badge-gray'))

const statusLabel = computed(() => ({
  open: 'Открыт', closed: 'Закрыт', paused: 'Приостановлен',
}[circle.value?.status ?? ''] ?? ''))

const spotsPercent = computed(() => {
  if (!circle.value) return 0
  return Math.round((circle.value.enrolled_count / circle.value.total_slots) * 100)
})

const isFull = computed(() => circle.value ? circle.value.enrolled_count >= circle.value.total_slots : false)

const schedule = computed(() => {
  if (!circle.value?.schedule) return []
  const s = circle.value.schedule
  if (typeof s === 'string') { try { return JSON.parse(s) } catch { return [] } }
  return Array.isArray(s) ? s : []
})

const dayLabels: Record<string, string> = {
  monday: 'Понедельник', tuesday: 'Вторник', wednesday: 'Среда',
  thursday: 'Четверг', friday: 'Пятница', saturday: 'Суббота', sunday: 'Воскресенье',
}
function dayLabel(d: string) { return dayLabels[d] || d }

async function fetchCircle() {
  loading.value = true
  try {
    circle.value = await api.get<Circle>(`/circles/${route.params.id}`)
    if (auth.isAuthenticated) {
      try {
        const apps = await api.get<any>('/applications/my')
        hasApplication.value = (apps.items ?? []).some(
          (a: any) => a.circle_id === circle.value?.id && ['new','pending','approved'].includes(a.status)
        )
      } catch {}
    }
  } finally {
    loading.value = false
  }
}

async function submitApplication() {
  if (!circle.value) return
  applying.value = true
  applyError.value = ''
  try {
    await api.post('/applications/', {
      circle_id: circle.value.id,
      student_name: applyForm.student_name,
      student_age: applyForm.student_age,
      contact_phone: applyForm.contact_phone || undefined,
      comment: applyForm.comment || undefined,
    })
    applyModal.value = false
    hasApplication.value = true
  } catch (e: any) {
    applyError.value = e.message || 'Ошибка при подаче заявки'
  } finally {
    applying.value = false
  }
}

onMounted(fetchCircle)
useHead({ title: computed(() => `${circle.value?.name ?? 'Кружок'} — Digital Urpaq`) })
</script>

<style scoped>
.modal-enter-active, .modal-leave-active { transition: all 0.2s ease; }
.modal-enter-from, .modal-leave-to { opacity: 0; }
</style>
