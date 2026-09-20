<script setup lang="ts">
import { reactive, ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAreasStore, type AreaCreateData } from '@/stores/areas'
import { useDialog } from '@/composables/useDialog'

const router = useRouter()
const route = useRoute()
const areasStore = useAreasStore()
const { alert, error, success } = useDialog()

const editAreaId = ref<number | null>(null)
const isEditMode = computed(() => editAreaId.value !== null)

onMounted(async () => {
  const editParam = route.query.edit
  if (editParam) {
    editAreaId.value = parseInt(editParam as string, 10)

    try {
      const area = await areasStore.fetchArea(editAreaId.value)
      if (!area) {
        await alert('Area not found')
        router.push('/dashboard/areas')
        return
      }

      const [actionService, actionName] = area.action.split('/')
      actionForm.service = actionService || ''
      actionForm.action = area.action || ''
      actionForm.parameters = area.action_config || {}

      const [reactionService, reactionName] = area.reaction.split('/')
      reactionForm.service = reactionService || ''
      reactionForm.reaction = area.reaction || ''
      reactionForm.parameters = area.reaction_config || {}

      areaName.value = `Edit: ${area.action} → ${area.reaction}`
      areaDescription.value = 'Editing existing automation'

    } catch (err) {
      console.error('Failed to load area:', err)
      await error('Failed to load area for editing')
      router.push('/dashboard/areas')
    }
  }
})

type Step = 'select-action' | 'configure-action' | 'select-reaction' | 'configure-reaction' | 'review'

const currentStep = ref<Step>('select-action')
const areaName = ref('')
const areaDescription = ref('')

const actionForm = reactive({
  service: '',
  action: '',
  parameters: {} as Record<string, any>,
})

const reactionForm = reactive({
  service: '',
  reaction: '',
  parameters: {} as Record<string, any>,
})

const availableServices = [
  { id: 'github', name: 'GitHub', icon: '🐱', category: 'Development' },
  { id: 'microsoft-teams', name: 'Microsoft Teams', icon: '💬', category: 'Communication' },
  { id: 'onedrive', name: 'OneDrive', icon: '☁️', category: 'Productivity' },
  { id: 'outlook', name: 'Outlook', icon: '📧', category: 'Productivity' },
  { id: 'steam', name: 'Steam', icon: '🎮', category: 'Entertainment' },
  { id: 'tomorrowio', name: 'Tomorrow.io', icon: '🌤️', category: 'Weather' }
]

const actionTriggers = {
  'github': [
    { id: 'github_new_push', name: 'New Push to Repository', description: '✅ WORKING - Webhook fully implemented. Triggers when code is pushed to repository.' }
  ],
  'microsoft-teams': [
    { id: 'message_received', name: 'Message Received', description: '❌ Not implemented - no webhook handler in backend' }
  ],
  'onedrive': [
    { id: 'onedrive_new_file', name: 'New File Uploaded', description: '✅ WORKING - Fully implemented with webhook. Subscription created automatically.' }
  ],
  'outlook': [
    { id: 'email_received', name: 'Email Received', description: '✅ WORKING - Fully implemented with webhook. Subscription created automatically.' },
    { id: 'email_sent', name: 'Email Sent', description: '✅ WORKING - Fully implemented with webhook. Subscription created automatically.' }
  ],
  'steam': [
    { id: 'steam_new_game', name: 'New Game Added', description: '✅ WORKING - Triggers when a new game is added to library (polling)' },
    { id: 'steam_started_playing', name: 'Started Playing Game', description: '✅ WORKING - Triggers when user starts playing a game (polling)' },
    { id: 'steam_stopped_playing', name: 'Stopped Playing Game', description: '✅ WORKING - Triggers when user stops playing a game (polling)' },
    { id: 'steam_status_changed', name: 'Online Status Changed', description: '✅ WORKING - Triggers when user online status changes (polling)' }
  ],
  'tomorrowio': [
    { id: 'is_raining', name: 'Rain Detected in City', description: '✅ WORKING - Webhook triggers when rain is detected in specified city. Requires city_name parameter.' }
  ]
}

const reactionActions = {
  'github': [
    { id: 'github_open_issue', name: 'Create Issue', description: '✅ WORKING - Creates an issue in your GitHub repository. Requires: repo_owner, repo_name, title, body parameters.' },
    { id: 'create_branch', name: 'Create Branch', description: '✅ WORKING - Creates a new branch in your GitHub repository. Requires: owner, repo, branch, from_branch parameters.' },
    { id: 'update_file', name: 'Update File', description: '✅ WORKING - Updates a file in your GitHub repository. Requires: owner, repo, path, content, message, branch parameters.' },
    { id: 'watch_repository', name: 'Watch Repository', description: '✅ WORKING - Subscribe/watch a GitHub repository. Requires: owner, repo parameters.' }
  ],
  'microsoft-teams': [
    { id: 'teams_new_message', name: 'Send Message', description: '✅ WORKING - Sends message to Teams webhook with variable support' }
  ],
  'onedrive': [
    { id: 'create_onedrive_file', name: 'Create File', description: '✅ WORKING - Creates a new file in OneDrive. Requires: file_name, folder_path, content parameters.' }
  ],
  'outlook': [
    { id: 'send_outlook_email', name: 'Send Email', description: '✅ WORKING - Sends an email via Outlook with customizable recipients, subject, and body' }
  ],
  'steam': [
    { id: 'not_implemented', name: 'Not Available', description: '❌ Steam reactions not implemented in backend' }
  ],
  'tomorrowio': [
    { id: 'not_implemented', name: 'Not Available', description: '❌ Tomorrow.io reactions not implemented in backend' }
  ]
}

const steps = [
  { id: 'select-action', title: 'Choose Action', subtitle: 'Select the trigger service', icon: '🎯' },
  { id: 'configure-action', title: 'Configure Action', subtitle: 'Set up action parameters', icon: '⚙️' },
  { id: 'select-reaction', title: 'Choose Reaction', subtitle: 'Select the response service', icon: '🚀' },
  { id: 'configure-reaction', title: 'Configure Reaction', subtitle: 'Set up reaction parameters', icon: '🔧' },
  { id: 'review', title: 'Review & Publish', subtitle: 'Finalize your automation', icon: '✨' }
]

const currentStepIndex = computed(() => {
  return steps.findIndex(step => step.id === currentStep.value)
})

const progress = computed(() => {
  return ((currentStepIndex.value + 1) / steps.length) * 100
})

const canProceedFromSelectAction = computed(() => {
  return actionForm.service !== ''
})

