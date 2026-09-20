<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useServicesStore } from '@/stores/services'
import { useAuthStore } from '@/stores/auth'

const servicesStore = useServicesStore()
const authStore = useAuthStore()

const activeTab = ref('overview')
const selectedService = ref('')
const githubTestResult = ref('')
const teamsTestResult = ref('')
const webhookUrl = ref('')

const showGitHubWebhookModal = ref(false)
const webhookLoading = ref(false)
const webhookRepoOwner = ref('')
const webhookRepoName = ref('')

const testGitHubIssue = ref({
  repository: 'your-repo',
  issue_title: 'Test Issue from AREA',
  issue_body: 'This is a test issue created by the AREA automation platform.',
  labels: ['automation', 'test']
})

const testTeamsMessageData = ref({
  message: 'Hello from AREA! This is a test message.',
  reaction_type: 'success' as 'info' | 'success' | 'warning' | 'error' | 'celebration' | 'thinking' | 'robot'
})

const isAuthenticated = computed(() => authStore.isAuthenticated)
const githubStatus = computed(() => servicesStore.githubAuth)
const teamsStatus = computed(() => servicesStore.teamsAuth)

onMounted(async () => {
  if (isAuthenticated.value) {
    await servicesStore.initializeAuthStatus()
  }
})

async function connectGitHub() {
  try {
    await servicesStore.authenticateGitHub()
  } catch (error) {
    console.error('GitHub authentication failed:', error)
  }
}

async function connectTeams() {
  try {
    await servicesStore.authenticateTeams()
  } catch (error) {
    console.error('Teams authentication failed:', error)
  }
}

async function createGitHubWebhook() {
  if (!webhookRepoOwner.value.trim() || !webhookRepoName.value.trim()) {
    githubTestResult.value = 'Error: Please enter both repository owner and name'
    return
  }

  webhookLoading.value = true
  try {
    const result = await servicesStore.createGitHubWebhook(webhookRepoOwner.value.trim(), webhookRepoName.value.trim())
    githubTestResult.value = `Webhook created successfully: ${JSON.stringify(result, null, 2)}`
    showGitHubWebhookModal.value = false
    webhookRepoOwner.value = ''
    webhookRepoName.value = ''
  } catch (error: any) {
    githubTestResult.value = `Error: ${error.message}`
  } finally {
    webhookLoading.value = false
  }
}

function openGitHubWebhookModal() {
  showGitHubWebhookModal.value = true
  githubTestResult.value = ''
}

async function testTeamsMessage() {
  try {
    const result = await servicesStore.sendTeamsMessage(testTeamsMessageData.value)
    teamsTestResult.value = `Message sent successfully: ${JSON.stringify(result, null, 2)}`
  } catch (error: any) {
    teamsTestResult.value = `Error: ${error.message}`
  }
}

async function sendTeamsWelcome() {
  try {
    const result = await servicesStore.sendTeamsWelcome()
    teamsTestResult.value = `Welcome message sent: ${JSON.stringify(result, null, 2)}`
  } catch (error: any) {
    teamsTestResult.value = `Error: ${error.message}`
  }
}

async function configureTeamsWebhook() {
  if (!webhookUrl.value) {
    teamsTestResult.value = 'Error: Please enter a webhook URL'
    return
  }
  
  try {
    const result = await servicesStore.configureTeamsWebhook(webhookUrl.value)
    teamsTestResult.value = `Webhook configured: ${JSON.stringify(result, null, 2)}`
  } catch (error: any) {
    teamsTestResult.value = `Error: ${error.message}`
  }
}

function clearResults() {
  githubTestResult.value = ''
  teamsTestResult.value = ''
}
</script>

