<script setup lang="ts">
import { reactive, ref, computed, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { useAreasStore } from '@/stores/areas'
import { useServicesStore } from '@/stores/services'
import api from '@/services/api'
import { useDialog } from '@/composables/useDialog'

const authStore = useAuthStore()
const areasStore = useAreasStore()
const servicesStore = useServicesStore()
const { confirm } = useDialog()

const currentUser = computed(() => authStore.currentUser)

const profileForm = reactive({
  fullName: '',
  email: '',
  password: '',
  jobTitle: 'Automation Engineer',
  company: '',
  timezone: 'Europe/Paris',
  language: 'en',
  notifications: true,
  bio: '',
  website: '',
  location: '',
  phone: ''
})

const confirmPassword = ref('')
const initialLoading = ref(true)
const saving = ref(false)
const successMessage = ref<string | null>(null)
const errorMessage = ref<string | null>(null)

const stats = computed(() => ({
  areasCreated: areasStore.areas.length,
  automationsRun: areasStore.totalRuns,
  servicesConnected: connectedServicesCount.value,
  uptime: '99.8%',
  joinDate: 'March 2024',
  lastActive: 'Just now'
}))

const connectedServicesCount = computed(() => {
  let count = 0
  if (currentUser.value?.github_user_token) count++
  if (currentUser.value?.microsoft_user_token) count++
  if (currentUser.value?.steam_id) count++
  return count
})

onMounted(async () => {
  try {
    initialLoading.value = true

    await areasStore.fetchAreas()
    
    if (currentUser.value) {
      profileForm.fullName = currentUser.value.username
      profileForm.email = currentUser.value.email
    }
  } catch (error) {
    console.error('Failed to load data:', error)
  } finally {
    initialLoading.value = false
  }
})

const activeTab = ref('profile')
const isUploading = ref(false)
const profileImage = ref('/api/placeholder/120/120')
const showPasswordModal = ref(false)

const tabs = [
  { id: 'profile', label: 'Profile', icon: '👤', description: 'Personal information' },
  { id: 'preferences', label: 'Preferences', icon: '⚙️', description: 'App settings' },
  { id: 'security', label: 'Security', icon: '🛡️', description: 'Privacy & access' },
  { id: 'activity', label: 'Activity', icon: '📊', description: 'Usage statistics' }
]

const recentActivity = [
  { action: 'Created automation', details: 'Slack → Email notifications', time: '2 hours ago', type: 'success' },
  { action: 'Connected service', details: 'Google Drive integration', time: '1 day ago', type: 'info' },
  { action: 'Updated profile', details: 'Changed job title', time: '3 days ago', type: 'info' },
  { action: 'Security alert', details: 'New login from Chrome', time: '1 week ago', type: 'warning' }
]

const achievements = computed(() => [
  { title: 'Automation Master', description: '50+ areas created', icon: '🏆', unlocked: stats.value.areasCreated >= 50 },
  { title: 'Service Explorer', description: '20+ services connected', icon: '🔌', unlocked: stats.value.servicesConnected >= 20 },
  { title: 'Power User', description: '10k+ automations run', icon: '⚡', unlocked: stats.value.automationsRun >= 10000 },
  { title: 'Early Adopter', description: 'Using AREA automation', icon: '🤝', unlocked: true }
])

const getGradeFromStats = computed(() => {
  const totalScore = stats.value.areasCreated + Math.floor(stats.value.automationsRun / 100) + (stats.value.servicesConnected * 5)
  if (totalScore > 150) return { level: 'Expert', color: 'from-yellow-400 to-orange-500', progress: 95 }
  if (totalScore > 100) return { level: 'Advanced', color: 'from-blue-400 to-purple-500', progress: 75 }
  if (totalScore > 50) return { level: 'Intermediate', color: 'from-green-400 to-blue-500', progress: 50 }
  return { level: 'Beginner', color: 'from-gray-400 to-gray-600', progress: 25 }
})

function showSuccess(message: string) {
  successMessage.value = message
  setTimeout(() => { successMessage.value = null }, 5000)
}

function showError(message: string) {
  errorMessage.value = message
  setTimeout(() => { errorMessage.value = null }, 5000)
}

async function saveProfile() {
  if (!currentUser.value) return
  
  try {
    saving.value = true
    
    await api.users.updateUser(currentUser.value.id, {
      username: profileForm.fullName,
      email: profileForm.email
    })

    await authStore.updateProfile({
      username: profileForm.fullName,
      email: profileForm.email
    })
    
    showSuccess('Profile updated successfully! 🎉')
  } catch (error: any) {
    console.error('Failed to update profile:', error)
    showError(error.message || 'Failed to update profile')
  } finally {
    saving.value = false
  }
}

async function changePassword() {
  if (!currentUser.value) return
  
  if (!profileForm.password || profileForm.password !== confirmPassword.value) {
    showError('Passwords do not match')
    return
  }
  
  try {
    saving.value = true
    
    await api.users.updateUser(currentUser.value.id, {
      password: profileForm.password
    })
    
    profileForm.password = ''
    confirmPassword.value = ''
    showPasswordModal.value = false
    
    showSuccess('Password changed successfully! 🔒')
  } catch (error: any) {
    console.error('Failed to change password:', error)
    showError(error.message || 'Failed to change password')
  } finally {
    saving.value = false
  }
}

function handleImageUpload() {
  isUploading.value = true
  setTimeout(() => {
    isUploading.value = false
    showSuccess('Profile image upload feature coming soon!')
  }, 1000)
}

function exportData() {
  showSuccess('Exporting your data... This feature is coming soon!')
}

async function deleteAccount() {
  if (!currentUser.value) return
  
  const confirmed = await confirm('⚠️ Are you sure you want to delete your account? This action cannot be undone and all your automations will be lost.', 'Delete Account')
  if (confirmed) {
    try {
      await api.users.deleteUser(currentUser.value.id)
      await authStore.logout()
      showSuccess('Account deleted successfully')
    } catch (error: any) {
      console.error('Failed to delete account:', error)
      showError(error.message || 'Failed to delete account')
    }
  }
}
</script>

<template>
  <div class="modern-profile">
    <header class="profile-header">
      <div class="header-background">
        <div class="bg-pattern"></div>
        <div class="floating-elements">
          <div class="floating-orb orb-1"></div>
          <div class="floating-orb orb-2"></div>
          <div class="floating-orb orb-3"></div>
        </div>
      </div>
      
      <div class="header-content">
        <div class="avatar-section">
          <div class="avatar-container">
            <div class="avatar-wrapper">
              <img :src="profileImage" alt="Profile" class="avatar-image" />
              <div class="avatar-status"></div>
              <button @click="handleImageUpload" class="avatar-upload" :class="{ 'uploading': isUploading }">
                <span v-if="!isUploading">📷</span>
                <span v-else class="spinner">⏳</span>
              </button>
            </div>
            <div class="user-level">
              <div class="level-badge" :class="`bg-gradient-to-r ${getGradeFromStats.color}`">
                {{ getGradeFromStats.level }}
              </div>
              <div class="level-progress">
                <div class="progress-bar" :style="{ width: `${getGradeFromStats.progress}%` }"></div>
              </div>
            </div>
          </div>
        </div>

        <div class="user-info">
          <h1 class="user-name">{{ profileForm.fullName || 'User' }}</h1>
          <p class="user-title">{{ getGradeFromStats.level }} User</p>
          <p class="user-company">{{ currentUser?.email }}</p>
          <div class="user-meta">
            <span class="meta-item">
              <span class="meta-icon">�</span>
              {{ profileForm.email }}
            </span>
            <span class="meta-item">
              <span class="meta-icon">🗓️</span>
              Joined {{ stats.joinDate }}
            </span>
            <span class="meta-item">
              <span class="meta-icon">🟢</span>
              {{ stats.lastActive }}
            </span>
          </div>
        </div>

        <div class="quick-stats">
          <div class="stat-card">
            <div class="stat-icon">⚡</div>
            <div class="stat-content">
              <div class="stat-value">{{ stats.areasCreated }}</div>
              <div class="stat-label">Areas Created</div>
            </div>
          </div>
          <div class="stat-card">
            <div class="stat-icon">🔄</div>
            <div class="stat-content">
              <div class="stat-value">{{ stats.automationsRun.toLocaleString() }}</div>
              <div class="stat-label">Automations Run</div>
            </div>
          </div>
          <div class="stat-card">
            <div class="stat-icon">🔌</div>
            <div class="stat-content">
              <div class="stat-value">{{ stats.servicesConnected }}</div>
              <div class="stat-label">Services Connected</div>
            </div>
          </div>
          <div class="stat-card">
            <div class="stat-icon">📈</div>
            <div class="stat-content">
              <div class="stat-value">{{ stats.uptime }}</div>
              <div class="stat-label">Uptime</div>
            </div>
          </div>
        </div>
      </div>
    </header>

    <nav class="tab-navigation">
      <div class="tab-container">
        <button
          v-for="tab in tabs"
          :key="tab.id"
          @click="activeTab = tab.id"
          class="tab-button"
          :class="{ 'tab-button--active': activeTab === tab.id }"
        >
          <span class="tab-icon">{{ tab.icon }}</span>
          <div class="tab-content">
            <span class="tab-label">{{ tab.label }}</span>
            <span class="tab-description">{{ tab.description }}</span>
          </div>
        </button>
      </div>
    </nav>

    <main class="tab-content">
      <div v-if="activeTab === 'profile'" class="content-panel">
        <div class="panel-grid">
          <section class="info-card">
            <div class="card-header">
              <h2 class="card-title">Personal Information</h2>
              <p class="card-description">Update your basic profile details</p>
            </div>
            <form @submit.prevent="saveProfile" class="form-grid">
              <div class="form-group">
                <label class="form-label">Full Name</label>
                <input 
                  v-model="profileForm.fullName" 
                  type="text" 
                  class="form-input"
                  placeholder="Enter your full name"
                  required 
                />
              </div>
              <div class="form-group">
                <label class="form-label">Email Address</label>
                <input 
                  v-model="profileForm.email" 
                  type="email" 
                  class="form-input"
                  placeholder="your.email@example.com"
                  required 
                />
              </div>
              <div class="form-group">
                <label class="form-label">Job Title</label>
                <input 
                  v-model="profileForm.jobTitle" 
                  type="text" 
                  class="form-input"
                  placeholder="Your professional title"
                />
              </div>
              <div class="form-group">
                <label class="form-label">Company</label>
                <input 
                  v-model="profileForm.company" 
                  type="text" 
                  class="form-input"
                  placeholder="Your company name"
                />
              </div>
              <div class="form-group">
                <label class="form-label">Website</label>
                <input 
                  v-model="profileForm.website" 
                  type="url" 
                  class="form-input"
                  placeholder="https://yourwebsite.com"
                />
              </div>
              <div class="form-group">
                <label class="form-label">Phone</label>
                <input 
                  v-model="profileForm.phone" 
                  type="tel" 
                  class="form-input"
                  placeholder="+1 (555) 123-4567"
                />
              </div>
              <div class="form-group span-2">
                <label class="form-label">Bio</label>
                <textarea 
                  v-model="profileForm.bio" 
                  class="form-textarea"
                  placeholder="Tell us about yourself..."
                  rows="4"
                ></textarea>
              </div>
            </form>
          </section>

          <section class="achievements-card">
            <div class="card-header">
              <h2 class="card-title">Achievements</h2>
              <p class="card-description">Your automation milestones</p>
            </div>
            <div class="achievements-grid">
              <div 
                v-for="achievement in achievements" 
                :key="achievement.title"
                class="achievement-item"
                :class="{ 'achievement-item--unlocked': achievement.unlocked }"
              >
                <div class="achievement-icon">{{ achievement.icon }}</div>
                <div class="achievement-content">
                  <h3 class="achievement-title">{{ achievement.title }}</h3>
                  <p class="achievement-description">{{ achievement.description }}</p>
                </div>
                <div class="achievement-status">
                  <span v-if="achievement.unlocked" class="status-badge unlocked">✓</span>
                  <span v-else class="status-badge locked">🔒</span>
                </div>
              </div>
            </div>
          </section>
        </div>
      </div>

      <div v-if="activeTab === 'preferences'" class="content-panel">
        <section class="info-card">
          <div class="card-header">
            <h2 class="card-title">App Preferences</h2>
            <p class="card-description">Customize your automation experience</p>
          </div>
          <div class="form-grid">
            <div class="form-group">
              <label class="form-label">Timezone</label>
              <select v-model="profileForm.timezone" class="form-select">
                <option value="Europe/Paris">Europe/Paris (CET)</option>
                <option value="America/New_York">America/New_York (EST)</option>
                <option value="America/Los_Angeles">America/Los_Angeles (PST)</option>
                <option value="Asia/Tokyo">Asia/Tokyo (JST)</option>
                <option value="Australia/Sydney">Australia/Sydney (AEDT)</option>
              </select>
            </div>
            <div class="form-group">
              <label class="form-label">Language</label>
              <select v-model="profileForm.language" class="form-select">
                <option value="en">English</option>
                <option value="fr">Français</option>
                <option value="es">Español</option>
                <option value="de">Deutsch</option>
                <option value="ja">日本語</option>
              </select>
            </div>
            <div class="form-group span-2">
              <div class="toggle-group">
                <label class="toggle-item">
                  <input v-model="profileForm.notifications" type="checkbox" class="toggle-input" />
                  <span class="toggle-slider"></span>
                  <div class="toggle-content">
                    <span class="toggle-label">Email Notifications</span>
                    <span class="toggle-description">Receive digest emails for failed automations</span>
                  </div>
                </label>
              </div>
            </div>
          </div>
        </section>
      </div>

      <div v-if="activeTab === 'activity'" class="content-panel">
        <section class="info-card">
          <div class="card-header">
            <h2 class="card-title">Recent Activity</h2>
            <p class="card-description">Your latest actions and events</p>
          </div>
          <div class="activity-feed">
            <div 
              v-for="activity in recentActivity" 
              :key="activity.action + activity.time"
              class="activity-item"
              :class="`activity-item--${activity.type}`"
            >
              <div class="activity-icon"></div>
              <div class="activity-content">
                <div class="activity-header">
                  <h3 class="activity-action">{{ activity.action }}</h3>
                  <span class="activity-time">{{ activity.time }}</span>
                </div>
                <p class="activity-details">{{ activity.details }}</p>
              </div>
            </div>
          </div>
        </section>
      </div>

      <div v-if="activeTab === 'security'" class="content-panel">
        <section class="info-card">
          <div class="card-header">
            <h2 class="card-title">Security & Privacy</h2>
            <p class="card-description">Manage your account security</p>
          </div>
          <div class="security-grid">
            <div class="security-item">
              <div class="security-icon">🔐</div>
              <div class="security-content">
                <h3 class="security-title">Change Password</h3>
                <p class="security-description">Update your account password</p>
              </div>
              <button @click="showPasswordModal = true" class="security-action">Change</button>
            </div>
            <div class="security-item">
              <div class="security-icon">📱</div>
              <div class="security-content">
                <h3 class="security-title">Two-Factor Authentication</h3>
                <p class="security-description">Add an extra layer of security (Coming Soon)</p>
              </div>
              <button class="security-action" disabled>Enable</button>
            </div>
            <div class="security-item">
              <div class="security-icon">📥</div>
              <div class="security-content">
                <h3 class="security-title">Export Data</h3>
                <p class="security-description">Download your automation data</p>
              </div>
              <button @click="exportData" class="security-action">Export</button>
            </div>
            <div class="security-item danger">
              <div class="security-icon">🗑️</div>
              <div class="security-content">
                <h3 class="security-title">Delete Account</h3>
                <p class="security-description">Permanently remove your account</p>
              </div>
              <button @click="deleteAccount" class="security-action danger">Delete</button>
            </div>
          </div>
        </section>
      </div>

      <div class="save-section" v-if="activeTab === 'profile' || activeTab === 'preferences'">
        <button @click="saveProfile" class="save-button" :disabled="saving">
          <span class="save-icon">💾</span>
          <span>{{ saving ? 'Saving...' : 'Save Changes' }}</span>
        </button>
      </div>
    </main>

    <!-- Password Change Modal -->
    <transition name="modal">
      <div v-if="showPasswordModal" class="modal-overlay" @click.self="showPasswordModal = false">
        <div class="modal-content">
          <div class="modal-header">
            <h2 class="modal-title">Change Password</h2>
            <button @click="showPasswordModal = false" class="modal-close">×</button>
          </div>
          <div class="modal-body">
            <div class="form-group">
              <label class="form-label">New Password</label>
              <input
                v-model="profileForm.password"
                type="password"
                class="form-input"
                placeholder="Enter new password"
                @keyup.enter="changePassword"
              />
            </div>
            <div class="form-group">
              <label class="form-label">Confirm Password</label>
              <input
                v-model="confirmPassword"
                type="password"
                class="form-input"
                placeholder="Confirm new password"
                @keyup.enter="changePassword"
              />
            </div>
          </div>
          <div class="modal-footer">
            <button @click="showPasswordModal = false" class="modal-button secondary">
              Cancel
            </button>
            <button 
              @click="changePassword" 
              class="modal-button primary"
              :disabled="saving || !profileForm.password || profileForm.password !== confirmPassword"
            >
              {{ saving ? 'Changing...' : 'Change Password' }}
            </button>
          </div>
        </div>
      </div>
    </transition>

    <!-- Success/Error Notifications -->
    <transition name="notification">
      <div v-if="successMessage" class="notification success-notification">
        <span class="notification-icon">✅</span>
        <span class="notification-text">{{ successMessage }}</span>
        <button class="notification-close" @click="successMessage = null">×</button>
      </div>
    </transition>

    <transition name="notification">
      <div v-if="errorMessage" class="notification error-notification">
        <span class="notification-icon">❌</span>
        <span class="notification-text">{{ errorMessage }}</span>
        <button class="notification-close" @click="errorMessage = null">×</button>
      </div>
    </transition>
  </div>
</template>

<style scoped>
.modern-profile {
  min-height: 100vh;
  background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #374151 100%);
  color: #f8fafc;
  animation: fadeIn 0.6s ease-out;
}

.profile-header {
  position: relative;
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 215, 0, 0.2);
  border-radius: 24px;
  margin-bottom: 2rem;
  overflow: hidden;
}

