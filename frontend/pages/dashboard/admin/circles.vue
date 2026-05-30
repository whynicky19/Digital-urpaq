<template>
  <div>
    <!-- Header -->
    <div class="flex items-center justify-between mb-6">
      <div>
        <h1 class="text-[22px] font-bold text-gray-900 tracking-tight">Кружки</h1>
        <p class="text-[13px] text-gray-400 mt-0.5">{{ total }} кружков</p>
      </div>
      <button @click="openCreate" class="btn-primary btn-sm flex items-center gap-1.5">
        <PlusIcon class="w-4 h-4" /> Добавить кружок
      </button>
    </div>

    <!-- Filters -->
    <div class="card mb-5 p-4">
      <div class="flex flex-wrap gap-3">
        <div class="flex-1 min-w-[180px] relative">
          <MagnifyingGlassIcon class="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
          <input v-model="search" class="input pl-9 text-[14px]" placeholder="Поиск кружков..." @input="debouncedFetch" />
        </div>
        <select v-model="filterDirection" @change="fetchData" class="input text-[14px] w-44">
          <option value="">Все направления</option>
          <option v-for="d in directions" :key="d.value" :value="d.value">{{ d.label }}</option>
        </select>
        <select v-model="filterStatus" @change="fetchData" class="input text-[14px] w-40">
          <option value="">Все статусы</option>
          <option value="open">Открыт</option>
          <option value="closed">Закрыт</option>
          <option value="paused">Приостановлен</option>
        </select>
      </div>
    </div>

    <!-- Loading -->
    <div v-if="loading" class="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
      <div v-for="i in 6" :key="i" class="skeleton h-[120px]" />
    </div>

    <!-- Empty -->
    <div v-else-if="!circles.length" class="card text-center py-16">
      <AcademicCapIcon class="w-12 h-12 text-gray-300 mx-auto mb-3" />
      <p class="text-gray-500 text-[15px]">Кружки не найдены</p>
      <button @click="openCreate" class="btn-primary btn-sm mt-4">Создать первый кружок</button>
    </div>

    <!-- Grid -->
    <div v-else class="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
      <div v-for="circle in circles" :key="circle.id"
        class="card p-4 flex flex-col gap-3">
        <!-- Row 1: name + actions -->
        <div class="flex items-start justify-between gap-2">
          <div class="min-w-0 flex-1">
            <h3 class="font-semibold text-[15px] text-gray-900 leading-snug">{{ circle.name }}</h3>
            <span class="badge text-[11px] mt-1 w-fit" :class="`direction-${circle.direction}`">
              {{ dirLabel(circle.direction) }}
            </span>
          </div>
          <div class="flex gap-1 flex-shrink-0">
            <button @click="openEdit(circle)"
              class="w-8 h-8 flex items-center justify-center rounded-xl hover:bg-gray-100 text-gray-400 hover:text-gray-700 transition-colors">
              <PencilIcon class="w-4 h-4" />
            </button>
            <button @click="confirmDelete(circle)"
              class="w-8 h-8 flex items-center justify-center rounded-xl hover:bg-red-50 text-gray-400 hover:text-red-500 transition-colors">
              <TrashIcon class="w-4 h-4" />
            </button>
          </div>
        </div>

        <!-- Row 2: stats -->
        <div class="flex items-center justify-between text-[12px] pt-2.5 border-t" style="border-color:rgba(60,60,67,0.08)">
          <div class="flex items-center gap-1 text-gray-500">
            <UserGroupIcon class="w-3.5 h-3.5" />
            <span>{{ circle.enrolled_count }}/{{ circle.total_slots }}</span>
          </div>
          <span class="badge text-[11px]" :class="statusClass(circle.status)">{{ statusLabel(circle.status) }}</span>
          <div v-if="circle.room" class="flex items-center gap-1 text-gray-400">
            <MapPinIcon class="w-3.5 h-3.5" />
            <span>{{ circle.room }}</span>
          </div>
        </div>

        <!-- Row 3: teacher -->
        <div v-if="circle.teacher" class="flex items-center gap-1.5 text-[12px] text-gray-400">
          <AcademicCapIcon class="w-3.5 h-3.5 flex-shrink-0" />
          <span class="truncate">{{ circle.teacher.full_name }}</span>
        </div>
      </div>
    </div>

    <!-- Modal -->
    <Teleport to="body">
      <Transition name="modal">
        <div v-if="modal.open"
          class="fixed inset-0 z-[100] flex items-end sm:items-center justify-center p-4"
          style="background:rgba(0,0,0,0.35);backdrop-filter:blur(6px)"
          @click.self="modal.open = false">
          <div class="bg-white rounded-3xl w-full max-w-xl shadow-modal max-h-[92vh] overflow-y-auto animate-scale-in">
            <!-- Header -->
            <div class="flex items-center justify-between px-6 py-4 border-b" style="border-color:rgba(60,60,67,0.1)">
              <h3 class="text-[17px] font-semibold text-gray-900 tracking-tight">
                {{ modal.editId ? 'Редактировать кружок' : 'Новый кружок' }}
              </h3>
              <button @click="modal.open = false"
                class="w-8 h-8 flex items-center justify-center rounded-full hover:bg-gray-100 text-gray-400">
                <XMarkIcon class="w-4 h-4" />
              </button>
            </div>

            <form @submit.prevent="saveCircle" class="px-6 py-5 space-y-4">
              <!-- Name -->
              <div>
                <label class="label">Название *</label>
                <input v-model="form.name" class="input" :class="{'input-error': errors.name}"
                  placeholder="Например: Робототехника" required />
                <p v-if="errors.name" class="text-[12px] text-red-500 mt-1">{{ errors.name }}</p>
              </div>

              <div class="grid grid-cols-2 gap-3">
                <!-- Direction -->
                <div>
                  <label class="label">Направление *</label>
                  <select v-model="form.direction" class="input" required>
                    <option v-for="d in directions" :key="d.value" :value="d.value">{{ d.label }}</option>
                  </select>
                </div>
                <!-- Status -->
                <div>
                  <label class="label">Статус набора</label>
                  <select v-model="form.status" class="input">
                    <option value="open">Открыт</option>
                    <option value="closed">Закрыт</option>
                    <option value="paused">Приостановлен</option>
                  </select>
                </div>
              </div>

              <div class="grid grid-cols-2 gap-3">
                <!-- Slots -->
                <div>
                  <label class="label">Мест</label>
                  <input v-model.number="form.total_slots" class="input" type="number" min="1" max="200" />
                </div>
                <!-- Room -->
                <div>
                  <label class="label">Кабинет</label>
                  <input v-model="form.room" class="input" placeholder="Каб. 214" />
                </div>
              </div>

              <div class="grid grid-cols-2 gap-3">
                <div>
                  <label class="label">Возраст от</label>
                  <input v-model.number="form.age_min" class="input" type="number" placeholder="7" min="4" max="25" />
                </div>
                <div>
                  <label class="label">Возраст до</label>
                  <input v-model.number="form.age_max" class="input" type="number" placeholder="17" min="4" max="25" />
                </div>
              </div>

              <!-- Teacher -->
              <div>
                <label class="label">Преподаватель</label>
                <select v-model.number="form.teacher_id" class="input">
                  <option :value="null">Не назначен</option>
                  <option v-for="t in teachers" :key="t.id" :value="t.id">{{ t.full_name }}</option>
                </select>
              </div>

              <!-- Description -->
              <div>
                <label class="label">Описание</label>
                <textarea v-model="form.description" class="input resize-none" rows="3"
                  placeholder="Краткое описание кружка..." />
              </div>

              <!-- Schedule -->
              <div>
                <div class="flex items-center justify-between mb-2">
                  <label class="label mb-0">Расписание</label>
                  <button type="button" @click="addScheduleRow"
                    class="text-[13px] text-[#007aff] font-medium flex items-center gap-1 hover:opacity-70 transition-opacity">
                    <PlusIcon class="w-3.5 h-3.5" /> Добавить день
                  </button>
                </div>
                <div class="space-y-2">
                  <div v-for="(s, i) in form.schedule" :key="i"
                    class="grid grid-cols-[1fr_100px_28px] gap-2 items-center">
                    <select v-model="s.day" class="input text-[13px]">
                      <option value="">День недели</option>
                      <option v-for="d in weekDays" :key="d.value" :value="d.value">{{ d.label }}</option>
                    </select>
                    <input v-model="s.time" class="input text-[13px]" type="time" />
                    <button type="button" @click="form.schedule!.splice(i, 1)"
                      class="w-7 h-7 flex items-center justify-center rounded-lg hover:bg-red-50 text-gray-300 hover:text-red-400 transition-colors">
                      <XMarkIcon class="w-3.5 h-3.5" />
                    </button>
                  </div>
                </div>
              </div>

              <!-- Error -->
              <div v-if="saveError" class="bg-red-50 text-red-600 text-[13px] rounded-xl px-4 py-3 flex items-center gap-2">
                <ExclamationCircleIcon class="w-4 h-4 flex-shrink-0" />
                {{ saveError }}
              </div>

              <!-- Actions -->
              <div class="flex gap-2.5 pt-1">
                <button type="button" @click="modal.open = false" class="btn-ghost flex-1">Отмена</button>
                <button type="submit" class="btn-primary flex-1" :disabled="saving">
                  <span v-if="saving" class="flex items-center gap-2">
                    <span class="w-3.5 h-3.5 border-2 border-white/40 border-t-white rounded-full animate-spin"></span>
                    Сохранение...
                  </span>
                  <span v-else>{{ modal.editId ? 'Сохранить' : 'Создать кружок' }}</span>
                </button>
              </div>
            </form>
          </div>
        </div>
      </Transition>
    </Teleport>

    <!-- Delete confirm dialog -->
    <Teleport to="body">
      <Transition name="modal">
        <div v-if="deleteTarget"
          class="fixed inset-0 z-[100] flex items-center justify-center p-4"
          style="background:rgba(0,0,0,0.35);backdrop-filter:blur(6px)">
          <div class="bg-white rounded-3xl w-full max-w-sm shadow-modal p-6 animate-scale-in text-center">
            <div class="w-12 h-12 bg-red-50 rounded-2xl flex items-center justify-center mx-auto mb-4">
              <TrashIcon class="w-6 h-6 text-red-500" />
            </div>
            <h3 class="text-[17px] font-semibold text-gray-900 mb-2">Удалить кружок?</h3>
            <p class="text-[14px] text-gray-500 mb-5">«{{ deleteTarget.name }}» будет деактивирован</p>
            <div class="flex gap-2.5">
              <button @click="deleteTarget = null" class="btn-ghost flex-1">Отмена</button>
              <button @click="doDelete" :disabled="deleting" class="btn-danger flex-1">
                {{ deleting ? 'Удаление...' : 'Удалить' }}
              </button>
            </div>
          </div>
        </div>
      </Transition>
    </Teleport>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ layout: 'dashboard', middleware: 'auth' })