<template>
  <div class="services-integration">
    <header class="integration-header">
      <div class="header-content">
        <h1 class="page-title">🔧 Service Integrations</h1>
        <p class="page-description">Connect GitHub and Microsoft Teams for powerful automation workflows</p>
      </div>
      
      <div class="quick-status" v-if="isAuthenticated">
        <div class="status-item" :class="{ 'connected': githubStatus.authenticated }">
          <span class="status-icon">🐱</span>
          <span class="status-text">GitHub</span>
          <span class="status-badge" :class="{ 'success': githubStatus.authenticated, 'warning': !githubStatus.authenticated }">
            {{ githubStatus.authenticated ? 'Connected' : 'Not Connected' }}
          </span>
          <span class="status-user" v-if="githubStatus.username">{{ githubStatus.username }}</span>
        </div>
        <div class="status-item" :class="{ 'connected': teamsStatus.authenticated }">
          <span class="status-icon">💬</span>
          <span class="status-text">Teams</span>
          <span class="status-badge" :class="{ 'success': teamsStatus.authenticated, 'warning': !teamsStatus.authenticated }">
            {{ teamsStatus.authenticated ? 'Connected' : 'Not Connected' }}
          </span>
          <span class="status-user" v-if="teamsStatus.user">{{ teamsStatus.user }}</span>
        </div>
      </div>
    </header>

    <nav class="integration-tabs">
      <button 
        v-for="tab in [
          { id: 'overview', label: 'Overview', icon: '📊' },
          { id: 'github', label: 'GitHub', icon: '🐱' },
          { id: 'teams', label: 'Microsoft Teams', icon: '💬' },
          { id: 'testing', label: 'Testing', icon: '🧪' }
        ]" 
        :key="tab.id"
        @click="activeTab = tab.id"
        class="tab-button"
        :class="{ 'active': activeTab === tab.id }"
      >
        <span class="tab-icon">{{ tab.icon }}</span>
        <span class="tab-label">{{ tab.label }}</span>
      </button>
    </nav>

    <main class="integration-content">
      <!-- Overview Tab -->
      <div v-if="activeTab === 'overview'" class="tab-panel">
        <div class="overview-grid">
          <div class="service-overview github-overview">
            <div class="service-header">
              <div class="service-info">
                <span class="service-icon">🐱</span>
                <div>
                  <h3 class="service-title">GitHub Integration</h3>
                  <p class="service-subtitle">Repository automation and issue management</p>
                </div>
              </div>
              <div class="service-status" :class="{ 'connected': githubStatus.authenticated }">
                {{ githubStatus.authenticated ? '✅ Connected' : '⭕ Not Connected' }}
              </div>
            </div>
            
            <div class="service-features">
              <div class="feature-section">
                <h4>🎯 Available Actions</h4>
                <ul class="feature-list">
                  <li>Repository push events</li>
                  <li>New release notifications</li>
                  <li>Issue and PR events</li>
                  <li>Branch creation/deletion</li>
                </ul>
              </div>
              
              <div class="feature-section">
                <h4>⚡ Available Reactions</h4>
                <ul class="feature-list">
                  <li>Create GitHub issues</li>
                  <li>Add comments to PRs</li>
                  <li>Create repository branches</li>
                  <li>Update issue labels</li>
                </ul>
              </div>
            </div>

            <div class="service-actions">
              <button 
                v-if="!githubStatus.authenticated"
                @click="connectGitHub"
                class="connect-button github"
                :disabled="servicesStore.loading"
              >
                {{ servicesStore.loading ? '🔄 Connecting...' : '🔗 Connect GitHub' }}
              </button>
              <button 
                v-else
                @click="activeTab = 'github'"
                class="manage-button"
              >
                ⚙️ Manage Integration
              </button>
            </div>
          </div>

          <div class="service-overview teams-overview">
            <div class="service-header">
              <div class="service-info">
                <span class="service-icon">💬</span>
                <div>
                  <h3 class="service-title">Microsoft Teams</h3>
                  <p class="service-subtitle">Team communication and message automation</p>
                </div>
              </div>
              <div class="service-status" :class="{ 'connected': teamsStatus.authenticated }">
                {{ teamsStatus.authenticated ? '✅ Connected' : '⭕ Not Connected' }}
              </div>
            </div>
            
            <div class="service-features">
              <div class="feature-section">
                <h4>🎯 Available Actions</h4>
                <ul class="feature-list">
                  <li>Message received triggers</li>
                  <li>User mention notifications</li>
                  <li>Keyword detection</li>
                  <li>Channel activity monitoring</li>
                </ul>
              </div>
              
              <div class="feature-section">
                <h4>⚡ Available Reactions</h4>
                <ul class="feature-list">
                  <li>Send automated messages</li>
                  <li>Create message cards</li>
                  <li>Auto-reply to mentions</li>
                  <li>Send formatted notifications</li>
                </ul>
              </div>
            </div>

            <div class="service-actions">
              <button 
                v-if="!teamsStatus.authenticated"
                @click="connectTeams"
                class="connect-button teams"
                :disabled="servicesStore.loading"
              >
                {{ servicesStore.loading ? '🔄 Connecting...' : '🔗 Connect Teams' }}
              </button>
              <button 
                v-else
                @click="activeTab = 'teams'"
                class="manage-button"
              >
                ⚙️ Manage Integration
              </button>
            </div>
          </div>
        </div>

        <div class="integration-tips">
          <h3>💡 Integration Tips</h3>
          <div class="tips-grid">
            <div class="tip-card">
              <span class="tip-icon">🔐</span>
              <h4>Secure Authentication</h4>
              <p>All integrations use OAuth 2.0 for secure, token-based authentication without storing passwords.</p>
            </div>
            <div class="tip-card">
              <span class="tip-icon">🔄</span>
              <h4>Real-time Updates</h4>
              <p>Webhooks ensure your automations trigger instantly when events occur in connected services.</p>
            </div>
            <div class="tip-card">
              <span class="tip-icon">⚙️</span>
              <h4>Easy Configuration</h4>
              <p>Use our visual builder to create complex automation workflows without writing code.</p>
            </div>
            <div class="tip-card">
              <span class="tip-icon">📊</span>
              <h4>Monitor Performance</h4>
              <p>Track automation success rates and debug issues with detailed execution logs.</p>
            </div>
          </div>
        </div>
      </div>

      <!-- GitHub Tab -->
      <div v-if="activeTab === 'github'" class="tab-panel">
        <div class="service-detail">
          <div class="detail-header">
            <h2 class="detail-title">🐱 GitHub Integration</h2>
            <p class="detail-description">Configure GitHub webhooks and automation reactions</p>
          </div>
          
          <div class="auth-section">
            <div class="auth-card" :class="{ 'authenticated': githubStatus.authenticated }">
              <div class="auth-status">
                <span class="auth-icon">{{ githubStatus.authenticated ? '✅' : '❌' }}</span>
                <div class="auth-details">
                  <h3>Authentication Status</h3>
                  <p v-if="githubStatus.authenticated" class="auth-success">
                    🎉 Successfully connected as <strong>{{ githubStatus.username }}</strong>
                  </p>
                  <p v-else class="auth-pending">
                    🔐 Connect your GitHub account to enable repository automation
                  </p>
                </div>
              </div>
              <button 
                v-if="!githubStatus.authenticated"
                @click="connectGitHub"
                class="auth-button"
                :disabled="servicesStore.loading"
              >
                {{ servicesStore.loading ? '🔄 Connecting...' : '🔗 Connect GitHub Account' }}
              </button>
            </div>
          </div>

          <div v-if="githubStatus.authenticated" class="configuration-section">
            <div class="config-grid">
              <div class="config-card">
                <h3>🎯 Trigger Actions</h3>
                <p class="config-description">Events that can trigger your automations</p>
                <div class="capability-list">
                  <div v-for="action in servicesStore.getServiceActions('github')" :key="action.name" class="capability-item">
                    <span class="capability-icon">⚡</span>
                    <div class="capability-info">
                      <h4>{{ action.name.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase()) }}</h4>
                      <p>{{ action.description }}</p>
                    </div>
                  </div>
                </div>
              </div>

              <div class="config-card">
                <h3>⚡ Reaction Actions</h3>
                <p class="config-description">Actions your automations can perform</p>
                <div class="capability-list">
                  <div v-for="reaction in servicesStore.getServiceReactions('github')" :key="reaction.name" class="capability-item">
                    <span class="capability-icon">🔧</span>
                    <div class="capability-info">
                      <h4>{{ reaction.name.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase()) }}</h4>
                      <p>{{ reaction.description }}</p>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <div class="webhook-section">
              <h3>🌐 Webhook Management</h3>
              <p class="section-description">
                Webhooks allow GitHub to notify AREA when events occur in your repositories.
              </p>
              <div class="webhook-actions">
                <button @click="openGitHubWebhookModal" class="action-button" :disabled="servicesStore.loading">
                  {{ servicesStore.loading ? '🔄 Creating...' : '🔗 Create Repository Webhook' }}
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Teams Tab -->
      <div v-if="activeTab === 'teams'" class="tab-panel">
        <div class="service-detail">
          <div class="detail-header">
            <h2 class="detail-title">💬 Microsoft Teams Integration</h2>
            <p class="detail-description">Configure Teams webhooks and message automation</p>
          </div>
          
          <div class="auth-section">
            <div class="auth-card" :class="{ 'authenticated': teamsStatus.authenticated }">
              <div class="auth-status">
                <span class="auth-icon">{{ teamsStatus.authenticated ? '✅' : '❌' }}</span>
                <div class="auth-details">
                  <h3>Authentication Status</h3>
                  <p v-if="teamsStatus.authenticated" class="auth-success">
                    🎉 Successfully connected as <strong>{{ teamsStatus.user }}</strong>
                  </p>
                  <p v-else class="auth-pending">
                    🔐 Connect your Microsoft account to enable Teams automation
                  </p>
                </div>
              </div>
              <button 
                v-if="!teamsStatus.authenticated"
                @click="connectTeams"
                class="auth-button"
                :disabled="servicesStore.loading"
              >
                {{ servicesStore.loading ? '🔄 Connecting...' : '🔗 Connect Microsoft Account' }}
              </button>
            </div>
          </div>

          <div v-if="teamsStatus.authenticated" class="configuration-section">
            <div class="webhook-config">
              <h3>🔗 Incoming Webhook Configuration</h3>
              <p class="config-description">
                Configure your Teams channel webhook URL to enable message automation and responses.
              </p>
              <div class="webhook-form">
                <div class="form-group">
                  <label for="webhook-url">Teams Webhook URL</label>
                  <input 
                    id="webhook-url"
                    v-model="webhookUrl"
                    type="url"
                    placeholder="https://outlook.office.com/webhook/..."
                    class="webhook-input"
                  />
                  <p class="input-help">
                    💡 Get this URL from your Teams channel: Settings → Connectors → Incoming Webhook
                  </p>
                </div>
                <button 
                  @click="configureTeamsWebhook"
                  class="configure-button"
                  :disabled="!webhookUrl || servicesStore.loading"
                >
                  {{ servicesStore.loading ? '🔄 Configuring...' : '⚙️ Configure Webhook' }}
                </button>
              </div>
            </div>

            <div class="config-grid">
              <div class="config-card">
                <h3>🎯 Trigger Actions</h3>
                <p class="config-description">Events that can trigger your automations</p>
                <div class="capability-list">
                  <div v-for="action in servicesStore.getServiceActions('teams')" :key="action.name" class="capability-item">
                    <span class="capability-icon">⚡</span>
                    <div class="capability-info">
                      <h4>{{ action.name.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase()) }}</h4>
                      <p>{{ action.description }}</p>
                    </div>
                  </div>
                </div>
              </div>

              <div class="config-card">
                <h3>⚡ Reaction Actions</h3>
                <p class="config-description">Actions your automations can perform</p>
                <div class="capability-list">
                  <div v-for="reaction in servicesStore.getServiceReactions('teams')" :key="reaction.name" class="capability-item">
                    <span class="capability-icon">🔧</span>
                    <div class="capability-info">
                      <h4>{{ reaction.name.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase()) }}</h4>
                      <p>{{ reaction.description }}</p>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Testing Tab -->
      <div v-if="activeTab === 'testing'" class="tab-panel">
        <div class="testing-dashboard">
          <div class="testing-header">
            <h2 class="testing-title">🧪 Integration Testing</h2>
            <p class="testing-description">Test your service integrations to ensure they work correctly</p>
            <button @click="clearResults" class="clear-button">🗑️ Clear All Results</button>
          </div>

          <!-- GitHub Testing -->
          <div v-if="githubStatus.authenticated" class="test-section">
            <h3 class="test-section-title">🐱 GitHub Tests</h3>
            
            <div class="test-grid">
              <div class="test-card">
                <div class="test-header">
                  <h4>🔗 Webhook Creation</h4>
                  <p>Test creating a GitHub webhook for repository events</p>
                </div>
                <button @click="openGitHubWebhookModal" class="test-button" :disabled="servicesStore.loading">
                  {{ servicesStore.loading ? '🔄 Creating...' : '🔗 Create Test Webhook' }}
                </button>
              </div>

              <div class="test-card">
                <div class="test-header">
                  <h4>📝 Issue Creation</h4>
                  <p>Test creating a GitHub issue with custom parameters</p>
                </div>
                <div class="test-config">
                  <input 
                    v-model="testGitHubIssue.repository" 
                    placeholder="Repository name (e.g., username/repo)" 
                    class="config-input" 
                  />
                  <input 
                    v-model="testGitHubIssue.issue_title" 
                    placeholder="Issue title" 
                    class="config-input" 
                  />
                  <textarea 
                    v-model="testGitHubIssue.issue_body" 
                    placeholder="Issue description and details..." 
                    class="config-textarea"
                  ></textarea>
                </div>
              </div>
            </div>

            <div v-if="githubTestResult" class="test-result success">
              <h4>🐱 GitHub Test Result</h4>
              <pre class="result-output">{{ githubTestResult }}</pre>
            </div>
          </div>

          <!-- Teams Testing -->
          <div v-if="teamsStatus.authenticated" class="test-section">
            <h3 class="test-section-title">💬 Microsoft Teams Tests</h3>
            
            <div class="test-grid">
              <div class="test-card">
                <div class="test-header">
                  <h4>👋 Welcome Message</h4>
                  <p>Send a welcome message to your configured Teams channel</p>
                </div>
                <button @click="sendTeamsWelcome" class="test-button" :disabled="servicesStore.loading">
                  {{ servicesStore.loading ? '🔄 Sending...' : '👋 Send Welcome Message' }}
                </button>
              </div>

              <div class="test-card">
                <div class="test-header">
                  <h4>💬 Custom Message</h4>
                  <p>Send a custom message with different reaction types</p>
                </div>
                <div class="test-config">
                  <textarea 
                    v-model="testTeamsMessageData.message" 
                    placeholder="Enter your test message here..." 
                    class="config-textarea"
                  ></textarea>
                  <select v-model="testTeamsMessageData.reaction_type" class="config-select">
                    <option value="info">ℹ️ Info</option>
                    <option value="success">✅ Success</option>
                    <option value="warning">⚠️ Warning</option>
                    <option value="error">❌ Error</option>
                    <option value="celebration">🎉 Celebration</option>
                    <option value="thinking">🤔 Thinking</option>
                    <option value="robot">🤖 Robot</option>
                  </select>
                </div>
                <button @click="testTeamsMessage" class="test-button" :disabled="servicesStore.loading">
                  {{ servicesStore.loading ? '🔄 Sending...' : '💬 Send Test Message' }}
                </button>
              </div>
            </div>

            <div v-if="teamsTestResult" class="test-result success">
              <h4>💬 Teams Test Result</h4>
              <pre class="result-output">{{ teamsTestResult }}</pre>
            </div>
          </div>

          <div v-if="!githubStatus.authenticated && !teamsStatus.authenticated" class="no-services">
            <div class="no-services-content">
              <span class="no-services-icon">🔗</span>
              <h3>No Services Connected</h3>
              <p>Connect to GitHub or Microsoft Teams to test integrations.</p>
              <div class="no-services-actions">
                <button @click="activeTab = 'github'" class="nav-button">🐱 Connect GitHub</button>
                <button @click="activeTab = 'teams'" class="nav-button">💬 Connect Teams</button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </main>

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
            <p>Creates a webhook in your GitHub repository that will trigger AREA automations when events occur.</p>
            
            <h3>⚠️ Requirements:</h3>
            <ul>
              <li>You must have <strong>admin access</strong> to the repository: <code>{{ webhookRepoOwner || 'owner' }}/{{ webhookRepoName || 'repo' }}</code></li>
              <li>Your GitHub account must be connected (already done ✅)</li>
            </ul>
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
.services-integration {
  min-height: 100vh;
  background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #374151 100%);
  color: #f8fafc;
  padding: 2rem;
}

