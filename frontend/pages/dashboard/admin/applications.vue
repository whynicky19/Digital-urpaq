<template>
  <div>
    <div class="flex items-center justify-between mb-6">
      <div>
        <h1 class="text-[22px] font-bold text-gray-900 tracking-tight">Заявки</h1>
        <p class="text-[13px] text-gray-400 mt-0.5">{{ total }} заявок</p>
      </div>
    </div>

    <!-- Status tabs -->
    <div class="flex gap-1.5 flex-wrap mb-5">
      <button v-for="tab in tabs" :key="tab.value"
        @click="activeTab = tab.value; fetchData()"
        class="px-4 py-2 rounded-xl text-[13px] font-semibold transition-all"
        :class="activeTab === tab.value
          ? 'bg-[#007aff] text-white shadow-blue'
          : 'bg-white text-gray-500 hover:bg-gray-100 border border-gray-200'">
        {{ tab.label }}
        <span v-if="counts[tab.value]" class="ml-1.5 text-[11px] opacity-70">({{ counts[tab.value] }})</span>
      </button>
    </div>

    <div v-if="loading" class="space-y-3">
      <div v-for="i in 5" :key="i" class="skeleton h-[76px]" />
    </div>

    <div v-else-if="!items.length" class="card text-center py-16">
      <ClipboardDocumentListIcon class="w-10 h-10 text-gray-300 mx-auto mb-3" />
      <p class="text-gray-400 text-[15px]">Заявок нет</p>
    </div>

    <div v-else class="space-y-2.5">
      <div v-for="app in items" :key="app.id"
        class="card p-4 flex items-center gap-4 hover:shadow-elevated transition-shadow cursor-pointer"
        @click="openDetail(app)">
        <div class="w-2.5 h-2.5 rounded-full flex-shrink-0" :class="dotClass(app.status)" />
        <div class="flex-1 min-w-0">
          <div class="flex items-center gap-2 flex-wrap">
            <span class="font-semibold text-[15px] text-gray-900">{{ app.student_name }}</span>
            <span class="text-[12px] text-gray-400">{{ app.student_age }} лет</span>
            <span class="badge text-[11px]" :class="statusClass(app.status)">{{ statusLabel(app.status) }}</span>
          </div>
          <p class="text-[13px] text-gray-400 mt-0.5 truncate">
            {{ app.circle?.name }} · {{ formatDate(app.created_at) }}
          </p>
        </div>
        <ChevronRightIcon class="w-4 h-4 text-gray-300 flex-shrink-0" />
      </div>
    </div>

    <!-- Detail modal — uses boolean ref, not expression -->
    <AppModal v-model="modalOpen" :title="selected ? 'Заявка #' + selected.id : ''"
      @update:modelValue="val => { if (!val) selected = null; modalOpen = val }">
      <template v-if="selected">
        <div class="space-y-4">
          <div class="grid grid-cols-2 gap-3">
            <div class="bg-gray-50 rounded-2xl p-3">
              <p class="text-[11px] text-gray-400 mb-0.5">Ученик</p>
              <p class="font-semibold text-[14px] text-gray-900">{{ selected.student_name }}</p>
              <p class="text-[12px] text-gray-500">{{ selected.student_age }} лет</p>
            </div>
            <div class="bg-gray-50 rounded-2xl p-3">
              <p class="text-[11px] text-gray-400 mb-0.5">Кружок</p>
              <p class="font-semibold text-[14px] text-gray-900">{{ selected.circle?.name }}</p>
            </div>
          </div>

          <div v-if="selected.contact_phone || selected.comment" class="space-y-2">
            <div v-if="selected.contact_phone" class="flex items-center gap-2 text-[14px]">
              <PhoneIcon class="w-4 h-4 text-gray-400" />
              <span class="text-gray-700">{{ selected.contact_phone }}</span>
            </div>
            <div v-if="selected.comment"
              class="text-[14px] text-gray-600 bg-gray-50 rounded-xl p-3">
              {{ selected.comment }}
            </div>
          </div>

          <div>
            <label class="label">Статус</label>
            <select v-model="newStatus" class="input">
              <option value="new">Новая</option>
              <option value="pending">В ожидании</option>
              <option value="approved">Одобрена</option>
              <option value="rejected">Отклонена</option>
            </select>
          </div>

          <div>
            <label class="label">Комментарий администратора</label>
            <textarea v-model="adminComment" class="input resize-none" rows="2"
              placeholder="Необязательно" />
          </div>

          <p v-if="statusError" class="text-[13px] text-red-500 bg-red-50 rounded-xl px-3 py-2">
            {{ statusError }}
          </p>
        </div>
      </template>
      <template #footer>
        <div class="flex gap-2.5">
          <button @click="closeModal" class="btn-ghost flex-1">Закрыть</button>
          <button @click="updateStatus" :disabled="updatingStatus" class="btn-primary flex-1">
            {{ updatingStatus ? 'Сохранение...' : 'Сохранить' }}
          </button>
        </div>
      </template>
    </AppModal>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ layout: 'dashboard', middleware: 'auth' })
