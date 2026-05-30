import type { Config } from 'tailwindcss'

export default {
  content: [
    './components/**/*.{js,vue,ts}',
    './layouts/**/*.vue',
    './pages/**/*.vue',
    './plugins/**/*.{js,ts}',
    './app.vue',
  ],
  theme: {
    extend: {
      fontFamily: {
        display: ['-apple-system', 'SF Pro Display', 'Unbounded', 'system-ui', 'sans-serif'],
        body:    ['-apple-system', 'SF Pro Text', 'Onest', 'system-ui', 'sans-serif'],
        sans:    ['-apple-system', 'SF Pro Text', 'Onest', 'system-ui', 'sans-serif'],
      },
      colors: {
        // Apple system colors
        blue:   { DEFAULT: '#007aff', dark: '#0056b3', light: 'rgba(0,122,255,0.1)' },
        green:  { DEFAULT: '#34c759', dark: '#1a9e3f', light: 'rgba(52,199,89,0.12)' },
        orange: { DEFAULT: '#ff9500', dark: '#b86e00', light: 'rgba(255,149,0,0.12)' },
        red:    { DEFAULT: '#ff3b30', dark: '#d93025', light: 'rgba(255,59,48,0.1)' },
        purple: { DEFAULT: '#af52de', dark: '#8e35c0', light: 'rgba(175,82,222,0.1)' },
        // urpaq brand = apple blue
        urpaq: {
          50:  '#f0f7ff',
          100: 'rgba(0,122,255,0.1)',
          200: 'rgba(0,122,255,0.2)',
          300: '#5ac8fa',
          400: '#38a4f7',
          500: '#007aff',
          600: '#007aff',
          700: '#0056b3',
          800: '#003f80',
          900: '#002966',
        },
        gray: {
          50:  '#f2f2f7',
          100: '#e5e5ea',
          200: '#d1d1d6',
          300: '#c7c7cc',
          400: '#aeaeb2',
          500: '#8e8e93',
          600: '#636366',
          700: '#48484a',
          800: '#3a3a3c',
          900: '#1c1c1e',
        },
      },
      borderRadius: {
        'xl':  '12px',
        '2xl': '16px',
        '3xl': '20px',
        '4xl': '28px',
      },
      boxShadow: {
        'card':    '0 1px 3px rgba(0,0,0,0.06), 0 1px 2px rgba(0,0,0,0.04)',
        'elevated':'0 4px 16px rgba(0,0,0,0.10), 0 1px 4px rgba(0,0,0,0.06)',
        'modal':   '0 20px 60px rgba(0,0,0,0.18), 0 4px 16px rgba(0,0,0,0.08)',
        'blue':    '0 2px 8px rgba(0,122,255,0.28)',
      },
      animation: {
        'fade-in':   'fadeIn 0.2s ease',
        'slide-up':  'slideUp 0.3s ease',
        'scale-in':  'scaleIn 0.2s ease',
      },
      keyframes: {
        fadeIn:  { '0%': { opacity: '0' }, '100%': { opacity: '1' } },
        slideUp: { '0%': { opacity: '0', transform: 'translateY(12px)' }, '100%': { opacity: '1', transform: 'translateY(0)' } },
        scaleIn: { '0%': { opacity: '0', transform: 'scale(0.96)' }, '100%': { opacity: '1', transform: 'scale(1)' } },
      },
    },
  },
  plugins: [],
} satisfies Config