const canProceedFromConfigureAction = computed(() => {
  return actionForm.action !== ''
})

const canProceedFromSelectReaction = computed(() => {
  return reactionForm.service !== ''
})

const canProceedFromConfigureReaction = computed(() => {
  return reactionForm.reaction !== ''
})

const canProceed = computed(() => {
  switch (currentStep.value) {
    case 'select-action':
      return canProceedFromSelectAction.value
    case 'configure-action':
      return canProceedFromConfigureAction.value
    case 'select-reaction':
      return canProceedFromSelectReaction.value
    case 'configure-reaction':
      return canProceedFromConfigureReaction.value
    case 'review':
      return areaName.value.trim() !== '' && areaDescription.value.trim() !== ''
    default:
      return true
  }
})

function goTo(step: Step) {
  currentStep.value = step
}

function next() {
  if (!canProceed.value) {
    return
  }

  const order: Step[] = ['select-action', 'configure-action', 'select-reaction', 'configure-reaction', 'review']
  const index = order.indexOf(currentStep.value)
  if (index < order.length - 1) {
    currentStep.value = order[index + 1]
  }
}

function previous() {
  const order: Step[] = ['select-action', 'configure-action', 'select-reaction', 'configure-reaction', 'review']
  const index = order.indexOf(currentStep.value)
  if (index > 0) {
    currentStep.value = order[index - 1]
  }
}

function selectService(serviceId: string, type: 'action' | 'reaction') {
  if (type === 'action') {
    actionForm.service = serviceId
    actionForm.action = ''
  } else {
    reactionForm.service = serviceId
    reactionForm.reaction = ''
  }
}

function selectTrigger(triggerId: string) {
  actionForm.action = triggerId
}

function selectReaction(reactionId: string) {
  reactionForm.reaction = reactionId
}

async function submitArea() {
  if (!areaName.value.trim() && !isEditMode.value) {
    await alert('Please enter a name for your area')
    return
  }

  if (reactionForm.reaction === 'teams_new_message') {
    if (!reactionForm.parameters.webhook_url) {
      await alert('⚠️ Teams message requires a Webhook URL')
      return
    }
    if (!reactionForm.parameters.message) {
      await alert('⚠️ Teams message requires a Message Template')
      return
    }
  }

  if (reactionForm.reaction === 'github_open_issue') {
    if (!reactionForm.parameters.title) {
      await alert('⚠️ GitHub issue requires a Title')
      return
    }
    if (!reactionForm.parameters.body) {
      await alert('⚠️ GitHub issue requires a Body')
      return
    }
  }

  if (reactionForm.reaction === 'create_branch') {
    if (!reactionForm.parameters.owner || !reactionForm.parameters.repo) {
      await alert('⚠️ Create branch requires Owner and Repository')
      return
    }
    if (!reactionForm.parameters.branch) {
      await alert('⚠️ Create branch requires a Branch name')
      return
    }
  }

  if (reactionForm.reaction === 'update_file') {
    if (!reactionForm.parameters.owner || !reactionForm.parameters.repo) {
      await alert('⚠️ Update file requires Owner and Repository')
      return
    }
    if (!reactionForm.parameters.path) {
      await alert('⚠️ Update file requires a File path')
      return
    }
    if (!reactionForm.parameters.content) {
      await alert('⚠️ Update file requires Content')
      return
    }
  }

  if (reactionForm.reaction === 'watch_repository') {
    if (!reactionForm.parameters.owner || !reactionForm.parameters.repo) {
      await alert('⚠️ Watch repository requires Owner and Repository')
      return
    }
  }

  if (reactionForm.reaction === 'create_onedrive_file') {
    if (!reactionForm.parameters.file_name) {
      await alert('⚠️ OneDrive file creation requires a File name')
      return
    }
    if (!reactionForm.parameters.content) {
      await alert('⚠️ OneDrive file creation requires Content')
      return
    }
  }

  if (reactionForm.reaction === 'send_outlook_email') {
    if (!reactionForm.parameters.to_recipients_text) {
      await alert('⚠️ Outlook email requires at least one recipient')
      return
    }
    if (!reactionForm.parameters.subject) {
      await alert('⚠️ Outlook email requires a Subject')
      return
    }
    if (!reactionForm.parameters.body) {
      await alert('⚠️ Outlook email requires a Body')
      return
    }
  }

  try {
    const reactionConfig = { ...reactionForm.parameters }
    
    if (reactionForm.reaction === 'send_outlook_email' && reactionConfig.to_recipients_text) {

      const recipients = reactionConfig.to_recipients_text
        .split(/[\n,]+/)
        .map((email: string) => email.trim())
        .filter((email: string) => email.length > 0)
      
      reactionConfig.to_recipients = recipients
      delete reactionConfig.to_recipients_text
      
      if (!reactionConfig.body_type) {
        reactionConfig.body_type = 'Text'
      }
    }

    const areaData = {
      action: actionForm.action,
      action_config: actionForm.parameters,
      reaction: reactionForm.reaction,
      reaction_config: reactionConfig
    }

    if (isEditMode.value && editAreaId.value) {
      console.log('Updating area', editAreaId.value, 'with data:', areaData)
      await areasStore.updateArea(editAreaId.value, areaData)
      console.log('Area updated successfully')
      await success('Area updated successfully! 🎉')
    } else {
      console.log('Creating area with data:', areaData)
      const result = await areasStore.createArea(areaData)
      console.log('Area created successfully:', result)
      await success('Area created successfully! 🎉\n\nNote: Subscriptions for OneDrive/Outlook are created automatically!')
    }

    router.push('/dashboard/areas')
  } catch (err: any) {
    console.error('Failed to save area:', err)
    const errorMessage = err?.message || err?.toString() || 'Unknown error'
    await error(`Failed to save area: ${errorMessage}`)
  }
}
</script>

