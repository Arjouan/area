<script setup lang="ts">
import { ref } from 'vue'

const activeTab = ref('general')

const settingsCategories = [
  { id: 'general', label: 'General', icon: '⚙️', description: 'Basic app preferences' },
  { id: 'notifications', label: 'Notifications', icon: '🔔', description: 'Alert settings' },
  { id: 'automations', label: 'Automations', icon: '⚡', description: 'Automation preferences' },
  { id: 'security', label: 'Security', icon: '🛡️', description: 'Privacy & security' },
  { id: 'integrations', label: 'Integrations', icon: '🔌', description: 'Connected services' },
  { id: 'advanced', label: 'Advanced', icon: '🔬', description: 'Developer options' },
]

const settings = ref({
  general: {
    theme: 'dark',
    language: 'en',
    timezone: 'UTC',
    autoSave: true,
    compactView: false,
  },
  notifications: {
    emailNotifications: true,
    pushNotifications: true,
    automationAlerts: true,
    weeklyReports: true,
    maintenanceAlerts: false,
  },
  automations: {
    autoRetry: true,
    retryAttempts: 3,
    retryDelay: 60,
    loggingLevel: 'info',
    parallelExecution: true,
  },
  security: {
    twoFactorAuth: false,
    sessionTimeout: 8,
    allowApiAccess: true,
    ipWhitelist: false,
  },
  integrations: {
    allowNewConnections: true,
    autoSyncInterval: 15,
    dataRetention: 90,
  },
  advanced: {
    debugMode: false,
    experimentalFeatures: false,
    telemetry: true,
    apiLogs: false,
  }
})

const updateSetting = (category: string, setting: string, value: any) => {
  (settings.value as any)[category][setting] = value
  console.log(`Updated ${category}.${setting} to:`, value)
}

const handleSelectChange = (category: string, setting: string, event: Event) => {
  const target = event.target as HTMLSelectElement
  updateSetting(category, setting, target.value)
}

const handleCheckboxChange = (category: string, setting: string, event: Event) => {
  const target = event.target as HTMLInputElement
  updateSetting(category, setting, target.checked)
}

const resetCategory = (category: string) => {
  console.log(`Reset ${category} settings`)
}

const exportSettings = () => {
  console.log('Export settings')
}

const importSettings = () => {
  console.log('Import settings')
}
</script>

