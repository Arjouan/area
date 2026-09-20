<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()

const loading = ref(false)
const errorMessage = ref('')
const successMessage = ref('')
const tomorrowioStatus = ref({
  configured: true,
  apiKey: 'Configured globally by system',
  webhookUrl: 'Configured globally by system'
})

onMounted(async () => {
  // TomorrowIO doesn't require user authentication
})

function goToServices() {
  router.push('/dashboard/services')
}
</script>

<template>
  <div class="tomorrowio-settings">
    <header class="settings-header">
      <div class="header-content">
        <div class="header-icon">🌤️</div>
        <div class="header-text">
          <h1 class="page-title">Tomorrow.io Settings</h1>
          <p class="page-subtitle">Weather alerts and forecasting automation</p>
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
      <h2 class="section-title">Service Status</h2>
      <div class="status-card">
        <div class="status-connected">
          <div class="status-icon">✅</div>
          <div class="status-info">
            <h3>Tomorrow.io is Ready</h3>
            <p>Weather monitoring is configured and ready to use</p>
            <p class="api-key-status">🔑 Global API configuration by system</p>
          </div>
        </div>
      </div>
    </section>

    <!-- Service Information -->
    <section class="settings-section">
      <h2 class="section-title">About Tomorrow.io Integration</h2>
      <div class="info-card">
        <div class="info-content">
          <div class="info-icon">ℹ️</div>
          <h3>Automated Weather Monitoring</h3>
          <p class="info-text">
            Tomorrow.io integration is configured globally by your system administrator. 
            You can use it in your automations without any setup!
          </p>
          <div class="feature-list">
            <div class="feature-item">
              <span class="feature-icon">✅</span>
              <span>Real-time weather alerts for any city</span>
            </div>
            <div class="feature-item">
              <span class="feature-icon">✅</span>
              <span>Rain detection and precipitation tracking</span>
            </div>
            <div class="feature-item">
              <span class="feature-icon">✅</span>
              <span>Webhook-based instant notifications</span>
            </div>
            <div class="feature-item">
              <span class="feature-icon">✅</span>
              <span>Location-based weather monitoring</span>
            </div>
          </div>
          <p class="info-note">
            💡 Just create an automation with Tomorrow.io actions and specify your city. The system will handle the rest!
          </p>
        </div>
      </div>
    </section>

    <!-- How to Use -->
    <section class="settings-section">
      <h2 class="section-title">How to Use</h2>
      <div class="usage-card">
        <div class="usage-step">
          <div class="step-number">1</div>
          <div class="step-content">
            <h4>Create an Automation</h4>
            <p>Go to the Areas page and create a new automation</p>
          </div>
        </div>
        <div class="usage-step">
          <div class="step-number">2</div>
          <div class="step-content">
            <h4>Select Tomorrow.io Action</h4>
            <p>Choose "Rain detected in city" or other weather triggers</p>
          </div>
        </div>
        <div class="usage-step">
          <div class="step-number">3</div>
          <div class="step-content">
            <h4>Configure City</h4>
            <p>Enter the city name you want to monitor (e.g., "Paris", "New York")</p>
          </div>
        </div>
        <div class="usage-step">
          <div class="step-number">4</div>
          <div class="step-content">
            <h4>Add Reactions</h4>
            <p>Choose what should happen when rain is detected (send email, Teams message, etc.)</p>
          </div>
        </div>
      </div>
    </section>

    <!-- Available Triggers -->
    <section class="settings-section">
      <h2 class="section-title">Available Weather Triggers</h2>
      <div class="triggers-grid">
        <div class="trigger-card">
          <div class="trigger-icon">🌧️</div>
          <div class="trigger-content">
            <h3>Rain Detected</h3>
            <p>Triggered when precipitation is detected in your specified city</p>
            <span class="trigger-badge">Real-time</span>
          </div>
        </div>
        <div class="trigger-card">
          <div class="trigger-icon">🌤️</div>
          <div class="trigger-content">
            <h3>Weather Changes</h3>
            <p>Monitor temperature, wind, and other weather conditions</p>
            <span class="trigger-badge">Coming Soon</span>
          </div>
        </div>
        <div class="trigger-card">
          <div class="trigger-icon">⚠️</div>
          <div class="trigger-content">
            <h3>Severe Weather</h3>
            <p>Get alerts for storms, high winds, or extreme conditions</p>
            <span class="trigger-badge">Coming Soon</span>
          </div>
        </div>
      </div>
    </section>

    <!-- Quick Actions -->
    <section class="settings-section">
      <h2 class="section-title">Quick Actions</h2>
      <div class="actions-grid">
        <button class="action-card" @click="router.push('/dashboard/areas/new')">
          <div class="action-icon">➕</div>
          <div class="action-content">
            <h3>Create Weather Automation</h3>
            <p>Set up a new automation with weather triggers</p>
          </div>
        </button>
        <button class="action-card" @click="router.push('/dashboard/areas')">
          <div class="action-icon">📋</div>
          <div class="action-content">
            <h3>View My Automations</h3>
            <p>Manage your existing weather automations</p>
          </div>
        </button>
        <button class="action-card" @click="goToServices">
          <div class="action-icon">🔗</div>
          <div class="action-content">
            <h3>Browse Services</h3>
            <p>Explore other integrations and services</p>
          </div>
        </button>
      </div>
    </section>
  </div>
