<template>
  <div class="account-settings">
    <div class="settings-header">
      <h1 class="page-title">Account Settings</h1>
      <p class="page-subtitle">Manage your account information and preferences</p>
    </div>

    <!-- Loading State -->
    <div v-if="initialLoading" class="loading-container">
      <div class="spinner"></div>
      <p>Loading account information...</p>
    </div>

    <!-- Main Content -->
    <div v-else class="settings-content">
      <!-- Account Information -->
      <div class="section">
        <div class="section-header">
          <h2 class="section-title">Account Information</h2>
        </div>

        <div class="info-card">
          <div class="info-row">
            <span class="info-label">User ID:</span>
            <span class="info-value">{{ user?.id }}</span>
          </div>
          <div class="info-row">
            <span class="info-label">Username:</span>
            <span class="info-value">{{ user?.username }}</span>
          </div>
          <div class="info-row">
            <span class="info-label">Email:</span>
            <span class="info-value">{{ user?.email }}</span>
          </div>
          <div class="info-row">
            <span class="info-label">Account Status:</span>
            <span class="info-value" :class="user?.is_active ? 'status-active' : 'status-inactive'">
              {{ user?.is_active ? 'Active' : 'Inactive' }}
            </span>
          </div>
          <div class="info-row">
            <span class="info-label">Role:</span>
            <span class="info-value badge" :class="user?.is_admin ? 'badge-admin' : 'badge-user'">
              {{ user?.is_admin ? 'Administrator' : 'User' }}
            </span>
          </div>
        </div>
      </div>

      <!-- Connected Services -->
      <div class="section">
        <div class="section-header">
          <h2 class="section-title">Connected Services</h2>
        </div>

        <div class="services-grid">
          <div class="service-status-card" :class="{ connected: user?.github_user_token }">
            <div class="service-icon">🐱</div>
            <div class="service-info">
              <h3>GitHub</h3>
              <p>{{ user?.github_user_token ? 'Connected' : 'Not Connected' }}</p>
            </div>
          </div>

          <div class="service-status-card" :class="{ connected: user?.microsoft_user_token }">
            <div class="service-icon">💼</div>
            <div class="service-info">
              <h3>Microsoft</h3>
              <p>{{ user?.microsoft_user_token ? 'Connected' : 'Not Connected' }}</p>
            </div>
          </div>

          <div class="service-status-card" :class="{ connected: user?.steam_id }">
            <div class="service-icon">🎮</div>
            <div class="service-info">
              <h3>Steam</h3>
              <p>{{ user?.steam_id ? 'Connected' : 'Not Connected' }}</p>
            </div>
          </div>
        </div>
      </div>

      <!-- Update Email -->
      <div class="section">
        <div class="section-header">
          <h2 class="section-title">Update Email</h2>
        </div>

        <div class="form-card">
          <div class="form-group">
            <label class="form-label">New Email</label>
            <input
              v-model="updateForm.email"
              type="email"
              class="form-input"
              placeholder="Enter new email address"
            />
          </div>

          <div class="form-actions">
            <button
              class="primary-button"
              @click="updateEmail"
              :disabled="loading || !updateForm.email"
            >
              <span v-if="loading">Updating...</span>
              <span v-else>Update Email</span>
            </button>
          </div>
        </div>
      </div>

      <!-- Change Password -->
      <div class="section">
        <div class="section-header">
          <h2 class="section-title">Change Password</h2>
        </div>

        <div class="form-card">
          <div class="form-group">
            <label class="form-label">New Password</label>
            <input
              v-model="updateForm.password"
              type="password"
              class="form-input"
              placeholder="Enter new password"
            />
          </div>

          <div class="form-group">
            <label class="form-label">Confirm Password</label>
            <input
              v-model="confirmPassword"
              type="password"
              class="form-input"
              placeholder="Confirm new password"
            />
          </div>

          <div class="form-actions">
            <button
              class="primary-button"
              @click="updatePassword"
              :disabled="loading || !updateForm.password || updateForm.password !== confirmPassword"
            >
              <span v-if="loading">Updating...</span>
              <span v-else>Change Password</span>
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Success Notification -->
    <transition name="notification">
      <div v-if="successMessage" class="notification success-notification">
        <span class="notification-icon">✅</span>
        <span class="notification-text">{{ successMessage }}</span>
        <button class="notification-close" @click="successMessage = null">×</button>
      </div>
    </transition>

    <!-- Error Notification -->
    <transition name="notification">
      <div v-if="errorMessage" class="notification error-notification">
        <span class="notification-icon">❌</span>
        <span class="notification-text">{{ errorMessage }}</span>
        <button class="notification-close" @click="errorMessage = null">×</button>
      </div>
    </transition>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import api from '@/services/api'
