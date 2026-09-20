<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAreasStore } from '@/stores/areas'
import { useDialog } from '@/composables/useDialog'

const router = useRouter()
const areasStore = useAreasStore()
const { confirm, alert, error } = useDialog()

const searchQuery = ref('')
const selectedStatus = ref('all')

onMounted(async () => {
  await areasStore.fetchAreas()
})

const stats = computed(() => [
  { label: 'Total Areas', value: areasStore.areas.length.toString(), icon: '⚡' },
  { label: 'Active', value: areasStore.activeAreas.length.toString(), icon: '✅' },
  { label: 'Total Runs', value: areasStore.totalRuns.toString(), icon: '🔄' },
  { label: 'Avg Success Rate', value: areasStore.averageSuccessRate + '%', icon: '📊' }
])

const filteredAreas = computed(() => {
  return areasStore.areas.filter(area => {
    const matchesStatus = selectedStatus.value === 'all' || area.status === selectedStatus.value
    return matchesStatus
  })
})

function formatDate(dateString?: string) {
  if (!dateString) return 'Never'
  const date = new Date(dateString)
  return date.toLocaleDateString() + ' at ' + date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
}

function getServiceIcon(serviceName: string): string {
  const icons: Record<string, string> = {
    'github': '🐙',
    'teams': '👥',
    'gmail': '📧',
    'slack': '💬',
    'jira': '📋',
    'notion': '📝',
    'zendesk': '🎫',
    'aws': '☁️',
    'drive': '💾'
  }
  return icons[serviceName.toLowerCase()] || '⚡'
}

function editArea(areaId: number) {
  console.log('Editing area:', areaId)
  router.push(`/dashboard/areas/builder?edit=${areaId}`)
}

async function toggleArea(areaId: number) {
  try {
    await areasStore.toggleAreaStatus(areaId)
  } catch (err) {
    await error('Failed to toggle area status')
  }
}

async function deleteArea(areaId: number) {
  const confirmed = await confirm('Are you sure you want to delete this automation?', 'Delete Area')
  if (!confirmed) {
    return
  }

  try {
    await areasStore.deleteArea(areaId)
  } catch (err) {
    await error('Failed to delete area')
  }
}

function createNewArea() {
  router.push('/dashboard/areas/builder')
}
</script>

<template>
  <div class="areas-dashboard">
    <header class="areas-header">
      <div class="header-content">
        <div class="header-text">
          <h1 class="page-title">Automation Areas</h1>
          <p class="page-subtitle">
            Manage your automation workflows. Create, monitor, and optimize your action-reaction chains.
          </p>
        </div>
        <router-link class="primary-button" :to="{ name: 'area-builder' }">
          <span class="button-icon">⚡</span>
          Create New Area
        </router-link>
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
        <h2 class="section-title">Your Areas</h2>
        <div class="filters">
          <div class="search-box">
            <input
              v-model="searchQuery"
              type="search"
              placeholder="Search areas..."
              class="search-input"
            />
          </div>
          <select v-model="selectedStatus" class="filter-select">
            <option value="all">All Status</option>
            <option value="active">Active</option>
            <option value="paused">Paused</option>
            <option value="inactive">Inactive</option>
          </select>
        </div>
      </div>
    </section>

    <section class="areas-grid">
      <div v-for="area in filteredAreas" :key="area.id" class="area-card">
        <div class="area-header">
          <div class="area-info">
            <h3 class="area-name">{{ area.action }}</h3>
            <span class="area-status" :class="area.status">
              <span class="status-dot"></span>
              {{ area.status }}
            </span>
          </div>
          <div class="area-menu">
            <button @click="editArea(area.id)" class="menu-btn" title="Edit area">✏️</button>
            <button 
              @click="toggleArea(area.id)" 
              class="menu-btn" 
              :title="area.status === 'active' ? 'Pause area' : 'Activate area'"
            >
              {{ area.status === 'active' ? '⏸️' : '▶️' }}
            </button>
            <button @click="deleteArea(area.id)" class="menu-btn danger" title="Delete area">🗑️</button>
          </div>
        </div>

        <p class="area-description">{{ area.reaction }}</p>

        <div class="area-flow">
          <div class="flow-item">
            <div class="flow-icon">{{ getServiceIcon(area.action) }}</div>
            <div class="flow-content">
              <h4 class="flow-title">{{ area.action }}</h4>
              <p class="flow-description">{{ area.action }}</p>
            </div>
          </div>

          <div class="flow-arrow">→</div>

          <div class="flow-item">
            <div class="flow-icon">{{ getServiceIcon(area.reaction) }}</div>
            <div class="flow-content">
              <h4 class="flow-title">{{ area.reaction }}</h4>
              <p class="flow-description">{{ area.reaction }}</p>
            </div>
          </div>
        </div>

        <div class="area-metrics">
          <div class="metric-item">
            <span class="metric-value">{{ area.run_count ?? 0 }}</span>
            <span class="metric-label">Runs</span>
          </div>
          <div class="metric-item">
            <span class="metric-value">{{ area.success_rate ?? 0 }}%</span>
            <span class="metric-label">Success</span>
          </div>
          <div class="metric-item">
            <span class="metric-label">Last run:</span>
            <span class="metric-time">{{ formatDate(area.last_run) }}</span>
          </div>
        </div>

        <div class="area-actions">
          <button @click="editArea(area.id)" class="action-btn primary">
            Edit Area
          </button>
          <button class="action-btn secondary" disabled title="View Logs feature not yet implemented">
            View Logs
          </button>
        </div>
      </div>
    </section>

    <div v-if="filteredAreas.length === 0" class="empty-state">
      <div class="empty-icon">⚡</div>
      <h3>No areas found</h3>
      <p>Try adjusting your search or create your first automation area</p>
      <router-link :to="{ name: 'area-builder' }" class="primary-button">
        Create Your First Area
      </router-link>
    </div>
  </div>
