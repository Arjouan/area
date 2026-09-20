<script setup lang="ts">
import { computed, ref, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const currentTime = ref(new Date())
const isDropdownOpen = ref(false)

onMounted(() => {
  setInterval(() => {
    currentTime.value = new Date()
  }, 1000)
  document.addEventListener('click', handleClickOutside)

  authStore.initializeAuth()
})

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside)
})

const dropdownRef = ref<HTMLElement>()

const handleClickOutside = (event: Event) => {
  if (dropdownRef.value && !dropdownRef.value.contains(event.target as Node)) {
    isDropdownOpen.value = false
  }
}

const toggleDropdown = () => {
  isDropdownOpen.value = !isDropdownOpen.value
}

const handleDropdownAction = async (action: string) => {
  isDropdownOpen.value = false
  
  switch (action) {
    case 'profile':
      router.push({ name: 'profile' })
      break
    case 'account':
      router.push({ name: 'profile' })
      break
    case 'settings':
      router.push({ name: 'settings' })
      break
    case 'admin-config':
      router.push({ name: 'admin-config' })
      break
    case 'notifications':
      console.log('Notifications clicked')
      break
    case 'help':
      console.log('Help clicked')
      break
    case 'logout':
      try {
        await authStore.logout()
        router.push({ name: 'login' })
      } catch (error) {
        console.error('Logout failed:', error)
      }
      break
  }
}

const navLinks = computed(() => {
  const links = [
    { 
      label: 'Dashboard', 
      to: { name: 'dashboard' }, 
      icon: '📊',
      description: 'Control Center'
    },
    { 
      label: 'Services', 
      to: { name: 'services' }, 
      icon: '🔌',
      description: 'Integrations'
    },
    { 
      label: 'Areas', 
      to: { name: 'areas' }, 
      icon: '⚡',
      description: 'Automations'
    },
    { 
      label: 'Builder', 
      to: { name: 'area-builder' }, 
      icon: '🏗️',
      description: 'Create New'
    },
    { 
      label: 'About', 
      to: { name: 'about' }, 
      icon: 'ℹ️',
      description: 'Platform Info'
    },
  ]

  if (authStore.isAdmin) {
    links.push({
      label: 'Admin', 
      to: { name: 'admin-users' }, 
      icon: '👑',
      description: 'Management'
    })
  }
  
  return links
})

const dropdownItems = computed(() => {
  const items = [
    { label: 'Profile', action: 'profile', icon: '👤', description: 'View your profile' },
    { label: 'Account', action: 'account', icon: '🔐', description: 'Manage your account' },
    { label: 'Settings', action: 'settings', icon: '⚙️', description: 'App preferences' },
  ]

  if (authStore.isAdmin) {
    items.push({ label: 'Admin Config', action: 'admin-config', icon: '🔧', description: 'System configuration' })
  }
  
  items.push(
    { label: 'Notifications', action: 'notifications', icon: '🔔', description: 'Alert settings' },
    { label: 'Help & Support', action: 'help', icon: '❓', description: 'Get assistance' },
    { label: 'Sign Out', action: 'logout', icon: '🚪', description: 'End your session' }
  )
  
  return items
})

const formatTime = () => {
  return currentTime.value.toLocaleTimeString([], { 
    hour: '2-digit', 
    minute: '2-digit',
    hour12: false 
  })
}

const getGreeting = () => {
  const hour = currentTime.value.getHours()
  if (hour < 12) return 'Good morning'
  if (hour < 18) return 'Good afternoon'
  return 'Good evening'
}

const currentUser = computed(() => authStore.currentUser)
const userName = computed(() => currentUser.value?.username || 'User')
const userEmail = computed(() => currentUser.value?.email || 'user@example.com')
const userInitials = computed(() => {
  if (!currentUser.value) return 'U'
  const name = currentUser.value.username
  return name.length >= 2 ? name.substring(0, 2).toUpperCase() : name.charAt(0).toUpperCase()
})
const userRole = computed(() => {
  if (!currentUser.value) return 'User'
  return currentUser.value.is_admin ? 'Administrator' : 'User'
})

const stats = ref({
  activeAreas: 24,
  uptime: '99.9%',
  lastSync: '2s ago'
})
</script>