.header-background {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  overflow: hidden;
}

.bg-pattern {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: linear-gradient(
    45deg,
    rgba(255, 215, 0, 0.1) 0%,
    transparent 25%,
    transparent 75%,
    rgba(255, 107, 107, 0.1) 100%
  );
  background-size: 60px 60px;
}

.floating-elements {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
}

.floating-orb {
  position: absolute;
  border-radius: 50%;
  background: linear-gradient(135deg, #ffd700, #ff6b6b);
  opacity: 0.1;
  animation: float 8s ease-in-out infinite;
}

.orb-1 {
  width: 100px;
  height: 100px;
  top: 20%;
  left: 10%;
  animation-delay: 0s;
}

.orb-2 {
  width: 80px;
  height: 80px;
  top: 60%;
  right: 15%;
  animation-delay: 3s;
}

.orb-3 {
  width: 60px;
  height: 60px;
  top: 30%;
  right: 40%;
  animation-delay: 6s;
}

.header-content {
  position: relative;
  z-index: 10;
  display: grid;
  grid-template-columns: auto 1fr auto;
  gap: 3rem;
  padding: 3rem;
  align-items: center;
}

.avatar-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 1rem;
}

.avatar-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 1rem;
}

.avatar-wrapper {
  position: relative;
  width: 120px;
  height: 120px;
}

