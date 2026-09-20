import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { User, LoginCredentials, UserCreate } from '@/types'
import { api } from '@/services/api'

export const useAuthStore = defineStore('auth', () => {
  // State
  const user = ref<User | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)

  // Getters
  const isAuthenticated = computed(() => !!user.value && api.auth.isAuthenticated())
  const isAdmin = computed(() => user.value?.is_admin ?? false)
  const currentUser = computed(() => user.value)

  // Actions
  async function login(credentials: LoginCredentials): Promise<void> {
    loading.value = true
    error.value = null
    
    try {
      const token = await api.auth.login(credentials)
      
      const userData = await api.auth.getCurrentUser()
      user.value = userData

      saveUserToStorage()
    } catch (err: any) {
      error.value = err.message || 'Login failed'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function register(userData: UserCreate): Promise<void> {
    loading.value = true
    error.value = null
    
    try {
      const newUser = await api.users.createUser(userData)

      await login({ email: userData.email, password: userData.password })
    } catch (err: any) {
      error.value = err.message || 'Registration failed'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function logout(): Promise<void> {
    loading.value = true
    error.value = null
    
    try {
      await api.auth.logout()
    } catch (err: any) {
      console.error('Logout error:', err)
    } finally {
      user.value = null
      localStorage.removeItem('user')
      loading.value = false
    }
  }

  async function getCurrentUser(): Promise<User | null> {
    if (!api.auth.isAuthenticated()) {
      return null
    }

    try {
      const userData = await api.auth.getCurrentUser()
      user.value = userData
      saveUserToStorage()
      return userData
    } catch (err: any) {
      console.error('Failed to get current user:', err)

      if (err.status === 401) {
        console.log('Token is invalid (401), logging out...')
        await logout()
        return null
      }

      const savedUser = localStorage.getItem('user')
      if (savedUser) {
        try {
          user.value = JSON.parse(savedUser)
          return user.value
        } catch {
          await logout()
        }
      }
    }
    
    return user.value
  }

  async function updateProfile(userData: Partial<User>): Promise<void> {
    if (!user.value) throw new Error('No user logged in')
    
    loading.value = true
    error.value = null
    
    try {
      const updatedUser = await api.users.updateUser(user.value.id, userData)
      user.value = updatedUser
      saveUserToStorage()
    } catch (err: any) {
      error.value = err.message || 'Profile update failed'
      throw err
    } finally {
      loading.value = false
    }
  }

  function initializeAuth(): void {
    const savedUser = localStorage.getItem('user')
    if (savedUser && api.auth.isAuthenticated()) {
      try {
        user.value = JSON.parse(savedUser)
      } catch (err) {
        console.error('Failed to parse saved user:', err)
        localStorage.removeItem('user')
      }
    }

    if (api.auth.isAuthenticated()) {
      getCurrentUser().catch(() => {
        console.log('Using cached user data')
      })
    }
  }

  function saveUserToStorage(): void {
    if (user.value) {
      localStorage.setItem('user', JSON.stringify(user.value))
    } else {
      localStorage.removeItem('user')
    }
  }

  function clearError(): void {
    error.value = null
  }

  return {
    user,
    loading,
    error,
    
    isAuthenticated,
    isAdmin,
    currentUser,

    login,
    register,
    logout,
    getCurrentUser,
    updateProfile,
    initializeAuth,
    saveUserToStorage,
    clearError
  }
})