<template>
  <div class="builder-wizard">
    <!-- Warning Banner -->
    <div class="warning-banner">
      <div class="warning-icon">✨</div>
      <div class="warning-content">
        <h3 class="warning-title">Automatic Subscription Management</h3>
        <p class="warning-message">
          <strong>✅ What's automated:</strong><br>
          • OneDrive & Outlook subscriptions are created/deleted automatically<br>
          • Subscriptions are shared between AREAs with the same configuration<br>
          • No manual subscription management needed!<br>
          <br>
          <strong>Working combinations:</strong><br>
          ✅ GitHub Push → Teams Message / GitHub Issue<br>
          ✅ OneDrive New File → Teams Message / Outlook Email<br>
          ✅ Outlook Email Received/Sent → Teams Message / Outlook Email<br>
          ✅ Steam (New Game/Started Playing/Stopped Playing/Status Changed) → Teams Message / Outlook Email<br>
          <br>
          <strong>Note:</strong> GitHub webhooks require ngrok URL in backend .env. Steam uses global API key (no per-user config needed).
        </p>
      </div>
    </div>

    <!-- Header Section -->
    <header class="wizard-header">
      <div class="header-content">
        <div class="header-text">
          <h1 class="page-title">{{ isEditMode ? 'Edit Automation' : 'Automation Builder' }}</h1>
          <p class="page-subtitle">{{ isEditMode ? 'Modify your automation workflow' : 'Create powerful workflows by connecting actions and reactions' }}</p>
        </div>
        <div class="progress-circle">
          <svg class="progress-ring" width="60" height="60">
            <circle
              class="progress-ring-circle"
              stroke="rgba(255, 215, 0, 0.2)"
              stroke-width="4"
              fill="transparent"
              r="26"
              cx="30"
              cy="30"
            />
            <circle
              class="progress-ring-circle progress-ring-fill"
              stroke="#ffd700"
              stroke-width="4"
              fill="transparent"
              r="26"
              cx="30"
              cy="30"
              :stroke-dasharray="`${progress * 1.63} 163`"
            />
          </svg>
          <span class="progress-text">{{ Math.round(progress) }}%</span>
        </div>
      </div>
    </header>

    <!-- Step Navigation -->
    <nav class="step-navigation">
      <div class="steps-container">
        <div
          v-for="(step, index) in steps"
          :key="step.id"
          class="step-item"
          :class="{
            active: currentStep === step.id,
            completed: index < currentStepIndex,
            disabled: index > currentStepIndex + 1
          }"
          @click="goTo(step.id as Step)"
        >
          <div class="step-icon">{{ step.icon }}</div>
          <div class="step-content">
            <h3 class="step-title">{{ step.title }}</h3>
            <p class="step-subtitle">{{ step.subtitle }}</p>
          </div>
          <div v-if="index < currentStepIndex" class="step-check">✓</div>
        </div>
      </div>
    </nav>

    <!-- Main Content Area -->
    <main class="wizard-content">
      <!-- Step 1: Select Action Service -->
      <div v-if="currentStep === 'select-action'" class="step-panel">
        <div class="panel-header">
          <h2 class="panel-title">Choose Your Trigger Service</h2>
          <p class="panel-description">Select the service that will start your automation</p>
        </div>

        <div class="services-grid">
          <div
            v-for="service in availableServices"
            :key="service.id"
            class="service-card"
            :class="{ selected: actionForm.service === service.id }"
            @click="selectService(service.id, 'action')"
          >
            <div class="service-icon">{{ service.icon }}</div>
            <h3 class="service-name">{{ service.name }}</h3>
            <p class="service-category">{{ service.category }}</p>
          </div>
        </div>

        <div v-if="!canProceedFromSelectAction" class="validation-message">
          ⚠️ Please select a service to continue
        </div>
      </div>

      <!-- Step 2: Configure Action -->
      <div v-else-if="currentStep === 'configure-action'" class="step-panel">
        <div class="panel-header">
          <h2 class="panel-title">Choose Your Trigger</h2>
          <p class="panel-description">Select what will trigger your automation</p>
        </div>

        <div v-if="actionForm.service && (actionTriggers as any)[actionForm.service]" class="triggers-grid">
          <div
            v-for="trigger in (actionTriggers as any)[actionForm.service]"
            :key="trigger.id"
            class="trigger-card"
            :class="{ selected: actionForm.action === trigger.id }"
            @click="selectTrigger(trigger.id)"
          >
            <h3 class="trigger-name">{{ trigger.name }}</h3>
            <p class="trigger-description">{{ trigger.description }}</p>
          </div>
        </div>

        <div class="configuration-form" v-if="actionForm.action">
          <h3 class="form-title">Configure Parameters</h3>

          <!-- GitHub Actions -->
          <div v-if="actionForm.service === 'github'" class="form-grid">
            <div class="field-group">
              <label class="field-label">Repository Owner</label>
              <input
                v-model="actionForm.parameters.repo_owner"
                type="text"
                class="field-input"
                placeholder="e.g., octocat"
              />
            </div>
            <div class="field-group">
              <label class="field-label">Repository Name</label>
              <input
                v-model="actionForm.parameters.repo_name"
                type="text"
                class="field-input"
                placeholder="e.g., Hello-World"
              />
            </div>
          </div>

          <!-- OneDrive Actions -->
          <div v-if="actionForm.service === 'onedrive'" class="form-grid">
            <div class="field-group full-width">
              <label class="field-label">Folder Path</label>
              <input
                v-model="actionForm.parameters.folder_path"
                type="text"
                class="field-input"
                placeholder="root (default) or folder ID"
              />
              <p class="field-hint">✅ Use "root" to monitor the root folder. Subscription will be created automatically!</p>
            </div>
          </div>

          <!-- Outlook Actions -->
          <div v-if="actionForm.service === 'outlook'" class="form-grid">
            <div class="field-group full-width">
              <label class="field-label">Mailbox Folder (Optional)</label>
              <select
                v-model="actionForm.parameters.mailbox_folder"
                class="field-input"
              >
                <option value="inbox">Inbox (default for email_received)</option>
                <option value="sentitems">Sent Items (automatically used for email_sent)</option>
                <option value="drafts">Drafts</option>
                <option value="deleteditems">Deleted Items</option>
              </select>
              <p class="field-hint">✅ Subscription will be created automatically! For 'email_sent', sentitems is used automatically.</p>
            </div>
          </div>

          <!-- Teams Actions -->
          <div v-if="actionForm.service === 'microsoft-teams'" class="form-grid">
            <div class="field-group">
              <label class="field-label">Channel/Webhook</label>
              <input
                v-model="actionForm.parameters.channel_name"
                type="text"
                class="field-input"
                placeholder="e.g., #general"
              />
              <p class="field-hint">Note: Teams actions require webhook configuration</p>
            </div>
          </div>

          <!-- Steam Actions -->
          <div v-if="actionForm.service === 'steam'" class="form-grid">
            <div class="field-group full-width">
              <label class="field-label">Steam ID</label>
              <input
                v-model="actionForm.parameters.steam_id"
                type="text"
                class="field-input"
                placeholder="e.g., 76561198XXXXXXXXX"
              />
              <p class="field-hint">✅ Your Steam ID is used automatically from your profile. Uses polling (every 5 minutes).</p>
              <p class="field-hint">Find your Steam ID at: <a href="https://steamid.io/" target="_blank" style="color: #ffd700">steamid.io</a></p>
            </div>
          </div>

          <!-- Tomorrow.io Actions -->
          <div v-if="actionForm.service === 'tomorrowio'" class="form-grid">
            <div class="field-group full-width">
              <label class="field-label">City Name *</label>
              <input
                v-model="actionForm.parameters.city_name"
                type="text"
                class="field-input"
                placeholder="e.g., Paris, New York, Tokyo"
                required
              />
              <p class="field-hint">✅ Enter the city you want to monitor for rain. Webhook will be created automatically!</p>
              <p class="field-hint">💡 The system will detect rain using Tomorrow.io's real-time weather API.</p>
            </div>
          </div>
        </div>

        <div v-if="!canProceedFromConfigureAction" class="validation-message">
          ⚠️ Please select a trigger to continue
        </div>
      </div>

      <!-- Step 3: Select Reaction Service -->
      <div v-else-if="currentStep === 'select-reaction'" class="step-panel">
        <div class="panel-header">
          <h2 class="panel-title">Choose Your Response Service</h2>
          <p class="panel-description">Select the service that will respond to the trigger</p>
        </div>

        <div class="services-grid">
          <div
            v-for="service in availableServices"
            :key="service.id"
            class="service-card"
            :class="{ selected: reactionForm.service === service.id }"
            @click="selectService(service.id, 'reaction')"
          >
            <div class="service-icon">{{ service.icon }}</div>
            <h3 class="service-name">{{ service.name }}</h3>
            <p class="service-category">{{ service.category }}</p>
          </div>
        </div>

        <div v-if="!canProceedFromSelectReaction" class="validation-message">
          ⚠️ Please select a service to continue
        </div>
      </div>

      <!-- Step 4: Configure Reaction -->
      <div v-else-if="currentStep === 'configure-reaction'" class="step-panel">
        <div class="panel-header">
          <h2 class="panel-title">Choose Your Action</h2>
          <p class="panel-description">Select what action to perform</p>
        </div>

        <div v-if="reactionForm.service && (reactionActions as any)[reactionForm.service]" class="triggers-grid">
          <div
            v-for="reaction in (reactionActions as any)[reactionForm.service]"
            :key="reaction.id"
            class="trigger-card"
            :class="{ selected: reactionForm.reaction === reaction.id }"
            @click="selectReaction(reaction.id)"
          >
            <h3 class="trigger-name">{{ reaction.name }}</h3>
            <p class="trigger-description">{{ reaction.description }}</p>
          </div>
        </div>

        <div class="configuration-form" v-if="reactionForm.reaction">
          <h3 class="form-title">Configure Parameters</h3>

          <!-- GitHub Reactions -->
          <div v-if="reactionForm.service === 'github'" class="form-grid">
            <div v-if="reactionForm.reaction === 'github_open_issue'" class="field-group full-width">
              <label class="field-label">Issue Title *</label>
              <input
                v-model="reactionForm.parameters.title"
                type="text"
                class="field-input"
                placeholder="e.g., New file uploaded: {file_name}"
                required
              />
              <p class="field-hint">⚠️ Note: Backend currently ignores this and uses hardcoded values</p>
            </div>
            <div v-if="reactionForm.reaction === 'github_open_issue'" class="field-group full-width">
              <label class="field-label">Issue Body *</label>
              <textarea
                v-model="reactionForm.parameters.body"
                rows="4"
                class="field-textarea"
                placeholder="e.g., A new file was uploaded to OneDrive: {file_name} by {creator_name}"
                required
              ></textarea>
              <p class="field-hint">Available variables: {file_name}, {file_size}, {file_url}, {folder_path}, {sender_email}, {sender_name}, {subject}, {body}, {received_time}</p>
            </div>
            <div v-if="reactionForm.reaction === 'github_open_issue'" class="field-group">
              <label class="field-label">Repository Owner *</label>
              <input
                v-model="reactionForm.parameters.owner"
                type="text"
                class="field-input"
                placeholder="e.g., octocat"
                required
              />
            </div>
            <div v-if="reactionForm.reaction === 'github_open_issue'" class="field-group">
              <label class="field-label">Repository Name *</label>
              <input
                v-model="reactionForm.parameters.repo"
                type="text"
                class="field-input"
                placeholder="e.g., Hello-World"
                required
              />
            </div>

            <!-- Create Branch -->
            <div v-if="reactionForm.reaction === 'create_branch'" class="field-group">
              <label class="field-label">Repository Owner *</label>
              <input
                v-model="reactionForm.parameters.owner"
                type="text"
                class="field-input"
                placeholder="e.g., octocat"
                required
              />
            </div>
            <div v-if="reactionForm.reaction === 'create_branch'" class="field-group">
              <label class="field-label">Repository Name *</label>
              <input
                v-model="reactionForm.parameters.repo"
                type="text"
                class="field-input"
                placeholder="e.g., Hello-World"
                required
              />
            </div>
            <div v-if="reactionForm.reaction === 'create_branch'" class="field-group">
              <label class="field-label">New Branch Name *</label>
              <input
                v-model="reactionForm.parameters.branch"
                type="text"
                class="field-input"
                placeholder="e.g., feature-{file_name} or hotfix-{subject}"
                required
              />
              <p class="field-hint">You can use variables like {file_name}, {sender_name}, {subject}, etc.</p>
            </div>
            <div v-if="reactionForm.reaction === 'create_branch'" class="field-group">
              <label class="field-label">From Branch (Optional)</label>
              <input
                v-model="reactionForm.parameters.from_branch"
                type="text"
                class="field-input"
                placeholder="main (default)"
              />
              <p class="field-hint">The branch to create from (defaults to 'main')</p>
            </div>

            <!-- Update File -->
            <div v-if="reactionForm.reaction === 'update_file'" class="field-group">
              <label class="field-label">Repository Owner *</label>
              <input
                v-model="reactionForm.parameters.owner"
                type="text"
                class="field-input"
                placeholder="e.g., octocat"
                required
              />
            </div>
            <div v-if="reactionForm.reaction === 'update_file'" class="field-group">
              <label class="field-label">Repository Name *</label>
              <input
                v-model="reactionForm.parameters.repo"
                type="text"
                class="field-input"
                placeholder="e.g., Hello-World"
                required
              />
            </div>
            <div v-if="reactionForm.reaction === 'update_file'" class="field-group full-width">
              <label class="field-label">File Path *</label>
              <input
                v-model="reactionForm.parameters.path"
                type="text"
                class="field-input"
                placeholder="e.g., README.md or src/config.json"
                required
              />
              <p class="field-hint">Path to the file in the repository</p>
            </div>
            <div v-if="reactionForm.reaction === 'update_file'" class="field-group full-width">
              <label class="field-label">File Content *</label>
              <textarea
                v-model="reactionForm.parameters.content"
                rows="6"
                class="field-textarea"
                placeholder="New file content here...&#10;You can use variables: {file_name}, {creator_name}, etc."
                required
              ></textarea>
              <p class="field-hint">The new content for the file. Variables are supported.</p>
            </div>
            <div v-if="reactionForm.reaction === 'update_file'" class="field-group">
              <label class="field-label">Commit Message (Optional)</label>
              <input
                v-model="reactionForm.parameters.message"
                type="text"
                class="field-input"
                placeholder="Update file via automation"
              />
              <p class="field-hint">Commit message (defaults to "Update file via automation")</p>
            </div>
            <div v-if="reactionForm.reaction === 'update_file'" class="field-group">
              <label class="field-label">Branch (Optional)</label>
              <input
                v-model="reactionForm.parameters.branch"
                type="text"
                class="field-input"
                placeholder="main (default)"
              />
              <p class="field-hint">Branch to update (defaults to 'main')</p>
            </div>

            <!-- Watch Repository -->
            <div v-if="reactionForm.reaction === 'watch_repository'" class="field-group">
              <label class="field-label">Repository Owner *</label>
              <input
                v-model="reactionForm.parameters.owner"
                type="text"
                class="field-input"
                placeholder="e.g., octocat"
                required
              />
            </div>
            <div v-if="reactionForm.reaction === 'watch_repository'" class="field-group">
              <label class="field-label">Repository Name *</label>
              <input
                v-model="reactionForm.parameters.repo"
                type="text"
                class="field-input"
                placeholder="e.g., Hello-World"
                required
              />
            </div>
            <div v-if="reactionForm.reaction === 'watch_repository'" class="field-group full-width">
              <p class="field-hint">✅ This will subscribe you to notifications for the repository</p>
            </div>
          </div>

          <!-- Teams Reactions -->
          <div v-if="reactionForm.service === 'microsoft-teams'" class="form-grid">
            <!-- Webhook Instructions -->
            <div class="field-group full-width webhook-instructions">
              <div class="instructions-header">
                <span class="instructions-icon">💡</span>
                <h4>How to get your Teams Webhook URL</h4>
              </div>
              <ol class="instructions-list">
                <li>Open Microsoft Teams and navigate to your desired channel</li>
                <li>Click on the three dots (•••) next to the channel name</li>
                <li>Select <strong>Connectors</strong> or <strong>Workflows</strong></li>
                <li>Search for <strong>"Incoming Webhook"</strong></li>
                <li>Click <strong>Configure</strong> or <strong>Add</strong></li>
                <li>Give your webhook a name (e.g., "AREA Notifications")</li>
                <li>Optionally upload an image</li>
                <li>Click <strong>Create</strong></li>
                <li>Copy the webhook URL and paste it below</li>
              </ol>
              <p class="instructions-note">⚠️ Keep this URL private - anyone with it can send messages to your channel!</p>
            </div>

            <div class="field-group full-width">
              <label class="field-label">Webhook URL *</label>
              <input
                v-model="reactionForm.parameters.webhook_url"
                type="url"
                class="field-input"
                placeholder="https://outlook.office.com/webhook/..."
                required
              />
              <p class="field-hint">Paste your Teams Incoming Webhook URL here</p>
            </div>
            <div class="field-group full-width">
              <label class="field-label">Message Template *</label>
              <textarea
                v-model="reactionForm.parameters.message"
                rows="4"
                class="field-textarea"
                placeholder="🎉 New file uploaded: {file_name} by {creator_name}"
                required
              ></textarea>
              <p class="field-hint">Use variables like {file_name}, {sender_email}, {subject}, {folder_path}</p>
            </div>
          </div>

          <!-- OneDrive Reactions -->
          <div v-if="reactionForm.service === 'onedrive'" class="form-grid">
            <div v-if="reactionForm.reaction === 'create_onedrive_file'" class="field-group full-width">
              <label class="field-label">File Name *</label>
              <input
                v-model="reactionForm.parameters.file_name"
                type="text"
                class="field-input"
                placeholder="e.g., report-{file_name}.txt or log-{received_at}.md"
                required
              />
              <p class="field-hint">Use variables like {file_name}, {sender_name}, {subject}, etc.</p>
            </div>
            <div v-if="reactionForm.reaction === 'create_onedrive_file'" class="field-group full-width">
              <label class="field-label">Folder Path (Optional)</label>
              <input
                v-model="reactionForm.parameters.folder_path"
                type="text"
                class="field-input"
                placeholder="root (default) or /Documents/Reports"
              />
              <p class="field-hint">Where to create the file. Use 'root' for root folder or path like /Documents/Folder</p>
            </div>
            <div v-if="reactionForm.reaction === 'create_onedrive_file'" class="field-group full-width">
              <label class="field-label">File Content *</label>
              <textarea
                v-model="reactionForm.parameters.content"
                rows="6"
                class="field-textarea"
                placeholder="File uploaded: {file_name}&#10;Created by: {creator_name}&#10;Size: {file_size}&#10;Date: {received_at}"
                required
              ></textarea>
              <p class="field-hint">Available variables: {file_name}, {creator_name}, {file_size}, {file_url}, {sender_email}, {sender_name}, {subject}, {body_preview}, {received_at}</p>
            </div>
            <div v-if="reactionForm.reaction === 'create_onedrive_file'" class="field-group">
              <label class="field-label">Content Type (Optional)</label>
              <select
                v-model="reactionForm.parameters.content_type"
                class="field-input"
              >
                <option value="">Auto-detect</option>
                <option value="text/plain">Plain Text</option>
                <option value="text/markdown">Markdown</option>
                <option value="text/html">HTML</option>
                <option value="application/json">JSON</option>
              </select>
              <p class="field-hint">File content type (auto-detected if not specified)</p>
            </div>
            <div v-if="reactionForm.reaction === 'not_implemented'" class="field-group full-width">
              <p class="field-hint">⚠️ This OneDrive reaction is not yet available. Please select 'Create File'.</p>
            </div>
          </div>

          <!-- Outlook Reactions -->
          <div v-if="reactionForm.service === 'outlook'" class="form-grid">
            <div v-if="reactionForm.reaction === 'send_outlook_email'" class="field-group full-width">
              <label class="field-label">To Recipients (one per line or comma-separated) *</label>
              <textarea
                v-model="reactionForm.parameters.to_recipients_text"
                rows="3"
                class="field-textarea"
                placeholder="recipient1@example.com&#10;recipient2@example.com&#10;or use {sender_email} for dynamic recipient"
                required
              ></textarea>
              <p class="field-hint">Enter email addresses, one per line or comma-separated. You can use variables like {sender_email}</p>
            </div>
            <div v-if="reactionForm.reaction === 'send_outlook_email'" class="field-group full-width">
              <label class="field-label">Email Subject *</label>
              <input
                v-model="reactionForm.parameters.subject"
                type="text"
                class="field-input"
                placeholder="e.g., Re: {subject} or New file uploaded: {file_name}"
                required
              />
              <p class="field-hint">You can use variables like {file_name}, {sender_name}, {subject}, etc.</p>
            </div>
            <div v-if="reactionForm.reaction === 'send_outlook_email'" class="field-group full-width">
              <label class="field-label">Email Body *</label>
              <textarea
                v-model="reactionForm.parameters.body"
                rows="6"
                class="field-textarea"
                placeholder="Hello,&#10;&#10;A new file has been uploaded: {file_name} by {creator_name}&#10;&#10;Best regards"
                required
              ></textarea>
              <p class="field-hint">Available variables: {file_name}, {creator_name}, {sender_email}, {sender_name}, {subject}, {body_preview}, {received_at}, etc.</p>
            </div>
            <div v-if="reactionForm.reaction === 'send_outlook_email'" class="field-group">
              <label class="field-label">Body Type</label>
              <select
                v-model="reactionForm.parameters.body_type"
                class="field-input"
              >
                <option value="Text">Plain Text</option>
                <option value="HTML">HTML</option>
              </select>
              <p class="field-hint">Choose the format of your email body</p>
            </div>
          </div>

          <!-- Steam Reactions -->
          <div v-if="reactionForm.service === 'steam'" class="form-grid">
            <div class="field-group full-width">
              <p class="field-hint">⚠️ Steam reactions are not yet implemented in the backend. Please choose another service.</p>
            </div>
          </div>
        </div>

        <div v-if="!canProceedFromConfigureReaction" class="validation-message">
          ⚠️ Please select an action to continue
        </div>
      </div>

      <!-- Step 5: Review -->
      <div v-else-if="currentStep === 'review'" class="step-panel">
        <div class="panel-header">
          <h2 class="panel-title">Review Your Automation</h2>
          <p class="panel-description">Give your automation a name and review the configuration</p>
        </div>

        <!-- Area Name and Description -->
        <div class="area-metadata">
          <div class="form-group">
            <label for="area-name" class="form-label">Automation Name *</label>
            <input
              id="area-name"
              v-model="areaName"
              type="text"
              class="form-input"
              placeholder="E.g., GitHub Push → Teams Notification"
              required
            />
          </div>
          <div class="form-group">
            <label for="area-description" class="form-label">Description (Optional)</label>
            <textarea
              id="area-description"
              v-model="areaDescription"
              class="form-textarea"
              placeholder="Describe what this automation does..."
              rows="3"
            ></textarea>
          </div>
        </div>

        <div class="review-flow">
          <div class="flow-step">
            <div class="flow-icon">🎯</div>
            <div class="flow-content">
              <h3 class="flow-title">Trigger</h3>
              <div class="flow-details">
                <p class="flow-service">{{ actionForm.service || 'Not selected' }}</p>
                <p class="flow-action">{{ actionForm.action || 'Not configured' }}</p>
                <div v-if="Object.keys(actionForm.parameters).length > 0" class="flow-params">
                  <span v-for="(value, key) in actionForm.parameters" :key="key">
                    {{ key }}: {{ value }}
                  </span>
                </div>
              </div>
            </div>
          </div>

          <div class="flow-arrow">→</div>

          <div class="flow-step">
            <div class="flow-icon">🚀</div>
            <div class="flow-content">
              <h3 class="flow-title">Action</h3>
              <div class="flow-details">
                <p class="flow-service">{{ reactionForm.service || 'Not selected' }}</p>
                <p class="flow-action">{{ reactionForm.reaction || 'Not configured' }}</p>
                <div v-if="Object.keys(reactionForm.parameters).length > 0" class="flow-params">
                  <span v-for="(value, key) in reactionForm.parameters" :key="key">
                    {{ key }}: {{ value }}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div class="review-summary">
          <h3 class="summary-title">Automation Summary</h3>
          <p class="summary-description">
            When a {{ actionForm.service }} {{ actionForm.action }} occurs,
            this will {{ reactionForm.reaction }} in {{ reactionForm.service }}.
          </p>
        </div>
      </div>
    </main>

    <!-- Navigation Actions -->
    <footer class="wizard-footer">
      <div class="footer-actions">
        <button
          type="button"
          class="action-btn secondary"
          @click="previous"
          :disabled="currentStep === 'select-action'"
        >
          Back
        </button>
        <button
          v-if="currentStep !== 'review'"
          type="button"
          class="action-btn primary"
          :disabled="!canProceed"
          @click="next"
        >
          Continue
        </button>
        <button
          v-else
          type="button"
          class="action-btn primary"
          :disabled="!canProceed"
          @click="submitArea"
        >
          {{ isEditMode ? '💾 Update Automation' : '🚀 Publish Automation' }}
        </button>
      </div>
    </footer>
  </div>