.avatar-image {
  width: 100%;
  height: 100%;
  border-radius: 20px;
  border: 3px solid rgba(255, 215, 0, 0.5);
  object-fit: cover;
  transition: all 0.3s ease;
}

.avatar-image:hover {
  transform: scale(1.05);
  border-color: rgba(255, 215, 0, 0.8);
}

.avatar-status {
  position: absolute;
  bottom: 8px;
  right: 8px;
  width: 20px;
  height: 20px;
  background: #10b981;
  border: 3px solid #0f172a;
  border-radius: 50%;
  animation: pulse 2s infinite;
}

.avatar-upload {
  position: absolute;
  top: -10px;
  right: -10px;
  width: 40px;
  height: 40px;
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  border: none;
  border-radius: 50%;
  color: #1a202c;
  font-size: 1.2rem;
  cursor: pointer;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 15px rgba(255, 215, 0, 0.3);
}

.avatar-upload:hover {
  transform: scale(1.1);
  box-shadow: 0 6px 20px rgba(255, 215, 0, 0.4);
}

.avatar-upload.uploading {
  animation: spin 1s linear infinite;
}

.user-level {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.5rem;
}

.level-badge {
  padding: 0.5rem 1rem;
  border-radius: 20px;
  font-size: 0.8rem;
  font-weight: 700;
  color: white;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.level-progress {
  width: 80px;
  height: 4px;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 2px;
  overflow: hidden;
}

.progress-bar {
  height: 100%;
  background: linear-gradient(90deg, #ffd700, #ff6b6b);
  transition: width 0.3s ease;
  border-radius: 2px;
}

.user-info {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.user-name {
  font-size: 2.5rem;
  font-weight: 800;
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  background-clip: text;
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  margin: 0;
}

.user-title {
  font-size: 1.2rem;
  color: #e2e8f0;
  font-weight: 600;
  margin: 0;
}

.user-company {
  font-size: 1rem;
  color: #94a3b8;
  margin: 0;
}

.user-meta {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  margin-top: 1rem;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.9rem;
  color: #cbd5e1;
}

.meta-icon {
  font-size: 1rem;
}

.quick-stats {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 1rem;
}

.stat-card {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 215, 0, 0.2);
  border-radius: 15px;
  padding: 1.5rem;
  display: flex;
  align-items: center;
  gap: 1rem;
  transition: all 0.3s ease;
}

.stat-card:hover {
  transform: translateY(-2px);
  border-color: rgba(255, 215, 0, 0.4);
  box-shadow: 0 8px 25px rgba(255, 215, 0, 0.2);
}

.stat-icon {
  font-size: 2rem;
  width: 50px;
  text-align: center;
}

.stat-content {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.stat-value {
  font-size: 1.5rem;
  font-weight: 700;
  color: #ffd700;
}

.stat-label {
  font-size: 0.8rem;
  color: #94a3b8;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.tab-navigation {
  margin-bottom: 2rem;
}

.tab-container {
  display: flex;
  gap: 0.5rem;
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 215, 0, 0.2);
  border-radius: 20px;
  padding: 0.5rem;
}

.tab-button {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem 1.5rem;
  background: transparent;
  border: none;
  border-radius: 15px;
  color: #cbd5e1;
  cursor: pointer;
  transition: all 0.3s ease;
  flex: 1;
}

.tab-button:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #ffd700;
}

.tab-button--active {
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  color: #1a202c;
  font-weight: 700;
}

.tab-icon {
  font-size: 1.2rem;
}

.tab-content {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.tab-label {
  font-size: 0.9rem;
  font-weight: 600;
}

.tab-description {
  font-size: 0.75rem;
  opacity: 0.8;
}

.content-panel {
  animation: slideIn 0.3s ease-out;
}

.panel-grid {
  display: grid;
  grid-template-columns: 1fr 400px;
  gap: 2rem;
}

.info-card {
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 215, 0, 0.2);
  border-radius: 20px;
  padding: 2rem;
}

.achievements-card {
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 215, 0, 0.2);
  border-radius: 20px;
  padding: 2rem;
}

