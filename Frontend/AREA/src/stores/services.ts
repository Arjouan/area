import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { api } from '@/services/api'
import type { ServiceConfig, GitHubActionParams, GitHubReactionParams, TeamsActionParams, TeamsReactionParams } from '@/types'

export const useServicesStore = defineStore('services', () => {
  // State
  const githubAuth = ref({ authenticated: false, username: '' })
  const teamsAuth = ref({ authenticated: false, user: '' })
  const onedriveAuth = ref<{ authenticated: boolean; subscriptions: any[] }>({ authenticated: false, subscriptions: [] })
  const outlookAuth = ref<{ authenticated: boolean; subscriptions: any[] }>({ authenticated: false, subscriptions: [] })
  const steamAuth = ref<{ authenticated: boolean; steam_id: string; profile: any | null }>({ authenticated: false, steam_id: '', profile: null })
  const loading = ref(false)
  const error = ref<string | null>(null)

  // Available services configuration
  const availableServices = ref<ServiceConfig[]>([
    {
      name: 'github',
      display_name: 'GitHub',
      description: 'Integrate with GitHub repositories for automation',
      auth_required: true,
      auth_url: '/hooks/auth/github',
      actions: [
        {
          name: 'push_to_repo',
          description: 'Triggered when code is pushed to a repository'
        },
        {
          name: 'create_release',
          description: 'Triggered when a new release is created'
        },
        {
          name: 'issue_opened',
          description: 'Triggered when a new issue is opened'
        },
        {
          name: 'pull_request',
          description: 'Triggered when a pull request is created or updated'
        }
      ],
      reactions: [
        {
          name: 'create_issue',
          description: 'Create a new issue in a repository'
        },
        {
          name: 'add_comment',
          description: 'Add a comment to an issue or pull request'
        },
        {
          name: 'create_branch',
          description: 'Create a new branch'
        }
      ]
    },
    {
      name: 'teams',
      display_name: 'Microsoft Teams',
      description: 'Integrate with Microsoft Teams for communication automation',
      auth_required: true,
      auth_url: '/microsoft/auth',
      actions: [
        {
          name: 'message_received',
          description: 'Triggered when a message is received in a channel'
        },
        {
          name: 'user_mentioned',
          description: 'Triggered when the bot is mentioned'
        },
        {
          name: 'keyword_detected',
          description: 'Triggered when specific keywords are mentioned'
        }
      ],
      reactions: [
        {
          name: 'send_message',
          description: 'Send a message to a Teams channel'
        },
        {
          name: 'send_reaction',
          description: 'Send an automatic reaction to a message'
        },
        {
          name: 'send_card',
          description: 'Send a formatted card message'
        }
      ]
    },
    {
      name: 'onedrive',
      display_name: 'OneDrive',
      description: 'Integrate with Microsoft OneDrive for file automation',
      auth_required: true,
      auth_url: '/microsoft/auth',
      actions: [
        {
          name: 'new_file',
          description: 'Triggered when a new file is uploaded to OneDrive'
        },
        {
          name: 'file_modified',
          description: 'Triggered when a file is modified'
        },
        {
          name: 'folder_created',
          description: 'Triggered when a new folder is created'
        }
      ],
      reactions: [
        {
          name: 'upload_file',
          description: 'Upload a file to OneDrive'
        },
        {
          name: 'create_folder',
          description: 'Create a new folder'
        },
        {
          name: 'share_file',
          description: 'Share a file with others'
        }
      ]
    },
    {
      name: 'outlook',
      display_name: 'Outlook',
      description: 'Integrate with Outlook for email automation',
      auth_required: true,
      auth_url: '/microsoft/auth',
      actions: [
        {
          name: 'email_received',
          description: 'Triggered when a new email is received'
        },
        {
          name: 'email_sent',
          description: 'Triggered when an email is sent'
        },
        {
          name: 'calendar_event',
          description: 'Triggered on calendar events'
        }
      ],
      reactions: [
        {
          name: 'send_email',
          description: 'Send an email'
        },
        {
          name: 'mark_as_read',
          description: 'Mark an email as read'
        },
        {
          name: 'reply_to_email',
          description: 'Reply to an email'
        }
      ]
    },
    {
      name: 'steam',
      display_name: 'Steam',
      description: 'Integrate with Steam for gaming automation',
      auth_required: true,
      auth_url: '/steam/auth',
      actions: [
        {
          name: 'game_achievement',
          description: 'Triggered when earning a game achievement'
        },
        {
          name: 'new_game',
          description: 'Triggered when a new game is added to library'
        },
        {
          name: 'friend_online',
          description: 'Triggered when a friend comes online'
        }
      ],
      reactions: [
        {
          name: 'post_status',
          description: 'Post a status update'
        },
        {
          name: 'send_message',
          description: 'Send a message to a friend'
        },
        {
          name: 'join_game',
          description: 'Join a game'
        }
      ]
    }
  ])

  // Getters
  const isGitHubAuthenticated = computed(() => githubAuth.value.authenticated)
  const isTeamsAuthenticated = computed(() => teamsAuth.value.authenticated)
  const isOneDriveAuthenticated = computed(() => onedriveAuth.value.authenticated)
  const isOutlookAuthenticated = computed(() => outlookAuth.value.authenticated)
  const isSteamAuthenticated = computed(() => steamAuth.value.authenticated)
  const githubUsername = computed(() => githubAuth.value.username)
  const teamsUser = computed(() => teamsAuth.value.user)
  const steamProfile = computed(() => steamAuth.value.profile)

  // Actions
  async function initializeAuthStatus(): Promise<void> {
    loading.value = true
    error.value = null

    try {
      // Check GitHub auth status
      const githubStatus = await api.github.getAuthStatus()
      githubAuth.value = {
        authenticated: githubStatus.authenticated,
        username: githubStatus.username || ''
      }

      // Check Teams auth status (Teams, OneDrive, and Outlook all use Microsoft auth)
      const teamsStatus = await api.teams.getAuthStatus()
      const isMicrosoftAuthenticated = teamsStatus.authenticated
      
      teamsAuth.value = {
        authenticated: isMicrosoftAuthenticated,
        user: teamsStatus.user || ''
      }

      // OneDrive and Outlook share Microsoft authentication
      if (isMicrosoftAuthenticated) {
        // Check OneDrive subscriptions
        try {
          const onedriveSubscriptions = await api.onedrive.getSubscriptions()
          onedriveAuth.value = {
            authenticated: true,
            subscriptions: onedriveSubscriptions.subscriptions || []
          }
        } catch {
          onedriveAuth.value = { authenticated: true, subscriptions: [] }
        }

        // Check Outlook subscriptions
        try {
          const outlookSubscriptions = await api.outlook.getSubscriptions()
          outlookAuth.value = {
            authenticated: true,
            subscriptions: outlookSubscriptions.subscriptions || []
          }
        } catch {
          outlookAuth.value = { authenticated: true, subscriptions: [] }
        }
      } else {
        onedriveAuth.value = { authenticated: false, subscriptions: [] }
        outlookAuth.value = { authenticated: false, subscriptions: [] }
      }

      // Check Steam auth status
      const steamStatus = await api.steam.getAuthStatus()
      steamAuth.value = {
        authenticated: steamStatus.authenticated,
        steam_id: steamStatus.steam_id || '',
        profile: steamStatus.profile || null
      }
    } catch (err: any) {
      if (err.status !== 401) {
        error.value = err.message || 'Failed to check authentication status'
      }
      console.error('Auth status check failed:', err)
    } finally {
      loading.value = false
    }
  }

  async function authenticateGitHub(): Promise<void> {
    try {
      await api.github.initiateAuth()
    } catch (err: any) {
      console.error('GitHub authentication error:', err)
      error.value = err.message || 'GitHub authentication failed'
      throw err
    }
  }

  async function authenticateTeams(): Promise<void> {
    try {
      await api.teams.initiateAuth()
    } catch (err: any) {
      console.error('Teams authentication error:', err)
      error.value = err.message || 'Teams authentication failed'
      throw err
    }
  }

  async function disconnectGitHub(): Promise<void> {
    loading.value = true
    error.value = null

    try {
      const result = await api.github.disconnect()
      if (result.success) {
        githubAuth.value = { authenticated: false, username: '' }
      } else {
        throw new Error(result.message || 'Failed to disconnect GitHub')
      }
    } catch (err: any) {
      error.value = err.message || 'GitHub disconnect failed'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function disconnectTeams(): Promise<void> {
    loading.value = true
    error.value = null

    try {
      const result = await api.teams.disconnect()
      if (result.success) {
        teamsAuth.value = { authenticated: false, user: '' }
      } else {
        throw new Error(result.message || 'Failed to disconnect Teams')
      }
    } catch (err: any) {
      error.value = err.message || 'Teams disconnect failed'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function createGitHubWebhook(repoOwner: string, repoName: string): Promise<any> {
    loading.value = true
    error.value = null

    try {
      const result = await api.github.createWebhook(repoOwner, repoName)
      return result
    } catch (err: any) {
      error.value = err.message || 'Failed to create GitHub webhook'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function createGitHubIssue(repoOwner: string, repoName: string, title: string, body: string): Promise<any> {
    loading.value = true
    error.value = null

    try {
      const result = await api.github.createIssue(repoOwner, repoName, title, body)
      return result
    } catch (err: any) {
      error.value = err.message || 'Failed to create GitHub issue'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function sendTeamsMessage(params: TeamsReactionParams): Promise<any> {
    loading.value = true
    error.value = null

    try {
      const result = await api.teams.sendMessage(params.message, params.reaction_type)
      return result
    } catch (err: any) {
      error.value = err.message || 'Failed to send Teams message'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function configureTeamsWebhook(webhookUrl: string): Promise<any> {
    loading.value = true
    error.value = null

    try {
      const result = await api.teams.configureWebhook(webhookUrl)
      return result
    } catch (err: any) {
      error.value = err.message || 'Failed to configure Teams webhook'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function sendTeamsWelcome(): Promise<any> {
    loading.value = true
    error.value = null

    try {
      const result = await api.teams.sendWelcomeMessage()
      return result
    } catch (err: any) {
      error.value = err.message || 'Failed to send welcome message'
      throw err
    } finally {
      loading.value = false
    }
  }

  function getServiceByName(serviceName: string): ServiceConfig | undefined {
    return availableServices.value.find(service => service.name === serviceName)
  }

  function getServiceActions(serviceName: string) {
    const service = getServiceByName(serviceName)
    return service?.actions || []
  }

  function getServiceReactions(serviceName: string) {
    const service = getServiceByName(serviceName)
    return service?.reactions || []
  }

  function clearError(): void {
    error.value = null
  }

  // OneDrive functions
  async function authenticateOneDrive(): Promise<void> {
    // OneDrive uses Microsoft auth, same as Teams
    await authenticateTeams()
  }

  async function subscribeOneDriveFolder(folderPath: string = 'root'): Promise<any> {
    loading.value = true
    error.value = null

    try {
      const result = await api.onedrive.subscribe(folderPath)
      await initializeAuthStatus() // Refresh subscriptions
      return result
    } catch (err: any) {
      error.value = err.message || 'Failed to subscribe to OneDrive folder'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function disconnectOneDrive(): Promise<void> {
    loading.value = true
    error.value = null

    try {
      // Delete all OneDrive subscriptions
      const subscriptions = onedriveAuth.value.subscriptions || []
      for (const sub of subscriptions) {
        await api.onedrive.deleteSubscription(sub.id)
      }
      
      onedriveAuth.value = { authenticated: true, subscriptions: [] }
      await initializeAuthStatus()
    } catch (err: any) {
      error.value = err.message || 'Failed to disconnect OneDrive'
      throw err
    } finally {
      loading.value = false
    }
  }

  // Outlook functions
  async function authenticateOutlook(): Promise<void> {
    await authenticateTeams()
  }

  async function subscribeOutlookFolder(mailboxFolder: string = 'inbox'): Promise<any> {
    loading.value = true
    error.value = null

    try {
      const result = await api.outlook.subscribe(mailboxFolder)
      await initializeAuthStatus() // Refresh subscriptions
      return result
    } catch (err: any) {
      error.value = err.message || 'Failed to subscribe to Outlook folder'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function disconnectOutlook(): Promise<void> {
    loading.value = true
    error.value = null

    try {
      // Delete all Outlook subscriptions
      const subscriptions = outlookAuth.value.subscriptions || []
      for (const sub of subscriptions) {
        await api.outlook.deleteSubscription(sub.id)
      }
      
      outlookAuth.value = { authenticated: true, subscriptions: [] }
      await initializeAuthStatus() // Refresh status
    } catch (err: any) {
      error.value = err.message || 'Failed to disconnect Outlook'
      throw err
    } finally {
      loading.value = false
    }
  }

  // Steam functions
  async function authenticateSteam(): Promise<void> {
    try {
      await api.steam.initiateAuth()
    } catch (err: any) {
      error.value = err.message || 'Steam authentication failed'
      throw err
    }
  }

  async function setSteamApiKey(apiKey: string): Promise<any> {
    loading.value = true
    error.value = null

    try {
      const result = await api.steam.setApiKey(apiKey)
      await initializeAuthStatus()
      return result
    } catch (err: any) {
      error.value = err.message || 'Failed to set Steam API key'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function disconnectSteam(): Promise<void> {
    loading.value = true
    error.value = null

    try {
      const result: any = await api.steam.disconnect()
      // Backend returns {status: "success", message: "..."} not {success: true}
      if (result.status === 'success') {
        steamAuth.value = { authenticated: false, steam_id: '', profile: null }
      } else {
        throw new Error(result.message || 'Failed to disconnect Steam')
      }
    } catch (err: any) {
      error.value = err.message || 'Steam disconnect failed'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function getSteamGames(): Promise<any> {
    loading.value = true
    error.value = null

    try {
      const result = await api.steam.getGames()
      return result
    } catch (err: any) {
      error.value = err.message || 'Failed to get Steam games'
      throw err
    } finally {
      loading.value = false
    }
  }

  return {
    // State
    githubAuth,
    teamsAuth,
    onedriveAuth,
    outlookAuth,
    steamAuth,
    loading,
    error,
    availableServices,

    // Getters
    isGitHubAuthenticated,
    isTeamsAuthenticated,
    isOneDriveAuthenticated,
    isOutlookAuthenticated,
    isSteamAuthenticated,
    githubUsername,
    teamsUser,
    steamProfile,

    // Actions
    initializeAuthStatus,
    
    // GitHub
    authenticateGitHub,
    disconnectGitHub,
    createGitHubWebhook,
    createGitHubIssue,
    
    // Teams
    authenticateTeams,
    disconnectTeams,
    sendTeamsMessage,
    configureTeamsWebhook,
    sendTeamsWelcome,
    
    // OneDrive
    authenticateOneDrive,
    subscribeOneDriveFolder,
    disconnectOneDrive,
    
    // Outlook
    authenticateOutlook,
    subscribeOutlookFolder,
    disconnectOutlook,
    
    // Steam
    authenticateSteam,
    setSteamApiKey,
    disconnectSteam,
    getSteamGames,
    
    // Utilities
    getServiceByName,
    getServiceActions,
    getServiceReactions,
    clearError
  }
})