<template>
  <div class="app-shell">
    <!-- Futuristic Header with Glass Morphism -->
    <header class="futuristic-header" role="banner">
      <!-- Background Animation -->
      <div class="header-background">
        <div class="floating-orb orb-1"></div>
        <div class="floating-orb orb-2"></div>
        <div class="floating-orb orb-3"></div>
      </div>

      <!-- Main Header Content -->
      <div class="header-content">
        <!-- Brand Section with 3D Effect -->
        <div class="brand-section">
          <router-link :to="{ name: 'dashboard' }" class="brand-link" aria-label="AREA platform dashboard">
            <div class="brand-logo">
              <div class="logo-core">
                <span class="logo-text">AR</span>
                <div class="logo-pulse"></div>
              </div>
              <div class="brand-info">
                <span class="brand-name">AREA</span>
                <span class="brand-tagline">Automation Engine</span>
              </div>
            </div>
          </router-link>
        </div>

        <!-- Central Navigation with Hover Effects -->
        <nav class="central-nav" aria-label="Primary navigation">
          <div class="nav-container">
            <div class="nav-items">
              <router-link 
                v-for="link in navLinks" 
                :key="link.label"
                :to="link.to" 
                class="nav-item"
                :class="{ 'nav-item--active': route.name === link.to.name }"
                :aria-current="route.name === link.to.name ? 'page' : undefined"
              >
                <div class="nav-icon">{{ link.icon }}</div>
                <div class="nav-content">
                  <span class="nav-label">{{ link.label }}</span>
                  <span class="nav-description">{{ link.description }}</span>
                </div>
                <div class="nav-indicator"></div>
              </router-link>
            </div>
          </div>
        </nav>

        <!-- User Section with Live Stats -->
        <div class="user-section">
          <!-- Live Clock -->
          <div class="live-clock">
            <div class="time-display">{{ formatTime() }}</div>
            <div class="time-label">{{ getGreeting() }}</div>
          </div>

          <!-- Quick Stats -->
          <div class="quick-stats">
            <div class="stat-item">
              <span class="stat-icon">⚡</span>
              <span class="stat-value">{{ stats.activeAreas }}</span>
              <span class="stat-label">Active</span>
            </div>
            <div class="stat-item">
              <span class="stat-icon">📈</span>
              <span class="stat-value">{{ stats.uptime }}</span>
              <span class="stat-label">Uptime</span>
            </div>
          </div>

          <!-- User Profile -->
          <div class="user-profile" ref="dropdownRef">
            <button 
              type="button" 
              class="profile-button" 
              aria-haspopup="menu" 
              :aria-expanded="isDropdownOpen"
              @click="toggleDropdown"
            >
              <div class="profile-avatar">
                <span class="avatar-text">{{ userInitials }}</span>
                <div class="status-indicator"></div>
              </div>
              <div class="profile-info">
                <span class="profile-name">{{ userName }}</span>
                <span class="profile-role">{{ userRole }}</span>
              </div>
              <div class="profile-dropdown">
                <span class="dropdown-icon" :class="{ 'dropdown-icon--open': isDropdownOpen }">⚙️</span>
              </div>
            </button>

            <!-- Dropdown Menu -->
            <div class="dropdown-menu" v-show="isDropdownOpen">
              <div class="dropdown-header">
                <div class="dropdown-avatar">
                  <span class="avatar-text">{{ userInitials }}</span>
                </div>
                <div class="dropdown-user-info">
                  <h4 class="dropdown-name">{{ userName }}</h4>
                  <p class="dropdown-email">{{ userEmail }}</p>
                  <span class="dropdown-role">{{ userRole }}</span>
                </div>
              </div>

              <div class="dropdown-divider"></div>

              <div class="dropdown-items">
                <button 
                  v-for="item in dropdownItems" 
                  :key="item.action"
                  @click="handleDropdownAction(item.action)"
                  class="dropdown-item"
                  :class="{ 'dropdown-item--danger': item.action === 'logout' }"
                >
                  <span class="dropdown-item-icon">{{ item.icon }}</span>
                  <div class="dropdown-item-content">
                    <span class="dropdown-item-label">{{ item.label }}</span>
                    <span class="dropdown-item-description">{{ item.description }}</span>
                  </div>
                  <span class="dropdown-item-arrow">→</span>
                </button>
              </div>

              <div class="dropdown-footer">
                <div class="dropdown-stats">
                  <div class="dropdown-stat">
                    <span class="stat-icon">⚡</span>
                    <span class="stat-text">{{ stats.activeAreas }} active areas</span>
                  </div>
                  <div class="dropdown-stat">
                    <span class="stat-icon">🕒</span>
                    <span class="stat-text">Last login: Today</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Status Bar -->
      <div class="status-bar">
        <div class="status-items">
          <div class="status-item success">
            <span class="status-dot"></span>
            <span class="status-text">All systems operational</span>
          </div>
          <div class="status-item">
            <span class="sync-icon">🔄</span>
            <span class="status-text">Last sync: {{ stats.lastSync }}</span>
          </div>
        </div>
      </div>
    </header>

    <!-- Enhanced Main Content -->
    <main id="main-content" class="app-shell__main" role="main">
      <!-- Dynamic Breadcrumb -->
      <section class="dynamic-breadcrumb" aria-label="Breadcrumb">
        <div class="breadcrumb-content">
          <div class="breadcrumb-info">
            <h1 class="page-title">{{ (route.meta?.breadcrumb as string) ?? route.meta?.title ?? route.name }}</h1>
            <p class="page-subtitle">Manage your automation workflow efficiently</p>
          </div>
          <div class="breadcrumb-actions">
            <button class="action-button">
              <span class="action-icon">🔍</span>
              <span>Search</span>
            </button>
            <button class="action-button primary">
              <span class="action-icon">✨</span>
              <span>Quick Action</span>
            </button>
          </div>
        </div>
      </section>

      <!-- Content Container -->
      <section class="content-container">
        <router-view />
      </section>
    </main>

    <!-- Modern Footer -->
    <footer class="modern-footer" role="contentinfo">
      <div class="footer-content">
        <div class="footer-left">
          <p class="footer-copyright">© {{ new Date().getFullYear() }} AREA Automation Platform</p>
          <p class="footer-tagline">Powering the future of automation</p>
        </div>
        <div class="footer-right">
          <div class="footer-stats">
            <span class="footer-stat">🚀 v2.1.0</span>
            <span class="footer-stat">⚡ {{ stats.activeAreas }} automations</span>
            <span class="footer-stat">🌟 {{ stats.uptime }} uptime</span>
          </div>
        </div>
      </div>
    </footer>
  </div>