</template>

<style scoped>
.builder-wizard {
  display: flex;
  flex-direction: column;
  gap: 2rem;
  color: #f8fafc;
  min-height: 100vh;
}

/* Warning Banner */
.warning-banner {
  display: flex;
  align-items: flex-start;
  gap: 1rem;
  background: linear-gradient(135deg, rgba(34, 197, 94, 0.2) 0%, rgba(59, 130, 246, 0.2) 100%);
  backdrop-filter: blur(20px);
  border: 2px solid rgba(34, 197, 94, 0.4);
  border-radius: 1rem;
  padding: 1.5rem;
  box-shadow: 0 10px 30px rgba(34, 197, 94, 0.2);
  animation: pulse-success 2s ease-in-out infinite;
}

@keyframes pulse-success {
  0%, 100% {
    border-color: rgba(34, 197, 94, 0.4);
    box-shadow: 0 10px 30px rgba(34, 197, 94, 0.2);
  }
  50% {
    border-color: rgba(59, 130, 246, 0.6);
    box-shadow: 0 15px 40px rgba(59, 130, 246, 0.3);
  }
}

.warning-icon {
  font-size: 2rem;
  line-height: 1;
  flex-shrink: 0;
  animation: sparkle 3s ease-in-out infinite;
}

@keyframes sparkle {
  0%, 100% { transform: scale(1) rotate(0deg); }
  25% { transform: scale(1.1) rotate(-5deg); }
  50% { transform: scale(1) rotate(0deg); }
  75% { transform: scale(1.1) rotate(5deg); }
}

