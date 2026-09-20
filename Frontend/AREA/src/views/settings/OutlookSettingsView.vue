<template>
  <div class="outlook-settings">
    <div class="settings-header">
      <h1 class="page-title">Outlook Subscription Management</h1>
      <p class="page-subtitle">
        Configure email notifications for your Outlook mailboxes
      </p>
    </div>

    <!-- Loading State -->
    <div v-if="initialLoading" class="loading-container">
      <div class="spinner"></div>
      <p>Loading subscriptions...</p>
    </div>

    <!-- Error State -->
    <div v-else-if="error" class="error-state">
      <span class="error-icon">⚠️</span>
      <h3>Failed to Load Subscriptions</h3>
      <p>{{ error }}</p>
      <button class="primary-button" @click="loadSubscriptions">Retry</button>
    </div>

    <!-- Main Content -->
    <div v-else class="settings-content">
      <!-- Subscriptions List -->
      <div class="section">
        <div class="section-header">
          <h2 class="section-title">Active Subscriptions</h2>
          <button class="primary-button" @click="loadSubscriptions" :disabled="loading">
            <span v-if="loading">Refreshing...</span>
            <span v-else>🔄 Refresh</span>
          </button>
        </div>

        <div v-if="subscriptions.length === 0" class="empty-state">
          <span class="empty-icon">📭</span>
          <h3>No Active Subscriptions</h3>
          <p>Create a subscription below to receive email notifications</p>
        </div>

        <div v-else class="subscriptions-grid">
          <div
            v-for="subscription in subscriptions"
            :key="subscription.subscription_id"
            class="subscription-card"
          >
            <div class="subscription-header">
              <span class="subscription-icon">📧</span>
              <div class="subscription-info">
                <h3 class="subscription-title">{{ formatMailboxFolder(subscription.mailbox_folder) }}</h3>
                <p class="subscription-meta">ID: {{ subscription.subscription_id }}</p>
              </div>
            </div>

            <div class="subscription-details">
              <div class="detail-row">
                <span class="detail-label">Mailbox Folder:</span>
                <span class="detail-value">{{ subscription.mailbox_folder }}</span>
              </div>
              <div class="detail-row">
                <span class="detail-label">Resource:</span>
                <span class="detail-value">{{ subscription.resource || 'N/A' }}</span>
              </div>
              <div class="detail-row">
                <span class="detail-label">Expires:</span>
                <span class="detail-value">{{ formatDate(subscription.expires_at) }}</span>
              </div>
            </div>

            <div class="subscription-actions">
              <button
                class="danger-button"
                @click="deleteSubscription(subscription.subscription_id)"
                :disabled="loading"
              >
                🗑️ Delete
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- Create New Subscription -->
      <div class="section">
        <div class="section-header">
          <h2 class="section-title">Create New Subscription</h2>
        </div>

        <div class="form-card">
          <div class="help-box">
            <span class="help-icon">💡</span>
            <div>
              <h4>How Outlook Subscriptions Work:</h4>
              <p>Outlook will send webhook notifications when new emails arrive in the selected mailbox folder.</p>
              <p><strong>Note:</strong> The backend automatically configures the webhook URL using your ngrok endpoint.</p>
            </div>
          </div>

          <div class="form-group">
            <label class="form-label">Mailbox Folder *</label>
            <select
              v-model="newSubscription.mailbox_folder"
              class="form-select"
              :disabled="loading"
            >
              <option value="">Select a mailbox folder</option>
              <option value="inbox">📥 Inbox</option>
              <option value="sentitems">📤 Sent Items</option>
            </select>
            <p class="form-hint">Choose which mailbox folder to monitor for new emails</p>
          </div>

          <div class="form-actions">
            <button
              class="primary-button"
              @click="createSubscription"
              :disabled="loading || !newSubscription.mailbox_folder"
            >
              <span v-if="loading">Creating...</span>
              <span v-else>✅ Create Subscription</span>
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
import api from '@/services/api'
import { useDialog } from '@/composables/useDialog'

const { confirm } = useDialog()

interface OutlookSubscription {
  subscription_id: string
  mailbox_folder: string
  expires_at: string
  resource?: string
  notification_url?: string
  client_state?: string
}