</template>

<style scoped>
.app-shell {
  min-height: 100vh;
  background: linear-gradient(135deg, #0f172a 0%, #1e293b 30%, #374151 100%);
  color: #f8fafc;
  position: relative;
  overflow-x: hidden;
}

/* Futuristic Header */
.futuristic-header {
  position: sticky;
  top: 0;
  z-index: 1000;
  background: rgba(15, 23, 42, 0.95);
  backdrop-filter: blur(20px);
  border-bottom: 1px solid rgba(255, 215, 0, 0.2);
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
}

/* Animated Background */
.header-background {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  overflow: hidden;
  pointer-events: none;
}

.floating-orb {
  position: absolute;
  border-radius: 50%;
  background: linear-gradient(135deg, #ffd700, #ff6b6b);
  opacity: 0.1;
  animation: float 6s ease-in-out infinite;
}

.orb-1 {
  width: 80px;
  height: 80px;
  top: -40px;
  left: 10%;
  animation-delay: 0s;
}

.orb-2 {
  width: 60px;
  height: 60px;
  top: -30px;
  right: 20%;
  animation-delay: 2s;
}

.orb-3 {
  width: 100px;
  height: 100px;
  top: -50px;
  left: 60%;
  animation-delay: 4s;
}

/* Header Content */
.header-content {
  display: grid;
  grid-template-columns: auto 1fr auto;
  align-items: center;
  gap: 2rem;
  padding: 1rem 2rem;
  position: relative;
  z-index: 10;
}

/* Brand Section */
.brand-section {
  display: flex;
  align-items: center;
}

.brand-link {
  text-decoration: none;
  color: inherit;
  transition: all 0.3s ease;
}

.brand-link:hover {
  transform: translateY(-2px);
}

.brand-logo {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.logo-core {
  position: relative;
  width: 50px;
  height: 50px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  border-radius: 12px;
  box-shadow: 0 8px 25px rgba(255, 215, 0, 0.3);
  transform-style: preserve-3d;
}

.logo-text {
  font-weight: 900;
  font-size: 1.2rem;
  color: #1a202c;
  z-index: 2;
  position: relative;
}

.logo-pulse {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  border-radius: 12px;
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  opacity: 0.7;
  animation: pulse-glow 2s infinite;
}

.brand-info {
  display: flex;
  flex-direction: column;
}

.brand-name {
  font-size: 1.5rem;
  font-weight: 800;
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  background-clip: text;
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

.brand-tagline {
  font-size: 0.8rem;
  color: #94a3b8;
  font-weight: 500;
}

/* Central Navigation */
.central-nav {
  display: flex;
  justify-content: center;
}

.nav-container {
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 215, 0, 0.2);
  border-radius: 20px;
  padding: 0.5rem;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
}

.nav-items {
  display: flex;
  gap: 0.25rem;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.75rem 1.25rem;
  border-radius: 15px;
  text-decoration: none;
  color: #cbd5e1;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  position: relative;
  overflow: hidden;
  min-width: 120px;
}

.nav-item::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.1), transparent);
  transition: left 0.6s;
}

