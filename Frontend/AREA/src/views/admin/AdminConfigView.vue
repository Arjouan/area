<template>
  <div class="admin-settings">
    <div class="settings-header">
      <h1 class="page-title">⚙️ Admin Configuration</h1>
      <p class="page-subtitle">Manage system configuration and ngrok settings</p>
    </div>

    <!-- Ngrok Configuration -->
    <div class="section">
      <div class="section-header">
        <h2 class="section-title">Ngrok Webhook Configuration</h2>
        <p class="section-description">
          Configure the public ngrok URL for webhook callbacks. This URL will be used automatically 
          for all webhook subscriptions (OneDrive, Outlook, GitHub).
        </p>
      </div>

      <div class="form-card">
        <div class="help-box">
          <span class="help-icon">💡</span>
          <div>
            <h4>How to Set Up Ngrok:</h4>
            <ol>
              <li>Install ngrok: <code>npm install -g ngrok</code></li>
              <li>Start ngrok tunnel: <code>ngrok http 8080</code></li>
              <li>Copy the HTTPS forwarding URL (e.g., <code>https://xxxx.ngrok-free.app</code>)</li>
              <li>Paste it below and save</li>
            </ol>
            <p><strong>Note:</strong> The ngrok URL changes each time you restart ngrok unless you use a paid account.</p>
          </div>
        </div>

        <div class="form-group">
          <label class="form-label">Ngrok Public URL</label>
          <input
            v-model="ngrokUrl"
            type="url"
            class="form-input"
            placeholder="https://xxxx.ngrok-free.app"
            :disabled="loading"
          />
          <p class="form-hint">Enter the HTTPS URL provided by ngrok (without trailing slash)</p>
        </div>

        <div class="current-config" v-if="currentNgrokUrl">
          <span class="config-label">Current Configuration:</span>
          <code class="config-value">{{ currentNgrokUrl }}</code>
        </div>

        <div class="form-actions">
          <button
            class="secondary-button"
            @click="testNgrokUrl"
            :disabled="loading || !ngrokUrl"
          >
            <span v-if="testing">Testing...</span>
            <span v-else>🔍 Test Connection</span>
          </button>
          <button
            class="primary-button"
            @click="saveNgrokUrl"
            :disabled="loading || !ngrokUrl"
          >
            <span v-if="loading">Saving...</span>
            <span v-else>💾 Save Configuration</span>
          </button>
        </div>
      </div>
    </div>

    <!-- Webhook URLs Reference -->
    <div class="section">
      <div class="section-header">
        <h2 class="section-title">Webhook Endpoints Reference</h2>
        <p class="section-description">
          Once ngrok is configured, these are the webhook URLs that will be used:
        </p>
      </div>

      <div class="webhooks-grid">
        <div class="webhook-card">
          <div class="webhook-icon">☁️</div>
          <div class="webhook-info">
            <h3>OneDrive</h3>
            <code>{{ webhookBaseUrl }}/microsoft/onedrive/webhook</code>
          </div>
        </div>

        <div class="webhook-card">
          <div class="webhook-icon">📧</div>
          <div class="webhook-info">
            <h3>Outlook</h3>
            <code>{{ webhookBaseUrl }}/microsoft/outlook/webhook</code>
          </div>
        </div>

        <div class="webhook-card">
          <div class="webhook-icon">🐱</div>
          <div class="webhook-info">
            <h3>GitHub</h3>
            <code>{{ webhookBaseUrl }}/hooks/github</code>
          </div>
        </div>
      </div>
    </div>

    <!-- System Information -->
    <div class="section">
      <div class="section-header">
        <h2 class="section-title">System Information</h2>
      </div>

      <div class="info-card">
        <div class="info-row">
          <span class="info-label">API Base URL:</span>
          <code class="info-value">{{ apiBaseUrl }}</code>
        </div>
        <div class="info-row">
          <span class="info-label">Frontend URL:</span>
          <code class="info-value">{{ frontendUrl }}</code>
        </div>
        <div class="info-row">
          <span class="info-label">Ngrok Status:</span>
          <span class="info-value" :class="currentNgrokUrl ? 'status-active' : 'status-inactive'">
            {{ currentNgrokUrl ? 'Configured' : 'Not Configured' }}
          </span>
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
import { ref, computed, onMounted } from 'vue'

function getApiBase(): string {
  if (import.meta.env.VITE_API_BASE) {
    return import.meta.env.VITE_API_BASE
  }
  
  const hostname = location.hostname
  const apiPort = location.port === '8081' ? '8080' : '8080'
  
  return `${location.protocol}//${hostname}:${apiPort}`
}

const API_BASE = getApiBase()

const ngrokUrl = ref('')
const currentNgrokUrl = ref('')
const loading = ref(false)
const testing = ref(false)
const successMessage = ref<string | null>(null)
const errorMessage = ref<string | null>(null)

const webhookBaseUrl = computed(() => {
  return ngrokUrl.value || currentNgrokUrl.value || 'https://your-ngrok-url.ngrok-free.app'
})

const apiBaseUrl = computed(() => API_BASE)
const frontendUrl = computed(() => window.location.origin)

const loadNgrokConfig = async () => {
  try {
    const saved = localStorage.getItem('ngrok_url')
    if (saved) {
      currentNgrokUrl.value = saved
      ngrokUrl.value = saved
    }
  } catch (err: any) {
    console.error('Failed to load ngrok config:', err)
  }
}

const testNgrokUrl = async () => {
  if (!ngrokUrl.value) return

  try {
    testing.value = true

    const url = new URL(ngrokUrl.value)
    if (url.protocol !== 'https:') {
      throw new Error('Ngrok URL must use HTTPS protocol')
    }

    const response = await fetch(`${ngrokUrl.value}/`, {
      method: 'GET',
      mode: 'no-cors',
    })

    showSuccess('Ngrok URL appears to be valid! You can save it now.')
  } catch (err: any) {
    console.error('Ngrok test failed:', err)
    showError(err.message || 'Failed to validate ngrok URL. Make sure ngrok is running and the URL is correct.')
  } finally {
    testing.value = false
  }
}

const saveNgrokUrl = async () => {
  if (!ngrokUrl.value) return

  try {
    loading.value = true

    const url = new URL(ngrokUrl.value)
    if (url.protocol !== 'https:') {
      throw new Error('Ngrok URL must use HTTPS protocol')
    }

    const cleanUrl = ngrokUrl.value.replace(/\/$/, '')

    localStorage.setItem('ngrok_url', cleanUrl)
    currentNgrokUrl.value = cleanUrl

    showSuccess('Ngrok URL saved successfully! All webhook subscriptions will use this URL.')
  } catch (err: any) {
    console.error('Failed to save ngrok URL:', err)
    showError(err.message || 'Failed to save ngrok URL')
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
  await loadNgrokConfig()
})
</script>

<style scoped>
.admin-settings {
  max-width: 1000px;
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

/* Sections */
.section {
  margin-bottom: 3rem;
}

.section-header {
  margin-bottom: 1.5rem;
}

.section-title {
  font-size: 1.5rem;
  font-weight: 600;
  color: var(--color-heading);
  margin: 0 0 0.5rem 0;
}

.section-description {
  font-size: 0.875rem;
  color: var(--color-text-muted);
  margin: 0;
  line-height: 1.5;
}

/* Form Card */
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

.help-box ol {
  margin: 0.5rem 0;
  padding-left: 1.5rem;
}

.help-box li {
  font-size: 0.875rem;
  color: var(--color-text-muted);
  margin: 0.25rem 0;
}

.help-box p {
  font-size: 0.875rem;
  color: var(--color-text-muted);
  margin: 0.5rem 0 0 0;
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

.form-input {
  width: 100%;
  padding: 0.75rem;
  background: var(--color-background);
  border: 1px solid var(--color-border);
  border-radius: 6px;
  font-size: 0.875rem;
  color: var(--color-text);
  font-family: 'Courier New', monospace;
  transition: all 0.2s ease;
}

.form-input:focus {
  outline: none;
  border-color: var(--color-brand);
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}

.form-hint {
  font-size: 0.8125rem;
  color: var(--color-text-muted);
  margin: 0.5rem 0 0 0;
}

.current-config {
  background: rgba(34, 197, 94, 0.1);
  border: 1px solid rgba(34, 197, 94, 0.2);
  border-radius: 6px;
  padding: 1rem;
  margin-bottom: 1.5rem;
  display: flex;
  align-items: center;
  gap: 1rem;
}

.config-label {
  font-size: 0.875rem;
  font-weight: 600;
  color: #22c55e;
}

.config-value {
  background: rgba(0, 0, 0, 0.2);
  padding: 0.25rem 0.75rem;
  border-radius: 4px;
  font-size: 0.875rem;
  font-family: 'Courier New', monospace;
  color: var(--color-text);
}

.form-actions {
  display: flex;
  gap: 0.75rem;
  justify-content: flex-end;
}

/* Webhooks Grid */
.webhooks-grid {
  display: grid;
  gap: 1rem;
}

.webhook-card {
  background: var(--color-background-soft);
  border: 1px solid var(--color-border);
  border-radius: 8px;
  padding: 1.5rem;
  display: flex;
  align-items: flex-start;
  gap: 1rem;
}

.webhook-icon {
  font-size: 2rem;
  flex-shrink: 0;
}

.webhook-info {
  flex: 1;
  min-width: 0;
}

.webhook-info h3 {
  font-size: 1rem;
  font-weight: 600;
  color: var(--color-heading);
  margin: 0 0 0.5rem 0;
}

.webhook-info code {
  display: block;
  background: rgba(0, 0, 0, 0.2);
  padding: 0.5rem 0.75rem;
  border-radius: 4px;
  font-size: 0.8125rem;
  font-family: 'Courier New', monospace;
  color: var(--color-text);
  word-break: break-all;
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
  font-size: 0.875rem;
}

.info-value {
  color: var(--color-text);
  font-family: 'Courier New', monospace;
  font-size: 0.875rem;
}

.status-active {
  color: #22c55e;
  font-weight: 600;
}

.status-inactive {
  color: #ef4444;
  font-weight: 600;
}

/* Buttons */
.primary-button,
.secondary-button {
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

.primary-button:disabled,
.secondary-button:disabled {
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
  .admin-settings {
    padding: 1rem;
  }

  .page-title {
    font-size: 1.5rem;
  }

  .form-actions {
    flex-direction: column;
  }

  .primary-button,
  .secondary-button {
    width: 100%;
  }

  .notification {
    right: 1rem;
    left: 1rem;
    max-width: none;
  }
}
</style>
