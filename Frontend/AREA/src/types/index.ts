export interface User {
  id: number
  email: string
  username: string
  is_active: boolean
  is_admin: boolean
  github_user_token?: string
  microsoft_user_token?: string
  steam_id?: string
}

export interface UserCreate {
  email: string
  username: string
  password: string
  is_active?: boolean
}

export interface UserUpdate {
  email?: string
  username?: string
  password?: string
  is_active?: boolean
}

export interface LoginCredentials {
  email: string
  password: string
}

export interface Token {
  access_token: string
  token_type?: string
}

export interface ApiResponse<T = any> {
  data?: T
  message?: string
  error?: string
}

export interface Area {
  id: number
  user_id: number
  action: string
  action_config: Record<string, any>
  reaction: string
  reaction_config: Record<string, any>
}

export interface ActionConfig {
  service: string
  name: string
  parameters: Record<string, any>
}

export interface ReactionConfig {
  service: string
  name: string
  parameters: Record<string, any>
}

export interface Service {
  name: string
  actions: ServiceAction[]
  reactions: ServiceReaction[]
}

export interface ServiceAction {
  name: string
  description: string
}

export interface ServiceReaction {
  name: string
  description: string
}

export interface AboutResponse {
  client: {
    host: string
  }
  server: {
    current_time: number
    services: Service[]
  }
}

export interface GitHubOAuthResponse {
  access_token: string
  token_type: string
}

export interface GitHubWebhookConfig {
  name: string
  active: boolean
  events: string[]
  config: {
    url: string
    content_type: string
    insecure_ssl: string
  }
}

export interface GitHubIssue {
  title: string
  body: string
  assignee?: string
  labels?: string[]
}

export interface TeamsMessage {
  "@type": string
  "@context": string
  themeColor: string
  summary: string
  sections: TeamsMessageSection[]
}

export interface TeamsMessageSection {
  activityTitle: string
  activitySubtitle: string
  activityImage?: string
  text: string
  markdown?: boolean
}

export interface TeamsWebhookResponse {
  status: string
  action?: string
  original_message?: string
  reaction_sent?: string
}

export interface ServiceConfig {
  name: string
  display_name: string
  description: string
  auth_required: boolean
  auth_url?: string
  actions: ServiceAction[]
  reactions: ServiceReaction[]
}

export interface GitHubActionParams {
  repository?: string
  branch?: string
  event_types?: string[]
}

export interface GitHubReactionParams {
  repository: string
  issue_title: string
  issue_body: string
  assignee?: string
  labels?: string[]
}

export interface TeamsActionParams {
  webhook_url?: string
  channel_name?: string
  trigger_words?: string[]
}

export interface TeamsReactionParams {
  message: string
  reaction_type?: 'info' | 'success' | 'warning' | 'error' | 'celebration' | 'thinking' | 'robot'
  auto_reply?: boolean
}