.nav-item:hover::before {
  left: 100%;
}

.nav-item:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #ffd700;
  transform: translateY(-2px);
  box-shadow: 0 4px 15px rgba(255, 215, 0, 0.2);
}

.nav-item--active {
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  color: #1a202c;
  font-weight: 700;
  box-shadow: 0 4px 20px rgba(255, 215, 0, 0.4);
}

.nav-item--active:hover {
  transform: translateY(-3px);
  box-shadow: 0 6px 25px rgba(255, 215, 0, 0.5);
}

.nav-icon {
  font-size: 1.2rem;
  transition: transform 0.3s ease;
}

.nav-item:hover .nav-icon {
  transform: scale(1.2);
}

.nav-content {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
}

.nav-label {
  font-size: 0.9rem;
  font-weight: 600;
}

.nav-description {
  font-size: 0.7rem;
  opacity: 0.8;
  font-weight: 400;
}

.nav-indicator {
  position: absolute;
  bottom: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 0;
  height: 2px;
  background: linear-gradient(90deg, #ffd700, #ff6b6b);
  transition: width 0.3s ease;
}

.nav-item:hover .nav-indicator {
  width: 80%;
}

/* User Section */
.user-section {
  display: flex;
  align-items: center;
  gap: 1.5rem;
}

/* Live Clock */
.live-clock {
  text-align: center;
  padding: 0.5rem 1rem;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 10px;
  border: 1px solid rgba(255, 215, 0, 0.2);
}

.time-display {
  font-family: 'Monaco', monospace;
  font-size: 1.1rem;
  font-weight: 700;
  color: #ffd700;
}

.time-label {
  font-size: 0.7rem;
  color: #94a3b8;
  margin-top: 0.25rem;
}

/* Quick Stats */
.quick-stats {
  display: flex;
  gap: 1rem;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 0.5rem;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 8px;
  border: 1px solid rgba(255, 215, 0, 0.1);
  min-width: 60px;
}

.stat-icon {
  font-size: 1rem;
  margin-bottom: 0.25rem;
}

.stat-value {
  font-size: 0.9rem;
  font-weight: 700;
  color: #ffd700;
}

.stat-label {
  font-size: 0.6rem;
  color: #94a3b8;
}

/* User Profile */
.user-profile {
  position: relative;
}

.profile-button {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.5rem 1rem;
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 215, 0, 0.2);
  border-radius: 12px;
  color: #f8fafc;
  cursor: pointer;
  transition: all 0.3s ease;
}

.profile-button:hover {
  background: rgba(255, 255, 255, 0.12);
  border-color: rgba(255, 215, 0, 0.4);
  transform: translateY(-1px);
  box-shadow: 0 4px 15px rgba(255, 215, 0, 0.2);
}