</template>

<style scoped>
.tomorrowio-settings {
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
  background: rgba(59, 130, 246, 0.1);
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

.status-connected {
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

.api-key-status {
  margin-top: 0.5rem;
  padding: 0.5rem 1rem;
  background: rgba(34, 197, 94, 0.2);
  border-radius: 0.5rem;
  display: inline-block;
}

.info-card {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.info-content {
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

.info-content h3 {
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
  background: rgba(59, 130, 246, 0.1);
  border: 1px solid rgba(59, 130, 246, 0.3);
  border-radius: 0.75rem;
  color: #60a5fa;
  font-size: 0.95rem;
}

.usage-card {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.usage-step {
  display: flex;
  align-items: flex-start;
  gap: 1.5rem;
  padding: 1.5rem;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 1rem;
}

.step-number {
  width: 2.5rem;
  height: 2.5rem;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #3b82f6 0%, #8b5cf6 100%);
  border-radius: 50%;
  font-size: 1.25rem;
  font-weight: 700;
  color: white;
  flex-shrink: 0;
}

.step-content h4 {
  font-size: 1.1rem;
  color: #f8fafc;
  margin: 0 0 0.5rem 0;
}

.step-content p {
  font-size: 0.95rem;
  color: #cbd5e1;
  margin: 0;
}

.triggers-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 1rem;
}

.trigger-card {
  padding: 1.5rem;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 1rem;
  transition: all 0.3s ease;
}

.trigger-card:hover {
  background: rgba(255, 255, 255, 0.1);
  border-color: rgba(59, 130, 246, 0.3);
  transform: translateY(-2px);
}

.trigger-icon {
  font-size: 2.5rem;
  margin-bottom: 1rem;
}

.trigger-content h3 {
  font-size: 1.1rem;
  color: #f8fafc;
  margin: 0 0 0.5rem 0;
}

.trigger-content p {
  font-size: 0.9rem;
  color: #cbd5e1;
  margin: 0 0 0.75rem 0;
}

.trigger-badge {
  display: inline-block;
  padding: 0.25rem 0.75rem;
  background: rgba(34, 197, 94, 0.2);
  border: 1px solid rgba(34, 197, 94, 0.5);
  border-radius: 0.5rem;
  font-size: 0.75rem;
  font-weight: 600;
  color: #22c55e;
}

.trigger-badge:contains("Coming Soon") {
  background: rgba(156, 163, 175, 0.2);
  border-color: rgba(156, 163, 175, 0.5);
  color: #9ca3af;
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
  border-color: rgba(59, 130, 246, 0.3);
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
</style>
