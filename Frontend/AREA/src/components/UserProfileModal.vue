<script setup lang="ts">
import { computed } from 'vue'
import type { User } from '@/types'

interface Props {
  show: boolean
  user: User | null
}

interface Emits {
  (e: 'close'): void
  (e: 'edit'): void
}

const props = defineProps<Props>()
const emit = defineEmits<Emits>()

const userInitials = computed(() => {
  if (!props.user) return '??'
  return props.user.username.length >= 2 
    ? props.user.username.substring(0, 2).toUpperCase() 
    : props.user.username.charAt(0).toUpperCase()
})

const userRole = computed(() => {
  return props.user?.is_admin ? 'Administrator' : 'User'
})

const userStatus = computed(() => {
  return props.user?.is_active ? 'Active' : 'Inactive'
})

const statusClass = computed(() => {
  return props.user?.is_active ? 'active' : 'inactive'
})

function handleClose() {
  emit('close')
}

function handleEdit() {
  emit('edit')
}
</script>

<template>
  <div v-if="show && user" class="modal-overlay" @click.self="handleClose">
    <div class="modal-container">
      <div class="modal-header">
        <button type="button" class="close-button" @click="handleClose">
          ✕
        </button>
      </div>

      <div class="modal-body">
        <!-- User Avatar Section -->
        <div class="user-avatar-section">
          <div class="user-avatar-large">
            <span class="avatar-text">{{ userInitials }}</span>
          </div>
          <h2 class="user-name">{{ user.username }}</h2>
          <p class="user-email">{{ user.email }}</p>
          <div class="user-badges">
            <span class="badge" :class="user.is_admin ? 'admin' : 'user'">
              {{ userRole }}
            </span>
            <span class="badge" :class="statusClass">
              <span class="status-dot"></span>
              {{ userStatus }}
            </span>
          </div>
        </div>

        <!-- User Information Grid -->
        <div class="info-grid">
          <div class="info-item">
            <div class="info-icon">🆔</div>
            <div class="info-content">
              <span class="info-label">User ID</span>
              <span class="info-value">#{{ user.id }}</span>
            </div>
          </div>

          <div class="info-item">
            <div class="info-icon">📧</div>
            <div class="info-content">
              <span class="info-label">Email</span>
              <span class="info-value">{{ user.email }}</span>
            </div>
          </div>

          <div class="info-item">
            <div class="info-icon">👤</div>
            <div class="info-content">
              <span class="info-label">Username</span>
              <span class="info-value">{{ user.username }}</span>
            </div>
          </div>

          <div class="info-item">
            <div class="info-icon">🔑</div>
            <div class="info-content">
              <span class="info-label">Role</span>
              <span class="info-value">{{ userRole }}</span>
            </div>
          </div>
        </div>

        <!-- Service Connections -->
        <div class="connections-section">
          <h3 class="section-title">Service Connections</h3>
          <div class="connections-grid">
            <div class="connection-item" :class="{ connected: user.github_user_token }">
              <div class="connection-icon">🐙</div>
              <div class="connection-info">
                <span class="connection-name">GitHub</span>
                <span class="connection-status">
                  {{ user.github_user_token ? 'Connected' : 'Not Connected' }}
                </span>
              </div>
              <div class="connection-indicator">
                {{ user.github_user_token ? '✓' : '✗' }}
              </div>
            </div>

            <div class="connection-item" :class="{ connected: user.microsoft_user_token }">
              <div class="connection-icon">👥</div>
              <div class="connection-info">
                <span class="connection-name">Microsoft Teams</span>
                <span class="connection-status">
                  {{ user.microsoft_user_token ? 'Connected' : 'Not Connected' }}
                </span>
              </div>
              <div class="connection-indicator">
                {{ user.microsoft_user_token ? '✓' : '✗' }}
              </div>
            </div>
          </div>
        </div>

        <!-- Action Buttons -->
        <div class="modal-footer">
          <button type="button" class="btn btn-primary" @click="handleEdit">
            Edit Profile
          </button>
          <button type="button" class="btn btn-secondary" @click="handleClose">
            Close
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.7);
  backdrop-filter: blur(8px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 1rem;
}

.modal-container {
  background: linear-gradient(135deg, rgba(30, 41, 59, 0.95) 0%, rgba(15, 23, 42, 0.95) 100%);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 1.5rem;
  max-width: 600px;
  width: 100%;
  max-height: 90vh;
  overflow-y: auto;
  box-shadow: 0 25px 80px rgba(0, 0, 0, 0.5);
  animation: modalSlideIn 0.3s ease-out;
}