.profile-avatar {
  position: relative;
  width: 36px;
  height: 36px;
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.avatar-text {
  font-weight: 700;
  font-size: 0.8rem;
  color: #1a202c;
}

.status-indicator {
  position: absolute;
  bottom: -2px;
  right: -2px;
  width: 12px;
  height: 12px;
  background: #10b981;
  border: 2px solid #0f172a;
  border-radius: 50%;
  animation: pulse-status 2s infinite;
}

.profile-info {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
}

.profile-name {
  font-size: 0.9rem;
  font-weight: 600;
}

.profile-role {
  font-size: 0.7rem;
  color: #94a3b8;
}

.profile-dropdown {
  margin-left: 0.5rem;
}

.dropdown-icon {
  font-size: 0.9rem;
  transition: transform 0.3s ease;
}

.dropdown-icon--open {
  transform: rotate(180deg);
}

/* Dropdown Menu */
.dropdown-menu {
  position: absolute;
  top: calc(100% + 0.5rem);
  right: 0;
  width: 320px;
  background: rgba(15, 23, 42, 0.95);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 215, 0, 0.3);
  border-radius: 20px;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.3);
  z-index: 1000;
  animation: dropdownFadeIn 0.2s ease-out;
  overflow: hidden;
}

.dropdown-header {
  padding: 1.5rem;
  background: linear-gradient(135deg, rgba(255, 215, 0, 0.1) 0%, rgba(255, 107, 107, 0.1) 100%);
  border-bottom: 1px solid rgba(255, 215, 0, 0.2);
  display: flex;
  align-items: center;
  gap: 1rem;
}

.dropdown-avatar {
  width: 48px;
  height: 48px;
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.dropdown-avatar .avatar-text {
  font-size: 1rem;
  font-weight: 800;
}

.dropdown-user-info {
  flex: 1;
}

.dropdown-name {
  font-size: 1.1rem;
  font-weight: 700;
  color: #f8fafc;
  margin: 0 0 0.25rem 0;
}

.dropdown-email {
  font-size: 0.85rem;
  color: #94a3b8;
  margin: 0 0 0.5rem 0;
}

.dropdown-role {
  font-size: 0.75rem;
  color: #ffd700;
  background: rgba(255, 215, 0, 0.1);
  padding: 0.25rem 0.5rem;
  border-radius: 6px;
  border: 1px solid rgba(255, 215, 0, 0.2);
}

.dropdown-divider {
  height: 1px;
  background: linear-gradient(90deg, transparent, rgba(255, 215, 0, 0.3), transparent);
  margin: 0 1rem;
}

.dropdown-items {
  padding: 0.5rem;
}

.dropdown-item {
  display: flex;
  align-items: center;
  gap: 1rem;
  width: 100%;
  padding: 0.75rem 1rem;
  background: transparent;
  border: none;
  border-radius: 10px;
  color: #f8fafc;
  cursor: pointer;
  transition: all 0.2s ease;
  text-align: left;
}

.dropdown-item:hover {
  background: rgba(255, 255, 255, 0.1);
  transform: translateX(4px);
}

.dropdown-item--danger {
  color: #ff6b6b;
}

.dropdown-item--danger:hover {
  background: rgba(255, 107, 107, 0.1);
}

.dropdown-item-icon {
  font-size: 1.1rem;
  width: 20px;
  text-align: center;
  flex-shrink: 0;
}

.dropdown-item-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.dropdown-item-label {
  font-size: 0.9rem;
  font-weight: 600;
}

.dropdown-item-description {
  font-size: 0.75rem;
  color: #94a3b8;
}

.dropdown-item-arrow {
  font-size: 0.8rem;
  color: #94a3b8;
  transition: transform 0.2s ease;
}

.dropdown-item:hover .dropdown-item-arrow {
  transform: translateX(2px);
}

.dropdown-footer {
  padding: 1rem 1.5rem;
  background: rgba(0, 0, 0, 0.2);
  border-top: 1px solid rgba(255, 215, 0, 0.1);
}

.dropdown-stats {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.dropdown-stat {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.75rem;
  color: #94a3b8;
}

.dropdown-stat .stat-icon {
  font-size: 0.9rem;
}

/* Status Bar */
.status-bar {
  background: rgba(0, 0, 0, 0.2);
  border-top: 1px solid rgba(255, 215, 0, 0.1);
  padding: 0.5rem 2rem;
}

.status-items {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.status-item {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.8rem;
  color: #94a3b8;
}

.status-item.success {
  color: #10b981;
}

.status-dot {
  width: 6px;
  height: 6px;
  background: #10b981;
  border-radius: 50%;
  animation: pulse-status 2s infinite;
}

.sync-icon {
  animation: spin 2s linear infinite;
}

/* Main Content */
.app-shell__main {
  padding: 2rem;
  display: flex;
  flex-direction: column;
  gap: 2rem;
  flex: 1;
}

/* Dynamic Breadcrumb */
.dynamic-breadcrumb {
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 215, 0, 0.2);
  border-radius: 20px;
  padding: 2rem;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
}

.breadcrumb-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 2rem;
}

.page-title {
  font-size: 2rem;
  font-weight: 800;
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  background-clip: text;
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  margin: 0 0 0.5rem 0;
}

.page-subtitle {
  color: #94a3b8;
  font-size: 1rem;
  margin: 0;
}

.breadcrumb-actions {
  display: flex;
  gap: 1rem;
}

.action-button {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.75rem 1.5rem;
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 215, 0, 0.2);
  border-radius: 10px;
  color: #f8fafc;
  cursor: pointer;
  transition: all 0.3s ease;
  font-size: 0.9rem;
  font-weight: 500;
}