<template>
  <div class="settings-view">
    <header class="settings-header">
      <div class="header-content">
        <div class="header-info">
          <h1 class="page-title">Settings</h1>
          <p class="page-subtitle">Customize your AREA automation experience</p>
        </div>
        <div class="header-actions">
          <button @click="exportSettings" class="action-button">
            <span class="action-icon">📤</span>
            <span>Export</span>
          </button>
          <button @click="importSettings" class="action-button primary">
            <span class="action-icon">📥</span>
            <span>Import</span>
          </button>
        </div>
      </div>
    </header>

    <div class="settings-container">
      <nav class="settings-nav">
        <div class="nav-header">
          <h3 class="nav-title">Categories</h3>
        </div>
        <div class="nav-items">
          <button
            v-for="category in settingsCategories"
            :key="category.id"
            @click="activeTab = category.id"
            class="nav-item"
            :class="{ 'nav-item--active': activeTab === category.id }"
          >
            <span class="nav-icon">{{ category.icon }}</span>
            <div class="nav-content">
              <span class="nav-label">{{ category.label }}</span>
              <span class="nav-description">{{ category.description }}</span>
            </div>
          </button>
        </div>
      </nav>

      <main class="settings-content">
        <div v-if="activeTab === 'general'" class="settings-panel">
          <div class="panel-header">
            <h2 class="panel-title">General Settings</h2>
            <p class="panel-description">Configure basic application preferences</p>
          </div>

          <div class="settings-grid">
            <div class="setting-group">
              <h3 class="group-title">Appearance</h3>
              <div class="setting-item">
                <div class="setting-info">
                  <label class="setting-label">Theme</label>
                  <p class="setting-description">Choose your preferred visual theme</p>
                </div>
                <select 
                  v-model="settings.general.theme"
                  @change="handleSelectChange('general', 'theme', $event)"
                  class="setting-select"
                >
                  <option value="dark">Dark</option>
                  <option value="light">Light</option>
                  <option value="auto">Auto</option>
                </select>
              </div>

              <div class="setting-item">
                <div class="setting-info">
                  <label class="setting-label">Compact View</label>
                  <p class="setting-description">Use a more compact interface layout</p>
                </div>
                <label class="setting-toggle">
                  <input 
                    type="checkbox" 
                    v-model="settings.general.compactView"
                    @change="handleCheckboxChange('general', 'compactView', $event)"
                  >
                  <span class="toggle-slider"></span>
                </label>
              </div>
            </div>

            <div class="setting-group">
              <h3 class="group-title">Localization</h3>
              <div class="setting-item">
                <div class="setting-info">
                  <label class="setting-label">Language</label>
                  <p class="setting-description">Select your preferred language</p>
                </div>
                <select 
                  v-model="settings.general.language"
                  @change="handleSelectChange('general', 'language', $event)"
                  class="setting-select"
                >
                  <option value="en">English</option>
                  <option value="fr">Français</option>
                  <option value="es">Español</option>
                  <option value="de">Deutsch</option>
                </select>
              </div>

              <div class="setting-item">
                <div class="setting-info">
                  <label class="setting-label">Timezone</label>
                  <p class="setting-description">Your local timezone for scheduling</p>
                </div>
                <select 
                  v-model="settings.general.timezone"
                  @change="handleSelectChange('general', 'timezone', $event)"
                  class="setting-select"
                >
                  <option value="UTC">UTC</option>
                  <option value="America/New_York">Eastern Time</option>
                  <option value="America/Los_Angeles">Pacific Time</option>
                  <option value="Europe/London">London</option>
                  <option value="Europe/Paris">Paris</option>
                </select>
              </div>
            </div>
          </div>
        </div>

        <div v-if="activeTab === 'notifications'" class="settings-panel">
          <div class="panel-header">
            <h2 class="panel-title">Notification Settings</h2>
            <p class="panel-description">Manage how and when you receive notifications</p>
          </div>

          <div class="settings-grid">
            <div class="setting-group">
              <h3 class="group-title">Delivery Methods</h3>
              <div class="setting-item">
                <div class="setting-info">
                  <label class="setting-label">Email Notifications</label>
                  <p class="setting-description">Receive notifications via email</p>
                </div>
                <label class="setting-toggle">
                  <input 
                    type="checkbox" 
                    v-model="settings.notifications.emailNotifications"
                    @change="handleCheckboxChange('notifications', 'emailNotifications', $event)"
                  >
                  <span class="toggle-slider"></span>
                </label>
              </div>

              <div class="setting-item">
                <div class="setting-info">
                  <label class="setting-label">Push Notifications</label>
                  <p class="setting-description">Real-time browser notifications</p>
                </div>
                <label class="setting-toggle">
                  <input 
                    type="checkbox" 
                    v-model="settings.notifications.pushNotifications"
                    @change="handleCheckboxChange('notifications', 'pushNotifications', $event)"
                  >
                  <span class="toggle-slider"></span>
                </label>
              </div>
            </div>

            <div class="setting-group">
              <h3 class="group-title">Content Types</h3>
              <div class="setting-item">
                <div class="setting-info">
                  <label class="setting-label">Automation Alerts</label>
                  <p class="setting-description">Notifications for automation events</p>
                </div>
                <label class="setting-toggle">
                  <input 
                    type="checkbox" 
                    v-model="settings.notifications.automationAlerts"
                    @change="handleCheckboxChange('notifications', 'automationAlerts', $event)"
                  >
                  <span class="toggle-slider"></span>
                </label>
              </div>

              <div class="setting-item">
                <div class="setting-info">
                  <label class="setting-label">Weekly Reports</label>
                  <p class="setting-description">Summary of your automation activity</p>
                </div>
                <label class="setting-toggle">
                  <input 
                    type="checkbox" 
                    v-model="settings.notifications.weeklyReports"
                    @change="handleCheckboxChange('notifications', 'weeklyReports', $event)"
                  >
                  <span class="toggle-slider"></span>
                </label>
              </div>
            </div>
          </div>
        </div>

        <div v-if="activeTab === 'security'" class="settings-panel">
          <div class="panel-header">
            <h2 class="panel-title">Security Settings</h2>
            <p class="panel-description">Protect your account and data</p>
          </div>

          <div class="settings-grid">
            <div class="setting-group">
              <h3 class="group-title">Authentication</h3>
              <div class="setting-item">
                <div class="setting-info">
                  <label class="setting-label">Two-Factor Authentication</label>
                  <p class="setting-description">Add an extra layer of security</p>
                </div>
                <label class="setting-toggle">
                  <input 
                    type="checkbox" 
                    v-model="settings.security.twoFactorAuth"
                    @change="handleCheckboxChange('security', 'twoFactorAuth', $event)"
                  >
                  <span class="toggle-slider"></span>
                </label>
              </div>

              <div class="setting-item">
                <div class="setting-info">
                  <label class="setting-label">Session Timeout</label>
                  <p class="setting-description">Hours before automatic logout</p>
                </div>
                <select 
                  v-model="settings.security.sessionTimeout"
                  @change="handleSelectChange('security', 'sessionTimeout', $event)"
                  class="setting-select"
                >
                  <option value="1">1 hour</option>
                  <option value="4">4 hours</option>
                  <option value="8">8 hours</option>
                  <option value="24">24 hours</option>
                </select>
              </div>
            </div>
          </div>
        </div>

        <div v-if="activeTab === 'automations'" class="settings-panel">
          <div class="panel-header">
            <h2 class="panel-title">Automation Settings</h2>
            <p class="panel-description">Configure automation behavior and performance</p>
          </div>
          <div class="coming-soon">
            <span class="coming-soon-icon">🔧</span>
            <h3>Coming Soon</h3>
            <p>Advanced automation settings will be available in the next update.</p>
          </div>
        </div>

        <div v-if="activeTab === 'integrations'" class="settings-panel">
          <div class="panel-header">
            <h2 class="panel-title">Integration Settings</h2>
            <p class="panel-description">Manage connected services and APIs</p>
          </div>
          
          <div class="integration-links">
            <div class="integration-card">
              <div class="integration-icon">🎮</div>
              <div class="integration-info">
                <h3>Steam</h3>
                <p>View your Steam profile, games library, and connection status</p>
              </div>
              <router-link :to="{ name: 'steam-settings' }" class="integration-btn">
                Configure →
              </router-link>
            </div>

            <div class="integration-card">
              <div class="integration-icon">☁️</div>
              <div class="integration-info">
                <h3>OneDrive</h3>
                <p>Manage file subscriptions and webhooks</p>
              </div>
              <router-link :to="{ name: 'onedrive-settings' }" class="integration-btn">
                Configure →
              </router-link>
            </div>

            <div class="integration-card">
              <div class="integration-icon">📧</div>
              <div class="integration-info">
                <h3>Outlook</h3>
                <p>Manage email subscriptions and webhooks</p>
              </div>
              <router-link :to="{ name: 'outlook-settings' }" class="integration-btn">
                Configure →
              </router-link>
            </div>

            <div class="integration-card disabled">
              <div class="integration-icon">⚙️</div>
              <div class="integration-info">
                <h3>GitHub</h3>
                <p>Configure webhooks and repository settings</p>
              </div>
              <button class="integration-btn" disabled>
                Coming Soon
              </button>
            </div>

            <div class="integration-card disabled">
              <div class="integration-icon">💬</div>
              <div class="integration-info">
                <h3>Microsoft Teams</h3>
                <p>Manage incoming webhooks configuration</p>
              </div>
              <button class="integration-btn" disabled>
                Coming Soon
              </button>
            </div>
          </div>
        </div>

        <div v-if="activeTab === 'advanced'" class="settings-panel">
          <div class="panel-header">
            <h2 class="panel-title">Advanced Settings</h2>
            <p class="panel-description">Developer and experimental options</p>
          </div>
          <div class="coming-soon">
            <span class="coming-soon-icon">🔬</span>
            <h3>Coming Soon</h3>
            <p>Advanced developer settings are being prepared.</p>
          </div>
        </div>
      </main>
    </div>
  </div>
