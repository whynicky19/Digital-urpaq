<template>
  <div>
    <!-- Hero -->
    <section class="relative overflow-hidden" style="background:linear-gradient(155deg,#007aff 0%,#0056b3 45%,#003f80 100%)">
      <div class="absolute inset-0 opacity-10">
        <div class="absolute top-10 right-20 w-72 h-72 rounded-full bg-white/20 blur-3xl" />
        <div class="absolute bottom-10 left-10 w-96 h-96 rounded-full bg-white/10 blur-3xl" />
      </div>
      <div class="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20 sm:py-28">
        <div class="max-w-2xl">
          <div class="inline-flex items-center gap-2 bg-white/15 backdrop-blur-sm text-white text-[13px] font-medium px-3.5 py-1.5 rounded-full mb-6 border border-white/20">
            <SparklesIcon class="w-3.5 h-3.5" />
            Дворец школьников Петропавловска
          </div>
          <h1 class="text-[40px] sm:text-[52px] font-bold text-white leading-tight tracking-tight mb-5">
            Digital<br>Urpaq
          </h1>
          <p class="text-[17px] text-white/75 leading-relaxed mb-8 max-w-lg">
            Развивай таланты, находи друзей и открывай новые возможности в наших кружках и секциях
          </p>
          <div class="flex flex-wrap gap-3">
            <NuxtLink to="/circles" class="btn-primary btn-lg bg-white text-[#007aff] hover:bg-white/90 shadow-none">
              Найти кружок
            </NuxtLink>
            <NuxtLink to="/auth/register"
              class="btn-lg text-white border border-white/30 hover:bg-white/10 transition-all"
              style="border-radius:14px;padding:14px 28px;font-size:17px;font-weight:600">
              Зарегистрироваться
            </NuxtLink>
          </div>
        </div>
      </div>
    </section>

    <!-- Stats -->
    <section class="bg-white border-b" style="border-color:rgba(60,60,67,0.1)">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div class="grid grid-cols-3 sm:grid-cols-4 gap-6 text-center">
          <div v-for="s in stats" :key="s.label">
            <p class="text-[28px] sm:text-[36px] font-bold text-gray-900 tracking-tight">{{ s.value }}</p>
            <p class="text-[13px] text-gray-400 mt-0.5">{{ s.label }}</p>
          </div>
        </div>
      </div>
    </section>

    <!-- Why us -->
    <section class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
      <h2 class="text-[28px] font-bold text-gray-900 tracking-tight mb-8">Почему Digital Urpaq?</h2>
      <div class="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div v-for="card in whyCards" :key="card.title" class="card p-5">
          <div class="w-11 h-11 rounded-2xl flex items-center justify-center mb-4" :class="card.bg">
            <component :is="card.icon" class="w-6 h-6" :class="card.color" />
          </div>
          <h3 class="font-semibold text-[15px] text-gray-900 mb-1.5">{{ card.title }}</h3>
          <p class="text-[13px] text-gray-400 leading-snug">{{ card.desc }}</p>
        </div>
      </div>
    </section>

    <!-- Directions -->
    <section class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pb-16">
      <div class="flex items-center justify-between mb-6">
        <h2 class="text-[28px] font-bold text-gray-900 tracking-tight">Направления</h2>
        <NuxtLink to="/circles" class="text-[14px] text-[#007aff] font-semibold hover:opacity-70 transition-opacity">
          Все кружки
        </NuxtLink>
      </div>
      <div class="grid grid-cols-2 sm:grid-cols-4 gap-3">
        <NuxtLink v-for="dir in directions" :key="dir.value"
          :to="`/circles?direction=${dir.value}`"
          class="card-hover p-5 flex flex-col items-center gap-3 text-center group">
          <div class="w-12 h-12 rounded-2xl flex items-center justify-center" :class="dir.bg">
            <component :is="dir.icon" class="w-6 h-6" :class="dir.color" />
          </div>
          <div>
            <p class="font-semibold text-[14px] text-gray-900">{{ dir.label }}</p>
            <p class="text-[12px] text-gray-400 mt-0.5">{{ dir.sub }}</p>
          </div>
        </NuxtLink>
      </div>
    </section>

    <!-- Popular circles -->
    <section v-if="circles.length" class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pb-16">
      <div class="flex items-center justify-between mb-6">
        <h2 class="text-[28px] font-bold text-gray-900 tracking-tight">Популярные кружки</h2>
        <NuxtLink to="/circles" class="text-[14px] text-[#007aff] font-semibold hover:opacity-70 transition-opacity">
          Смотреть все
        </NuxtLink>
      </div>
      <div class="grid sm:grid-cols-2 lg:grid-cols-3 gap-5">
        <CircleCard v-for="circle in circles" :key="circle.id" :circle="circle" />
      </div>
    </section>

    <!-- CTA -->
    <section class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pb-16">
      <div class="bg-[#007aff] rounded-3xl p-8 sm:p-12 text-center relative overflow-hidden">
        <div class="absolute inset-0 opacity-20">
          <div class="absolute top-5 right-10 w-48 h-48 rounded-full bg-white/30 blur-3xl" />
        </div>
        <div class="relative">
          <h2 class="text-[28px] sm:text-[36px] font-bold text-white tracking-tight mb-3">
            Начни прямо сейчас
          </h2>
          <p class="text-white/70 text-[16px] mb-7 max-w-md mx-auto">
            Зарегистрируйся и найди кружок, который тебе подойдёт
          </p>
          <NuxtLink to="/auth/register"
            class="inline-flex items-center gap-2 bg-white text-[#007aff] font-bold px-8 py-3.5 rounded-2xl hover:bg-white/90 transition-all text-[16px] shadow-lg">
            Записаться бесплатно
            <ArrowRightIcon class="w-4 h-4" />
          </NuxtLink>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { useApi } from '~/composables/useApi'