const subscriptions = ref<OutlookSubscription[]>([])
const initialLoading = ref(true)
const loading = ref(false)
const error = ref<string | null>(null)
const successMessage = ref<string | null>(null)
const errorMessage = ref<string | null>(null)

const newSubscription = ref({
  mailbox_folder: ''
})

const loadSubscriptions = async () => {
  try {
    loading.value = true
    error.value = null

    const response = await api.outlook.getSubscriptions()
    subscriptions.value = response.subscriptions || []
  } catch (err: any) {
    console.error('Failed to load subscriptions:', err)
    error.value = err.response?.data?.detail || err.message || 'Failed to load subscriptions'
  } finally {
    loading.value = false
    initialLoading.value = false
  }
}

const createSubscription = async () => {
  if (!newSubscription.value.mailbox_folder) {
    showError('Please select a mailbox folder')
    return
  }

  try {
    loading.value = true

    await api.outlook.subscribe(newSubscription.value.mailbox_folder)
    
    showSuccess(`Subscription created for ${formatMailboxFolder(newSubscription.value.mailbox_folder)}`)
    
    newSubscription.value.mailbox_folder = ''

    await loadSubscriptions()
  } catch (err: any) {
    console.error('Failed to create subscription:', err)
    showError(err.response?.data?.detail || err.message || 'Failed to create subscription')
  } finally {
    loading.value = false
  }
}

const deleteSubscription = async (subscriptionId: string) => {
  const confirmed = await confirm('Are you sure you want to delete this subscription?', 'Delete Outlook Subscription')
  if (!confirmed) {
    return
  }

  try {
    loading.value = true

    await api.outlook.deleteSubscription(subscriptionId)
    
    showSuccess('Subscription deleted successfully')

    await loadSubscriptions()
  } catch (err: any) {
    console.error('Failed to delete subscription:', err)
    showError(err.response?.data?.detail || err.message || 'Failed to delete subscription')
  } finally {
    loading.value = false
  }
}

const formatMailboxFolder = (folder: string): string => {
  switch (folder) {
    case 'inbox':
      return 'Inbox'
    case 'sentitems':
      return 'Sent Items'
    default:
      return folder
  }
}

const formatDate = (dateString: string): string => {
  if (!dateString) return 'N/A'
  
  try {
    const date = new Date(dateString)
    
    if (isNaN(date.getTime())) {
      return 'Invalid date'
    }

    const now = new Date()
    const isExpired = date < now
    
    const formatted = date.toLocaleString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    })
    
    return isExpired ? `${formatted} (EXPIRED)` : formatted
  } catch {
    return 'Invalid date'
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
  await loadSubscriptions()
})
</script>

<style scoped>
.outlook-settings {
  max-width: 1200px;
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

/* Error State */
.error-state {
  background: rgba(239, 68, 68, 0.1);
  border: 1px solid rgba(239, 68, 68, 0.2);
  border-radius: 8px;
  padding: 2rem;
  text-align: center;
}

.error-icon {
  font-size: 3rem;
  display: block;
  margin-bottom: 1rem;
}

.error-state h3 {
  font-size: 1.25rem;
  font-weight: 600;
  color: #ef4444;
  margin: 0 0 0.5rem 0;
}

.error-state p {
  color: var(--color-text-muted);
  margin: 0 0 1.5rem 0;
}

/* Sections */
.section {
  margin-bottom: 3rem;
}

.section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 1.5rem;
}

.section-title {
  font-size: 1.5rem;
  font-weight: 600;
  color: var(--color-heading);
  margin: 0;
}

/* Empty State */
.empty-state {
  background: var(--color-background-soft);
  border: 1px dashed var(--color-border);
  border-radius: 8px;
  padding: 3rem 2rem;
  text-align: center;
}

.empty-icon {
  font-size: 4rem;
  display: block;
  margin-bottom: 1rem;
  opacity: 0.5;
}

.empty-state h3 {
  font-size: 1.25rem;
  font-weight: 600;
  color: var(--color-heading);
  margin: 0 0 0.5rem 0;
}

.empty-state p {
  color: var(--color-text-muted);
  margin: 0;
}

/* Subscriptions Grid */
.subscriptions-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 1.5rem;
}