.card-header {
  margin-bottom: 2rem;
  padding-bottom: 1rem;
  border-bottom: 1px solid rgba(255, 215, 0, 0.2);
}

.card-title {
  font-size: 1.5rem;
  font-weight: 700;
  color: #e2e8f0;
  margin: 0 0 0.5rem 0;
}

.card-description {
  color: #94a3b8;
  margin: 0;
}

.form-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1.5rem;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.form-group.span-2 {
  grid-column: span 2;
}

.form-label {
  font-size: 0.9rem;
  font-weight: 600;
  color: #e2e8f0;
}

.form-input,
.form-select,
.form-textarea {
  padding: 0.75rem 1rem;
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 215, 0, 0.2);
  border-radius: 10px;
  color: #f8fafc;
  font-size: 0.9rem;
  transition: all 0.3s ease;
}

.form-input:focus,
.form-select:focus,
.form-textarea:focus {
  outline: none;
  border-color: rgba(255, 215, 0, 0.5);
  box-shadow: 0 0 0 3px rgba(255, 215, 0, 0.1);
}

.form-textarea {
  resize: vertical;
  min-height: 100px;
}

.toggle-group {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.toggle-item {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 215, 0, 0.1);
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.toggle-item:hover {
  background: rgba(255, 255, 255, 0.1);
  border-color: rgba(255, 215, 0, 0.3);
}

.toggle-input {
  display: none;
}

.toggle-slider {
  position: relative;
  width: 50px;
  height: 28px;
  background: rgba(255, 255, 255, 0.2);
  border: 1px solid rgba(255, 215, 0, 0.2);
  border-radius: 28px;
  transition: all 0.3s ease;
}

.toggle-slider::before {
  content: '';
  position: absolute;
  top: 3px;
  left: 3px;
  width: 20px;
  height: 20px;
  background: #f8fafc;
  border-radius: 50%;
  transition: all 0.3s ease;
}

.toggle-input:checked + .toggle-slider {
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  border-color: rgba(255, 215, 0, 0.5);
}

.toggle-input:checked + .toggle-slider::before {
  transform: translateX(22px);
  background: #1a202c;
}

.toggle-content {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.toggle-label {
  font-size: 0.9rem;
  font-weight: 600;
  color: #e2e8f0;
}

.toggle-description {
  font-size: 0.8rem;
  color: #94a3b8;
}

.achievements-grid {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.achievement-item {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 215, 0, 0.1);
  border-radius: 10px;
  transition: all 0.3s ease;
  opacity: 0.6;
}

.achievement-item--unlocked {
  opacity: 1;
  border-color: rgba(255, 215, 0, 0.3);
}

.achievement-item:hover {
  background: rgba(255, 255, 255, 0.1);
}

.achievement-icon {
  font-size: 2rem;
  width: 50px;
  text-align: center;
}

.achievement-content {
  flex: 1;
}

.achievement-title {
  font-size: 1rem;
  font-weight: 600;
  color: #e2e8f0;
  margin: 0 0 0.25rem 0;
}

.achievement-description {
  font-size: 0.8rem;
  color: #94a3b8;
  margin: 0;
}

.status-badge {
  padding: 0.5rem;
  border-radius: 50%;
  font-size: 0.8rem;
}

.status-badge.unlocked {
  background: linear-gradient(135deg, #10b981, #059669);
  color: white;
}

.status-badge.locked {
  background: rgba(255, 255, 255, 0.1);
  color: #6b7280;
}

.activity-feed {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.activity-item {
  display: flex;
  gap: 1rem;
  padding: 1rem;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 215, 0, 0.1);
  border-radius: 10px;
  border-left: 4px solid #ffd700;
  transition: all 0.3s ease;
}

.activity-item--success {
  border-left-color: #10b981;
}

.activity-item--warning {
  border-left-color: #f59e0b;
}

.activity-item--info {
  border-left-color: #3b82f6;
}

.activity-item:hover {
  background: rgba(255, 255, 255, 0.1);
}

.activity-icon {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: #ffd700;
  margin-top: 0.5rem;
  flex-shrink: 0;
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

.activity-action {
  font-size: 1rem;
  font-weight: 600;
  color: #e2e8f0;
  margin: 0;
}

.activity-time {
  font-size: 0.8rem;
  color: #94a3b8;
}

.activity-details {
  font-size: 0.9rem;
  color: #cbd5e1;
  margin: 0;
}

.security-grid {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.security-item {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1.5rem;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 215, 0, 0.1);
  border-radius: 10px;
  transition: all 0.3s ease;
}

.security-item:hover {
  background: rgba(255, 255, 255, 0.1);
}

.security-item.danger {
  border-color: rgba(239, 68, 68, 0.3);
}

.security-icon {
  font-size: 1.5rem;
  width: 40px;
  text-align: center;
}

.security-content {
  flex: 1;
}

.security-title {
  font-size: 1rem;
  font-weight: 600;
  color: #e2e8f0;
  margin: 0 0 0.25rem 0;
}

.security-description {
  font-size: 0.8rem;
  color: #94a3b8;
  margin: 0;
}

.security-action {
  padding: 0.5rem 1rem;
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 215, 0, 0.2);
  border-radius: 8px;
  color: #f8fafc;
  cursor: pointer;
  transition: all 0.3s ease;
  font-size: 0.8rem;
  font-weight: 500;
}

.security-action:hover {
  background: rgba(255, 255, 255, 0.15);
  border-color: rgba(255, 215, 0, 0.4);
}

.security-action:disabled {
  opacity: 0.5;
  cursor: not-allowed;
  transform: none !important;
  background: rgba(100, 100, 100, 0.2);
  border-color: rgba(100, 100, 100, 0.2);
}

.security-action.danger {
  background: rgba(239, 68, 68, 0.2);
  border-color: rgba(239, 68, 68, 0.4);
  color: #fca5a5;
}

.security-action.danger:hover {
  background: rgba(239, 68, 68, 0.3);
}

.save-section {
  margin-top: 2rem;
  text-align: center;
}

.save-button {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  padding: 1rem 2rem;
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  border: none;
  border-radius: 12px;
  color: #1a202c;
  font-size: 1rem;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 4px 15px rgba(255, 215, 0, 0.3);
}

.save-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(255, 215, 0, 0.4);
}

.save-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
  transform: none !important;
}

.save-icon {
  font-size: 1.2rem;
}

/* Modal Styles */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.75);
  backdrop-filter: blur(8px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 2rem;
}

