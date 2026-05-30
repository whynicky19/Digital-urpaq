import { useAuthStore } from '~/stores/auth'

export default defineNuxtRouteMiddleware(async (to) => {
  if (process.server) return

  const auth = useAuthStore()

  if (!auth.user && auth.isAuthenticated !== false) {
    await auth.fetchMe()
  }

  const requiresAuth = to.meta.requiresAuth as boolean
  const requiredRoles = to.meta.roles as string[] | undefined

  if (requiresAuth && !auth.isAuthenticated) {
    return navigateTo(`/auth/login?redirect=${encodeURIComponent(to.fullPath)}`)
  }

  if (requiredRoles && auth.user && !requiredRoles.includes(auth.user.role)) {
    return navigateTo('/dashboard')
  }
})