</template>

<style scoped>
.settings-view {
  min-height: 100vh;
  background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #374151 100%);
  color: #f8fafc;
}

.settings-header {
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 215, 0, 0.2);
  border-radius: 20px;
  margin-bottom: 2rem;
  padding: 2rem;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 2rem;
}

.page-title {
  font-size: 2.5rem;
  font-weight: 800;
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  background-clip: text;
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  margin: 0 0 0.5rem 0;
}

.page-subtitle {
  color: #94a3b8;
  font-size: 1.1rem;
  margin: 0;
}

.header-actions {
  display: flex;
  gap: 1rem;
}

.action-button {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.75rem 1.5rem;
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 215, 0, 0.2);
  border-radius: 10px;
  color: #f8fafc;
  cursor: pointer;
  transition: all 0.3s ease;
  font-size: 0.9rem;
  font-weight: 500;
}

.action-button:hover {
  background: rgba(255, 255, 255, 0.15);
  border-color: rgba(255, 215, 0, 0.4);
  transform: translateY(-2px);
}

.action-button.primary {
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  color: #1a202c;
  border: none;
}

.settings-container {
  display: grid;
  grid-template-columns: 300px 1fr;
  gap: 2rem;
  height: calc(100vh - 200px);
}

.settings-nav {
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 215, 0, 0.2);
  border-radius: 20px;
  padding: 1.5rem;
  height: fit-content;
  position: sticky;
  top: 2rem;
}

