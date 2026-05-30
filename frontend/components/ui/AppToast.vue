<template>
  <Teleport to="body">
    <div class="fixed top-4 right-4 z-[200] flex flex-col gap-2 pointer-events-none">
      <TransitionGroup name="toast">
        <div v-for="toast in toasts" :key="toast.id"
          class="pointer-events-auto flex items-start gap-3 px-4 py-3 rounded-2xl text-[13px] font-medium min-w-[260px] max-w-xs shadow-elevated"
          :class="typeClass(toast.type)">
          <component :is="typeIcon(toast.type)" class="w-4 h-4 mt-0.5 flex-shrink-0" />
          <span class="flex-1 leading-snug">{{ toast.message }}</span>
          <button @click="remove(toast.id)"
            class="opacity-50 hover:opacity-100 transition-opacity flex-shrink-0 mt-0.5">
            <XMarkIcon class="w-3.5 h-3.5" />
          </button>
        </div>
      </TransitionGroup>
    </div>
  </Teleport>
</template>

<script setup lang="ts">
import {
  CheckCircleIcon, XCircleIcon, ExclamationTriangleIcon,
  InformationCircleIcon, XMarkIcon
} from '@heroicons/vue/24/solid'

interface Toast { id: number; message: string; type: 'success' | 'error' | 'info' | 'warning' }

const toasts = ref<Toast[]>([])
let nextId = 0

function add(message: string, type: Toast['type'] = 'info', duration = 4000) {
  const id = ++nextId
  toasts.value.push({ id, message, type })
  if (duration > 0) setTimeout(() => remove(id), duration)
}

function remove(id: number) {
  const i = toasts.value.findIndex(t => t.id === id)
  if (i !== -1) toasts.value.splice(i, 1)
}

function typeClass(type: Toast['type']) {
  return {
    success: 'bg-white text-green-700 border border-green-100',
    error:   'bg-white text-red-600 border border-red-100',
    warning: 'bg-white text-amber-700 border border-amber-100',
    info:    'bg-white text-[#007aff] border border-blue-100',
  }[type]
}

function typeIcon(type: Toast['type']) {
  return { success: CheckCircleIcon, error: XCircleIcon, warning: ExclamationTriangleIcon, info: InformationCircleIcon }[type]
}

defineExpose({ add })
</script>

<style scoped>
.toast-enter-active, .toast-leave-active { transition: all 0.25s ease; }
.toast-enter-from { opacity: 0; transform: translateX(12px); }
.toast-leave-to { opacity: 0; transform: translateX(12px); }
</style>