.warning-content {
  flex: 1;
}

.warning-title {
  font-size: 1.25rem;
  font-weight: 700;
  color: #22c55e;
  margin: 0 0 0.75rem 0;
}

.warning-message {
  font-size: 0.95rem;
  color: #f8fafc;
  margin: 0;
  line-height: 1.8;
}

.warning-message strong {
  color: #22c55e;
  font-weight: 600;
}

/* Header Styles */
.wizard-header {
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

.progress-circle {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
}

.progress-ring {
  transform: rotate(-90deg);
}

.progress-ring-circle {
  transition: stroke-dasharray 0.5s ease;
}

.progress-text {
  position: absolute;
  font-size: 1rem;
  font-weight: 600;
  color: #ffd700;
}

/* Step Navigation */
.step-navigation {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 1.25rem;
  padding: 1.5rem;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
}

.steps-container {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
}

.step-item {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  border-radius: 1rem;
  border: 1px solid rgba(255, 255, 255, 0.1);
  background: rgba(255, 255, 255, 0.05);
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
}

.step-item:hover:not(.disabled) {
  background: rgba(255, 255, 255, 0.1);
  border-color: rgba(255, 215, 0, 0.3);
  transform: translateY(-2px);
}

.step-item.active {
  background: linear-gradient(135deg, rgba(255, 215, 0, 0.2) 0%, rgba(255, 107, 107, 0.2) 100%);
  border-color: rgba(255, 215, 0, 0.5);
  box-shadow: 0 8px 25px rgba(255, 215, 0, 0.2);
}

.step-item.completed {
  background: rgba(34, 197, 94, 0.1);
  border-color: rgba(34, 197, 94, 0.3);
}

.step-item.disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.step-icon {
  font-size: 1.5rem;
  width: 2.5rem;
  height: 2.5rem;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 215, 0, 0.1);
  border-radius: 0.75rem;
}

