import type {
  User,
  UserCreate,
  UserUpdate,
  LoginCredentials,
  Token,
  ApiResponse,
  Area,
  AboutResponse
} from '@/types'

function getApiBase(): string {
  if (import.meta.env.VITE_API_BASE) {
    return import.meta.env.VITE_API_BASE
  }
  
  const hostname = location.hostname
  const apiPort = location.port === '8081' ? '8080' : '8080'
  
  const apiBase = `${location.protocol}//${hostname}:${apiPort}`
  console.log('[API] Detected API Base URL:', apiBase)
  console.log('[API] location.hostname:', hostname, 'location.port:', location.port)
  return apiBase
}

const API_BASE = "http://" + location.hostname + ":8080"

class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message)
    this.name = 'ApiError'
  }
}

async function handleResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    const errorText = await response.text()
    let errorMessage = `HTTP ${response.status}: ${response.statusText}`

    try {
      const errorData = JSON.parse(errorText)
      errorMessage = errorData.detail || errorData.message || errorMessage
    } catch {
      errorMessage = errorText || errorMessage
    }

    throw new ApiError(response.status, errorMessage)
  }

  const text = await response.text()
  if (!text) return {} as T

  try {
    return JSON.parse(text)
  } catch {
    return text as unknown as T
  }
}

function getAuthToken(): string | null {
  return localStorage.getItem('access_token')
}

function setAuthToken(token: string): void {
  localStorage.setItem('access_token', token)
}

function removeAuthToken(): void {
  localStorage.removeItem('access_token')
}

function createHeaders(includeAuth = false): HeadersInit {
  const headers: HeadersInit = {
    'Content-Type': 'application/json',
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Headers': 'Origin, X-Requested-With, Content-Type, Accept',
  }

  if (includeAuth) {
    const token = getAuthToken()
    if (token) {
      headers.Authorization = `Bearer ${token}`
    }
  }

  return headers
}

export const authApi = {
  async login(credentials: LoginCredentials): Promise<Token> {
    const response = await fetch(`${API_BASE}/auth/login`, {
      method: 'POST',
      mode: 'cors',
      headers: createHeaders(),
      body: JSON.stringify(credentials),
    })

    const token = await handleResponse<Token>(response)
    setAuthToken(token.access_token)
    return token
  },

  async logout(): Promise<void> {
    const token = getAuthToken()
    if (token) {
      try {
        await fetch(`${API_BASE}/auth/logout`, {
          method: 'POST',
          headers: createHeaders(),
          body: JSON.stringify({ token }),
        })
      } catch (error) {
        console.error('Logout error:', error)
      }
    }
    removeAuthToken()
  },

  isAuthenticated(): boolean {
    return !!getAuthToken()
  },

  getToken(): string | null {
    return getAuthToken()
  },

  async getCurrentUser(): Promise<User> {
    const response = await fetch(`${API_BASE}/auth/me`, {
      method: 'GET',
      headers: createHeaders(true),
    })

    return handleResponse<User>(response)
  }
}

export const usersApi = {
  async createUser(userData: UserCreate): Promise<User> {
    console.log(API_BASE)
    const response = await fetch(`${API_BASE}/users/`, {
      method: 'POST',
      mode: 'cors',
      headers: createHeaders(),
      body: JSON.stringify(userData),
    })

    return handleResponse<User>(response)
  },

  async getUsers(): Promise<User[]> {
    const response = await fetch(`${API_BASE}/users/`, {
      method: 'GET',
      headers: createHeaders(true),
    })

    return handleResponse<User[]>(response)
  },

  async getUser(userId: number): Promise<User> {
    const response = await fetch(`${API_BASE}/users/${userId}`, {
      method: 'GET',
      headers: createHeaders(true),
    })

    return handleResponse<User>(response)
  },

  async updateUser(userId: number, userData: UserUpdate): Promise<User> {
    const response = await fetch(`${API_BASE}/users/${userId}`, {
      method: 'PUT',
      headers: createHeaders(true),
      body: JSON.stringify(userData),
    })

    return handleResponse<User>(response)
  },

  async deleteUser(userId: number): Promise<void> {
    const response = await fetch(`${API_BASE}/users/${userId}`, {
      method: 'DELETE',
      headers: createHeaders(true),
    })

    await handleResponse<void>(response)
  }
}

