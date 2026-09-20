import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    name: 'landing',
    component: () => import('../views/LandingView.vue'),
    meta: { title: 'AREA - Automation Made Simple', requiresAuth: false },
  },
  {
    path: '/dashboard',
    component: () => import('../layouts/AppShell.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        name: 'dashboard',
        component: () => import('../views/dashboard/DashboardView.vue'),
        meta: { title: 'Dashboard', breadcrumb: 'Dashboard', requiresAuth: true },
      },
      {
        path: 'services',
        name: 'services',
        component: () => import('../views/services/ServicesCatalogView.vue'),
        meta: { title: 'Service Integrations', breadcrumb: 'Services', requiresAuth: true },
      },
      {
        path: 'services/:id',
        name: 'service-detail',
        component: () => import('../views/services/ServiceDetailView.vue'),
        meta: { title: 'Service detail', breadcrumb: 'Service detail', requiresAuth: true },
      },
      {
        path: 'areas',
        name: 'areas',
        component: () => import('../views/areas/AreasListView.vue'),
        meta: { title: 'Areas', breadcrumb: 'Areas', requiresAuth: true },
      },
      {
        path: 'areas/new',
        name: 'area-builder',
        component: () => import('../views/areas/AreaBuilderView.vue'),
        meta: { title: 'Create area', breadcrumb: 'Create area', requiresAuth: true },
      },
      {
        path: 'areas/builder',
        name: 'area-editor',
        component: () => import('../views/areas/AreaBuilderView.vue'),
        meta: { title: 'Edit area', breadcrumb: 'Edit area', requiresAuth: true },
      },
      {
        path: 'settings/profile',
        name: 'profile',
        component: () => import('../views/settings/ProfileView.vue'),
        meta: { title: 'Profile & Settings', breadcrumb: 'Profile', requiresAuth: true },
      },
      {
        path: 'settings',
        name: 'settings',
        component: () => import('../views/settings/SettingsView.vue'),
        meta: { title: 'Settings', breadcrumb: 'Settings', requiresAuth: true },
      },
      {
        path: 'settings/steam',
        name: 'steam-settings',
        component: () => import('../views/settings/SteamSettingsView.vue'),
        meta: { title: 'Steam Settings', breadcrumb: 'Steam', requiresAuth: true },
      },
      {
        path: 'settings/onedrive',
        name: 'onedrive-settings',
        component: () => import('../views/settings/OneDriveSettingsView.vue'),
        meta: { title: 'OneDrive Settings', breadcrumb: 'OneDrive', requiresAuth: true },
      },
      {
        path: 'settings/steam',
        name: 'steam-settings',
        component: () => import('../views/settings/SteamSettingsView.vue'),
        meta: { title: 'Steam Settings', breadcrumb: 'Steam', requiresAuth: true },
      },
      {
        path: 'settings/onedrive',
        name: 'onedrive-settings',
        component: () => import('../views/settings/OneDriveSettingsView.vue'),
        meta: { title: 'OneDrive Settings', breadcrumb: 'OneDrive', requiresAuth: true },
      },
      {
        path: 'settings/outlook',
        name: 'outlook-settings',
        component: () => import('../views/settings/OutlookSettingsView.vue'),
        meta: { title: 'Outlook Settings', breadcrumb: 'Outlook', requiresAuth: true },
      },
      {
        path: 'settings/tomorrowio',
        name: 'tomorrowio-settings',
        component: () => import('../views/settings/TomorrowIOSettingsView.vue'),
        meta: { title: 'Tomorrow.io Settings', breadcrumb: 'Tomorrow.io', requiresAuth: true },
      },
      {
        path: 'admin/users',
        name: 'admin-users',
        component: () => import('../views/admin/AdminUsersView.vue'),
        meta: { title: 'Admin • Users', breadcrumb: 'Admin', requiresAuth: true, requiresAdmin: true },
      },
      {
        path: 'admin/config',
        name: 'admin-config',
        component: () => import('../views/admin/AdminConfigView.vue'),
        meta: { title: 'Admin • Configuration', breadcrumb: 'Admin', requiresAuth: true, requiresAdmin: true },
      },
      {
        path: 'about',
        name: 'about',
        component: () => import('../views/about/AboutView.vue'),
        meta: { title: 'About AREA', breadcrumb: 'About', requiresAuth: true },
      },
    ],
  },
  {
    path: '/welcome',
    component: () => import('../layouts/PublicLayout.vue'),
    meta: { requiresAuth: false },
    children: [
      {
        path: '',
        name: 'welcome',
        component: () => import('../views/AboutView.vue'),
        meta: { title: 'Overview', requiresAuth: false },
      },
    ],
  },
  {
    path: '/login',
    component: () => import('../layouts/AuthLayout.vue'),
    meta: { requiresAuth: false, guestOnly: true },
    children: [
      {
        path: '',
        name: 'login',
        component: () => import('../views/auth/LoginView.vue'),
        meta: { title: 'Sign in', requiresAuth: false, guestOnly: true },
      },
    ],
  },
  {
    path: '/register',
    component: () => import('../layouts/AuthLayout.vue'),
    meta: { requiresAuth: false, guestOnly: true },
    children: [
      {
        path: '',
        name: 'register',
        component: () => import('../views/auth/RegisterView.vue'),
        meta: { title: 'Create account', requiresAuth: false, guestOnly: true },
      },
    ],
  },
  {
    path: '/confirm-account',
    component: () => import('../layouts/AuthLayout.vue'),
    meta: { requiresAuth: false },
    children: [
      {
        path: '',
        name: 'confirm-account',
        component: () => import('../views/auth/ConfirmAccountView.vue'),
        meta: { title: 'Confirm account', requiresAuth: false },
      },
    ],
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'not-found',
    component: () => import('../views/errors/NotFoundView.vue'),
    meta: { title: 'Not found', requiresAuth: false },
  },
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
  scrollBehavior() {
    return { top: 0 }
  },
})

router.beforeEach(async (to, from, next) => {
  const authStore = useAuthStore()

  if (!authStore.user && authStore.isAuthenticated) {
    try {
      await authStore.getCurrentUser()
    } catch (err) {
      console.log('Auth initialization failed, user will be redirected to login')
    }
  }
  
  const requiresAuth = to.matched.some(record => record.meta.requiresAuth)
  const requiresAdmin = to.matched.some(record => record.meta.requiresAdmin)
  const guestOnly = to.matched.some(record => record.meta.guestOnly)

  if (requiresAuth && !authStore.isAuthenticated) {
    next({ name: 'login', query: { redirect: to.fullPath } })
    return
  }

  if (requiresAdmin && !authStore.isAdmin) {
    next({ name: 'dashboard' })
    return
  }

  if (guestOnly && authStore.isAuthenticated) {
    const redirect = to.query.redirect as string
    next(redirect || { name: 'dashboard' })
    return
  }

  if (to.meta.title) {
    document.title = to.meta.title as string
  }
  
  next()
})

export default router