.step-content {
  flex: 1;
}

.step-title {
  font-size: 1rem;
  font-weight: 600;
  color: #f8fafc;
  margin: 0 0 0.25rem 0;
}

.step-subtitle {
  font-size: 0.875rem;
  color: #94a3b8;
  margin: 0;
}

.step-check {
  width: 1.5rem;
  height: 1.5rem;
  background: #22c55e;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.875rem;
  color: white;
  font-weight: bold;
}

/* Wizard Content */
.wizard-content {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 1.5rem;
  padding: 2rem;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.1);
  min-height: 400px;
}

.step-panel {
  display: flex;
  flex-direction: column;
  gap: 2rem;
}

.panel-header {
  text-align: center;
  max-width: 600px;
  margin: 0 auto;
}

.panel-title {
  font-size: 1.75rem;
  font-weight: 600;
  color: #f8fafc;
  margin: 0 0 0.5rem 0;
}

.panel-description {
  font-size: 1.1rem;
  color: #cbd5e1;
  margin: 0;
  line-height: 1.6;
}

/* Services Grid */
.services-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 1.5rem;
  margin-top: 1rem;
}

.service-card {
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(15px);
  border: 2px solid rgba(255, 255, 255, 0.15);
  border-radius: 1rem;
  padding: 1.5rem;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
}