import type { User, UserUpdate } from '@/types'

const authStore = useAuthStore()
const user = ref<User | null>(null)
const initialLoading = ref(true)
const loading = ref(false)
const successMessage = ref<string | null>(null)
const errorMessage = ref<string | null>(null)

const updateForm = ref<UserUpdate>({
  email: '',
  password: ''
})
const confirmPassword = ref('')

const loadUser = async () => {
  try {
    initialLoading.value = true
    user.value = await api.auth.getCurrentUser()
  } catch (err: any) {
    console.error('Failed to load user:', err)
    showError(err.message || 'Failed to load user information')
  } finally {
    initialLoading.value = false
  }
}

const updateEmail = async () => {
  if (!user.value || !updateForm.value.email) return

  try {
    loading.value = true

    await api.users.updateUser(user.value.id, { email: updateForm.value.email })
    
    showSuccess('Email updated successfully')
    updateForm.value.email = ''

    await loadUser()
  } catch (err: any) {
    console.error('Failed to update email:', err)
    showError(err.message || 'Failed to update email')
  } finally {
    loading.value = false
  }
}

const updatePassword = async () => {
  if (!user.value || !updateForm.value.password) return

  if (updateForm.value.password !== confirmPassword.value) {
    showError('Passwords do not match')
    return
  }

  try {
    loading.value = true

    await api.users.updateUser(user.value.id, { password: updateForm.value.password })
    
    showSuccess('Password changed successfully')
    updateForm.value.password = ''
    confirmPassword.value = ''
  } catch (err: any) {
    console.error('Failed to update password:', err)
    showError(err.message || 'Failed to change password')
  } finally {
    loading.value = false
  }
}

const showSuccess = (message: string) => {
  successMessage.value = message
  setTimeout(() => {
    successMessage.value = null
  }, 5000)
}

const showError = (message: string) => {
  errorMessage.value = message
  setTimeout(() => {
    errorMessage.value = null
  }, 5000)
}

onMounted(async () => {
  await loadUser()
})
</script>

<style scoped>
.account-settings {
  max-width: 900px;
  margin: 0 auto;
  padding: 2rem;
}

.settings-header {
  margin-bottom: 2rem;
}

.page-title {
  font-size: 2rem;
  font-weight: 700;
  color: var(--color-heading);
  margin: 0 0 0.5rem 0;
}

.page-subtitle {
  font-size: 1rem;
  color: var(--color-text-muted);
  margin: 0;
}

/* Loading State */
.loading-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 4rem 2rem;
  text-align: center;
}

.spinner {
  width: 48px;
  height: 48px;
  border: 4px solid rgba(255, 255, 255, 0.1);
  border-left-color: var(--color-brand);
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: 1rem;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

/* Sections */
.section {
  margin-bottom: 2.5rem;
}

.section-header {
  margin-bottom: 1.5rem;
}

.section-title {
  font-size: 1.5rem;
  font-weight: 600;
  color: var(--color-heading);
  margin: 0;
}

/* Info Card */
.info-card {
  background: var(--color-background-soft);
  border: 1px solid var(--color-border);
  border-radius: 8px;
  padding: 1.5rem;
}

.info-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1rem 0;
  border-bottom: 1px solid var(--color-border);
}

.info-row:last-child {
  border-bottom: none;
}

.info-label {
  font-weight: 600;
  color: var(--color-text-muted);
}