@keyframes modalSlideIn {
  from {
    opacity: 0;
    transform: translateY(-20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.modal-header {
  display: flex;
  justify-content: flex-end;
  padding: 1rem 1.5rem;
}

.close-button {
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 0.5rem;
  width: 2rem;
  height: 2rem;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #cbd5e1;
  font-size: 1.2rem;
  cursor: pointer;
  transition: all 0.3s ease;
}

.close-button:hover {
  background: rgba(255, 255, 255, 0.2);
  color: #f8fafc;
  transform: rotate(90deg);
}

.modal-body {
  padding: 0 2rem 2rem;
  display: flex;
  flex-direction: column;
  gap: 2rem;
}

.user-avatar-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 1rem;
  padding: 1rem 0;
}

.user-avatar-large {
  width: 6rem;
  height: 6rem;
  border-radius: 50%;
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  color: #1a202c;
  font-size: 2rem;
  box-shadow: 0 12px 35px rgba(255, 215, 0, 0.3);
}

.user-name {
  font-size: 1.75rem;
  font-weight: 700;
  color: #f8fafc;
  margin: 0;
  text-align: center;
}

.user-email {
  font-size: 1rem;
  color: #94a3b8;
  margin: 0;
  text-align: center;
}

.user-badges {
  display: flex;
  gap: 0.75rem;
  flex-wrap: wrap;
  justify-content: center;
  margin-top: 0.5rem;
}

.badge {
  padding: 0.375rem 1rem;
  border-radius: 999px;
  font-size: 0.875rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.badge.admin {
  background: rgba(59, 130, 246, 0.2);
  color: #3b82f6;
  border: 1px solid rgba(59, 130, 246, 0.3);
}

.badge.user {
  background: rgba(148, 163, 184, 0.2);
  color: #94a3b8;
  border: 1px solid rgba(148, 163, 184, 0.3);
}

.badge.active {
  background: rgba(34, 197, 94, 0.2);
  color: #22c55e;
  border: 1px solid rgba(34, 197, 94, 0.3);
}

.badge.inactive {
  background: rgba(248, 113, 113, 0.2);
  color: #f87171;
  border: 1px solid rgba(248, 113, 113, 0.3);
}

.status-dot {
  width: 0.5rem;
  height: 0.5rem;
  border-radius: 50%;
  background: currentColor;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 1rem;
}

.info-item {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 1rem;
  transition: all 0.3s ease;
}

.info-item:hover {
  background: rgba(255, 255, 255, 0.08);
  border-color: rgba(255, 215, 0, 0.2);
}

.info-icon {
  font-size: 1.5rem;
  width: 2.5rem;
  height: 2.5rem;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 215, 0, 0.1);
  border-radius: 0.75rem;
}

.info-content {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  flex: 1;
}

.info-label {
  font-size: 0.8rem;
  color: #94a3b8;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.info-value {
  font-size: 0.95rem;
  color: #f8fafc;
  font-weight: 500;
}

.connections-section {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.section-title {
  font-size: 1.25rem;
  font-weight: 600;
  color: #f8fafc;
  margin: 0;
}

.connections-grid {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.connection-item {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 1rem;
  transition: all 0.3s ease;
}

.connection-item.connected {
  background: rgba(34, 197, 94, 0.1);
  border-color: rgba(34, 197, 94, 0.3);
}

.connection-icon {
  font-size: 1.75rem;
  width: 2.5rem;
  height: 2.5rem;
  display: flex;
  align-items: center;
  justify-content: center;
}

.connection-info {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  flex: 1;
}

.connection-name {
  font-size: 1rem;
  color: #f8fafc;
  font-weight: 600;
}

.connection-status {
  font-size: 0.85rem;
  color: #94a3b8;
}

.connection-indicator {
  font-size: 1.25rem;
  font-weight: bold;
}

.connection-item.connected .connection-indicator {
  color: #22c55e;
}

.connection-item:not(.connected) .connection-indicator {
  color: #64748b;
}

.modal-footer {
  display: flex;
  gap: 1rem;
  padding-top: 1.5rem;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.btn {
  padding: 0.75rem 1.5rem;
  border-radius: 0.75rem;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  flex: 1;
  text-align: center;
  border: none;
}

.btn-primary {
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  color: #1a202c;
  box-shadow: 0 8px 25px rgba(255, 215, 0, 0.3);
}

.btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 12px 35px rgba(255, 215, 0, 0.4);
  background: linear-gradient(135deg, #ffed4e 0%, #ff8a80 100%);
}

.btn-secondary {
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.2);
  color: #f8fafc;
}

.btn-secondary:hover {
  background: rgba(255, 255, 255, 0.15);
  border-color: rgba(255, 215, 0, 0.3);
  transform: translateY(-1px);
}

@media (max-width: 640px) {
  .modal-container {
    max-width: 100%;
    border-radius: 1rem;
  }

  .modal-body {
    padding: 0 1.5rem 1.5rem;
  }

  .info-grid {
    grid-template-columns: 1fr;
  }

  .modal-footer {
    flex-direction: column-reverse;
  }
}
</style>
