<template>
  <Teleport to="body">
    <Transition name="modal">
      <div v-if="modelValue"
        class="fixed inset-0 z-50 flex items-end sm:items-center justify-center p-4"
        style="background:rgba(0,0,0,0.35);backdrop-filter:blur(6px)"
        @click.self="$emit('update:modelValue', false)">
        <div class="bg-white rounded-3xl w-full shadow-modal overflow-hidden animate-scale-in"
          :class="sizeClass">
          <!-- Header -->
          <div v-if="title || $slots.header"
            class="flex items-center justify-between px-6 py-4 border-b"
            style="border-color:rgba(60,60,67,0.1)">
            <slot name="header">
              <h3 class="text-[17px] font-semibold text-gray-900 tracking-tight">{{ title }}</h3>
            </slot>
            <button @click="$emit('update:modelValue', false)"
              class="w-8 h-8 flex items-center justify-center rounded-full hover:bg-gray-100 text-gray-400 transition-colors">
              <XMarkIcon class="w-4 h-4" />
            </button>
          </div>
          <!-- Body -->
          <div class="overflow-y-auto max-h-[80vh] px-6 py-5">
            <slot />
          </div>
          <!-- Footer -->
          <div v-if="$slots.footer" class="px-6 py-4 border-t bg-gray-50" style="border-color:rgba(60,60,67,0.1)">
            <slot name="footer" />
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup lang="ts">
import { XMarkIcon } from '@heroicons/vue/24/outline'

const props = withDefaults(defineProps<{
  modelValue: boolean
  title?: string
  size?: 'sm' | 'md' | 'lg' | 'xl'
}>(), { size: 'md' })

defineEmits<{ 'update:modelValue': [v: boolean] }>()

const sizeClass = computed(() => ({
  sm: 'max-w-sm', md: 'max-w-lg', lg: 'max-w-2xl', xl: 'max-w-4xl',
}[props.size]))
</script>

<style scoped>
.modal-enter-active, .modal-leave-active { transition: all 0.2s ease; }
.modal-enter-from, .modal-leave-to { opacity: 0; }
</style>