.subscription-card {
  background: var(--color-background-soft);
  border: 1px solid var(--color-border);
  border-radius: 8px;
  padding: 1.5rem;
  transition: all 0.2s ease;
}

.subscription-card:hover {
  border-color: var(--color-brand);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.subscription-header {
  display: flex;
  align-items: flex-start;
  gap: 1rem;
  margin-bottom: 1rem;
  padding-bottom: 1rem;
  border-bottom: 1px solid var(--color-border);
}

.subscription-icon {
  font-size: 2rem;
  flex-shrink: 0;
}

.subscription-info {
  flex: 1;
  min-width: 0;
}

.subscription-title {
  font-size: 1.125rem;
  font-weight: 600;
  color: var(--color-heading);
  margin: 0 0 0.25rem 0;
}

.subscription-meta {
  font-size: 0.875rem;
  color: var(--color-text-muted);
  margin: 0;
  font-family: 'Courier New', monospace;
}

.subscription-details {
  margin-bottom: 1rem;
}

.detail-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.5rem 0;
  font-size: 0.875rem;
}

.detail-label {
  color: var(--color-text-muted);
  font-weight: 500;
}

.detail-value {
  color: var(--color-text);
  font-family: 'Courier New', monospace;
  text-align: right;
}

.subscription-actions {
  display: flex;
  gap: 0.75rem;
}

/* Form */
.form-card {
  background: var(--color-background-soft);
  border: 1px solid var(--color-border);
  border-radius: 8px;
  padding: 1.5rem;
}

.help-box {
  display: flex;
  gap: 1rem;
  background: rgba(59, 130, 246, 0.1);
  border: 1px solid rgba(59, 130, 246, 0.2);
  border-radius: 6px;
  padding: 1rem;
  margin-bottom: 1.5rem;
}

.help-icon {
  font-size: 1.5rem;
  flex-shrink: 0;
}

.help-box h4 {
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--color-heading);
  margin: 0 0 0.5rem 0;
}

.help-box p {
  font-size: 0.875rem;
  color: var(--color-text-muted);
  margin: 0 0 0.5rem 0;
}

.help-box p:last-child {
  margin-bottom: 0;
}

.help-box code {
  background: rgba(0, 0, 0, 0.2);
  padding: 0.125rem 0.375rem;
  border-radius: 3px;
  font-size: 0.8125rem;
  font-family: 'Courier New', monospace;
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

.form-select,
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

.form-select:focus,
.form-input:focus {
  outline: none;
  border-color: var(--color-brand);
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}

.form-select:disabled,
.form-input:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.form-select option {
  background: var(--color-background);
  color: var(--color-text);
}

.form-hint {
  font-size: 0.8125rem;
  color: var(--color-text-muted);
  margin: 0.5rem 0 0 0;
}

.form-actions {
  display: flex;
  gap: 0.75rem;
  justify-content: flex-end;
  margin-top: 1.5rem;
}

/* Buttons */
.primary-button,
.secondary-button,
.danger-button {
  padding: 0.75rem 1.5rem;
  font-size: 0.875rem;
  font-weight: 600;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s ease;
  white-space: nowrap;
}

.primary-button {
  background: var(--color-brand);
  color: white;
}

.primary-button:hover:not(:disabled) {
  background: var(--color-brand-dark);
  transform: translateY(-1px);
}

.secondary-button {
  background: var(--color-background-soft);
  color: var(--color-text);
  border: 1px solid var(--color-border);
}

.secondary-button:hover:not(:disabled) {
  background: var(--color-background-mute);
  border-color: var(--color-brand);
}

.danger-button {
  background: rgba(239, 68, 68, 0.1);
  color: #ef4444;
  border: 1px solid rgba(239, 68, 68, 0.2);
  width: 100%;
}

.danger-button:hover:not(:disabled) {
  background: rgba(239, 68, 68, 0.2);
  border-color: #ef4444;
}

.primary-button:disabled,
.secondary-button:disabled,
.danger-button:disabled {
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
  .outlook-settings {
    padding: 1rem;
  }

  .page-title {
    font-size: 1.5rem;
  }

  .subscriptions-grid {
    grid-template-columns: 1fr;
  }

  .section-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 1rem;
  }

  .notification {
    right: 1rem;
    left: 1rem;
    max-width: none;
  }
}
</style>
