<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { api } from '@/services/api'
import { useDialog } from '@/composables/useDialog'

const { confirm, success: showSuccess, error: showDialogError } = useDialog()

const loading = ref(false)
const subscriptions = ref<any[]>([])
const folders = ref<any[]>([])
const showCreateForm = ref(false)
const showFolderBrowser = ref(false)

const newSubscription = ref({
  folder_path: 'root'
})

const error = ref('')
const success = ref('')

onMounted(async () => {
  await loadSubscriptions()
})

async function loadSubscriptions() {
  try {
    loading.value = true
    error.value = ''
    const result = await api.onedrive.getSubscriptions()
    subscriptions.value = result.subscriptions || []
  } catch (err: any) {
    error.value = 'Failed to load subscriptions: ' + (err.message || err)
  } finally {
    loading.value = false
  }
}

async function loadFolders(folderPath: string = 'root') {
  try {
    loading.value = true
    error.value = ''
    const result = await api.onedrive.listFiles(folderPath)
    folders.value = result.value || []
  } catch (err: any) {
    error.value = 'Failed to load folders: ' + (err.message || err)
  } finally {
    loading.value = false
  }
}

async function createSubscription() {
  try {
    loading.value = true
    error.value = ''
    success.value = ''
    
    await api.onedrive.subscribe(newSubscription.value.folder_path)
    
    success.value = '✅ Subscription created successfully!'
    showCreateForm.value = false
    newSubscription.value = { folder_path: 'root' }
    
    await loadSubscriptions()
  } catch (err: any) {
    error.value = 'Failed to create subscription: ' + (err.message || err)
  } finally {
    loading.value = false
  }
}

async function deleteSubscription(subscriptionId: string) {
  const confirmed = await confirm('Are you sure you want to delete this subscription?', 'Delete OneDrive Subscription')
  if (!confirmed) {
    return
  }

  try {
    loading.value = true
    error.value = ''
    success.value = ''
    
    await api.onedrive.deleteSubscription(subscriptionId)
    await showSuccess('✅ Subscription deleted successfully!')
    
    await loadSubscriptions()
  } catch (err: any) {
    error.value = 'Failed to delete subscription: ' + (err.message || err)
  } finally {
    loading.value = false
  }
}

function selectFolder(folderPath: string) {
  newSubscription.value.folder_path = folderPath
  showFolderBrowser.value = false
}

function formatDate(dateString: string) {
  if (!dateString) return 'N/A'
  return new Date(dateString).toLocaleString()
}
</script>

<template>
  <div class="onedrive-settings">
    <header class="settings-header">
      <div class="header-content">
        <div class="header-icon">☁️</div>
        <div class="header-text">
          <h1 class="page-title">OneDrive Subscriptions</h1>
          <p class="page-subtitle">Manage file change notifications and webhooks</p>
        </div>
        <button class="primary-button" @click="showCreateForm = !showCreateForm">
          {{ showCreateForm ? 'Cancel' : '+ New Subscription' }}
        </button>
      </div>
    </header>

    <!-- Notifications -->
    <div v-if="success" class="notification success">
      {{ success }}
    </div>
    <div v-if="error" class="notification error">
      {{ error }}
    </div>

    <!-- Create Subscription Form -->
    <section v-if="showCreateForm" class="settings-section">
      <h2 class="section-title">Create New Subscription</h2>
      <div class="form-card">
        <div class="help-box">
          <span class="help-icon">💡</span>
          <div>
            <h4>How OneDrive Subscriptions Work:</h4>
            <p>OneDrive will send webhook notifications when files change in the selected folder.</p>
            <p><strong>Note:</strong> The backend automatically configures the webhook URL using your ngrok endpoint.</p>
          </div>
        </div>

        <div class="form-group">
          <label class="form-label">Folder Path</label>
          <div class="input-with-button">
            <input
              v-model="newSubscription.folder_path"
              type="text"
              class="form-input"
              placeholder="root"
              :disabled="loading"
            />
            <button class="secondary-button" @click="showFolderBrowser = true; loadFolders()">
              Browse
            </button>
          </div>
          <p class="form-hint">Use "root" for all files, or specify a folder path</p>
        </div>

        <div class="form-actions">
          <button class="cancel-button" @click="showCreateForm = false" :disabled="loading">
            Cancel
          </button>
          <button class="primary-button" @click="createSubscription" :disabled="loading">
            {{ loading ? 'Creating...' : 'Create Subscription' }}
          </button>
        </div>
      </div>
    </section>

    <!-- Subscriptions List -->
    <section class="settings-section">
      <h2 class="section-title">Active Subscriptions ({{ subscriptions.length }})</h2>
      
      <div v-if="loading && subscriptions.length === 0" class="loading-state">
        <div class="spinner"></div>
        <p>Loading subscriptions...</p>
      </div>

      <div v-else-if="subscriptions.length === 0" class="empty-state">
        <div class="empty-icon">📭</div>
        <h3>No Subscriptions</h3>
        <p>Create a subscription to start receiving OneDrive file change notifications</p>
      </div>

      <div v-else class="subscriptions-grid">
        <div v-for="sub in subscriptions" :key="sub.id || sub.subscription_id" class="subscription-card">
          <div class="subscription-header">
            <span class="subscription-icon">🔔</span>
            <div class="subscription-info">
              <h3>{{ sub.folder_path || 'root' }}</h3>
              <p class="subscription-id">ID: {{ sub.id || sub.subscription_id }}</p>
            </div>
          </div>
          
          <div class="subscription-details">
            <div class="detail-item">
              <span class="detail-label">Expires:</span>
              <span class="detail-value">{{ formatDate(sub.expiration_date_time || sub.expiration) }}</span>
            </div>
            <div class="detail-item">
              <span class="detail-label">Status:</span>
              <span class="status-badge active">Active</span>
            </div>
          </div>

          <div class="subscription-actions">
            <button 
              class="delete-button"
              @click="deleteSubscription(sub.id || sub.subscription_id)"
              :disabled="loading"
            >
              🗑️ Delete
            </button>
          </div>
        </div>
      </div>
    </section>

    <!-- Folder Browser Modal -->
    <div v-if="showFolderBrowser" class="modal-overlay" @click="showFolderBrowser = false">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h2>📁 Browse OneDrive Folders</h2>
          <button class="modal-close" @click="showFolderBrowser = false">×</button>
        </div>
        
        <div class="modal-body">
          <div v-if="loading" class="loading-state">
            <div class="spinner"></div>
            <p>Loading folders...</p>
          </div>

          <div v-else class="folders-list">
            <div class="folder-item root" @click="selectFolder('root')">
              <span class="folder-icon">📂</span>
              <span class="folder-name">Root (All Files)</span>
            </div>
            <div 
              v-for="folder in folders.filter(f => f.folder)" 
              :key="folder.id"
              class="folder-item"
              @click="selectFolder(folder.name)"
            >
              <span class="folder-icon">📁</span>
              <span class="folder-name">{{ folder.name }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.onedrive-settings {
  min-height: 100vh;
  color: #f8fafc;
  display: flex;
  flex-direction: column;
  gap: 2rem;
}

.settings-header {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 1.5rem;
  padding: 2rem;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.1);
}