.integration-header {
  margin-bottom: 2rem;
}

.header-content {
  margin-bottom: 1.5rem;
}

.page-title {
  font-size: 2.5rem;
  font-weight: 800;
  margin: 0 0 0.5rem 0;
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  background-clip: text;
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

.page-description {
  font-size: 1.1rem;
  color: #cbd5e1;
  margin: 0;
}

.quick-status {
  display: flex;
  gap: 1rem;
  flex-wrap: wrap;
}

.status-item {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 1rem 1.5rem;
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 215, 0, 0.2);
  border-radius: 15px;
  transition: all 0.3s ease;
}

.status-item.connected {
  border-color: rgba(34, 197, 94, 0.4);
  background: rgba(34, 197, 94, 0.1);
}

.status-icon {
  font-size: 1.5rem;
}

.status-text {
  font-weight: 600;
  color: #e2e8f0;
}

.status-badge {
  padding: 0.25rem 0.75rem;
  border-radius: 20px;
  font-size: 0.8rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.status-badge.success {
  background: rgba(34, 197, 94, 0.2);
  color: #4ade80;
  border: 1px solid rgba(34, 197, 94, 0.3);
}

.status-badge.warning {
  background: rgba(251, 146, 60, 0.2);
  color: #fb923c;
  border: 1px solid rgba(251, 146, 60, 0.3);
}

.status-user {
  font-size: 0.9rem;
  color: #94a3b8;
  font-style: italic;
}

.integration-tabs {
  display: flex;
  gap: 0.5rem;
  margin-bottom: 2rem;
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 215, 0, 0.2);
  border-radius: 20px;
  padding: 0.5rem;
}