import {
  SparklesIcon, ArrowRightIcon, AcademicCapIcon, UserGroupIcon,
  TrophyIcon, ClockIcon, ComputerDesktopIcon, PaintBrushIcon,
  BoltIcon, BeakerIcon, MusicalNoteIcon, LanguageIcon,
  StarIcon, ShieldCheckIcon,
} from '@heroicons/vue/24/outline'
import type { Circle } from '~/types'

const api = useApi()
const circles = ref<Circle[]>([])

const stats = [
  { value: '20+', label: 'Кружков' },
  { value: '500+', label: 'Учащихся' },
  { value: '30+', label: 'Педагогов' },
  { value: '10+', label: 'Лет опыта' },
]

const whyCards = [
  { icon: AcademicCapIcon, title: 'Опытные педагоги', desc: 'Профессионалы с многолетним стажем', bg: 'bg-blue-50', color: 'text-[#007aff]' },
  { icon: TrophyIcon, title: 'Результаты', desc: 'Победители олимпиад и конкурсов', bg: 'bg-amber-50', color: 'text-amber-500' },
  { icon: UserGroupIcon, title: 'Дружная среда', desc: 'Команда единомышленников', bg: 'bg-green-50', color: 'text-green-600' },
  { icon: ClockIcon, title: 'Удобный график', desc: 'Занятия в удобное время', bg: 'bg-purple-50', color: 'text-purple-500' },
]

const directions = [
  { value: 'technical', label: 'Технический', sub: 'IT, робототехника', icon: ComputerDesktopIcon, bg: 'bg-blue-50', color: 'text-[#007aff]' },
  { value: 'creative',  label: 'Творческий',  sub: 'Дизайн, фото', icon: PaintBrushIcon, bg: 'bg-purple-50', color: 'text-purple-500' },
  { value: 'sports',    label: 'Спортивный',  sub: 'Командные игры', icon: BoltIcon, bg: 'bg-green-50', color: 'text-green-600' },
  { value: 'science',   label: 'Научный',     sub: 'Математика, физика', icon: BeakerIcon, bg: 'bg-cyan-50', color: 'text-cyan-600' },
  { value: 'music',     label: 'Музыка',      sub: 'Вокал, инструменты', icon: MusicalNoteIcon, bg: 'bg-violet-50', color: 'text-violet-500' },
  { value: 'languages', label: 'Языки',       sub: 'Английский, русский', icon: LanguageIcon, bg: 'bg-orange-50', color: 'text-orange-500' },
  { value: 'art',       label: 'Искусство',   sub: 'Живопись, лепка', icon: StarIcon, bg: 'bg-pink-50', color: 'text-pink-500' },
  { value: 'other',     label: 'Другое',      sub: 'Прочее', icon: SparklesIcon, bg: 'bg-gray-100', color: 'text-gray-500' },
]

onMounted(async () => {
  try {
    const data = await api.get<any>('/circles/', { page: 1, size: 6, status: 'open' })
    circles.value = data.items
  } catch {}
})

useHead({ title: 'Digital Urpaq — Дворец школьников' })
</script>