.info-value {
  color: var(--color-text);
  font-family: 'Courier New', monospace;
}

.status-active {
  color: #22c55e;
}

.status-inactive {
  color: #ef4444;
}

.badge {
  padding: 0.25rem 0.75rem;
  border-radius: 9999px;
  font-size: 0.875rem;
  font-weight: 600;
}

.badge-admin {
  background: rgba(255, 215, 0, 0.2);
  color: #ffd700;
}

.badge-user {
  background: rgba(59, 130, 246, 0.2);
  color: #3b82f6;
}

/* Services Grid */
.services-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
}

.service-status-card {
  background: var(--color-background-soft);
  border: 1px solid var(--color-border);
  border-radius: 8px;
  padding: 1.5rem;
  text-align: center;
  opacity: 0.5;
  transition: all 0.2s ease;
}

.service-status-card.connected {
  opacity: 1;
  border-color: #22c55e;
  background: rgba(34, 197, 94, 0.1);
}

.service-icon {
  font-size: 2.5rem;
  margin-bottom: 0.5rem;
}

.service-info h3 {
  font-size: 1rem;
  font-weight: 600;
  color: var(--color-heading);
  margin: 0 0 0.25rem 0;
}

.service-info p {
  font-size: 0.875rem;
  color: var(--color-text-muted);
  margin: 0;
}

/* Form Card */
.form-card {
  background: var(--color-background-soft);
  border: 1px solid var(--color-border);
  border-radius: 8px;
  padding: 1.5rem;
}

.form-group {
  margin-bottom: 1.5rem;
}

.form-label {
  display: block;
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--color-heading);
  margin-bottom: 0.5rem;
}

.form-input {
  width: 100%;
  padding: 0.75rem;
  background: var(--color-background);
  border: 1px solid var(--color-border);
  border-radius: 6px;
  font-size: 0.875rem;
  color: var(--color-text);
  transition: all 0.2s ease;
}

.form-input:focus {
  outline: none;
  border-color: var(--color-brand);
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}

.form-actions {
  display: flex;
  gap: 0.75rem;
  justify-content: flex-end;
  margin-top: 1.5rem;
}

/* Buttons */
.primary-button {
  padding: 0.75rem 1.5rem;
  font-size: 0.875rem;
  font-weight: 600;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s ease;
  background: var(--color-brand);
  color: white;
}

.primary-button:hover:not(:disabled) {
  background: var(--color-brand-dark);
  transform: translateY(-1px);
}

.primary-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
  transform: none;
}

/* Notifications */
.notification {
  position: fixed;
  top: 2rem;
  right: 2rem;
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 1rem 1.5rem;
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  z-index: 1000;
  max-width: 400px;
}

.success-notification {
  background: rgba(34, 197, 94, 0.1);
  border: 1px solid rgba(34, 197, 94, 0.2);
  color: #22c55e;
}

.error-notification {
  background: rgba(239, 68, 68, 0.1);
  border: 1px solid rgba(239, 68, 68, 0.2);
  color: #ef4444;
}

.notification-icon {
  font-size: 1.25rem;
  flex-shrink: 0;
}

.notification-text {
  flex: 1;
  font-size: 0.875rem;
  font-weight: 500;
}

.notification-close {
  background: none;
  border: none;
  color: inherit;
  font-size: 1.5rem;
  line-height: 1;
  cursor: pointer;
  padding: 0;
  opacity: 0.5;
  transition: opacity 0.2s ease;
}

.notification-close:hover {
  opacity: 1;
}

/* Notification Animation */
.notification-enter-active,
.notification-leave-active {
  transition: all 0.3s ease;
}

.notification-enter-from {
  transform: translateX(100%);
  opacity: 0;
}

.notification-leave-to {
  transform: translateX(100%);
  opacity: 0;
}

/* Responsive */
@media (max-width: 768px) {
  .account-settings {
    padding: 1rem;
  }

  .page-title {
    font-size: 1.5rem;
  }

  .services-grid {
    grid-template-columns: 1fr;
  }

  .notification {
    right: 1rem;
    left: 1rem;
    max-width: none;
  }
}
</style>