.tab-button {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 1rem 1.5rem;
  background: transparent;
  border: none;
  border-radius: 15px;
  color: #cbd5e1;
  cursor: pointer;
  transition: all 0.3s ease;
  flex: 1;
  justify-content: center;
  font-weight: 500;
}

.tab-button:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #ffd700;
}

.tab-button.active {
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  color: #1a202c;
  font-weight: 700;
}

.tab-icon {
  font-size: 1.2rem;
}

.integration-content {
  animation: fadeIn 0.5s ease-out;
}

.tab-panel {
  min-height: 400px;
}

.overview-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(500px, 1fr));
  gap: 2rem;
  margin-bottom: 3rem;
}

.service-overview {
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 215, 0, 0.2);
  border-radius: 20px;
  padding: 2rem;
  transition: all 0.3s ease;
}

.service-overview:hover {
  transform: translateY(-5px);
  border-color: rgba(255, 215, 0, 0.4);
  box-shadow: 0 20px 40px rgba(255, 215, 0, 0.1);
}

.service-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 1.5rem;
}

.service-info {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.service-icon {
  font-size: 2.5rem;
}

.service-title {
  font-size: 1.5rem;
  font-weight: 700;
  color: #e2e8f0;
  margin: 0 0 0.25rem 0;
}

.service-subtitle {
  color: #94a3b8;
  margin: 0;
}

.service-status {
  padding: 0.5rem 1rem;
  border-radius: 20px;
  font-size: 0.9rem;
  font-weight: 600;
  background: rgba(239, 68, 68, 0.2);
  color: #fca5a5;
  border: 1px solid rgba(239, 68, 68, 0.3);
}

.service-status.connected {
  background: rgba(34, 197, 94, 0.2);
  color: #4ade80;
  border-color: rgba(34, 197, 94, 0.3);
}

.service-features {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1.5rem;
  margin-bottom: 2rem;
}

.feature-section h4 {
  font-size: 1rem;
  font-weight: 600;
  color: #e2e8f0;
  margin: 0 0 0.75rem 0;
}

.feature-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.feature-list li {
  padding: 0.5rem 0;
  color: #cbd5e1;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  font-size: 0.9rem;
}

.feature-list li:last-child {
  border-bottom: none;
}

.service-actions {
  display: flex;
  gap: 1rem;
}

.connect-button {
  flex: 1;
  padding: 1rem 2rem;
  border: none;
  border-radius: 12px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  color: #1a202c;
}

.connect-button.github {
  background: linear-gradient(135deg, #374151 0%, #111827 100%);
  color: #f8fafc;
  border: 1px solid rgba(255, 255, 255, 0.2);
}

.connect-button.teams {
  background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%);
  color: #f8fafc;
}

.connect-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(255, 215, 0, 0.3);
}

