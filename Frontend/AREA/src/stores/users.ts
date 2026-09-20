import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { User, UserCreate, UserUpdate } from '@/types'
import { api } from '@/services/api'

export const useUsersStore = defineStore('users', () => {
  // State
  const users = ref<User[]>([])
  const loading = ref(false)
  const error = ref<string | null>(null)

  // Actions
  async function fetchUsers(): Promise<void> {
    loading.value = true
    error.value = null
    
    try {
      const usersData = await api.users.getUsers()
      users.value = usersData
    } catch (err: any) {
      error.value = err.message || 'Failed to fetch users'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function createUser(userData: UserCreate): Promise<User> {
    loading.value = true
    error.value = null
    
    try {
      const newUser = await api.users.createUser(userData)
      users.value.push(newUser)
      return newUser
    } catch (err: any) {
      error.value = err.message || 'Failed to create user'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function updateUser(userId: number, userData: UserUpdate): Promise<User> {
    loading.value = true
    error.value = null
    
    try {
      const updatedUser = await api.users.updateUser(userId, userData)
      const index = users.value.findIndex(u => u.id === userId)
      if (index !== -1) {
        users.value[index] = updatedUser
      }
      return updatedUser
    } catch (err: any) {
      error.value = err.message || 'Failed to update user'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function deleteUser(userId: number): Promise<void> {
    loading.value = true
    error.value = null
    
    try {
      await api.users.deleteUser(userId)
      users.value = users.value.filter(u => u.id !== userId)
    } catch (err: any) {
      error.value = err.message || 'Failed to delete user'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function getUser(userId: number): Promise<User> {
    loading.value = true
    error.value = null
    
    try {
      return await api.users.getUser(userId)
    } catch (err: any) {
      error.value = err.message || 'Failed to get user'
      throw err
    } finally {
      loading.value = false
    }
  }

  function clearError(): void {
    error.value = null
  }

  function reset(): void {
    users.value = []
    error.value = null
    loading.value = false
  }

  return {
    users,
    loading,
    error,
    
    fetchUsers,
    createUser,
    updateUser,
    deleteUser,
    getUser,
    clearError,
    reset
  }
})
