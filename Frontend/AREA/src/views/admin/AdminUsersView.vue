<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useUsersStore } from '@/stores/users'
import { useAuthStore } from '@/stores/auth'
import type { User, UserCreate } from '@/types'
import UserManagementModal from '@/components/UserManagementModal.vue'
import UserProfileModal from '@/components/UserProfileModal.vue'
import { useDialog } from '@/composables/useDialog'

const usersStore = useUsersStore()
const authStore = useAuthStore()
const { confirm, alert, success, error } = useDialog()
const searchQuery = ref('')
const selectedRole = ref('all')
const loading = ref(false)

const showManageModal = ref(false)
const showProfileModal = ref(false)
const selectedUser = ref<User | null>(null)
const modalMode = ref<'create' | 'edit'>('create')

const stats = computed(() => {
  const users = usersStore.users
  const totalUsers = users.length
  const activeUsers = users.filter(u => u.is_active).length
  const adminUsers = users.filter(u => u.is_admin).length
  
  return [
    { label: 'Total Users', value: totalUsers.toString(), icon: '👥', change: `${totalUsers} registered` },
    { label: 'Active Users', value: activeUsers.toString(), icon: '✨', change: `${Math.round((activeUsers / totalUsers) * 100) || 0}% active rate` },
    { label: 'Administrators', value: adminUsers.toString(), icon: '👑', change: `${adminUsers} admin users` },
    { label: 'Status', value: 'Live', icon: '🔗', change: 'System operational' },
  ]
})

const filteredUsers = computed(() => {
  return usersStore.users.filter(user => {
    const matchesSearch = user.username.toLowerCase().includes(searchQuery.value.toLowerCase()) ||
                         user.email.toLowerCase().includes(searchQuery.value.toLowerCase())
    const matchesRole = selectedRole.value === 'all' || 
                       (selectedRole.value === 'admin' && user.is_admin) ||
                       (selectedRole.value === 'user' && !user.is_admin)
    return matchesSearch && matchesRole
  })
})

const displayUsers = computed(() => {
  return filteredUsers.value.map(user => ({
    id: user.id.toString(),
    email: user.email,
    name: user.username,
    role: user.is_admin ? 'Admin' : 'User',
    status: user.is_active ? 'active' : 'inactive',
    areas: 0,
    services: 0,
    lastActive: 'Unknown',
    avatar: user.username.length >= 2 ? user.username.substring(0, 2).toUpperCase() : user.username.charAt(0).toUpperCase(),
    githubConnected: !!user.github_user_token
  }))
})

function getRoleColor(role: string) {
  switch (role.toLowerCase()) {
    case 'admin': return 'admin'
    case 'user': return 'user'
    default: return 'default'
  }
}

async function manageUser(userId: string) {
  const user = usersStore.users.find(u => u.id.toString() === userId)
  if (user) {
    selectedUser.value = user
    modalMode.value = 'edit'
    showManageModal.value = true
  }
}

async function viewProfile(userId: string) {
  const user = usersStore.users.find(u => u.id.toString() === userId)
  if (user) {
    selectedUser.value = user
    showProfileModal.value = true
  }
}

async function inviteUser() {
  selectedUser.value = null
  modalMode.value = 'create'
  showManageModal.value = true
}

async function handleSaveUser(userData: UserCreate) {
  try {
    if (modalMode.value === 'create') {
      await usersStore.createUser(userData)
      await success('User created successfully! 🎉')
    } else if (selectedUser.value) {
      await usersStore.updateUser(selectedUser.value.id, userData)
      await success('User updated successfully! ✅')
    }
    showManageModal.value = false
    selectedUser.value = null
  } catch (err: any) {
    await error(`Failed to ${modalMode.value} user: ${err.message}`)
  }
}

function handleProfileEdit() {
  showProfileModal.value = false
  if (selectedUser.value) {
    modalMode.value = 'edit'
    showManageModal.value = true
  }
}

async function deleteUser(userId: string) {
  const user = usersStore.users.find(u => u.id.toString() === userId)
  if (!user) return
  
  const confirmed = await confirm(`Are you sure you want to delete user "${user.username}"?`, 'Delete User')
  if (!confirmed) return
  
  try {
    await usersStore.deleteUser(parseInt(userId))
    await success('User deleted successfully! 🗑️')
  } catch (err: any) {
    await error(`Failed to delete user: ${err.message}`)
  }
}