.connect-button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none;
}

.manage-button {
  flex: 1;
  padding: 1rem 2rem;
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 215, 0, 0.3);
  border-radius: 12px;
  color: #e2e8f0;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.manage-button:hover {
  background: rgba(255, 215, 0, 0.1);
  border-color: rgba(255, 215, 0, 0.5);
}

.integration-tips {
  margin-top: 3rem;
}

.integration-tips h3 {
  font-size: 1.5rem;
  font-weight: 700;
  color: #e2e8f0;
  margin: 0 0 1.5rem 0;
}

.tips-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 1.5rem;
}

.tip-card {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 215, 0, 0.1);
  border-radius: 15px;
  padding: 1.5rem;
  text-align: center;
}

.tip-icon {
  font-size: 2rem;
  display: block;
  margin-bottom: 1rem;
}

.tip-card h4 {
  font-size: 1.1rem;
  font-weight: 600;
  color: #e2e8f0;
  margin: 0 0 0.5rem 0;
}

.tip-card p {
  color: #94a3b8;
  margin: 0;
  font-size: 0.9rem;
  line-height: 1.5;
}

.service-detail {
  max-width: 1000px;
  margin: 0 auto;
}

.detail-header {
  text-align: center;
  margin-bottom: 3rem;
}

.detail-title {
  font-size: 2rem;
  font-weight: 700;
  color: #e2e8f0;
  margin: 0 0 0.5rem 0;
}