import { useApi } from '~/composables/useApi'
import {
  PlusIcon, PencilIcon, TrashIcon, XMarkIcon, MagnifyingGlassIcon,
  UserGroupIcon, AcademicCapIcon, MapPinIcon, ExclamationCircleIcon,
} from '@heroicons/vue/24/outline'
import type { Circle } from '~/types'


const api = useApi()

// State
const circles = ref<Circle[]>([])
const total = ref(0)
const loading = ref(true)
const saving = ref(false)
const deleting = ref(false)
const saveError = ref('')
const search = ref('')
const filterDirection = ref('')
const filterStatus = ref('')

const modal = reactive({ open: false, editId: null as number | null })
const deleteTarget = ref<Circle | null>(null)

const errors = reactive({ name: '' })
const form = reactive({
  name: '',
  direction: 'technical' as string,
  status: 'open' as string,
  total_slots: 20,
  room: '',
  age_min: undefined as number | undefined,
  age_max: undefined as number | undefined,
  teacher_id: null as number | null,
  description: '',
  schedule: [] as { day: string; time: string }[],
})

const teachers = ref<any[]>([])

const directions = [
  { value: 'technical', label: 'Технический' },
  { value: 'creative',  label: 'Творческий' },
  { value: 'sports',    label: 'Спортивный' },
  { value: 'science',   label: 'Научный' },
  { value: 'languages', label: 'Языки' },
  { value: 'art',       label: 'Искусство' },
  { value: 'music',     label: 'Музыка' },
  { value: 'other',     label: 'Другое' },
]