onMounted(async () => {
  if (!authStore.isAuthenticated) {
    return
  }
  
  try {
    loading.value = true
    await usersStore.fetchUsers()
  } catch (error) {
    console.error('Failed to fetch users:', error)
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div class="admin-dashboard">
    <header class="admin-header">
      <div class="header-content">
        <div class="header-text">
          <h1 class="page-title">Admin Dashboard</h1>
          <p class="page-subtitle">Manage your workspace, users, and monitor platform activity</p>
        </div>
        <button type="button" class="primary-button" @click="inviteUser">
          <span class="button-icon">👤</span>
          Invite User
        </button>
      </div>
    </header>

    <section class="stats-grid">
      <div v-for="stat in stats" :key="stat.label" class="stat-card">
        <div class="stat-icon">{{ stat.icon }}</div>
        <div class="stat-content">
          <h3 class="stat-value">{{ stat.value }}</h3>
          <p class="stat-label">{{ stat.label }}</p>
          <span class="stat-change">{{ stat.change }}</span>
        </div>
      </div>
    </section>

    <section class="users-section">
      <div class="section-header">
        <h2 class="section-title">Team Members</h2>
        <div class="filters">
          <div class="search-box">
            <input 
              v-model="searchQuery"
              type="search" 
              placeholder="Search users..."
              class="search-input"
            />
          </div>
          <select v-model="selectedRole" class="role-filter">
            <option value="all">All Roles</option>
            <option value="admin">Admin</option>
            <option value="user">User</option>
          </select>
        </div>
      </div>

      <div class="users-grid">
        <div v-if="loading" class="loading-message">
          <p>Loading users...</p>
        </div>
        
        <div v-else-if="usersStore.error" class="error-message">
          <p>{{ usersStore.error }}</p>
          <button @click="usersStore.fetchUsers()" class="retry-button">Retry</button>
        </div>
        
        <div v-else v-for="user in displayUsers" :key="user.id" class="user-card">
          <div class="user-avatar">
            <span class="avatar-text">{{ user.avatar }}</span>
          </div>
          
          <div class="user-info">
            <h3 class="user-name">{{ user.name }}</h3>
            <p class="user-email">{{ user.email }}</p>
            <div class="user-meta">
              <span class="user-role" :class="getRoleColor(user.role)">{{ user.role }}</span>
              <span class="user-status" :class="user.status">
                <span class="status-dot"></span>
                {{ user.status }}
              </span>
            </div>
          </div>

          <div class="user-stats">
            <div class="stat-item">
              <span class="stat-number">{{ user.areas }}</span>
              <span class="stat-text">Areas</span>
            </div>
            <div class="stat-item">
              <span class="stat-number">{{ user.services }}</span>
              <span class="stat-text">Services</span>
            </div>
            <div class="stat-item">
              <span class="stat-text">Last active:</span>
              <span class="stat-time">{{ user.lastActive }}</span>
            </div>
          </div>

          <div class="user-actions">
            <button @click="manageUser(user.id)" class="action-btn primary">
              Manage
            </button>
            <button @click="viewProfile(user.id)" class="action-btn secondary">
              View Profile
            </button>
            <button @click="deleteUser(user.id)" class="action-btn danger">
              Delete
            </button>
          </div>
        </div>
      </div>
    </section>

    <!-- Modals -->
    <UserManagementModal
      :show="showManageModal"
      :user="selectedUser"
      :mode="modalMode"
      @close="showManageModal = false"
      @save="handleSaveUser"
    />

    <UserProfileModal
      :show="showProfileModal"
      :user="selectedUser"
      @close="showProfileModal = false"
      @edit="handleProfileEdit"
    />
  </div>
</template>

<style scoped>
.admin-dashboard {
  display: flex;
  flex-direction: column;
  gap: 2rem;
  color: #f8fafc;
  min-height: 100vh;
}

.admin-header {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 1.5rem;
  padding: 2rem;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.1);
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 2rem;
  flex-wrap: wrap;
}

.header-text h1 {
  color: #f8fafc;
  font-size: 2.5rem;
  font-weight: 700;
  margin-bottom: 0.5rem;
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.header-text p {
  color: #cbd5e1;
  font-size: 1.1rem;
  margin: 0;
}

.primary-button {
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  color: #1a202c;
  border: none;
  border-radius: 1rem;
  padding: 1rem 1.5rem;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 8px 25px rgba(255, 215, 0, 0.3);
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.primary-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 12px 35px rgba(255, 215, 0, 0.4);
  background: linear-gradient(135deg, #ffed4e 0%, #ff8a80 100%);
}

.button-icon {
  font-size: 1.2rem;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 1.5rem;
}

.stat-card {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 1.25rem;
  padding: 1.5rem;
  display: flex;
  align-items: center;
  gap: 1rem;
  transition: all 0.3s ease;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
}

.stat-card:hover {
  transform: translateY(-4px);
  background: rgba(255, 255, 255, 0.15);
  border-color: rgba(255, 215, 0, 0.3);
  box-shadow: 0 15px 40px rgba(255, 215, 0, 0.1);
}

.stat-icon {
  font-size: 2.5rem;
  width: 4rem;
  height: 4rem;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 215, 0, 0.1);
  border-radius: 1rem;
}

.stat-content {
  flex: 1;
}

.stat-value {
  font-size: 2rem;
  font-weight: 700;
  color: #f8fafc;
  margin: 0 0 0.25rem 0;
}

.stat-label {
  font-size: 1rem;
  font-weight: 600;
  color: #cbd5e1;
  margin: 0 0 0.25rem 0;
}

.stat-change {
  font-size: 0.875rem;
  color: rgba(255, 215, 0, 0.8);
  font-weight: 500;
}

.users-section {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 1.5rem;
  padding: 2rem;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.1);
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1.5rem;
  margin-bottom: 2rem;
  flex-wrap: wrap;
}

.section-title {
  font-size: 1.5rem;
  font-weight: 600;
  color: #f8fafc;
  margin: 0;
}

.filters {
  display: flex;
  gap: 1rem;
  flex-wrap: wrap;
}

.search-box {
  position: relative;
}

.search-input {
  padding: 0.75rem 1rem;
  border-radius: 0.75rem;
  border: 1px solid rgba(255, 255, 255, 0.2);
  background: rgba(255, 255, 255, 0.1);
  color: #f8fafc;
  backdrop-filter: blur(10px);
  font-size: 1rem;
  width: 250px;
}

.search-input::placeholder {
  color: rgba(203, 213, 225, 0.6);
}

.search-input:focus {
  outline: none;
  border-color: rgba(255, 215, 0, 0.5);
  background: rgba(255, 255, 255, 0.15);
}

.role-filter {
  padding: 0.75rem 1rem;
  border-radius: 0.75rem;
  border: 1px solid rgba(255, 255, 255, 0.2);
  background: rgba(255, 255, 255, 0.1);
  color: #f8fafc;
  backdrop-filter: blur(10px);
  font-size: 1rem;
  cursor: pointer;
}

.role-filter:focus {
  outline: none;
  border-color: rgba(255, 215, 0, 0.5);
  background: rgba(255, 255, 255, 0.15);
}

.users-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 1.5rem;
}

.user-card {
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(15px);
  border: 1px solid rgba(255, 255, 255, 0.15);
  border-radius: 1.25rem;
  padding: 1.5rem;
  transition: all 0.3s ease;
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.user-card:hover {
  transform: translateY(-4px);
  background: rgba(255, 255, 255, 0.12);
  border-color: rgba(255, 215, 0, 0.25);
  box-shadow: 0 15px 40px rgba(255, 215, 0, 0.1);
}

.user-avatar {
  width: 3.5rem;
  height: 3.5rem;
  border-radius: 50%;
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  color: #1a202c;
  font-size: 1.2rem;
  box-shadow: 0 8px 25px rgba(255, 215, 0, 0.2);
}

.user-info {
  flex: 1;
}

.user-name {
  font-size: 1.25rem;
  font-weight: 600;
  color: #f8fafc;
  margin: 0 0 0.25rem 0;
}

.user-email {
  font-size: 0.9rem;
  color: #cbd5e1;
  margin: 0 0 0.75rem 0;
}

.user-meta {
  display: flex;
  gap: 0.75rem;
  flex-wrap: wrap;
}

.user-role {
  padding: 0.25rem 0.75rem;
  border-radius: 999px;
  font-size: 0.8rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.user-role.owner {
  background: rgba(168, 85, 247, 0.2);
  color: #a855f7;
}

.user-role.admin {
  background: rgba(59, 130, 246, 0.2);
  color: #3b82f6;
}

.user-role.builder {
  background: rgba(34, 197, 94, 0.2);
  color: #22c55e;
}

.user-role.user {
  background: rgba(148, 163, 184, 0.2);
  color: #94a3b8;
}

.loading-message, .error-message {
  grid-column: 1 / -1;
  text-align: center;
  padding: 2rem;
  background: rgba(255, 255, 255, 0.08);
  border-radius: 1rem;
  color: #cbd5e1;
}

.error-message {
  color: #fca5a5;
}

.retry-button {
  margin-top: 1rem;
  padding: 0.5rem 1rem;
  background: rgba(255, 215, 0, 0.2);
  color: #ffd700;
  border: 1px solid rgba(255, 215, 0, 0.3);
  border-radius: 0.5rem;
  cursor: pointer;
  transition: all 0.3s ease;
}

.retry-button:hover {
  background: rgba(255, 215, 0, 0.3);
}

.user-role.default {
  background: rgba(148, 163, 184, 0.2);
  color: #94a3b8;
}

.user-status {
  display: flex;
  align-items: center;
  gap: 0.4rem;
  padding: 0.25rem 0.75rem;
  border-radius: 999px;
  font-size: 0.8rem;
  font-weight: 600;
  text-transform: capitalize;
}

.user-status.active {
  background: rgba(34, 197, 94, 0.2);
  color: #22c55e;
}

.user-status.inactive {
  background: rgba(248, 113, 113, 0.2);
  color: #f87171;
}

.user-status.invited {
  background: rgba(251, 191, 36, 0.2);
  color: #fbbf24;
}

.status-dot {
  width: 0.5rem;
  height: 0.5rem;
  border-radius: 50%;
  background: currentColor;
}

.user-stats {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0.75rem;
  margin: 0.5rem 0;
}

.stat-item {
  display: flex;
  flex-direction: column;
  gap: 0.1rem;
}

.stat-item:last-child {
  grid-column: 1 / -1;
  flex-direction: row;
  gap: 0.5rem;
}

.stat-number {
  font-size: 1.1rem;
  font-weight: 700;
  color: #f8fafc;
}

.stat-text {
  font-size: 0.8rem;
  color: #94a3b8;
  font-weight: 500;
}

.stat-time {
  font-size: 0.8rem;
  color: #cbd5e1;
  font-weight: 500;
}

.user-actions {
  display: flex;
  gap: 0.75rem;
  margin-top: 0.5rem;
}

.action-btn {
  padding: 0.6rem 1rem;
  border-radius: 0.6rem;
  font-size: 0.875rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  flex: 1;
  text-align: center;
}

.action-btn.primary {
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  color: #1a202c;
  border: none;
  box-shadow: 0 4px 15px rgba(255, 215, 0, 0.2);
}

.action-btn.primary:hover {
  transform: translateY(-1px);
  box-shadow: 0 6px 20px rgba(255, 215, 0, 0.3);
  background: linear-gradient(135deg, #ffed4e 0%, #ff8a80 100%);
}

.action-btn.secondary {
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.2);
  color: #f8fafc;
  backdrop-filter: blur(10px);
}

.action-btn.secondary:hover {
  background: rgba(255, 255, 255, 0.15);
  border-color: rgba(255, 215, 0, 0.3);
  transform: translateY(-1px);
}

.action-btn.danger {
  background: rgba(239, 68, 68, 0.2);
  border: 1px solid rgba(239, 68, 68, 0.4);
  color: #f87171;
  backdrop-filter: blur(10px);
}

.action-btn.danger:hover {
  background: rgba(239, 68, 68, 0.3);
  border-color: rgba(239, 68, 68, 0.6);
  color: #fca5a5;
  transform: translateY(-1px);
  box-shadow: 0 4px 15px rgba(239, 68, 68, 0.3);
}

/* Responsive */
@media (max-width: 1024px) {
  .users-grid {
    grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
  }
}

@media (max-width: 768px) {
  .header-content {
    flex-direction: column;
    align-items: stretch;
  }

  .header-text h1 {
    font-size: 2rem;
  }

  .section-header {
    flex-direction: column;
    align-items: stretch;
  }

  .filters {
    justify-content: stretch;
  }

  .search-input {
    width: 100%;
  }

  .users-grid {
    grid-template-columns: 1fr;
  }

  .stats-grid {
    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  }

  .user-actions {
    flex-direction: column;
  }

  .user-stats {
    grid-template-columns: 1fr;
  }

  .stat-item:last-child {
    grid-column: 1;
  }
}
</style>