.detail-description {
  color: #94a3b8;
  font-size: 1.1rem;
  margin: 0;
}

.auth-section {
  margin-bottom: 3rem;
}

.auth-card {
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(239, 68, 68, 0.3);
  border-radius: 20px;
  padding: 2rem;
}

.auth-card.authenticated {
  border-color: rgba(34, 197, 94, 0.4);
  background: rgba(34, 197, 94, 0.05);
}

.auth-status {
  display: flex;
  align-items: center;
  gap: 1rem;
  margin-bottom: 1.5rem;
}

.auth-icon {
  font-size: 2rem;
}

.auth-details h3 {
  font-size: 1.2rem;
  font-weight: 600;
  color: #e2e8f0;
  margin: 0 0 0.5rem 0;
}

.auth-success {
  color: #4ade80;
  margin: 0;
}

.auth-pending {
  color: #94a3b8;
  margin: 0;
}

.auth-button {
  padding: 1rem 2rem;
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  border: none;
  border-radius: 12px;
  color: #1a202c;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.auth-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(255, 215, 0, 0.3);
}

.auth-button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none;
}

.configuration-section {
  margin-top: 2rem;
}

.config-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 2rem;
  margin-bottom: 2rem;
}

.config-card {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 215, 0, 0.2);
  border-radius: 15px;
  padding: 1.5rem;
}