.service-card:hover {
  transform: translateY(-4px);
  background: rgba(255, 255, 255, 0.12);
  border-color: rgba(255, 215, 0, 0.3);
  box-shadow: 0 15px 40px rgba(255, 215, 0, 0.1);
}

.service-card.selected {
  background: linear-gradient(135deg, rgba(255, 215, 0, 0.2) 0%, rgba(255, 107, 107, 0.2) 100%);
  border-color: rgba(255, 215, 0, 0.5);
  box-shadow: 0 12px 35px rgba(255, 215, 0, 0.3);
}

.service-icon {
  font-size: 2.5rem;
  margin-bottom: 1rem;
}

.service-name {
  font-size: 1.1rem;
  font-weight: 600;
  color: #f8fafc;
  margin: 0 0 0.5rem 0;
}

.service-category {
  font-size: 0.875rem;
  color: #94a3b8;
  margin: 0;
}

/* Triggers Grid */
.triggers-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 1rem;
  margin-top: 1rem;
}

.trigger-card {
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(15px);
  border: 2px solid rgba(255, 255, 255, 0.15);
  border-radius: 1rem;
  padding: 1.5rem;
  cursor: pointer;
  transition: all 0.3s ease;
}

.trigger-card:hover {
  transform: translateY(-2px);
  background: rgba(255, 255, 255, 0.12);
  border-color: rgba(255, 215, 0, 0.3);
}

.trigger-card.selected {
  background: linear-gradient(135deg, rgba(255, 215, 0, 0.2) 0%, rgba(255, 107, 107, 0.2) 100%);
  border-color: rgba(255, 215, 0, 0.5);
  box-shadow: 0 8px 25px rgba(255, 215, 0, 0.2);
}

.trigger-name {
  font-size: 1.1rem;
  font-weight: 600;
  color: #f8fafc;
  margin: 0 0 0.5rem 0;
}

.trigger-description {
  font-size: 0.9rem;
  color: #cbd5e1;
  margin: 0;
  line-height: 1.5;
}