import { useApi } from '~/composables/useApi'
import { ClipboardDocumentListIcon, ChevronRightIcon, PhoneIcon } from '@heroicons/vue/24/outline'


const api = useApi()

const activeTab = ref('all')
const items = ref<any[]>([])
const total = ref(0)
const loading = ref(true)

// Modal state — separate boolean ref so v-model is a plain member expression
const modalOpen = ref(false)
const selected = ref<any>(null)
const newStatus = ref('')
const adminComment = ref('')
const updatingStatus = ref(false)
const statusError = ref('')

const counts = reactive<Record<string, number>>({
  all: 0, new: 0, pending: 0, approved: 0, rejected: 0,
})

const tabs = [
  { value: 'all',      label: 'Все' },
  { value: 'new',      label: 'Новые' },
  { value: 'pending',  label: 'Ожидание' },
  { value: 'approved', label: 'Одобрены' },
  { value: 'rejected', label: 'Отклонены' },
]

function openDetail(app: any) {
  selected.value = app
  newStatus.value = app.status
  adminComment.value = app.admin_comment || ''
  statusError.value = ''
  modalOpen.value = true
}

function closeModal() {
  modalOpen.value = false
  selected.value = null
}

async function fetchData() {
  loading.value = true
  try {
    const data = await api.get<any>('/applications/', {
      status: activeTab.value !== 'all' ? activeTab.value : undefined,
      page: 1,
      size: 100,
    })
    items.value = data.items
    total.value = data.total
    counts.all = total.value
  } finally {
    loading.value = false
  }
}

async function fetchCounts() {
  for (const s of ['new', 'pending', 'approved', 'rejected']) {
    try {
      const d = await api.get<any>('/applications/', { status: s, page: 1, size: 1 })
      counts[s] = d.total
    } catch {}
  }
}

async function updateStatus() {
  if (!selected.value) return
  updatingStatus.value = true
  statusError.value = ''
  try {
    await api.patch(`/applications/${selected.value.id}/status`, {
      status: newStatus.value,
      admin_comment: adminComment.value || undefined,
    })
    closeModal()
    await fetchData()
    await fetchCounts()
  } catch (e: any) {
    statusError.value = e.message || 'Ошибка'
  } finally {
    updatingStatus.value = false
  }
}

function dotClass(s: string) {
  return { new: 'bg-blue-400', pending: 'bg-amber-400', approved: 'bg-green-400', rejected: 'bg-red-400' }[s] ?? 'bg-gray-300'
}
function statusClass(s: string) {
  return { new: 'badge-blue', pending: 'badge-yellow', approved: 'badge-green', rejected: 'badge-red' }[s] ?? 'badge-gray'
}
function statusLabel(s: string) {
  return { new: 'Новая', pending: 'Ожидание', approved: 'Одобрена', rejected: 'Отклонена' }[s] ?? s
}
function formatDate(d: string) {
  return new Date(d).toLocaleDateString('ru-RU', { day: 'numeric', month: 'short' })
}

onMounted(() => {
  fetchData()
  fetchCounts()
})

useHead({ title: 'Заявки — Digital Urpaq' })
</script>