.header-content {
  display: flex;
  align-items: center;
  gap: 1.5rem;
}

.header-icon {
  font-size: 3rem;
  width: 4rem;
  height: 4rem;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 215, 0, 0.1);
  border-radius: 1rem;
  flex-shrink: 0;
}

.header-text {
  flex: 1;
}

.page-title {
  font-size: 2.5rem;
  font-weight: 700;
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin: 0 0 0.5rem 0;
}

.page-subtitle {
  color: #cbd5e1;
  font-size: 1.1rem;
  margin: 0;
}

.primary-button {
  padding: 0.75rem 1.5rem;
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  border: none;
  border-radius: 0.75rem;
  color: #1a202c;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  white-space: nowrap;
}

.primary-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(255, 215, 0, 0.3);
}

.notification {
  padding: 1rem 1.5rem;
  border-radius: 0.75rem;
  font-weight: 500;
}

.notification.success {
  background: rgba(34, 197, 94, 0.1);
  border: 1px solid rgba(34, 197, 94, 0.3);
  color: #22c55e;
}

.notification.error {
  background: rgba(239, 68, 68, 0.1);
  border: 1px solid rgba(239, 68, 68, 0.3);
  color: #ef4444;
}

.settings-section {
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(15px);
  border: 1px solid rgba(255, 255, 255, 0.15);
  border-radius: 1.25rem;
  padding: 2rem;
}

.section-title {
  font-size: 1.5rem;
  font-weight: 600;
  color: #f8fafc;
  margin: 0 0 1.5rem 0;
}

