<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { useAreasStore } from '@/stores/areas'
import { useServicesStore } from '@/stores/services'

const authStore = useAuthStore()
const areasStore = useAreasStore()
const servicesStore = useServicesStore()
const currentTime = ref(new Date())

const currentUser = computed(() => authStore.currentUser)
const userName = computed(() => currentUser.value?.username || 'User')

const connectedServicesCount = computed(() => {
  let count = 0
  if (servicesStore.isGitHubAuthenticated) count++
  if (servicesStore.isTeamsAuthenticated) count++
  if (servicesStore.isOneDriveAuthenticated) count++
  if (servicesStore.isOutlookAuthenticated) count++
  if (servicesStore.isSteamAuthenticated) count++
  return count
})

const totalServicesAvailable = 6 // GitHub, Teams, OneDrive, Outlook, Steam, Tommorow.io

const healthSignals = computed(() => [
  {
    title: 'Active Areas',
    value: areasStore.activeAreas.length,
    trend: areasStore.activeAreas.length > 0 ? `${areasStore.activeAreas.length} active` : 'Create your first',
    icon: '⚡',
    color: 'from-emerald-500 to-teal-500',
    percentage: areasStore.areas.length === 0 ? 0 : Math.min((areasStore.activeAreas.length / areasStore.areas.length) * 100, 100)
  },
  {
    title: 'Connected Services',
    value: `${connectedServicesCount.value}/${totalServicesAvailable}`,
    trend: connectedServicesCount.value > 0 ? 'Services ready' : 'Connect services',
    icon: '🔌',
    color: 'from-blue-500 to-cyan-500',
    percentage: (connectedServicesCount.value / totalServicesAvailable) * 100
  },
  {
    title: 'Response Time',
    value: '342ms',
    trend: 'Average latency',
    icon: '⚡',
    color: 'from-purple-500 to-pink-500',
    percentage: 78
  },
  {
    title: 'Platform Status',
    value: 'Operational',
    trend: '99.9% uptime',
    icon: '✅',
    color: 'from-green-500 to-emerald-500',
    percentage: 99.9
  }
])

const upcomingTasks = computed(() => {
  const tasks = []
  
  if (areasStore.areas.length === 0) {
    tasks.push({
      id: 'task-1',
      title: 'Create your first automation',
      description: 'Connect services and build your first action → reaction workflow.',
      due: 'Getting started',
      priority: 'high',
      category: 'setup'
    })
  }
  
  if (connectedServicesCount.value === 0) {
    tasks.push({
      id: 'task-2',
      title: 'Connect a service',
      description: 'Visit the Services page to connect GitHub, Teams, OneDrive, Outlook, or Steam.',
      due: 'Recommended',
      priority: 'high',
      category: 'setup'
    })
  }
  
  if (connectedServicesCount.value > 0 && areasStore.areas.length > 0) {
    tasks.push({
      id: 'task-3',
      title: 'Explore more integrations',
      description: 'Check out the About page to see all available actions and reactions.',
      due: 'Optional',
      priority: 'low',
      category: 'enhancement'
    })
  }
  
  return tasks
})

const recentActivity = [
  {
    id: 1,
    type: 'success',
    service: 'Gmail → Slack',
    action: 'New invoice alert sent',
    time: '2 minutes ago',
    details: 'Invoice #INV-2025-001 processed successfully'
  },
  {
    id: 2,
    type: 'warning',
    service: 'GitHub → Jira',
    action: 'Rate limit reached',
    time: '5 minutes ago',
    details: 'Will retry in 15 minutes'
  },
  {
    id: 3,
    type: 'success',
    service: 'Slack → Notion',
    action: 'Meeting notes created',
    time: '12 minutes ago',
    details: 'Daily standup notes added to workspace'
  },
  {
    id: 4,
    type: 'info',
    service: 'Drive → Teams',
    action: 'File shared',
    time: '18 minutes ago',
    details: '3 documents shared with marketing team'
  }
]

const quickActions = [
  { title: 'Create Area', icon: '⚡', action: 'create', color: 'from-yellow-500 to-orange-500' },
  { title: 'View Logs', icon: '📋', action: 'logs', color: 'from-blue-500 to-indigo-500' },
  { title: 'Analytics', icon: '📈', action: 'analytics', color: 'from-green-500 to-emerald-500' },
  { title: 'Settings', icon: '⚙️', action: 'settings', color: 'from-purple-500 to-pink-500' }
]

