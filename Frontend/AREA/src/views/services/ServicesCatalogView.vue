<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useServicesStore } from '@/stores/services'
import { useRoute, useRouter } from 'vue-router'
import { useDialog } from '@/composables/useDialog'

const servicesStore = useServicesStore()
const route = useRoute()
const router = useRouter()
const { confirm, alert, success, error } = useDialog()

const searchQuery = ref('')
const selectedCategory = ref('all')
const selectedStatus = ref('all')

const authNotification = ref<{ type: 'success' | 'error' | 'info', message: string } | null>(null)

const showGitHubWebhookModal = ref(false)
const webhookLoading = ref(false)
const webhookRepoOwner = ref('')
const webhookRepoName = ref('')

onMounted(async () => {
  const githubAuth = route.query.github_auth
  const microsoftAuth = route.query.microsoft_auth
  const steamAuth = route.query.steam_auth
  
  if (githubAuth === 'success') {
    authNotification.value = { type: 'success', message: '🎉 GitHub connected successfully!' }
    window.history.replaceState({}, '', window.location.pathname)
  } else if (githubAuth === 'error') {
    authNotification.value = { type: 'error', message: '❌ GitHub authentication failed. Please try again.' }
    window.history.replaceState({}, '', window.location.pathname)
  }
  
  if (microsoftAuth === 'success') {
    authNotification.value = { type: 'success', message: '🎉 Microsoft services connected successfully!' }
    window.history.replaceState({}, '', window.location.pathname)
  } else if (microsoftAuth === 'error') {
    authNotification.value = { type: 'error', message: '❌ Microsoft authentication failed. Please try again.' }
    window.history.replaceState({}, '', window.location.pathname)
  }

  if (steamAuth === 'success') {
    authNotification.value = { type: 'success', message: '✅ Steam connected successfully! You can now use Steam actions in your automations.' }
    window.history.replaceState({}, '', window.location.pathname)
    setTimeout(() => {
      router.push('/dashboard/settings/steam')
    }, 2000)
  } else if (steamAuth === 'error') {
    authNotification.value = { type: 'error', message: '❌ Steam authentication failed. Please try again.' }
    window.history.replaceState({}, '', window.location.pathname)
  }
  
  await servicesStore.initializeAuthStatus()

  if (githubAuth === 'success' || microsoftAuth === 'success' || steamAuth === 'success') {
    setTimeout(async () => {
      await servicesStore.initializeAuthStatus()
    }, 1000)
  }

  if (authNotification.value) {
    setTimeout(() => {
      authNotification.value = null
    }, 5000)
  }
})

const services = computed(() => [
  {
    id: 'github',
    name: 'GitHub',
    type: 'Development',
    category: 'development',
    description: 'Track repository events and trigger workflows when code changes.',
    status: servicesStore.isGitHubAuthenticated ? 'connected' : 'requires-auth',
    icon: '🐱',
    actions: 1,
    reactions: 4,
    popularity: 92,
    authInfo: servicesStore.githubAuth
  },
  {
    id: 'microsoft-teams',
    name: 'Microsoft Teams',
    type: 'Communication',
    category: 'communication',
    description: 'Send messages to channels and automate team communications.',
    status: servicesStore.isTeamsAuthenticated ? 'connected' : 'requires-auth',
    icon: '💬',
    actions: 0,
    reactions: 1,
    popularity: 85,
    authInfo: servicesStore.teamsAuth
  },
  {
    id: 'onedrive',
    name: 'OneDrive',
    type: 'Productivity',
    category: 'productivity',
    description: 'Automate file management and sync files across your workflows.',
    status: servicesStore.isOneDriveAuthenticated ? 'connected' : 'requires-auth',
    icon: '☁️',
    actions: 1,
    reactions: 2,
    popularity: 78,
    authInfo: servicesStore.onedriveAuth
  },
  {
    id: 'outlook',
    name: 'Outlook',
    type: 'Productivity',
    category: 'productivity',
    description: 'Automate email workflows and manage your inbox efficiently.',
    status: servicesStore.isOutlookAuthenticated ? 'connected' : 'requires-auth',
    icon: '📧',
    actions: 2,
    reactions: 1,
    popularity: 82,
    authInfo: servicesStore.outlookAuth
  },
  {
    id: 'steam',
    name: 'Steam',
    type: 'Entertainment',
    category: 'entertainment',
    description: 'Track gaming achievements and automate Steam notifications.',
    status: servicesStore.isSteamAuthenticated ? 'connected' : 'requires-auth',
    icon: '🎮',
    actions: 3,
    reactions: 0,
    popularity: 75,
    authInfo: servicesStore.steamAuth
  },
  {
    id: 'tomorrowio',
    name: 'Tomorrow.io',
    type: 'Weather',
    category: 'weather',
    description: 'Real-time weather alerts and precipitation monitoring for any city.',
    status: 'active',
    icon: '🌤️',
    actions: 1,
    reactions: 0,
    popularity: 70,
    authInfo: null
  }
])