export const areasApi = {
  async getAreas(): Promise<Area[]> {
    const response = await fetch(`${API_BASE}/areas/`, {
      method: 'GET',
      headers: createHeaders(true),
    })

    return handleResponse<Area[]>(response)
  },

  async createArea(area: Omit<Area, 'id' | 'user_id'>): Promise<Area> {
    const response = await fetch(`${API_BASE}/areas/`, {
      method: 'POST',
      headers: createHeaders(true),
      body: JSON.stringify(area),
    })

    return handleResponse<Area>(response)
  },

  async getArea(areaId: number): Promise<Area> {
    const response = await fetch(`${API_BASE}/areas/${areaId}`, {
      method: 'GET',
      headers: createHeaders(true),
    })

    return handleResponse<Area>(response)
  },

  async updateArea(areaId: number, area: Partial<Omit<Area, 'id' | 'user_id'>>): Promise<Area> {
    const response = await fetch(`${API_BASE}/areas/${areaId}`, {
      method: 'PUT',
      headers: createHeaders(true),
      body: JSON.stringify(area),
    })

    return handleResponse<Area>(response)
  },

  async deleteArea(areaId: number): Promise<void> {
    const response = await fetch(`${API_BASE}/areas/${areaId}`, {
      method: 'DELETE',
      headers: createHeaders(true),
    })

    await handleResponse<void>(response)
  }
}

export const systemApi = {
  async getAbout(): Promise<AboutResponse> {
    const response = await fetch(`${API_BASE}/about.json`, {
      method: 'GET',
    })

    return handleResponse<AboutResponse>(response)
  },

  async getHealth(): Promise<{ message: string }> {
    const response = await fetch(`${API_BASE}/`, {
      method: 'GET',
    })

    return handleResponse<{ message: string }>(response)
  }
}

export const githubApi = {
  async initiateAuth(): Promise<void> {
    const response = await fetch(`${API_BASE}/github/auth-url`, {
      method: 'GET',
      headers: createHeaders(true),
    })

    const data = await handleResponse<{ auth_url: string; message: string }>(response)

    window.location.href = data.auth_url
  },

  async createWebhook(repoOwner: string, repoName: string): Promise<any> {
    const response = await fetch(`${API_BASE}/github/create-webhook`, {
      method: 'POST',
      headers: createHeaders(true),
      body: JSON.stringify({
        repo_owner: repoOwner,
        repo_name: repoName
      }),
    })

    return handleResponse(response)
  },

  async createIssue(repoOwner: string, repoName: string, title: string, body: string): Promise<any> {
    const response = await fetch(`${API_BASE}/github/issue`, {
      method: 'POST',
      headers: createHeaders(true),
      body: JSON.stringify({
        repo_owner: repoOwner,
        repo_name: repoName,
        title,
        body
      }),
    })

    return handleResponse(response)
  },

  async getAuthStatus(): Promise<{ authenticated: boolean; username?: string }> {
    try {
      const response = await fetch(`${API_BASE}/github/status`, {
        method: 'GET',
        headers: createHeaders(true),
      })

      return handleResponse<{ authenticated: boolean; username?: string }>(response)
    } catch (error) {
      console.error('GitHub auth status check failed:', error)
      return { authenticated: false }
    }
  },

  async disconnect(): Promise<{ success: boolean; message: string }> {
    const response = await fetch(`${API_BASE}/github/disconnect`, {
      method: 'POST',
      headers: createHeaders(true),
    })

    return handleResponse<{ success: boolean; message: string }>(response)
  }
}

// Microsoft Teams API
export const teamsApi = {
  async initiateAuth(): Promise<void> {
    const response = await fetch(`${API_BASE}/microsoft/auth-url`, {
      method: 'GET',
      headers: createHeaders(true),
    })

    const data = await handleResponse<{ auth_url: string; message: string }>(response)
    window.location.href = data.auth_url
  },

  async sendMessage(message: string, messageType: string = 'info'): Promise<any> {
    const response = await fetch(`${API_BASE}/microsoft/teams/send-message`, {
      method: 'POST',
      headers: createHeaders(true),
      body: JSON.stringify({ message, reaction_type: messageType }),
    })

    return handleResponse(response)
  },

  async sendWelcomeMessage(): Promise<any> {
    const response = await fetch(`${API_BASE}/microsoft/teams/send-message`, {
      method: 'POST',
      headers: createHeaders(true),
      body: JSON.stringify({ message: '🎉 Welcome to AREA Teams integration!' }),
    })

    return handleResponse(response)
  },

  async getAuthStatus(): Promise<{ authenticated: boolean; user?: string }> {
    try {
      const response = await fetch(`${API_BASE}/microsoft/status`, {
        method: 'GET',
        headers: createHeaders(true),
      })

      return handleResponse<{ authenticated: boolean; user?: string }>(response)
    } catch (error) {
      console.error('Teams auth status check failed:', error)
      return { authenticated: false }
    }
  },

  async disconnect(): Promise<{ success: boolean; message: string }> {
    const response = await fetch(`${API_BASE}/microsoft/disconnect`, {
      method: 'POST',
      headers: createHeaders(true),
    })

    return handleResponse<{ success: boolean; message: string }>(response)
  },

  async configureWebhook(webhookUrl: string): Promise<any> {
    const response = await fetch(`${API_BASE}/microsoft/configure-webhook`, {
      method: 'POST',
      headers: createHeaders(true),
      body: JSON.stringify({ webhook_url: webhookUrl }),
    })

    return handleResponse(response)
  }
}