.modal-content {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 215, 0, 0.3);
  border-radius: 20px;
  width: 100%;
  max-width: 500px;
  max-height: 90vh;
  overflow: auto;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 2rem 2rem 1rem 2rem;
  border-bottom: 1px solid rgba(255, 215, 0, 0.2);
}

.modal-title {
  font-size: 1.5rem;
  font-weight: 700;
  color: #e2e8f0;
  margin: 0;
}

.modal-close {
  background: none;
  border: none;
  font-size: 2rem;
  color: #94a3b8;
  cursor: pointer;
  line-height: 1;
  padding: 0;
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 8px;
  transition: all 0.3s ease;
}

.modal-close:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #f8fafc;
}

.modal-body {
  padding: 2rem;
}

.modal-footer {
  display: flex;
  gap: 1rem;
  justify-content: flex-end;
  padding: 1rem 2rem 2rem 2rem;
  border-top: 1px solid rgba(255, 215, 0, 0.2);
}

.modal-button {
  padding: 0.75rem 1.5rem;
  border-radius: 10px;
  font-size: 0.9rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  border: none;
}

.modal-button.primary {
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  color: #1a202c;
  box-shadow: 0 4px 15px rgba(255, 215, 0, 0.3);
}

.modal-button.primary:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(255, 215, 0, 0.4);
}