const stats = computed(() => [
  { label: 'Total Services', value: services.value.length.toString(), icon: '🔗' },
  { label: 'Connected', value: services.value.filter(s => s.status === 'connected').length.toString(), icon: '✅' },
  { label: 'Available Actions', value: services.value.reduce((sum, s) => sum + s.actions, 0).toString(), icon: '⚡' },
  { label: 'Available Reactions', value: services.value.reduce((sum, s) => sum + s.reactions, 0).toString(), icon: '🎯' }
])

const filteredServices = computed(() => {
  return services.value.filter((service: any) => {
    const matchesSearch = service.name.toLowerCase().includes(searchQuery.value.toLowerCase()) ||
                         service.description.toLowerCase().includes(searchQuery.value.toLowerCase())
    const matchesCategory = selectedCategory.value === 'all' || service.category === selectedCategory.value
    const matchesStatus = selectedStatus.value === 'all' || service.status === selectedStatus.value
    return matchesSearch && matchesCategory && matchesStatus
  })
})

function statusLabel(status: string) {
  switch (status) {
    case 'connected':
      return 'Connected'
    case 'active':
      return 'Active'
    case 'requires-auth':
      return 'Needs Authorization'
    case 'coming-soon':
      return 'Coming Soon'
    default:
      return 'Unknown'
  }
}

function connectService(serviceId: string) {
  console.log('Connecting service:', serviceId)
  
  try {
    if (serviceId === 'github') {
      servicesStore.authenticateGitHub()
    } else if (serviceId === 'microsoft-teams') {
      servicesStore.authenticateTeams()
    } else if (serviceId === 'onedrive') {
      servicesStore.authenticateOneDrive()
    } else if (serviceId === 'outlook') {
      servicesStore.authenticateOutlook()
    } else if (serviceId === 'steam') {
      servicesStore.authenticateSteam()
    } else if (serviceId === 'tomorrowio') {
      router.push('/dashboard/settings/tomorrowio')
    }
  } catch (error) {
    console.error('Error connecting service:', error)
    authNotification.value = { type: 'error', message: '❌ Failed to connect: ' + error }
  }
}

async function testGitHubWebhook() {
  showGitHubWebhookModal.value = true
}

async function createGitHubWebhook() {
  if (!webhookRepoOwner.value.trim() || !webhookRepoName.value.trim()) {
    authNotification.value = { type: 'error', message: '❌ Please enter both repository owner and name' }
    return
  }

  webhookLoading.value = true
  try {
    const result = await servicesStore.createGitHubWebhook(webhookRepoOwner.value.trim(), webhookRepoName.value.trim())

    if (result && result.error) {
      authNotification.value = { type: 'error', message: '❌ ' + result.error }
    } else if (result && result.status === 'success') {
      authNotification.value = { type: 'success', message: '✅ GitHub webhook created successfully for ' + webhookRepoOwner.value + '/' + webhookRepoName.value }
      showGitHubWebhookModal.value = false
      webhookRepoOwner.value = ''
      webhookRepoName.value = ''
    } else if (result && result.message) {
      authNotification.value = { type: 'info', message: result.message }
    } else {
      authNotification.value = { type: 'success', message: '✅ GitHub webhook created successfully!' }
      showGitHubWebhookModal.value = false
      webhookRepoOwner.value = ''
      webhookRepoName.value = ''
    }
  } catch (error: any) {
    console.error('Webhook creation error:', error)
    let errorMessage = 'Failed to create webhook'
    
    if (error.message) {
      if (error.message.includes('NetworkError') || error.message.includes('fetch')) {
        errorMessage = 'Cannot connect to backend server. Please check if the backend is running.'
      } else {
        errorMessage = error.message
      }
    }
    
    authNotification.value = { type: 'error', message: '❌ ' + errorMessage }
  } finally {
    webhookLoading.value = false
  }
}