const weekDays = [
  { value: 'monday',    label: 'Понедельник' },
  { value: 'tuesday',   label: 'Вторник' },
  { value: 'wednesday', label: 'Среда' },
  { value: 'thursday',  label: 'Четверг' },
  { value: 'friday',    label: 'Пятница' },
  { value: 'saturday',  label: 'Суббота' },
  { value: 'sunday',    label: 'Воскресенье' },
]

function dirLabel(d: string) {
  return directions.find(x => x.value === d)?.label ?? d
}
function statusClass(s: string) {
  return { open: 'badge-green', closed: 'badge-red', paused: 'badge-yellow' }[s] ?? 'badge-gray'
}
function statusLabel(s: string) {
  return { open: 'Открыт', closed: 'Закрыт', paused: 'Приостановлен' }[s] ?? s
}

function resetForm() {
  form.name = ''
  form.direction = 'technical'
  form.status = 'open'
  form.total_slots = 20
  form.room = ''
  form.age_min = undefined
  form.age_max = undefined
  form.teacher_id = null
  form.description = ''
  form.schedule = []
  errors.name = ''
  saveError.value = ''
}

function openCreate() {
  resetForm()
  modal.editId = null
  modal.open = true
}

function openEdit(circle: Circle) {
  resetForm()
  modal.editId = circle.id
  form.name = circle.name
  form.direction = circle.direction
  form.status = circle.status
  form.total_slots = circle.total_slots
  form.room = circle.room || ''
  form.age_min = circle.age_min ?? undefined
  form.age_max = circle.age_max ?? undefined
  form.teacher_id = circle.teacher_id ?? null
  form.description = circle.description || ''
  // Normalize schedule to {day, time} format
  if (Array.isArray(circle.schedule)) {
    form.schedule = circle.schedule.map((s: any) => ({
      day: s.day || '',
      time: s.time || s.time_start || '',
    }))
  } else {
    form.schedule = []
  }
  modal.open = true
}