.config-card h3 {
  font-size: 1.2rem;
  font-weight: 600;
  color: #e2e8f0;
  margin: 0 0 0.5rem 0;
}

.config-description {
  color: #94a3b8;
  margin: 0 0 1.5rem 0;
  font-size: 0.9rem;
}

.capability-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.capability-item {
  display: flex;
  align-items: flex-start;
  gap: 1rem;
  padding: 1rem;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 10px;
}

.capability-icon {
  font-size: 1.2rem;
  margin-top: 0.1rem;
}

.capability-info h4 {
  font-size: 1rem;
  font-weight: 600;
  color: #e2e8f0;
  margin: 0 0 0.25rem 0;
}

.capability-info p {
  color: #94a3b8;
  margin: 0;
  font-size: 0.9rem;
}

.webhook-section, .webhook-config {
  margin-top: 2rem;
  padding: 2rem;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 215, 0, 0.2);
  border-radius: 15px;
}

.webhook-section h3, .webhook-config h3 {
  font-size: 1.3rem;
  font-weight: 600;
  color: #e2e8f0;
  margin: 0 0 0.5rem 0;
}

.section-description {
  color: #94a3b8;
  margin: 0 0 1.5rem 0;
}

.webhook-form {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.form-group label {
  font-weight: 600;
  color: #e2e8f0;
}

.webhook-input {
  width: 100%;
  padding: 1rem;
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 215, 0, 0.2);
  border-radius: 10px;
  color: #f8fafc;
  font-size: 1rem;
}

.webhook-input:focus {
  outline: none;
  border-color: rgba(255, 215, 0, 0.5);
  box-shadow: 0 0 0 3px rgba(255, 215, 0, 0.1);
}

.input-help {
  font-size: 0.85rem;
  color: #94a3b8;
  margin: 0;
}

.configure-button, .action-button {
  padding: 1rem 2rem;
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  border: none;
  border-radius: 12px;
  color: #1a202c;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.configure-button:hover, .action-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(255, 215, 0, 0.3);
}

.configure-button:disabled, .action-button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none;
}

.testing-dashboard {
  max-width: 1200px;
  margin: 0 auto;
}

.testing-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 3rem;
  flex-wrap: wrap;
  gap: 1rem;
}

.testing-title {
  font-size: 2rem;
  font-weight: 700;
  color: #e2e8f0;
  margin: 0;
}

.testing-description {
  color: #94a3b8;
  margin: 0;
  flex: 1;
}