async function testTeamsMessage() {
  try {
    await servicesStore.sendTeamsMessage({
      message: '🤖 Test message from AREA automation platform!',
      reaction_type: 'info'
    })
    await success('Teams message sent successfully!')
  } catch (err) {
    await error('Failed to send Teams message: ' + err)
  }
}

function addCustomService() {
  console.log('Adding custom service')
}

async function disconnectService(serviceId: string) {
  const confirmed = await confirm('Are you sure you want to disconnect this service?', 'Disconnect Service')
  if (!confirmed) {
    return
  }

  try {
    if (serviceId === 'github') {
      await servicesStore.disconnectGitHub()
      await success('GitHub disconnected successfully!')
    } else if (serviceId === 'microsoft-teams') {
      await servicesStore.disconnectTeams()
      await success('Teams disconnected successfully!')
    } else if (serviceId === 'onedrive') {
      await servicesStore.disconnectOneDrive()
      await success('OneDrive disconnected successfully!')
    } else if (serviceId === 'outlook') {
      await servicesStore.disconnectOutlook()
      await success('Outlook disconnected successfully!')
    } else if (serviceId === 'steam') {
      await servicesStore.disconnectSteam()
      await success('Steam disconnected successfully!')
    }

    await servicesStore.initializeAuthStatus()
  } catch (err: any) {
    console.error('Disconnect error:', err)
    await error('An unexpected error occurred while disconnecting')
  }
}
</script>