.action-button:hover {
  background: rgba(255, 255, 255, 0.15);
  border-color: rgba(255, 215, 0, 0.4);
  transform: translateY(-2px);
  box-shadow: 0 4px 15px rgba(255, 215, 0, 0.2);
}

.action-button.primary {
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  color: #1a202c;
  border: none;
}

.action-button.primary:hover {
  box-shadow: 0 4px 20px rgba(255, 215, 0, 0.4);
}

/* Content Container */
.content-container {
  flex: 1;
}

/* Modern Footer */
.modern-footer {
  background: rgba(15, 23, 42, 0.9);
  backdrop-filter: blur(20px);
  border-top: 1px solid rgba(255, 215, 0, 0.2);
  padding: 2rem;
}

.footer-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 1rem;
}

.footer-copyright {
  font-size: 0.9rem;
  color: #cbd5e1;
  margin: 0;
}

.footer-tagline {
  font-size: 0.8rem;
  color: #94a3b8;
  margin: 0.25rem 0 0 0;
}

.footer-stats {
  display: flex;
  gap: 1.5rem;
}

.footer-stat {
  font-size: 0.8rem;
  color: #94a3b8;
}

/* Animations */
@keyframes float {
  0%, 100% { transform: translateY(0px) rotate(0deg); }
  50% { transform: translateY(-20px) rotate(180deg); }
}

@keyframes pulse-glow {
  0%, 100% { opacity: 0.7; transform: scale(1); }
  50% { opacity: 0.9; transform: scale(1.05); }
}

@keyframes pulse-status {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

@keyframes dropdownFadeIn {
  from { 
    opacity: 0; 
    transform: translateY(-10px) scale(0.95); 
  }
  to { 
    opacity: 1; 
    transform: translateY(0) scale(1); 
  }
}

/* Responsive Design */
@media (max-width: 1200px) {
  .header-content {
    grid-template-columns: 1fr;
    gap: 1.5rem;
    text-align: center;
  }
  
  .nav-items {
    flex-wrap: wrap;
    justify-content: center;
  }
  
  .user-section {
    justify-content: center;
  }
}

@media (max-width: 768px) {
  .header-content {
    padding: 1rem;
  }
  
  .nav-item {
    min-width: auto;
    padding: 0.5rem 0.75rem;
  }
  
  .nav-content {
    display: none;
  }
  
  .nav-icon {
    font-size: 1.5rem;
  }
  
  .quick-stats {
    display: none;
  }
  
  .breadcrumb-content {
    flex-direction: column;
    text-align: center;
  }
  
  .page-title {
    font-size: 1.5rem;
  }
  
  .app-shell__main {
    padding: 1rem;
  }
}

/* Accessibility */
@media (prefers-reduced-motion: reduce) {
  .floating-orb,
  .logo-pulse,
  .status-dot,
  .sync-icon {
    animation: none;
  }
  
  .nav-item,
  .profile-button,
  .action-button {
    transition: none;
  }
}

/* Focus styles */
.nav-item:focus-visible,
.profile-button:focus-visible,
.action-button:focus-visible {
  outline: 3px solid #ffd700;
  outline-offset: 2px;
}
</style>
