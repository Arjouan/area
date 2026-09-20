<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '@/services/api'
import { useServicesStore } from '@/stores/services'
import { useDialog } from '@/composables/useDialog'

const router = useRouter()
const servicesStore = useServicesStore()
const { confirm } = useDialog()

const loading = ref(false)
const steamStatus = ref<any>(null)
const games = ref<any[]>([])
const showGames = ref(false)

const errorMessage = ref('')
const successMessage = ref('')

onMounted(async () => {
  await servicesStore.initializeAuthStatus()
  await loadSteamStatus()
})

async function loadSteamStatus() {
  try {
    loading.value = true
    errorMessage.value = ''
    steamStatus.value = await api.steam.getAuthStatus()
    console.log('Steam status loaded:', steamStatus.value)
  } catch (error: any) {
    console.error('Failed to load Steam status:', error)
    errorMessage.value = 'Failed to load Steam status: ' + (error.message || 'Unknown error')
  } finally {
    loading.value = false
  }
}

async function refreshProfile() {
  try {
    loading.value = true
    errorMessage.value = ''
    successMessage.value = ''
    
    const result = await api.steam.refreshApiKey()
    
    if (result.status === 'success') {
      successMessage.value = '✅ Profile refreshed successfully!'
      await loadSteamStatus()
    } else {
      errorMessage.value = result.message || 'Failed to refresh profile'
    }
  } catch (error: any) {
    errorMessage.value = error.message || 'Failed to refresh profile'
  } finally {
    loading.value = false
  }
}

async function loadGames() {
  try {
    loading.value = true
    errorMessage.value = ''
    
    const result = await api.steam.getGames()
    
    if (result.error) {
      errorMessage.value = result.error
    } else {
      games.value = result.games || []
      showGames.value = true
    }
  } catch (error: any) {
    errorMessage.value = error.message || 'Failed to load games'
  } finally {
    loading.value = false
  }
}