<template>
  <div class="services-catalog">
    <!-- Auth Notification Banner -->
    <transition name="slide-down">
      <div v-if="authNotification" class="auth-notification" :class="`notification-${authNotification.type}`">
        <div class="notification-content">
          <span class="notification-message">{{ authNotification.message }}</span>
          <button class="notification-close" @click="authNotification = null">×</button>
        </div>
      </div>
    </transition>

    <header class="catalog-header">
      <div class="header-content">
        <div class="header-text">
          <h1 class="page-title">Services Catalog</h1>
          <p class="page-subtitle">
            Connect and integrate with your favorite platforms. Each service provides powerful actions and reactions to build complete automation workflows.
          </p>
        </div>
        <div class="header-actions">
          <button type="button" class="primary-button" @click="addCustomService">
            <span class="button-icon">🔧</span>
            Add Custom Service
          </button>
        </div>
      </div>
    </header>

    <section class="stats-grid">
      <div v-for="stat in stats" :key="stat.label" class="stat-card">
        <div class="stat-icon">{{ stat.icon }}</div>
        <div class="stat-content">
          <h3 class="stat-value">{{ stat.value }}</h3>
          <p class="stat-label">{{ stat.label }}</p>
        </div>
      </div>
    </section>

    <section class="filters-section">
      <div class="filters-header">
        <h2 class="section-title">Browse Services</h2>
        <div class="filters">
          <div class="search-box">
            <input 
              v-model="searchQuery"
              type="search" 
              placeholder="Search services..."
              class="search-input"
            />
          </div>
          <select v-model="selectedCategory" class="filter-select">
            <option value="all">All Categories</option>
            <option value="productivity">Productivity</option>
            <option value="communication">Communication</option>
            <option value="development">Development</option>
            <option value="entertainment">Entertainment</option>
            <option value="weather">Weather</option>
          </select>
          <select v-model="selectedStatus" class="filter-select">
            <option value="all">All Status</option>
            <option value="connected">Connected</option>
            <option value="active">Active</option>
            <option value="requires-auth">Needs Auth</option>
            <option value="coming-soon">Coming Soon</option>
          </select>
        </div>
      </div>
    </section>

    <section class="services-grid">
      <div v-for="service in filteredServices" :key="service.id" class="service-card">
        <div class="service-header">
          <div class="service-icon">{{ service.icon }}</div>
          <div class="service-info">
            <h3 class="service-name">{{ service.name }}</h3>
            <span class="service-type">{{ service.type }}</span>
          </div>
          <span class="service-status" :class="service.status">
            <span class="status-dot"></span>
            {{ statusLabel(service.status) }}
          </span>
        </div>

        <p class="service-description">{{ service.description }}</p>

        <div class="service-stats">
          <div class="stat-item">
            <span class="stat-number">{{ service.actions }}</span>
            <span class="stat-text">Actions</span>
          </div>
          <div class="stat-item">
            <span class="stat-number">{{ service.reactions }}</span>
            <span class="stat-text">Reactions</span>
          </div>
          <div class="stat-item" v-if="service.popularity > 0">
            <span class="stat-number">{{ service.popularity }}%</span>
            <span class="stat-text">Popular</span>
          </div>
        </div>

        <div class="service-actions">
          <router-link 
            v-if="service.status !== 'coming-soon'"
            :to="{ name: 'service-detail', params: { id: service.id } }" 
            class="action-btn primary"
          >
            Explore Service
          </router-link>
          <button 
            v-if="service.status === 'requires-auth'"
            @click="connectService(service.id)"
            class="action-btn secondary"
          >
            Connect Now
          </button>
          
          <!-- Active services (no auth needed) -->
          <div v-if="service.status === 'active'" class="connected-actions">
            <span class="connected-label">✅ Ready to Use</span>
            <div class="button-group">
              <router-link 
                v-if="service.id === 'tomorrowio'"
                :to="{ name: 'tomorrowio-settings' }"
                class="action-btn settings"
              >
                ⚙️ Settings
              </router-link>
            </div>
          </div>
          
          <!-- Test buttons for connected services -->
          <div v-if="service.status === 'connected'" class="connected-actions">
            <span class="connected-label">✅ Connected</span>
            <div class="button-group">
              <button 
                v-if="service.id === 'github'"
                @click="testGitHubWebhook"
                class="action-btn test"
                :disabled="servicesStore.loading"
              >
                {{ servicesStore.loading ? 'Setting up...' : 'Setup Webhook' }}
              </button>
              <button 
                v-if="service.id === 'microsoft-teams'"
                @click="testTeamsMessage"
                class="action-btn test"
                :disabled="servicesStore.loading"
              >
                {{ servicesStore.loading ? 'Sending...' : 'Test Message' }}
              </button>
              <router-link 
                v-if="service.id === 'steam'"
                :to="{ name: 'steam-settings' }"
                class="action-btn settings"
              >
                ⚙️ Settings
              </router-link>
              <router-link 
                v-if="service.id === 'onedrive'"
                :to="{ name: 'onedrive-settings' }"
                class="action-btn settings"
              >
                ⚙️ Subscriptions
              </router-link>
              <router-link 
                v-if="service.id === 'outlook'"
                :to="{ name: 'outlook-settings' }"
                class="action-btn settings"
              >
                ⚙️ Subscriptions
              </router-link>
              <router-link 
                v-if="service.id === 'tomorrowio'"
                :to="{ name: 'tomorrowio-settings' }"
                class="action-btn settings"
              >
                ⚙️ Settings
              </router-link>
              <button 
                @click="disconnectService(service.id)"
                class="action-btn disconnect"
                :disabled="servicesStore.loading"
              >
                Disconnect
              </button>
            </div>
            <div v-if="service.authInfo?.authenticated" class="auth-info">
              <small v-if="service.id === 'github' && (service.authInfo as any).username">
                Connected as: {{ (service.authInfo as any).username }}
              </small>
              <small v-else-if="service.id === 'microsoft-teams' && (service.authInfo as any).user">
                Connected as: {{ (service.authInfo as any).user }}
              </small>
            </div>
          </div>
          
          <button 
            v-if="service.status === 'coming-soon'"
            disabled
            class="action-btn disabled"
          >
            Coming Soon
          </button>
        </div>
      </div>
    </section>

    <div v-if="filteredServices.length === 0" class="empty-state">
      <div class="empty-icon">🔍</div>
      <h3>No services found</h3>
      <p>Try adjusting your search or filter criteria</p>
    </div>

    <!-- GitHub Webhook Setup Modal -->
    <div v-if="showGitHubWebhookModal" class="modal-overlay" @click="showGitHubWebhookModal = false">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h2>🔗 Setup GitHub Webhook</h2>
          <button class="modal-close" @click="showGitHubWebhookModal = false">×</button>
        </div>
        
        <div class="modal-body">
          <div class="webhook-info">
            <h3>📋 Repository Information:</h3>
            <div class="form-group">
              <label for="repo-owner" class="form-label">Repository Owner *</label>
              <input
                id="repo-owner"
                v-model="webhookRepoOwner"
                type="text"
                class="form-input"
                placeholder="e.g., octocat or your-username"
                required
              />
              <p class="form-hint">Your GitHub username or organization name</p>
            </div>
            
            <div class="form-group">
              <label for="repo-name" class="form-label">Repository Name *</label>
              <input
                id="repo-name"
                v-model="webhookRepoName"
                type="text"
                class="form-input"
                placeholder="e.g., my-awesome-repo"
                required
              />
              <p class="form-hint">The name of the repository (e.g., "Hello-World")</p>
            </div>
            
            <h3>📋 What this does:</h3>
            <p>Creates a webhook in your GitHub repository that will trigger AREA automations when events occur (like pushes, pull requests, etc.).</p>
            
            <h3>⚠️ Requirements:</h3>
            <ul>
              <li>You must have <strong>admin access</strong> to the repository: <code>{{ webhookRepoOwner || 'owner' }}/{{ webhookRepoName || 'repo' }}</code></li>
              <li>Your GitHub account must be connected (already done ✅)</li>
              <li>The webhook URL will be automatically configured with your ngrok endpoint</li>
            </ul>
            
            <h3>🚀 What happens next:</h3>
            <ol>
              <li>AREA will create a webhook in <code>{{ webhookRepoOwner || 'owner' }}/{{ webhookRepoName || 'repo' }}</code></li>
              <li>The webhook will listen for push events</li>
              <li>When triggered, your AREA automations will execute</li>
            </ol>
            
            <div class="warning-box">
              <span class="warning-icon">💡</span>
              <p><strong>Note:</strong> Make sure your backend has ngrok configured. The webhook needs a public URL to receive GitHub events.</p>
            </div>
          </div>
        </div>
        
        <div class="modal-footer">
          <button class="modal-btn secondary" @click="showGitHubWebhookModal = false" :disabled="webhookLoading">
            Cancel
          </button>
          <button class="modal-btn primary" @click="createGitHubWebhook" :disabled="webhookLoading">
            {{ webhookLoading ? 'Creating...' : 'Create Webhook' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.services-catalog {
  display: flex;
  flex-direction: column;
  gap: 2rem;
  color: #f8fafc;
}

/* Auth Notification */
.auth-notification {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(20px);
  border-radius: 1rem;
  padding: 1rem 1.5rem;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
}

.notification-success {
  border: 2px solid rgba(34, 197, 94, 0.5);
  background: linear-gradient(135deg, rgba(34, 197, 94, 0.2) 0%, rgba(34, 197, 94, 0.1) 100%);
}

.notification-error {
  border: 2px solid rgba(239, 68, 68, 0.5);
  background: linear-gradient(135deg, rgba(239, 68, 68, 0.2) 0%, rgba(239, 68, 68, 0.1) 100%);
}

.notification-info {
  border: 2px solid rgba(59, 130, 246, 0.5);
  background: linear-gradient(135deg, rgba(59, 130, 246, 0.2) 0%, rgba(59, 130, 246, 0.1) 100%);
}

.notification-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.notification-message {
  color: #f8fafc;
  font-weight: 500;
  font-size: 1rem;
}

.notification-close {
  background: none;
  border: none;
  color: #f8fafc;
  font-size: 1.5rem;
  cursor: pointer;
  padding: 0 0.5rem;
  opacity: 0.7;
  transition: opacity 0.2s;
}

.notification-close:hover {
  opacity: 1;
}

.slide-down-enter-active,
.slide-down-leave-active {
  transition: all 0.3s ease;
}

.slide-down-enter-from {
  transform: translateY(-20px);
  opacity: 0;
}

.slide-down-leave-to {
  transform: translateY(-20px);
  opacity: 0;
}

.catalog-header {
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
  line-height: 1.6;
}

.header-actions {
  display: flex;
  gap: 1rem;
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
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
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
  font-size: 2rem;
  width: 3rem;
  height: 3rem;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 215, 0, 0.1);
  border-radius: 0.75rem;
}

.stat-content {
  flex: 1;
}

.stat-value {
  font-size: 1.5rem;
  font-weight: 700;
  color: #f8fafc;
  margin: 0 0 0.25rem 0;
}

.stat-label {
  font-size: 0.9rem;
  font-weight: 500;
  color: #cbd5e1;
  margin: 0;
}

.filters-section {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 1.25rem;
  padding: 1.5rem;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
}

.filters-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1.5rem;
  flex-wrap: wrap;
}

