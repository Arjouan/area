<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { api } from '@/services/api'

const loading = ref(false)
const aboutData = ref<any>(null)
const error = ref('')

onMounted(async () => {
  await loadAboutData()
})

async function loadAboutData() {
  try {
    loading.value = true
    error.value = ''
    aboutData.value = await api.system.getAbout()
  } catch (err: any) {
    error.value = err.message || 'Failed to load about data'
    console.error('Failed to load about.json:', err)
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="about-view">
    <header class="about-header">
      <div class="header-content">
        <div class="header-icon">ℹ️</div>
        <div class="header-text">
          <h1 class="page-title">About AREA</h1>
          <p class="page-subtitle">Platform information and available services</p>
        </div>
      </div>
    </header>

    <div v-if="loading" class="loading-state">
      <div class="spinner"></div>
      <p>Loading platform information...</p>
    </div>

    <div v-else-if="error" class="error-state">
      <div class="error-icon">❌</div>
      <h3>Failed to Load Information</h3>
      <p>{{ error }}</p>
      <button class="retry-button" @click="loadAboutData">Try Again</button>
    </div>

    <div v-else-if="aboutData" class="about-content">
      <!-- Platform Info -->
      <section class="info-section">
        <h2 class="section-title">Platform Information</h2>
        <div class="info-grid">
          <div class="info-card">
            <div class="info-icon">🏢</div>
            <div class="info-details">
              <h3>Client Host</h3>
              <p>{{ aboutData.client?.host || 'N/A' }}</p>
            </div>
          </div>
          <div class="info-card">
            <div class="info-icon">🚀</div>
            <div class="info-details">
              <h3>Server Time</h3>
              <p>{{ aboutData.server?.current_time ? new Date(aboutData.server.current_time * 1000).toLocaleString() : 'N/A' }}</p>
            </div>
          </div>
        </div>
      </section>

      <!-- Available Services -->
      <section class="services-section">
        <h2 class="section-title">Available Services ({{ aboutData.server?.services?.length || 0 }})</h2>
        <div class="services-grid">
          <div v-for="service in aboutData.server?.services" :key="service.name" class="service-card">
            <div class="service-header">
              <h3 class="service-name">{{ service.name }}</h3>
            </div>

            <!-- Actions -->
            <div class="service-features">
              <h4 class="feature-title">Actions ({{ service.actions?.length || 0 }})</h4>
              <div v-if="service.actions?.length" class="features-list">
                <div v-for="action in service.actions" :key="action.name" class="feature-item">
                  <span class="feature-icon">⚡</span>
                  <div class="feature-info">
                    <strong>{{ action.name }}</strong>
                    <p>{{ action.description }}</p>
                  </div>
                </div>
              </div>
              <p v-else class="no-features">No actions available</p>
            </div>

            <!-- Reactions -->
            <div class="service-features">
              <h4 class="feature-title">Reactions ({{ service.reactions?.length || 0 }})</h4>
              <div v-if="service.reactions?.length" class="features-list">
                <div v-for="reaction in service.reactions" :key="reaction.name" class="feature-item">
                  <span class="feature-icon">🎯</span>
                  <div class="feature-info">
                    <strong>{{ reaction.name }}</strong>
                    <p>{{ reaction.description }}</p>
                  </div>
                </div>
              </div>
              <p v-else class="no-features">No reactions available</p>
            </div>
          </div>
        </div>
      </section>
    </div>
  </div>
</template>

<style scoped>
.about-view {
  min-height: 100vh;
  color: #f8fafc;
  display: flex;
  flex-direction: column;
  gap: 2rem;
}

.about-header {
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

.loading-state,
.error-state {
  text-align: center;
  padding: 4rem 2rem;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 1.5rem;
  border: 1px solid rgba(255, 255, 255, 0.1);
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

.error-icon {
  font-size: 3rem;
  margin-bottom: 1rem;
}

.error-state h3 {
  color: #f8fafc;
  margin-bottom: 0.5rem;
}

.error-state p {
  color: #94a3b8;
  margin-bottom: 1.5rem;
}

.retry-button {
  padding: 0.75rem 1.5rem;
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  border: none;
  border-radius: 0.75rem;
  color: #1a202c;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.retry-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(255, 215, 0, 0.3);
}

.about-content {
  display: flex;
  flex-direction: column;
  gap: 2rem;
}

.section-title {
  font-size: 1.5rem;
  font-weight: 600;
  color: #f8fafc;
  margin: 0 0 1.5rem 0;
}

.info-section {
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(15px);
  border: 1px solid rgba(255, 255, 255, 0.15);
  border-radius: 1.25rem;
  padding: 2rem;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 1.5rem;
}

.info-card {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1.5rem;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 1rem;
  transition: all 0.3s ease;
}

.info-card:hover {
  background: rgba(255, 255, 255, 0.08);
  border-color: rgba(255, 215, 0, 0.3);
  transform: translateY(-2px);
}

.info-icon {
  font-size: 2rem;
  width: 3rem;
  height: 3rem;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 215, 0, 0.1);
  border-radius: 0.75rem;
  flex-shrink: 0;
}

.info-details h3 {
  font-size: 0.9rem;
  color: #94a3b8;
  margin: 0 0 0.25rem 0;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.info-details p {
  font-size: 1.1rem;
  color: #f8fafc;
  font-weight: 600;
  margin: 0;
}

.services-section {
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(15px);
  border: 1px solid rgba(255, 255, 255, 0.15);
  border-radius: 1.25rem;
  padding: 2rem;
}

.services-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 1.5rem;
}

.service-card {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 1rem;
  padding: 1.5rem;
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
  transition: all 0.3s ease;
}

.service-card:hover {
  background: rgba(255, 255, 255, 0.08);
  border-color: rgba(255, 215, 0, 0.3);
  transform: translateY(-4px);
  box-shadow: 0 10px 30px rgba(255, 215, 0, 0.1);
}

.service-header {
  padding-bottom: 1rem;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.service-name {
  font-size: 1.5rem;
  font-weight: 700;
  color: #f8fafc;
  margin: 0;
  text-transform: capitalize;
}

.service-features {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.feature-title {
  font-size: 1rem;
  font-weight: 600;
  color: #94a3b8;
  margin: 0;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.features-list {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.feature-item {
  display: flex;
  gap: 0.75rem;
  padding: 0.75rem;
  background: rgba(255, 255, 255, 0.03);
  border-radius: 0.5rem;
  border: 1px solid rgba(255, 255, 255, 0.05);
}

.feature-icon {
  font-size: 1.25rem;
  flex-shrink: 0;
}

.feature-info {
  flex: 1;
}

.feature-info strong {
  color: #f8fafc;
  font-size: 0.95rem;
  display: block;
  margin-bottom: 0.25rem;
}

.feature-info p {
  color: #94a3b8;
  font-size: 0.85rem;
  margin: 0;
  line-height: 1.4;
}

.no-features {
  color: #64748b;
  font-style: italic;
  font-size: 0.9rem;
  margin: 0;
}

@media (max-width: 768px) {
  .services-grid {
    grid-template-columns: 1fr;
  }

  .page-title {
    font-size: 2rem;
  }
}
</style>