const automationStats = [
  { label: 'Total Executions', value: '12,847', change: '+18%' },
  { label: 'Active Integrations', value: '47', change: '+3' },
  { label: 'Error Rate', value: '1.3%', change: '-0.7%' },
  { label: 'Avg. Processing', value: '342ms', change: '-12ms' }
]

onMounted(async () => {
  await Promise.all([
    areasStore.fetchAreas(),
    servicesStore.initializeAuthStatus()
  ])
  
  setInterval(() => {
    currentTime.value = new Date()
  }, 60000)
})

function getGreeting() {
  const hour = currentTime.value.getHours()
  if (hour < 12) return 'Good morning'
  if (hour < 18) return 'Good afternoon'
  return 'Good evening'
}

function formatTime() {
  return currentTime.value.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
}

function getPriorityColor(priority: string) {
  switch (priority) {
    case 'high': return 'from-red-500 to-pink-500'
    case 'medium': return 'from-yellow-500 to-orange-500'
    case 'low': return 'from-green-500 to-emerald-500'
    default: return 'from-gray-500 to-slate-500'
  }
}

function getActivityIcon(type: string) {
  switch (type) {
    case 'success': return '✅'
    case 'warning': return '⚠️'
    case 'error': return '❌'
    case 'info': return 'ℹ️'
    default: return '📝'
  }
}

function handleQuickAction(action: string) {
  console.log('Quick action:', action)
}
</script>