.form-card {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 1rem;
  padding: 1.5rem;
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.help-box {
  background: rgba(59, 130, 246, 0.1);
  border: 1px solid rgba(59, 130, 246, 0.3);
  border-radius: 0.75rem;
  padding: 1rem;
  display: flex;
  gap: 0.75rem;
}

.help-icon {
  font-size: 1.5rem;
  flex-shrink: 0;
}

.help-box h4 {
  color: #3b82f6;
  margin: 0 0 0.5rem 0;
}

.help-box p {
  color: #93c5fd;
  margin: 0.25rem 0;
  font-size: 0.9rem;
  line-height: 1.5;
}

.help-box code {
  background: rgba(0, 0, 0, 0.2);
  padding: 0.1rem 0.4rem;
  border-radius: 0.25rem;
  font-size: 0.85rem;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.form-label {
  color: #f8fafc;
  font-weight: 600;
  font-size: 0.95rem;
}

.form-input {
  padding: 0.75rem 1rem;
  background: rgba(255, 255, 255, 0.08);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 0.5rem;
  color: #f8fafc;
  font-size: 1rem;
  transition: all 0.3s ease;
}

.form-input:focus {
  outline: none;
  border-color: rgba(255, 215, 0, 0.5);
  background: rgba(255, 255, 255, 0.12);
}

.form-input:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.form-hint {
  color: #94a3b8;
  font-size: 0.85rem;
  margin: 0;
}

.input-with-button {
  display: flex;
  gap: 0.5rem;
}

.input-with-button .form-input {
  flex: 1;
}

.secondary-button {
  padding: 0.75rem 1.25rem;
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 0.5rem;
  color: #f8fafc;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  white-space: nowrap;
}

.secondary-button:hover {
  background: rgba(255, 255, 255, 0.15);
  border-color: rgba(255, 215, 0, 0.3);
}

.form-actions {
  display: flex;
  gap: 1rem;
  justify-content: flex-end;
  margin-top: 0.5rem;
}

.cancel-button {
  padding: 0.75rem 1.5rem;
  background: rgba(255, 255, 255, 0.1);
  border: none;
  border-radius: 0.75rem;
  color: #f8fafc;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.cancel-button:hover {
  background: rgba(255, 255, 255, 0.15);
}

.loading-state, .empty-state {
  text-align: center;
  padding: 3rem 2rem;
  color: #94a3b8;
}

.spinner {
  width: 50px;
  height: 50px;
  border: 4px solid rgba(255, 215, 0, 0.2);
  border-top-color: #ffd700;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 1rem;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.empty-icon {
  font-size: 3rem;
  margin-bottom: 1rem;
}

.empty-state h3 {
  color: #e2e8f0;
  margin-bottom: 0.5rem;
}

.subscriptions-grid {
  display: grid;
  gap: 1.5rem;
}

.subscription-card {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 1rem;
  padding: 1.5rem;
  transition: all 0.3s ease;
}

.subscription-card:hover {
  background: rgba(255, 255, 255, 0.08);
  border-color: rgba(255, 215, 0, 0.3);
  transform: translateY(-2px);
}

.subscription-header {
  display: flex;
  align-items: center;
  gap: 1rem;
  margin-bottom: 1rem;
}

.subscription-icon {
  font-size: 2rem;
  width: 3rem;
  height: 3rem;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 215, 0, 0.1);
  border-radius: 0.75rem;
}

.subscription-info h3 {
  margin: 0;
  color: #f8fafc;
  font-size: 1.2rem;
}

.subscription-id {
  color: #94a3b8;
  font-size: 0.85rem;
  margin: 0.25rem 0 0 0;
}

.subscription-details {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  margin-bottom: 1rem;
}

.detail-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.detail-label {
  color: #94a3b8;
  font-size: 0.9rem;
}

.detail-value {
  color: #f8fafc;
  font-weight: 500;
}

.status-badge {
  padding: 0.25rem 0.75rem;
  border-radius: 999px;
  font-size: 0.85rem;
  font-weight: 600;
}

.status-badge.active {
  background: rgba(34, 197, 94, 0.2);
  color: #22c55e;
}

.subscription-actions {
  display: flex;
  gap: 0.75rem;
  margin-top: 1rem;
  padding-top: 1rem;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.delete-button {
  padding: 0.5rem 1rem;
  background: rgba(239, 68, 68, 0.1);
  border: 1px solid rgba(239, 68, 68, 0.3);
  border-radius: 0.5rem;
  color: #ef4444;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.delete-button:hover:not(:disabled) {
  background: rgba(239, 68, 68, 0.2);
  border-color: rgba(239, 68, 68, 0.5);
}

.delete-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

/* Modal Styles */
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
}

.modal-content {
  background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
  border: 1px solid rgba(255, 215, 0, 0.3);
  border-radius: 1.5rem;
  width: 90%;
  max-width: 500px;
  max-height: 70vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1.5rem 2rem;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.modal-header h2 {
  margin: 0;
  color: #f8fafc;
  font-size: 1.5rem;
}

.modal-close {
  background: none;
  border: none;
  color: #94a3b8;
  font-size: 2rem;
  cursor: pointer;
  padding: 0;
  width: 2rem;
  height: 2rem;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 0.5rem;
  transition: all 0.2s;
}

.modal-close:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #f8fafc;
}

.modal-body {
  padding: 2rem;
  overflow-y: auto;
  flex: 1;
}

.folders-list {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.folder-item {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 1rem;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 0.75rem;
  cursor: pointer;
  transition: all 0.3s ease;
}

.folder-item:hover {
  background: rgba(255, 255, 255, 0.1);
  border-color: rgba(255, 215, 0, 0.3);
}

.folder-item.root {
  background: rgba(255, 215, 0, 0.1);
  border-color: rgba(255, 215, 0, 0.3);
}

.folder-icon {
  font-size: 1.5rem;
}

.folder-name {
  color: #f8fafc;
  font-weight: 500;
}
</style>