.section-title {
  font-size: 1.25rem;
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

.filter-select {
  padding: 0.75rem 1rem;
  border-radius: 0.75rem;
  border: 1px solid rgba(255, 255, 255, 0.2);
  background: rgba(255, 255, 255, 0.1);
  color: #f8fafc;
  backdrop-filter: blur(10px);
  font-size: 1rem;
  cursor: pointer;
}

.filter-select:focus {
  outline: none;
  border-color: rgba(255, 215, 0, 0.5);
  background: rgba(255, 255, 255, 0.15);
}

.services-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(380px, 1fr));
  gap: 1.5rem;
}

.service-card {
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

.service-card:hover {
  transform: translateY(-6px);
  background: rgba(255, 255, 255, 0.12);
  border-color: rgba(255, 215, 0, 0.25);
  box-shadow: 0 20px 50px rgba(255, 215, 0, 0.1);
}

.service-header {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.service-icon {
  font-size: 2.5rem;
  width: 3.5rem;
  height: 3.5rem;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 215, 0, 0.1);
  border-radius: 1rem;
}

.service-info {
  flex: 1;
}

.service-name {
  font-size: 1.25rem;
  font-weight: 600;
  color: #f8fafc;
  margin: 0 0 0.25rem 0;
}

.service-type {
  font-size: 0.875rem;
  color: #94a3b8;
  font-weight: 500;
}

.service-status {
  display: flex;
  align-items: center;
  gap: 0.4rem;
  padding: 0.3rem 0.75rem;
  border-radius: 999px;
  font-size: 0.8rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.service-status.connected {
  background: rgba(34, 197, 94, 0.2);
  color: #22c55e;
}

.service-status.active {
  background: rgba(59, 130, 246, 0.2);
  color: #3b82f6;
}

.service-status.requires-auth {
  background: rgba(251, 191, 36, 0.2);
  color: #fbbf24;
}

.service-status.coming-soon {
  background: rgba(148, 163, 184, 0.2);
  color: #94a3b8;
}

.status-dot {
  width: 0.5rem;
  height: 0.5rem;
  border-radius: 50%;
  background: currentColor;
}

.service-description {
  color: #cbd5e1;
  line-height: 1.6;
  margin: 0;
  flex: 1;
}

.service-stats {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 0.75rem;
  margin: 0.5rem 0;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.25rem;
  padding: 0.5rem;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 0.5rem;
}

.stat-number {
  font-size: 1.1rem;
  font-weight: 700;
  color: #f8fafc;
}

.stat-text {
  font-size: 0.75rem;
  color: #94a3b8;
  font-weight: 500;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.service-actions {
  display: flex;
  gap: 0.75rem;
  margin-top: 0.5rem;
}

.action-btn {
  padding: 0.75rem 1rem;
  border-radius: 0.75rem;
  font-size: 0.875rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  flex: 1;
  text-align: center;
  text-decoration: none;
  display: flex;
  align-items: center;
  justify-content: center;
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

.action-btn.disabled {
  background: rgba(148, 163, 184, 0.1);
  border: 1px solid rgba(148, 163, 184, 0.2);
  color: #64748b;
  cursor: not-allowed;
}

.action-btn.test {
  background: rgba(34, 197, 94, 0.1);
  border: 1px solid rgba(34, 197, 94, 0.3);
  color: #22c55e;
  font-size: 0.85rem;
  padding: 0.5rem 1rem;
}

.action-btn.test:hover {
  background: rgba(34, 197, 94, 0.2);
  border-color: rgba(34, 197, 94, 0.5);
}

.connected-actions {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  margin-top: 0.5rem;
}

.button-group {
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
}

.connected-label {
  font-size: 0.9rem;
  color: #22c55e;
  font-weight: 600;
}

.action-btn.disconnect {
  background: rgba(239, 68, 68, 0.1);
  border: 1px solid rgba(239, 68, 68, 0.3);
  color: #ef4444;
  font-size: 0.85rem;
  padding: 0.5rem 1rem;
}

.action-btn.disconnect:hover {
  background: rgba(239, 68, 68, 0.2);
  border-color: rgba(239, 68, 68, 0.5);
}

.action-btn.settings {
  background: rgba(59, 130, 246, 0.1);
  border: 1px solid rgba(59, 130, 246, 0.3);
  color: #3b82f6;
  font-size: 0.85rem;
  padding: 0.5rem 1rem;
  text-decoration: none;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.action-btn.settings:hover {
  background: rgba(59, 130, 246, 0.2);
  border-color: rgba(59, 130, 246, 0.5);
}

.auth-info {
  margin-top: 0.25rem;
}

.auth-info small {
  color: #94a3b8;
  font-size: 0.8rem;
}

.empty-state {
  text-align: center;
  padding: 3rem;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 1rem;
  border: 1px dashed rgba(255, 255, 255, 0.2);
}

.empty-icon {
  font-size: 3rem;
  margin-bottom: 1rem;
}

.empty-state h3 {
  color: #f8fafc;
  margin-bottom: 0.5rem;
}

.empty-state p {
  color: #94a3b8;
  margin: 0;
}

/* Responsive */
@media (max-width: 1024px) {
  .services-grid {
    grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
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

  .filters-header {
    flex-direction: column;
    align-items: stretch;
  }

  .filters {
    justify-content: stretch;
  }

  .search-input {
    width: 100%;
  }

  .services-grid {
    grid-template-columns: 1fr;
  }

  .service-stats {
    grid-template-columns: repeat(2, 1fr);
  }

  .service-actions {
    flex-direction: column;
  }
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
  animation: fadeIn 0.2s ease;
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

.modal-content {
  background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
  border: 1px solid rgba(255, 215, 0, 0.3);
  border-radius: 1.5rem;
  width: 90%;
  max-width: 600px;
  max-height: 90vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  animation: slideUp 0.3s ease;
}

@keyframes slideUp {
  from { 
    transform: translateY(50px);
    opacity: 0;
  }
  to { 
    transform: translateY(0);
    opacity: 1;
  }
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

.webhook-info h3 {
  color: #ffd700;
  margin: 1.5rem 0 0.75rem 0;
  font-size: 1.1rem;
}

.webhook-info h3:first-child {
  margin-top: 0;
}

.webhook-info p {
  color: #cbd5e1;
  line-height: 1.6;
  margin: 0 0 1rem 0;
}

.webhook-info ul,
.webhook-info ol {
  color: #cbd5e1;
  line-height: 1.8;
  margin: 0.5rem 0 1rem 1.5rem;
}

.webhook-info li {
  margin-bottom: 0.5rem;
}

.webhook-info strong {
  color: #f8fafc;
}

.webhook-info code {
  background: rgba(255, 215, 0, 0.1);
  color: #ffd700;
  padding: 0.2rem 0.4rem;
  border-radius: 0.25rem;
  font-family: 'Courier New', monospace;
  font-size: 0.9em;
}

.form-group {
  margin-bottom: 1.5rem;
}

.form-label {
  display: block;
  font-size: 0.9rem;
  font-weight: 600;
  color: #f8fafc;
  margin-bottom: 0.5rem;
}

.form-input {
  width: 100%;
  padding: 0.75rem 1rem;
  border-radius: 0.75rem;
  border: 1px solid rgba(255, 255, 255, 0.2);
  background: rgba(255, 255, 255, 0.05);
  color: #f8fafc;
  font-size: 1rem;
  transition: all 0.3s ease;
}

.form-input::placeholder {
  color: rgba(203, 213, 225, 0.5);
}

.form-input:focus {
  outline: none;
  border-color: rgba(255, 215, 0, 0.5);
  background: rgba(255, 255, 255, 0.08);
}

.form-hint {
  font-size: 0.85rem;
  color: #94a3b8;
  margin: 0.5rem 0 0 0;
  font-style: italic;
}

.warning-box {
  background: rgba(59, 130, 246, 0.1);
  border: 1px solid rgba(59, 130, 246, 0.3);
  border-radius: 0.75rem;
  padding: 1rem;
  display: flex;
  gap: 0.75rem;
  margin-top: 1.5rem;
}

.warning-icon {
  font-size: 1.5rem;
  flex-shrink: 0;
}

.warning-box p {
  margin: 0;
  color: #93c5fd;
}

.modal-footer {
  display: flex;
  gap: 1rem;
  padding: 1.5rem 2rem;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
  justify-content: flex-end;
}

.modal-btn {
  padding: 0.75rem 1.5rem;
  border-radius: 0.75rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  border: none;
}

.modal-btn.secondary {
  background: rgba(255, 255, 255, 0.1);
  color: #f8fafc;
}

.modal-btn.secondary:hover {
  background: rgba(255, 255, 255, 0.15);
}

.modal-btn.primary {
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  color: #1a202c;
}

.modal-btn.primary:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(255, 215, 0, 0.3);
}

.modal-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
</style>