<template>
  <div class="modern-dashboard">
    <header class="welcome-header">
      <div class="welcome-content">
        <div class="welcome-text">
          <h1 class="welcome-title">{{ getGreeting() }}, {{ userName }}! 👋</h1>
          <p class="welcome-subtitle">Your automation empire is running smoothly</p>
          <div class="time-display">
            <span class="current-time">{{ formatTime() }}</span>
            <span class="current-date">{{ currentTime.toLocaleDateString() }}</span>
          </div>
        </div>
        <div class="header-actions">
          <div class="quick-stats">
            <div class="quick-stat">
              <span class="stat-label">Uptime</span>
              <span class="stat-value">99.9%</span>
            </div>
            <div class="quick-stat">
              <span class="stat-label">Areas Active</span>
              <span class="stat-value">{{ areasStore.activeAreas.length }}/{{ areasStore.areas.length }}</span>
            </div>
          </div>
        </div>
      </div>
    </header>

    <section class="quick-actions-bar">
      <h2 class="section-title">Quick Actions</h2>
      <div class="actions-grid">
        <button 
          v-for="action in quickActions" 
          :key="action.action"
          @click="handleQuickAction(action.action)"
          class="quick-action-btn"
          :class="`bg-gradient-to-r ${action.color}`"
        >
          <span class="action-icon">{{ action.icon }}</span>
          <span class="action-label">{{ action.title }}</span>
        </button>
      </div>
    </section>

    <div class="dashboard-grid">
      <div class="left-column">
        <section class="metrics-section">
          <h2 class="section-title">
            <span class="title-icon">📊</span>
            Performance Overview
          </h2>
          <div class="metrics-grid">
            <div 
              v-for="signal in healthSignals" 
              :key="signal.title" 
              class="metric-card modern"
            >
              <div class="metric-header">
                <span class="metric-icon">{{ signal.icon }}</span>
                <h3 class="metric-title">{{ signal.title }}</h3>
              </div>
              <div class="metric-value">{{ signal.value }}</div>
              <div class="metric-trend">{{ signal.trend }}</div>
              <div class="metric-progress">
                <div 
                  class="progress-bar" 
                  :class="`bg-gradient-to-r ${signal.color}`"
                  :style="{ width: `${signal.percentage}%` }"
                ></div>
              </div>
            </div>
          </div>
        </section>

        <section class="stats-section">
          <h2 class="section-title">
            <span class="title-icon">⚡</span>
            Automation Statistics
          </h2>
          <div class="stats-grid">
            <div v-for="stat in automationStats" :key="stat.label" class="stat-item">
              <div class="stat-info">
                <span class="stat-label">{{ stat.label }}</span>
                <span class="stat-value">{{ stat.value }}</span>
              </div>
              <span class="stat-change" :class="{ positive: !stat.change.includes('-') }">
                {{ stat.change }}
              </span>
            </div>
          </div>
        </section>
      </div>

      <div class="right-column">
        <section class="activity-section">
          <h2 class="section-title">
            <span class="title-icon">🔄</span>
            Live Activity Feed
            <span class="live-indicator"></span>
          </h2>
          <div class="activity-feed">
            <div 
              v-for="activity in recentActivity" 
              :key="activity.id" 
              class="activity-item"
              :class="activity.type"
            >
              <div class="activity-icon">{{ getActivityIcon(activity.type) }}</div>
              <div class="activity-content">
                <div class="activity-header">
                  <span class="activity-service">{{ activity.service }}</span>
                  <span class="activity-time">{{ activity.time }}</span>
                </div>
                <p class="activity-action">{{ activity.action }}</p>
                <p class="activity-details">{{ activity.details }}</p>
              </div>
            </div>
          </div>
        </section>

        <section class="tasks-section">
          <h2 class="section-title">
            <span class="title-icon">📋</span>
            Upcoming Tasks
          </h2>
          <div class="tasks-list">
            <div 
              v-for="task in upcomingTasks" 
              :key="task.id" 
              class="task-card"
            >
              <div class="task-header">
                <div class="task-priority" :class="`bg-gradient-to-r ${getPriorityColor(task.priority)}`">
                  {{ task.priority.toUpperCase() }}
                </div>
                <span class="task-category">{{ task.category }}</span>
              </div>
              <h3 class="task-title">{{ task.title }}</h3>
              <p class="task-description">{{ task.description }}</p>
              <div class="task-footer">
                <span class="task-due">📅 {{ task.due }}</span>
                <button class="task-action">View Details</button>
              </div>
            </div>
          </div>
        </section>
      </div>
    </div>

    <section class="analytics-section">
      <h2 class="section-title">
        <span class="title-icon">📈</span>
        Automation Insights
      </h2>
      <div class="analytics-grid">
        <div class="chart-card">
          <h3 class="chart-title">Execution Trends</h3>
          <div class="chart-placeholder">
            <div class="chart-bars">
              <div class="bar" style="height: 60%"></div>
              <div class="bar" style="height: 80%"></div>
              <div class="bar" style="height: 45%"></div>
              <div class="bar" style="height: 90%"></div>
              <div class="bar" style="height: 75%"></div>
              <div class="bar" style="height: 95%"></div>
              <div class="bar" style="height: 85%"></div>
            </div>
            <p class="chart-description">Daily automation executions over the past week</p>
          </div>
        </div>
        
        <div class="chart-card">
          <h3 class="chart-title">Service Distribution</h3>
          <div class="chart-placeholder">
            <div class="donut-chart">
              <div class="donut-center">
                <span class="donut-value">47</span>
                <span class="donut-label">Services</span>
              </div>
            </div>
            <p class="chart-description">Most used services in your automations</p>
          </div>
        </div>

        <div class="chart-card">
          <h3 class="chart-title">Response Times</h3>
          <div class="chart-placeholder">
            <div class="line-chart">
              <svg viewBox="0 0 300 150" class="chart-svg">
                <polyline
                  points="0,100 50,80 100,60 150,45 200,50 250,30 300,35"
                  fill="none"
                  stroke="url(#gradient)"
                  stroke-width="3"
                />
                <defs>
                  <linearGradient id="gradient" x1="0%" y1="0%" x2="100%" y2="0%">
                    <stop offset="0%" style="stop-color:#ffd700;stop-opacity:1" />
                    <stop offset="100%" style="stop-color:#ff6b6b;stop-opacity:1" />
                  </linearGradient>
                </defs>
              </svg>
            </div>
            <p class="chart-description">Average response times improving over time</p>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.modern-dashboard {
  min-height: 100vh;
  background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #374151 100%);
  padding: 2rem;
  animation: fadeIn 0.6s ease-out;
}

.welcome-header {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 215, 0, 0.2);
  border-radius: 20px;
  padding: 2rem;
  margin-bottom: 2rem;
  position: relative;
  overflow: hidden;
}

.welcome-header::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 2px;
  background: linear-gradient(90deg, #ffd700 0%, #ff6b6b 50%, #ffd700 100%);
  background-size: 200% 100%;
  animation: shimmer 3s infinite;
}

.welcome-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 2rem;
}

.welcome-title {
  font-size: 2.5rem;
  font-weight: 700;
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  background-clip: text;
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  margin-bottom: 0.5rem;
}

.welcome-subtitle {
  color: #cbd5e1;
  font-size: 1.2rem;
  margin-bottom: 1rem;
}

.time-display {
  display: flex;
  gap: 1rem;
  align-items: center;
}

.current-time {
  font-size: 1.5rem;
  font-weight: 600;
  color: #ffd700;
  font-family: 'Monaco', monospace;
}

.current-date {
  color: #94a3b8;
  font-size: 1rem;
}