</template>

<style scoped>
.areas-dashboard {
  display: flex;
  flex-direction: column;
  gap: 2rem;
  color: #f8fafc;
}

.areas-header {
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
  text-decoration: none;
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

/* Areas Grid */
.areas-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 1.5rem;
}

.area-card {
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

.area-card:hover {
  transform: translateY(-6px);
  background: rgba(255, 255, 255, 0.12);
  border-color: rgba(255, 215, 0, 0.25);
  box-shadow: 0 20px 50px rgba(255, 215, 0, 0.1);
}

.area-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 1rem;
}

.area-info {
  flex: 1;
}

.area-name {
  font-size: 1.25rem;
  font-weight: 600;
  color: #f8fafc;
  margin: 0 0 0.5rem 0;
}

.area-status {
  display: flex;
  align-items: center;
  gap: 0.4rem;
  padding: 0.3rem 0.75rem;
  border-radius: 999px;
  font-size: 0.8rem;
  font-weight: 600;
  text-transform: capitalize;
}

.area-status.active {
  background: rgba(34, 197, 94, 0.2);
  color: #22c55e;
}

.area-status.paused {
  background: rgba(251, 191, 36, 0.2);
  color: #fbbf24;
}

.area-status.inactive {
  background: rgba(248, 113, 113, 0.2);
  color: #f87171;
}

.status-dot {
  width: 0.5rem;
  height: 0.5rem;
  border-radius: 50%;
  background: currentColor;
}

.area-menu {
  display: flex;
  gap: 0.5rem;
}

.menu-btn {
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 0.5rem;
  padding: 0.4rem;
  font-size: 0.9rem;
  cursor: pointer;
  transition: all 0.3s ease;
  backdrop-filter: blur(10px);
}

.menu-btn:hover {
  background: rgba(255, 255, 255, 0.15);
  border-color: rgba(255, 215, 0, 0.3);
  transform: translateY(-1px);
}

.menu-btn.danger:hover {
  background: rgba(248, 113, 113, 0.2);
  border-color: rgba(248, 113, 113, 0.5);
}

.area-description {
  color: #cbd5e1;
  line-height: 1.6;
  margin: 0;
}

.area-flow {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 0.75rem;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.flow-item {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  flex: 1;
}

.flow-icon {
  font-size: 1.5rem;
  width: 2.5rem;
  height: 2.5rem;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 215, 0, 0.1);
  border-radius: 0.5rem;
}

.flow-content {
  flex: 1;
}

.flow-title {
  font-size: 0.9rem;
  font-weight: 600;
  color: #f8fafc;
  margin: 0 0 0.25rem 0;
}

.flow-description {
  font-size: 0.8rem;
  color: #94a3b8;
  margin: 0;
}

.flow-arrow {
  font-size: 1.5rem;
  color: rgba(255, 215, 0, 0.8);
  font-weight: bold;
}

.area-metrics {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0.75rem;
  margin: 0.5rem 0;
}

.metric-item {
  display: flex;
  flex-direction: column;
  gap: 0.1rem;
  padding: 0.5rem;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 0.5rem;
}

.metric-item:last-child {
  grid-column: 1 / -1;
  flex-direction: row;
  gap: 0.5rem;
  align-items: center;
}

.metric-value {
  font-size: 1.1rem;
  font-weight: 700;
  color: #f8fafc;
}

.metric-label {
  font-size: 0.75rem;
  color: #94a3b8;
  font-weight: 500;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.metric-time {
  font-size: 0.8rem;
  color: #cbd5e1;
  font-weight: 500;
}

.area-actions {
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

.action-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
  transform: none !important;
  background: rgba(100, 100, 100, 0.2) !important;
  border-color: rgba(100, 100, 100, 0.2) !important;
}

/* Empty State */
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
  margin: 0 0 1.5rem 0;
}

/* Responsive Design */
@media (max-width: 1024px) {
  .areas-grid {
    grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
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

  .areas-grid {
    grid-template-columns: 1fr;
  }

  .area-flow {
    flex-direction: column;
  }

  .flow-arrow {
    transform: rotate(90deg);
  }

  .area-metrics {
    grid-template-columns: 1fr;
  }

  .metric-item:last-child {
    grid-column: 1;
  }

  .area-actions {
    flex-direction: column;
  }
}
</style>