.modal-button.primary:disabled {
  opacity: 0.5;
  cursor: not-allowed;
  transform: none !important;
}

.modal-button.secondary {
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 215, 0, 0.2);
  color: #f8fafc;
}

.modal-button.secondary:hover {
  background: rgba(255, 255, 255, 0.15);
}

/* Notification Styles */
.notification {
  position: fixed;
  top: 2rem;
  right: 2rem;
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem 1.5rem;
  border-radius: 12px;
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.3);
  z-index: 2000;
  max-width: 400px;
  backdrop-filter: blur(20px);
}

.success-notification {
  background: rgba(34, 197, 94, 0.2);
  border: 1px solid rgba(34, 197, 94, 0.4);
  color: #22c55e;
}

.error-notification {
  background: rgba(239, 68, 68, 0.2);
  border: 1px solid rgba(239, 68, 68, 0.4);
  color: #ef4444;
}

.notification-icon {
  font-size: 1.5rem;
  flex-shrink: 0;
}

.notification-text {
  flex: 1;
  font-size: 0.95rem;
  font-weight: 600;
  color: #f8fafc;
}

.notification-close {
  background: none;
  border: none;
  color: #f8fafc;
  font-size: 1.5rem;
  line-height: 1;
  cursor: pointer;
  padding: 0;
  opacity: 0.7;
  transition: opacity 0.3s ease;
  width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.notification-close:hover {
  opacity: 1;
}

/* Animations */
.modal-enter-active,
.modal-leave-active {
  transition: all 0.3s ease;
}

.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}