.quick-stats {
  display: flex;
  gap: 2rem;
}

.quick-stat {
  text-align: center;
}

.stat-label {
  display: block;
  color: #94a3b8;
  font-size: 0.9rem;
  margin-bottom: 0.25rem;
}

.stat-value {
  display: block;
  color: #ffd700;
  font-size: 1.8rem;
  font-weight: 700;
}

.quick-actions-bar {
  margin-bottom: 2rem;
}

.section-title {
  color: #e2e8f0;
  font-size: 1.5rem;
  font-weight: 600;
  margin-bottom: 1rem;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.title-icon {
  font-size: 1.2rem;
}

.actions-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
}

.quick-action-btn {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 215, 0, 0.3);
  border-radius: 15px;
  padding: 1.5rem;
  color: white;
  cursor: pointer;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  gap: 1rem;
  font-size: 1.1rem;
  font-weight: 500;
}

.quick-action-btn:hover {
  transform: translateY(-3px);
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
  border-color: rgba(255, 215, 0, 0.6);
}

.action-icon {
  font-size: 1.5rem;
}

.dashboard-grid {
  display: grid;
  grid-template-columns: 1fr 400px;
  gap: 2rem;
  margin-bottom: 2rem;
}

.left-column, .right-column {
  display: flex;
  flex-direction: column;
  gap: 2rem;
}

.metrics-section {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 215, 0, 0.2);
  border-radius: 20px;
  padding: 2rem;
}

.metrics-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 1.5rem;
}

.metric-card.modern {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 215, 0, 0.1);
  border-radius: 15px;
  padding: 1.5rem;
  transition: all 0.3s ease;
}

.metric-card.modern:hover {
  transform: translateY(-2px);
  border-color: rgba(255, 215, 0, 0.3);
}

.metric-header {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 1rem;
}

.metric-icon {
  font-size: 1.5rem;
}

.metric-title {
  color: #e2e8f0;
  font-size: 1rem;
  font-weight: 500;
}

.metric-value {
  font-size: 2rem;
  font-weight: 700;
  color: #ffd700;
  margin-bottom: 0.5rem;
}

.metric-trend {
  color: #94a3b8;
  font-size: 0.9rem;
  margin-bottom: 1rem;
}

.metric-progress {
  height: 4px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 2px;
  overflow: hidden;
}

.progress-bar {
  height: 100%;
  transition: width 0.3s ease;
}

.stats-section {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 215, 0, 0.2);
  border-radius: 20px;
  padding: 2rem;
}

.stats-grid {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.stat-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1rem;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 10px;
  border: 1px solid rgba(255, 215, 0, 0.1);
}

.stat-info {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.stat-label {
  color: #94a3b8;
  font-size: 0.9rem;
}

.stat-value {
  color: #e2e8f0;
  font-size: 1.2rem;
  font-weight: 600;
}

.stat-change {
  color: #ff6b6b;
  font-size: 0.9rem;
  font-weight: 500;
}

.stat-change.positive {
  color: #10b981;
}

.activity-section {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 215, 0, 0.2);
  border-radius: 20px;
  padding: 2rem;
  height: fit-content;
}

.live-indicator {
  width: 8px;
  height: 8px;
  background: #10b981;
  border-radius: 50%;
  animation: pulse 2s infinite;
  margin-left: 0.5rem;
}

.activity-feed {
  max-height: 400px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.activity-item {
  display: flex;
  gap: 1rem;
  padding: 1rem;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 10px;
  border-left: 3px solid #ffd700;
  transition: all 0.3s ease;
}

.activity-item:hover {
  background: rgba(255, 255, 255, 0.1);
}

.activity-item.success {
  border-left-color: #10b981;
}

.activity-item.warning {
  border-left-color: #f59e0b;
}

.activity-item.error {
  border-left-color: #ef4444;
}

.activity-icon {
  font-size: 1.2rem;
  width: 24px;
  text-align: center;
}

.activity-content {
  flex: 1;
}

.activity-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.5rem;
}

.activity-service {
  color: #ffd700;
  font-weight: 600;
  font-size: 0.9rem;
}

.activity-time {
  color: #94a3b8;
  font-size: 0.8rem;
}

.activity-action {
  color: #e2e8f0;
  font-size: 0.9rem;
  margin-bottom: 0.25rem;
}

.activity-details {
  color: #94a3b8;
  font-size: 0.8rem;
}

.tasks-section {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 215, 0, 0.2);
  border-radius: 20px;
  padding: 2rem;
}