async function disconnectSteam() {
  const confirmed = await confirm('Are you sure you want to disconnect your Steam account? This will remove your API key and profile data.', 'Disconnect Steam')
  if (!confirmed) {
    return
  }

  try {
    loading.value = true
    errorMessage.value = ''
    
    const result: any = await api.steam.disconnect()
    
    if (result.status === 'success' || result.success) {
      successMessage.value = '✅ Steam disconnected successfully!'
      setTimeout(() => {
        router.push('/dashboard/services')
      }, 1500)
    } else {
      errorMessage.value = result.message || 'Failed to disconnect'
    }
  } catch (error: any) {
    errorMessage.value = error.message || 'Failed to disconnect'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="steam-settings">
    <header class="settings-header">
      <div class="header-content">
        <div class="header-icon">🎮</div>
        <div class="header-text">
          <h1 class="page-title">Steam Settings</h1>
          <p class="page-subtitle">Manage your Steam integration and API key</p>
        </div>
      </div>
    </header>

    <!-- Notifications -->
    <div v-if="successMessage" class="notification success">
      {{ successMessage }}
    </div>
    <div v-if="errorMessage" class="notification error">
      {{ errorMessage }}
    </div>

    <!-- Connection Status -->
    <section class="settings-section">
      <h2 class="section-title">Connection Status</h2>
      <div class="status-card">
        <div v-if="steamStatus?.authenticated" class="status-connected">
          <div class="status-icon">✅</div>
          <div class="status-info">
            <h3>Connected to Steam</h3>
            <p>Steam ID: {{ steamStatus.steam_id }}</p>
            <div v-if="steamStatus.profile" class="profile-info">
              <img v-if="steamStatus.profile.avatar" :src="steamStatus.profile.avatar" alt="Avatar" class="profile-avatar">
              <p class="profile-name">{{ steamStatus.profile.personaname }}</p>
            </div>
            <p class="api-key-status">🔑 Global API Key configured by system</p>
          </div>
        </div>
        <div v-else class="status-disconnected">
          <div class="status-icon">❌</div>
          <div class="status-info">
            <h3>Not Connected</h3>
            <p>Please connect your Steam account from the Services page</p>
            <button class="primary-button" @click="router.push('/dashboard/services')">
              Go to Services
            </button>
          </div>
        </div>
      </div>
    </section>

    <!-- API Key Configuration -->
    <section v-if="steamStatus?.authenticated" class="settings-section">
      <h2 class="section-title">Steam API Configuration</h2>
      <div class="api-key-card">
        <div class="api-key-info">
          <div class="info-icon">ℹ️</div>
          <h3>Global API Key Configuration</h3>
          <p class="info-text">
            The Steam API key is now configured globally by the system administrator in the backend environment. 
            You no longer need to provide your own API key!
          </p>
          <div class="feature-list">
            <div class="feature-item">
              <span class="feature-icon">✅</span>
              <span>Automatic integration - no setup needed</span>
            </div>
            <div class="feature-item">
              <span class="feature-icon">✅</span>
              <span>Steam data polling every 5 minutes</span>
            </div>
            <div class="feature-item">
              <span class="feature-icon">✅</span>
              <span>Access to game library, play status, and profile info</span>
            </div>
          </div>
          <p class="info-note">
            💡 Just make sure you've connected your Steam account above, and you're ready to use Steam actions in your automations!
          </p>
        </div>
      </div>
    </section>

    <!-- Profile Actions -->
    <section v-if="steamStatus?.authenticated" class="settings-section">
      <h2 class="section-title">Profile Actions</h2>
      <div class="actions-grid">
        <button class="action-card" @click="refreshProfile" :disabled="loading">
          <div class="action-icon">🔄</div>
          <div class="action-content">
            <h3>Refresh Profile</h3>
            <p>Update your Steam profile information</p>
          </div>
        </button>
        <button class="action-card" @click="loadGames" :disabled="loading">
          <div class="action-icon">🎮</div>
          <div class="action-content">
            <h3>View Games</h3>
            <p>See your Steam library ({{ steamStatus.profile?.game_count || 0 }} games)</p>
          </div>
        </button>
      </div>
    </section>

    <!-- Games List -->
    <section v-if="showGames && games.length > 0" class="settings-section">
      <h2 class="section-title">Your Steam Library ({{ games.length }} games)</h2>
      <div class="games-grid">
        <div v-for="game in games" :key="game.appid" class="game-card">
          <img 
            v-if="game.img_icon_url"
            :src="`https://media.steampowered.com/steamcommunity/public/images/apps/${game.appid}/${game.img_icon_url}.jpg`"
            :alt="game.name"
            class="game-icon"
          />
          <div class="game-info">
            <h4>{{ game.name }}</h4>
            <p v-if="game.playtime_forever">{{ Math.round(game.playtime_forever / 60) }}h played</p>
          </div>
        </div>
      </div>
    </section>

    <!-- Danger Zone -->
    <section v-if="steamStatus?.authenticated" class="settings-section danger-zone">
      <h2 class="section-title">Danger Zone</h2>
      <div class="danger-card">
        <div class="danger-info">
          <h3>Disconnect Steam</h3>
          <p>Remove your Steam account connection and API key. This action cannot be undone.</p>
        </div>
        <button class="danger-button" @click="disconnectSteam" :disabled="loading">
          Disconnect Steam
        </button>
      </div>
    </section>
  </div>
</template>

<style scoped>
.steam-settings {
  display: flex;
  flex-direction: column;
  gap: 2rem;
  padding: 2rem;
  max-width: 1200px;
  margin: 0 auto;
}

.settings-header {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 1.5rem;
  padding: 2rem;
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
}

.page-title {
  font-size: 2rem;
  font-weight: 700;
  color: #f8fafc;
  margin: 0 0 0.5rem 0;
}

.page-subtitle {
  font-size: 1.1rem;
  color: #cbd5e1;
  margin: 0;
}

.notification {
  padding: 1rem 1.5rem;
  border-radius: 0.75rem;
  margin-bottom: 1rem;
  font-weight: 500;
}

.notification.success {
  background: rgba(34, 197, 94, 0.2);
  border: 1px solid rgba(34, 197, 94, 0.5);
  color: #22c55e;
}

.notification.error {
  background: rgba(239, 68, 68, 0.2);
  border: 1px solid rgba(239, 68, 68, 0.5);
  color: #ef4444;
}

.settings-section {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 1.5rem;
  padding: 2rem;
}

.section-title {
  font-size: 1.5rem;
  font-weight: 600;
  color: #f8fafc;
  margin: 0 0 1.5rem 0;
}

.status-card {
  padding: 1.5rem;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 1rem;
}

.status-connected, .status-disconnected {
  display: flex;
  align-items: center;
  gap: 1.5rem;
}

.status-icon {
  font-size: 3rem;
}

.status-info h3 {
  font-size: 1.25rem;
  color: #f8fafc;
  margin: 0 0 0.5rem 0;
}

.status-info p {
  color: #cbd5e1;
  margin: 0.25rem 0;
}

.profile-info {
  display: flex;
  align-items: center;
  gap: 1rem;
  margin: 1rem 0;
}

.profile-avatar {
  width: 48px;
  height: 48px;
  border-radius: 0.5rem;
}

.profile-name {
  font-size: 1.1rem;
  font-weight: 600;
  color: #ffd700;
}

.api-key-status {
  margin-top: 0.5rem;
  padding: 0.5rem 1rem;
  background: rgba(34, 197, 94, 0.2);
  border-radius: 0.5rem;
  display: inline-block;
}

.api-key-status.warning {
  background: rgba(255, 152, 0, 0.2);
}

.api-key-card {
  display: flex;
  flex-direction: column;
  gap: 2rem;
}

.api-key-info {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  padding: 1.5rem;
  background: rgba(59, 130, 246, 0.1);
  border: 1px solid rgba(59, 130, 246, 0.3);
  border-radius: 1rem;
}

.info-icon {
  font-size: 2rem;
  text-align: center;
}

.api-key-info h3 {
  color: #f8fafc;
  font-size: 1.25rem;
  margin: 0;
}

.info-text {
  color: #cbd5e1;
  line-height: 1.6;
  margin: 0;
}

.feature-list {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  margin: 1rem 0;
}

.feature-item {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  color: #f8fafc;
}

.feature-icon {
  font-size: 1.25rem;
}

.info-note {
  margin: 1rem 0 0 0;
  padding: 1rem;
  background: rgba(251, 191, 36, 0.1);
  border: 1px solid rgba(251, 191, 36, 0.3);
  border-radius: 0.75rem;
  color: #fbbf24;
  font-size: 0.95rem;
}

.api-key-steps {
  margin: 1rem 0;
  padding-left: 1.5rem;
  color: #cbd5e1;
  line-height: 1.8;
}

.api-key-steps code {
  background: rgba(255, 215, 0, 0.2);
  padding: 0.25rem 0.5rem;
  border-radius: 0.25rem;
  color: #ffd700;
}

.api-key-steps a {
  color: #ffd700;
  text-decoration: none;
}

.api-key-steps a:hover {
  text-decoration: underline;
}

.api-key-form {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.form-label {
  font-size: 0.9rem;
  font-weight: 600;
  color: #f8fafc;
}

.input-group {
  display: flex;
  gap: 1rem;
}

.form-input {
  flex: 1;
  padding: 0.75rem 1rem;
  border-radius: 0.75rem;
  border: 1px solid rgba(255, 255, 255, 0.2);
  background: rgba(255, 255, 255, 0.1);
  color: #f8fafc;
  font-size: 1rem;
}

.form-input:focus {
  outline: none;
  border-color: rgba(255, 215, 0, 0.5);
  background: rgba(255, 255, 255, 0.15);
}

.form-hint {
  font-size: 0.875rem;
  color: #94a3b8;
  margin: 0;
}

.primary-button {
  padding: 0.75rem 1.5rem;
  border-radius: 0.75rem;
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  color: #1a202c;
  border: none;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.primary-button:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 12px 35px rgba(255, 215, 0, 0.4);
}

.primary-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.actions-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 1rem;
}

.action-card {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1.5rem;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 1rem;
  cursor: pointer;
  transition: all 0.3s ease;
}

.action-card:hover:not(:disabled) {
  background: rgba(255, 255, 255, 0.1);
  border-color: rgba(255, 215, 0, 0.3);
  transform: translateY(-2px);
}

.action-icon {
  font-size: 2rem;
}

.action-content h3 {
  font-size: 1.1rem;
  color: #f8fafc;
  margin: 0 0 0.25rem 0;
}

.action-content p {
  font-size: 0.9rem;
  color: #cbd5e1;
  margin: 0;
}

.games-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 1rem;
  max-height: 500px;
  overflow-y: auto;
}

.game-card {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 0.75rem;
}

.game-icon {
  width: 32px;
  height: 32px;
  border-radius: 0.25rem;
}

.game-info h4 {
  font-size: 0.9rem;
  color: #f8fafc;
  margin: 0 0 0.25rem 0;
}

.game-info p {
  font-size: 0.8rem;
  color: #94a3b8;
  margin: 0;
}

.danger-zone {
  border-color: rgba(239, 68, 68, 0.5);
}

.danger-card {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1.5rem;
  background: rgba(239, 68, 68, 0.1);
  border-radius: 1rem;
}

.danger-info h3 {
  font-size: 1.1rem;
  color: #f8fafc;
  margin: 0 0 0.5rem 0;
}

.danger-info p {
  font-size: 0.9rem;
  color: #cbd5e1;
  margin: 0;
}

.danger-button {
  padding: 0.75rem 1.5rem;
  border-radius: 0.75rem;
  background: #ef4444;
  color: white;
  border: none;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.danger-button:hover:not(:disabled) {
  background: #dc2626;
  transform: translateY(-2px);
}

.danger-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
</style>