.nav-header {
  margin-bottom: 1.5rem;
}

.nav-title {
  color: #e2e8f0;
  font-size: 1.1rem;
  font-weight: 600;
  margin: 0;
}

.nav-items {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  background: transparent;
  border: none;
  border-radius: 12px;
  color: #cbd5e1;
  cursor: pointer;
  transition: all 0.3s ease;
  text-align: left;
  width: 100%;
}

.nav-item:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #ffd700;
}

.nav-item--active {
  background: linear-gradient(135deg, rgba(255, 215, 0, 0.2) 0%, rgba(255, 107, 107, 0.2) 100%);
  color: #ffd700;
  border: 1px solid rgba(255, 215, 0, 0.3);
}

.nav-icon {
  font-size: 1.2rem;
  flex-shrink: 0;
}

.nav-content {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.nav-label {
  font-size: 0.9rem;
  font-weight: 600;
}

.nav-description {
  font-size: 0.75rem;
  opacity: 0.8;
}

.settings-content {
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 215, 0, 0.2);
  border-radius: 20px;
  overflow-y: auto;
}

.settings-panel {
  padding: 2rem;
}

.panel-header {
  margin-bottom: 2rem;
  padding-bottom: 1.5rem;
  border-bottom: 1px solid rgba(255, 215, 0, 0.2);
}

.panel-title {
  font-size: 1.8rem;
  font-weight: 700;
  color: #e2e8f0;
  margin: 0 0 0.5rem 0;
}

.panel-description {
  color: #94a3b8;
  font-size: 1rem;
  margin: 0;
}

.settings-grid {
  display: flex;
  flex-direction: column;
  gap: 2rem;
}

.setting-group {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 215, 0, 0.1);
  border-radius: 15px;
  padding: 1.5rem;
}

.group-title {
  color: #e2e8f0;
  font-size: 1.1rem;
  font-weight: 600;
  margin: 0 0 1.5rem 0;
  padding-bottom: 0.5rem;
  border-bottom: 1px solid rgba(255, 215, 0, 0.1);
}

.setting-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1rem 0;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
}

.setting-item:last-child {
  border-bottom: none;
}

.setting-info {
  flex: 1;
}