.tasks-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.task-card {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 215, 0, 0.1);
  border-radius: 10px;
  padding: 1.5rem;
  transition: all 0.3s ease;
}

.task-card:hover {
  transform: translateY(-2px);
  border-color: rgba(255, 215, 0, 0.3);
}

.task-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.task-priority {
  padding: 0.25rem 0.75rem;
  border-radius: 15px;
  font-size: 0.7rem;
  font-weight: 600;
  color: white;
}

.task-category {
  color: #94a3b8;
  font-size: 0.8rem;
}

.task-title {
  color: #e2e8f0;
  font-size: 1.1rem;
  font-weight: 600;
  margin-bottom: 0.5rem;
}

.task-description {
  color: #94a3b8;
  font-size: 0.9rem;
  margin-bottom: 1rem;
}

.task-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.task-due {
  color: #94a3b8;
  font-size: 0.8rem;
}

.task-action {
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  border: none;
  border-radius: 8px;
  padding: 0.5rem 1rem;
  color: white;
  font-size: 0.8rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
}

.task-action:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 8px rgba(255, 215, 0, 0.3);
}

/* Analytics Section */
.analytics-section {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 215, 0, 0.2);
  border-radius: 20px;
  padding: 2rem;
}

.analytics-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 2rem;
}

.chart-card {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 215, 0, 0.1);
  border-radius: 15px;
  padding: 1.5rem;
  transition: all 0.3s ease;
}

.chart-card:hover {
  transform: translateY(-2px);
  border-color: rgba(255, 215, 0, 0.3);
}

.chart-title {
  color: #e2e8f0;
  font-size: 1.1rem;
  font-weight: 600;
  margin-bottom: 1rem;
}

.chart-placeholder {
  height: 200px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
}

.chart-bars {
  display: flex;
  align-items: end;
  gap: 8px;
  height: 120px;
  margin-bottom: 1rem;
}

.bar {
  width: 20px;
  background: linear-gradient(to top, #ffd700 0%, #ff6b6b 100%);
  border-radius: 4px 4px 0 0;
  transition: all 0.3s ease;
}

.bar:hover {
  opacity: 0.8;
  transform: scaleY(1.1);
}

.donut-chart {
  width: 120px;
  height: 120px;
  border-radius: 50%;
  background: conic-gradient(
    #ffd700 0deg 120deg,
    #ff6b6b 120deg 240deg,
    #10b981 240deg 360deg
  );
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  margin-bottom: 1rem;
}

.donut-chart::before {
  content: '';
  width: 80px;
  height: 80px;
  background: rgba(15, 23, 42, 0.9);
  border-radius: 50%;
  position: absolute;
}

.donut-center {
  display: flex;
  flex-direction: column;
  align-items: center;
  z-index: 1;
}

.donut-value {
  font-size: 1.5rem;
  font-weight: 700;
  color: #ffd700;
}

.donut-label {
  font-size: 0.8rem;
  color: #94a3b8;
}

.line-chart {
  width: 100%;
  height: 120px;
  margin-bottom: 1rem;
}

.chart-svg {
  width: 100%;
  height: 100%;
}

.chart-description {
  color: #94a3b8;
  font-size: 0.9rem;
  text-align: center;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(20px); }
  to { opacity: 1; transform: translateY(0); }
}

@keyframes shimmer {
  0% { background-position: -200% 0; }
  100% { background-position: 200% 0; }
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

/* Responsive */
@media (max-width: 1200px) {
  .dashboard-grid {
    grid-template-columns: 1fr;
  }
  
  .right-column {
    order: -1;
  }
}

@media (max-width: 768px) {
  .modern-dashboard {
    padding: 1rem;
  }
  
  .welcome-content {
    flex-direction: column;
    text-align: center;
  }
  
  .welcome-title {
    font-size: 2rem;
  }
  
  .actions-grid {
    grid-template-columns: 1fr;
  }
  
  .metrics-grid {
    grid-template-columns: 1fr;
  }
  
  .analytics-grid {
    grid-template-columns: 1fr;
  }
  
  .quick-stats {
    justify-content: center;
  }
}

.activity-feed::-webkit-scrollbar {
  width: 4px;
}

.activity-feed::-webkit-scrollbar-track {
  background: rgba(255, 255, 255, 0.1);
  border-radius: 2px;
}

.activity-feed::-webkit-scrollbar-thumb {
  background: rgba(255, 215, 0, 0.5);
  border-radius: 2px;
}

.activity-feed::-webkit-scrollbar-thumb:hover {
  background: rgba(255, 215, 0, 0.7);
}
</style>