function addScheduleRow() {
  form.schedule.push({ day: '', time: '09:00' })
}

function validate() {
  errors.name = form.name.trim().length < 2 ? 'Название обязательно' : ''
  return !errors.name
}

async function saveCircle() {
  if (!validate()) return
  saving.value = true
  saveError.value = ''
  try {
    const payload = {
      name: form.name.trim(),
      direction: form.direction,
      status: form.status,
      total_slots: form.total_slots,
      room: form.room || undefined,
      age_min: form.age_min || undefined,
      age_max: form.age_max || undefined,
      teacher_id: form.teacher_id || undefined,
      description: form.description || undefined,
      schedule: form.schedule.filter(s => s.day && s.time),
    }
    if (modal.editId) {
      await api.put(`/circles/${modal.editId}`, payload)
    } else {
      await api.post('/circles/', payload)
    }
    modal.open = false
    await fetchData()
  } catch (e: any) {
    saveError.value = e.message || 'Ошибка сохранения'
  } finally {
    saving.value = false
  }
}

function confirmDelete(circle: Circle) {
  deleteTarget.value = circle
}

async function doDelete() {
  if (!deleteTarget.value) return
  deleting.value = true
  try {
    await api.delete(`/circles/${deleteTarget.value.id}`)
    deleteTarget.value = null
    await fetchData()
  } catch (e: any) {
    alert(e.message)
  } finally {
    deleting.value = false
  }
}

async function fetchData() {
  loading.value = true
  try {
    const data = await api.get<any>('/circles/', {
      page: 1,
      size: 100,
      search: search.value || undefined,
      direction: filterDirection.value || undefined,
      status: filterStatus.value || undefined,
    })
    circles.value = data.items
    total.value = data.total
  } catch (e: any) {
    console.error('Failed to load circles:', e)
  } finally {
    loading.value = false
  }
}

async function fetchTeachers() {
  try {
    const data = await api.get<any>('/users/', { role: 'teacher', limit: 200 })
    teachers.value = data.items ?? []
  } catch {}
}

let debounceTimer: any
function debouncedFetch() {
  clearTimeout(debounceTimer)
  debounceTimer = setTimeout(fetchData, 350)
}

onMounted(() => {
  fetchData()
  fetchTeachers()
})
</script>

<style scoped>
.modal-enter-active, .modal-leave-active { transition: all 0.2s ease; }
.modal-enter-from, .modal-leave-to { opacity: 0; }
.modal-enter-from .bg-white, .modal-leave-to .bg-white { transform: scale(0.96) translateY(8px); }

@keyframes spin { to { transform: rotate(360deg); } }
.animate-spin { animation: spin 0.8s linear infinite; }
</style>