/* Configuration Form */
.configuration-form {
  margin-top: 2rem;
  padding: 1.5rem;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 1rem;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.form-title {
  font-size: 1.25rem;
  font-weight: 600;
  color: #f8fafc;
  margin: 0 0 1rem 0;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 1rem;
}

.field-group {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.field-group.full-width {
  grid-column: 1 / -1;
}

.field-label {
  font-size: 0.9rem;
  font-weight: 600;
  color: #f8fafc;
}

.field-hint {
  font-size: 0.8rem;
  color: #94a3b8;
  margin: 0;
  font-style: italic;
}

.field-input,
.field-textarea {
  padding: 0.75rem 1rem;
  border-radius: 0.75rem;
  border: 1px solid rgba(255, 255, 255, 0.2);
  background: rgba(255, 255, 255, 0.1);
  color: #f8fafc;
  backdrop-filter: blur(10px);
  font-size: 1rem;
  font-family: inherit;
}

.field-checkbox {
  width: 1.25rem;
  height: 1.25rem;
  cursor: pointer;
  accent-color: #ffd700;
}

.field-input::placeholder,
.field-textarea::placeholder {
  color: rgba(203, 213, 225, 0.6);
}

.field-input:focus,
.field-textarea:focus {
  outline: none;
  border-color: rgba(255, 215, 0, 0.5);
  background: rgba(255, 255, 255, 0.15);
}

.field-textarea {
  resize: vertical;
  min-height: 100px;
}

/* Review Flow */
.review-flow {
  display: flex;
  align-items: center;
  gap: 2rem;
  margin: 2rem 0;
  padding: 2rem;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 1rem;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.flow-step {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 1rem;
}

.flow-icon {
  font-size: 2rem;
  width: 3rem;
  height: 3rem;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 215, 0, 0.1);
  border-radius: 0.75rem;
}

.flow-content {
  flex: 1;
}

.flow-title {
  font-size: 1.1rem;
  font-weight: 600;
  color: #f8fafc;
  margin: 0 0 0.5rem 0;
}

.flow-details {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.flow-service {
  font-size: 1rem;
  font-weight: 500;
  color: #ffd700;
  margin: 0;
}

.flow-action {
  font-size: 0.9rem;
  color: #cbd5e1;
  margin: 0;
}

.flow-params {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  margin-top: 0.5rem;
}

.flow-params span {
  font-size: 0.8rem;
  color: #94a3b8;
}

.flow-arrow {
  font-size: 2rem;
  color: rgba(255, 215, 0, 0.8);
  font-weight: bold;
}

.flow-params span + span::before {
  content: ' • ';
  margin: 0 0.5rem;
  color: #64748b;
}

/* Area Metadata Form */
.area-metadata {
  margin-bottom: 2rem;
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

.form-input,
.form-textarea {
  width: 100%;
  padding: 0.75rem 1rem;
  border-radius: 0.75rem;
  border: 1px solid rgba(255, 255, 255, 0.2);
  background: rgba(255, 255, 255, 0.1);
  color: #f8fafc;
  font-size: 1rem;
  transition: all 0.3s ease;
}

.form-input::placeholder,
.form-textarea::placeholder {
  color: rgba(203, 213, 225, 0.6);
}

.form-input:focus,
.form-textarea:focus {
  outline: none;
  border-color: rgba(255, 215, 0, 0.5);
  background: rgba(255, 255, 255, 0.15);
}

.form-textarea {
  resize: vertical;
  min-height: 80px;
  font-family: inherit;
}

.review-summary {
  margin-top: 2rem;
  padding: 1.5rem;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 1rem;
  border: 1px solid rgba(255, 255, 255, 0.1);
  text-align: center;
}

.summary-title {
  font-size: 1.25rem;
  font-weight: 600;
  color: #f8fafc;
  margin: 0 0 1rem 0;
}

.summary-description {
  font-size: 1rem;
  color: #cbd5e1;
  margin: 0;
  line-height: 1.6;
}

/* Footer */
.wizard-footer {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 1rem;
  padding: 1.5rem;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
}

.footer-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1rem;
}

.action-btn {
  padding: 0.875rem 1.5rem;
  border-radius: 0.875rem;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.action-btn.primary {
  background: linear-gradient(135deg, #ffd700 0%, #ff6b6b 100%);
  color: #1a202c;
  border: none;
  box-shadow: 0 8px 25px rgba(255, 215, 0, 0.3);
}

.action-btn.primary:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 12px 35px rgba(255, 215, 0, 0.4);
  background: linear-gradient(135deg, #ffed4e 0%, #ff8a80 100%);
}

.action-btn.secondary {
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.2);
  color: #f8fafc;
  backdrop-filter: blur(10px);
}

.action-btn.secondary:hover:not(:disabled) {
  background: rgba(255, 255, 255, 0.15);
  border-color: rgba(255, 215, 0, 0.3);
  transform: translateY(-1px);
}

.action-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
  transform: none !important;
  background: rgba(100, 100, 100, 0.3) !important;
  border-color: rgba(100, 100, 100, 0.2) !important;
  box-shadow: none !important;
  filter: grayscale(0.8);
  color: rgba(255, 255, 255, 0.5) !important;
}

.validation-message {
  margin-top: 2rem;
  padding: 1rem 1.5rem;
  background: rgba(255, 107, 107, 0.1);
  border: 1px solid rgba(255, 107, 107, 0.3);
  border-radius: 12px;
  color: #ff6b6b;
  font-size: 0.95rem;
  text-align: center;
  backdrop-filter: blur(10px);
}

.webhook-instructions {
  background: rgba(59, 130, 246, 0.08);
  border: 1px solid rgba(59, 130, 246, 0.3);
  border-radius: 12px;
  padding: 1.5rem;
  margin-bottom: 1.5rem;
}

.instructions-header {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: 1rem;
}

.instructions-icon {
  font-size: 1.5rem;
}

.instructions-header h4 {
  color: #3b82f6;
  font-size: 1.1rem;
  margin: 0;
}

.instructions-list {
  margin: 1rem 0;
  padding-left: 1.5rem;
  color: #cbd5e1;
  line-height: 1.8;
}

.instructions-list li {
  margin-bottom: 0.5rem;
}

.instructions-list strong {
  color: #f8fafc;
  font-weight: 600;
}

.instructions-note {
  margin: 1rem 0 0 0;
  padding: 0.75rem;
  background: rgba(251, 191, 36, 0.1);
  border: 1px solid rgba(251, 191, 36, 0.3);
  border-radius: 8px;
  color: #fbbf24;
  font-size: 0.9rem;
}

/* Responsive Design */
@media (max-width: 1024px) {
  .steps-container {
    grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  }

  .services-grid {
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  }

  .triggers-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .header-content {
    flex-direction: column;
    align-items: stretch;
    text-align: center;
  }

  .header-text h1 {
    font-size: 2rem;
  }

  .steps-container {
    grid-template-columns: 1fr;
  }

  .step-item {
    justify-content: center;
    text-align: center;
  }

  .services-grid {
    grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
  }

  .review-flow {
    flex-direction: column;
    gap: 1rem;
  }

  .flow-arrow {
    transform: rotate(90deg);
  }

  .footer-actions {
    flex-direction: column;
    align-items: stretch;
  }

  .action-btn {
    justify-content: center;
  }

  .form-grid {
    grid-template-columns: 1fr;
  }
}
</style>