// OneDrive API
export const onedriveApi = {
  async subscribe(folderPath: string = 'root'): Promise<any> {
    const response = await fetch(`${API_BASE}/microsoft/onedrive/subscribe`, {
      method: 'POST',
      headers: createHeaders(true),
      body: JSON.stringify({ folder_path: folderPath }),
    })

    return handleResponse(response)
  },

  async getSubscriptions(): Promise<{ subscriptions: any[] }> {
    const response = await fetch(`${API_BASE}/microsoft/onedrive/subscriptions`, {
      method: 'GET',
      headers: createHeaders(true),
    })

    return handleResponse<{ subscriptions: any[] }>(response)
  },

  async deleteSubscription(subscriptionId: string): Promise<any> {
    const response = await fetch(`${API_BASE}/microsoft/onedrive/subscriptions/${subscriptionId}`, {
      method: 'DELETE',
      headers: createHeaders(true),
    })

    return handleResponse(response)
  },

  async listFiles(folderPath: string = 'root'): Promise<any> {
    const response = await fetch(`${API_BASE}/microsoft/onedrive/files?folder_path=${encodeURIComponent(folderPath)}`, {
      method: 'GET',
      headers: createHeaders(true),
    })

    return handleResponse(response)
  }
}

// Outlook API
export const outlookApi = {
  async subscribe(mailboxFolder: string = 'inbox'): Promise<any> {
    const response = await fetch(`${API_BASE}/microsoft/outlook/subscribe`, {
      method: 'POST',
      headers: createHeaders(true),
      body: JSON.stringify({ mailbox_folder: mailboxFolder }),
    })

    return handleResponse(response)
  },

  async getSubscriptions(): Promise<{ subscriptions: any[] }> {
    const response = await fetch(`${API_BASE}/microsoft/outlook/subscriptions`, {
      method: 'GET',
      headers: createHeaders(true),
    })

    return handleResponse<{ subscriptions: any[] }>(response)
  },

  async deleteSubscription(subscriptionId: string): Promise<any> {
    const response = await fetch(`${API_BASE}/microsoft/outlook/subscriptions/${subscriptionId}`, {
      method: 'DELETE',
      headers: createHeaders(true),
    })

    return handleResponse(response)
  },

  async markAsRead(messageId: string): Promise<any> {
    const response = await fetch(`${API_BASE}/microsoft/outlook/mark-read/${messageId}`, {
      method: 'POST',
      headers: createHeaders(true),
    })

    return handleResponse(response)
  },

  async replyToEmail(messageId: string, replyText: string, replyAll: boolean = false): Promise<any> {
    const response = await fetch(`${API_BASE}/microsoft/outlook/reply/${messageId}?reply_all=${replyAll}`, {
      method: 'POST',
      headers: createHeaders(true),
      body: JSON.stringify({ reply_text: replyText }),
    })

    return handleResponse(response)
  }
}

// Steam API
export const steamApi = {
  async initiateAuth(): Promise<void> {
    const response = await fetch(`${API_BASE}/steam/auth-url`, {
      method: 'GET',
      headers: createHeaders(true),
    })

    const data = await handleResponse<{ auth_url: string; message: string }>(response)
    window.location.href = data.auth_url
  },

  async setApiKey(apiKey: string): Promise<any> {
    const response = await fetch(`${API_BASE}/steam/api-key`, {
      method: 'POST',
      headers: createHeaders(true),
      body: JSON.stringify({ api_key: apiKey }),
    })

    return handleResponse(response)
  },

  async refreshApiKey(): Promise<any> {
    const response = await fetch(`${API_BASE}/steam/api-key`, {
      method: 'PUT',
      headers: createHeaders(true),
    })

    return handleResponse(response)
  },

  async getAuthStatus(): Promise<{ authenticated: boolean; steam_id?: string; profile?: any }> {
    try {
      const response = await fetch(`${API_BASE}/steam/status`, {
        method: 'GET',
        headers: createHeaders(true),
      })

      return handleResponse<{ authenticated: boolean; steam_id?: string; profile?: any }>(response)
    } catch (error) {
      console.error('Steam auth status check failed:', error)
      return { authenticated: false }
    }
  },

  async disconnect(): Promise<{ status: string; message: string }> {
    const response = await fetch(`${API_BASE}/steam/disconnect`, {
      method: 'POST',
      headers: createHeaders(true),
    })

    return handleResponse<{ status: string; message: string }>(response)
  },

  async getGames(): Promise<any> {
    const response = await fetch(`${API_BASE}/steam/games`, {
      method: 'GET',
      headers: createHeaders(true),
    })

    return handleResponse(response)
  }
}

export const api = {
  auth: authApi,
  users: usersApi,
  areas: areasApi,
  system: systemApi,
  github: githubApi,
  teams: teamsApi,
  onedrive: onedriveApi,
  outlook: outlookApi,
  steam: steamApi,
}

export default api