.setting-label {
  color: #e2e8f0;
  font-size: 1rem;
  font-weight: 600;
  display: block;
  margin-bottom: 0.25rem;
}

.setting-description {
  color: #94a3b8;
  font-size: 0.85rem;
  margin: 0;
}

.setting-select {
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 215, 0, 0.2);
  border-radius: 8px;
  padding: 0.5rem 1rem;
  color: #f8fafc;
  font-size: 0.9rem;
  min-width: 150px;
}

.setting-select:focus {
  outline: none;
  border-color: rgba(255, 215, 0, 0.5);
  box-shadow: 0 0 0 3px rgba(255, 215, 0, 0.1);
}

.setting-toggle {
  position: relative;
  display: inline-block;
  width: 50px;
  height: 28px;
}

.setting-toggle input {
  opacity: 0;
  width: 0;
  height: 0;
}

.toggle-slider {
  position: absolute;
  cursor: pointer;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(255, 255, 255, 0.2);
  border: 1px solid rgba(255, 215, 0, 0.2);
  border-radius: 28px;
  transition: all 0.3s ease;
}

.toggle-slider:before {
  position: absolute;
  content: "";
  height: 20px;
  width: 20px;
  left: 3px;
  bottom: 3px;
  background: #f8fafc;
  border-radius: 50%;
  transition: all 0.3s ease;
}

input:checked + .toggle-slider {
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  border-color: rgba(255, 215, 0, 0.5);
}

input:checked + .toggle-slider:before {
  transform: translateX(22px);
  background: #1a202c;
}

.coming-soon {
  text-align: center;
  padding: 4rem 2rem;
  color: #94a3b8;
}

.coming-soon-icon {
  font-size: 3rem;
  display: block;
  margin-bottom: 1rem;
}

.integration-links {
  display: grid;
  gap: 1rem;
}

.integration-card {
  display: flex;
  align-items: center;
  gap: 1.5rem;
  padding: 1.5rem;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 215, 0, 0.2);
  border-radius: 15px;
  transition: all 0.3s ease;
}

.integration-card:not(.disabled):hover {
  background: rgba(255, 255, 255, 0.08);
  border-color: rgba(255, 215, 0, 0.4);
  transform: translateY(-2px);
}

.integration-card.disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.integration-icon {
  font-size: 2.5rem;
  width: 60px;
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  flex-shrink: 0;
}

.integration-info {
  flex: 1;
}

.integration-info h3 {
  margin: 0 0 0.25rem 0;
  font-size: 1.2rem;
  color: #f8fafc;
}

.integration-info p {
  margin: 0;
  color: #94a3b8;
  font-size: 0.9rem;
}

.integration-btn {
  padding: 0.75rem 1.5rem;
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  border: none;
  border-radius: 10px;
  color: #1a202c;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  text-decoration: none;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  white-space: nowrap;
}

.integration-btn:not(:disabled):hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(255, 215, 0, 0.3);
}

.integration-btn:disabled {
  background: rgba(255, 255, 255, 0.1);
  color: #64748b;
  cursor: not-allowed;
}

.coming-soon h3 {
  font-size: 1.5rem;
  font-weight: 600;
  margin: 0 0 1rem 0;
  color: #e2e8f0;
}

.coming-soon p {
  font-size: 1rem;
  margin: 0;
}

@media (max-width: 1024px) {
  .settings-container {
    grid-template-columns: 1fr;
    gap: 1rem;
  }
  
  .settings-nav {
    position: static;
  }
  
  .nav-items {
    flex-direction: row;
    flex-wrap: wrap;
  }
  
  .nav-item {
    flex: 1;
    min-width: 150px;
  }
}

@media (max-width: 768px) {
  .header-content {
    flex-direction: column;
    text-align: center;
  }
  
  .page-title {
    font-size: 2rem;
  }
  
  .settings-panel {
    padding: 1.5rem;
  }
  
  .setting-item {
    flex-direction: column;
    align-items: flex-start;
    gap: 1rem;
  }
  
  .nav-items {
    flex-direction: column;
  }
}
</style>