.modal-enter-from .modal-content,
.modal-leave-to .modal-content {
  transform: scale(0.9) translateY(-20px);
}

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

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(20px); }
  to { opacity: 1; transform: translateY(0); }
}

@keyframes slideIn {
  from { opacity: 0; transform: translateX(20px); }
  to { opacity: 1; transform: translateX(0); }
}

@keyframes float {
  0%, 100% { transform: translateY(0px) rotate(0deg); }
  50% { transform: translateY(-20px) rotate(180deg); }
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

/* Responsive */
@media (max-width: 1200px) {
  .header-content {
    grid-template-columns: 1fr;
    gap: 2rem;
    text-align: center;
  }
  
  .panel-grid {
    grid-template-columns: 1fr;
  }
  
  .quick-stats {
    grid-template-columns: repeat(4, 1fr);
  }
}

@media (max-width: 768px) {
  .modern-profile {
    padding: 1rem;
  }
  
  .header-content {
    padding: 2rem;
  }
  
  .form-grid {
    grid-template-columns: 1fr;
  }
  
  .form-group.span-2 {
    grid-column: span 1;
  }
  
  .tab-container {
    flex-direction: column;
  }
  
  .quick-stats {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .user-name {
    font-size: 2rem;
  }
}

@media (max-width: 480px) {
  .quick-stats {
    grid-template-columns: 1fr;
  }
  
  .tab-button {
    padding: 0.75rem 1rem;
  }
  
  .header-content {
    padding: 1.5rem;
  }
  
  .info-card,
  .achievements-card {
    padding: 1.5rem;
  }
}
</style>