.clear-button {
  padding: 0.75rem 1.5rem;
  background: rgba(239, 68, 68, 0.2);
  border: 1px solid rgba(239, 68, 68, 0.3);
  border-radius: 10px;
  color: #fca5a5;
  cursor: pointer;
  transition: all 0.3s ease;
}

.clear-button:hover {
  background: rgba(239, 68, 68, 0.3);
}

.test-section {
  margin-bottom: 3rem;
}

.test-section-title {
  font-size: 1.5rem;
  font-weight: 600;
  color: #e2e8f0;
  margin: 0 0 1.5rem 0;
}

.test-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 2rem;
  margin-bottom: 2rem;
}

.test-card {
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 215, 0, 0.2);
  border-radius: 15px;
  padding: 1.5rem;
}

.test-header {
  margin-bottom: 1.5rem;
}

.test-header h4 {
  font-size: 1.1rem;
  font-weight: 600;
  color: #e2e8f0;
  margin: 0 0 0.5rem 0;
}

.test-header p {
  color: #94a3b8;
  margin: 0;
  font-size: 0.9rem;
}

.test-config {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  margin-bottom: 1.5rem;
}

.config-input, .config-textarea, .config-select {
  width: 100%;
  padding: 0.75rem;
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 215, 0, 0.2);
  border-radius: 8px;
  color: #f8fafc;
  font-size: 0.9rem;
}

.config-textarea {
  min-height: 80px;
  resize: vertical;
}

.config-input:focus, .config-textarea:focus, .config-select:focus {
  outline: none;
  border-color: rgba(255, 215, 0, 0.5);
  box-shadow: 0 0 0 3px rgba(255, 215, 0, 0.1);
}

.test-button {
  width: 100%;
  padding: 1rem;
  background: linear-gradient(135deg, #10b981 0%, #059669 100%);
  border: none;
  border-radius: 10px;
  color: #f8fafc;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.test-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(16, 185, 129, 0.3);
}

.test-button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none;
}

.test-result {
  margin-top: 2rem;
  padding: 1.5rem;
  background: rgba(34, 197, 94, 0.1);
  border: 1px solid rgba(34, 197, 94, 0.3);
  border-radius: 15px;
}

.test-result h4 {
  font-size: 1.1rem;
  font-weight: 600;
  color: #4ade80;
  margin: 0 0 1rem 0;
}

.result-output {
  background: rgba(0, 0, 0, 0.3);
  padding: 1rem;
  border-radius: 8px;
  color: #e2e8f0;
  font-family: 'Courier New', monospace;
  font-size: 0.85rem;
  overflow-x: auto;
  white-space: pre-wrap;
  margin: 0;
}

.no-services {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 300px;
}

.no-services-content {
  text-align: center;
  max-width: 400px;
}

.no-services-icon {
  font-size: 4rem;
  display: block;
  margin-bottom: 1rem;
}

.no-services-content h3 {
  font-size: 1.5rem;
  font-weight: 600;
  color: #e2e8f0;
  margin: 0 0 0.5rem 0;
}

.no-services-content p {
  color: #94a3b8;
  margin: 0 0 2rem 0;
}

.no-services-actions {
  display: flex;
  gap: 1rem;
  justify-content: center;
}

.nav-button {
  padding: 1rem 1.5rem;
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 215, 0, 0.3);
  border-radius: 10px;
  color: #e2e8f0;
  cursor: pointer;
  transition: all 0.3s ease;
}

.nav-button:hover {
  background: rgba(255, 215, 0, 0.1);
  border-color: rgba(255, 215, 0, 0.5);
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(20px); }
  to { opacity: 1; transform: translateY(0); }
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
  animation: modalFadeIn 0.2s ease;
}

@keyframes modalFadeIn {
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

.webhook-info ul {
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

/* Responsive Design */
@media (max-width: 768px) {
  .services-integration {
    padding: 1rem;
  }
  
  .page-title {
    font-size: 2rem;
  }
  
  .quick-status {
    flex-direction: column;
  }
  
  .integration-tabs {
    flex-direction: column;
  }
  
  .overview-grid, .config-grid, .test-grid {
    grid-template-columns: 1fr;
  }
  
  .service-features {
    grid-template-columns: 1fr;
  }
  
  .testing-header {
    flex-direction: column;
    align-items: flex-start;
  }
  
  .webhook-form {
    flex-direction: column;
  }
}
</style>
