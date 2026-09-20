# 🏗 Architecture Diagrams - AREA Platform

> *Visual representation of the Action-Reaction Platform system design*

---

## 📋 Table of Contents

- [Overview](#overview)
- [UML Class Diagram](#uml-class-diagram)
- [Sequence Diagrams](#sequence-diagrams)
- [System Architecture](#system-architecture)
- [Database Schema](#database-schema)
- [Component Relationships](#component-relationships)

---

## Overview

This document provides comprehensive visual documentation of the AREA Platform architecture, including:

- **UML Class Diagram** - Core entities and their relationships
- **Sequence Diagrams** - Process flows and interactions
- **System Architecture** - High-level component overview
- **Database Schema** - Data model relationships

---

## UML Class Diagram

### Core Domain Model

```mermaid
classDiagram
    class User {
        +int id
        +string email
        +string username
        +string password_hash
        +datetime created_at
        +datetime updated_at
        +boolean is_verified
        +boolean is_active
        +string[] oauth_providers
        +register(email, password) boolean
        +verify_account(token) boolean
        +authenticate(credentials) User
        +connect_oauth(provider, token) boolean
        +get_subscribed_services() Service[]
        +create_area(config) Area
    }

    class Service {
        +string name
        +string display_name
        +string description
        +string icon_url
        +string auth_type
        +dict oauth_config
        +boolean is_active
        +datetime created_at
        +validate_connection(credentials) boolean
        +get_available_actions() Action[]
        +get_available_reactions() Reaction[]
        +refresh_token(user_id) boolean
    }

    class UserService {
        +int user_id
        +string service_name
        +dict credentials
        +dict configuration
        +datetime connected_at
        +datetime last_sync
        +boolean is_active
        +string status
        +refresh_credentials() boolean
        +test_connection() boolean
    }

    class Action {
        +string id
        +string service_name
        +string name
        +string display_name
        +string description
        +dict parameters_schema
        +string trigger_type
        +int polling_interval
        +validate_parameters(params) boolean
        +check_trigger(credentials, params, last_check) TriggerResult
        +get_parameter_schema() dict
    }

    class Reaction {
        +string id
        +string service_name
        +string name
        +string display_name
        +string description
        +dict parameters_schema
        +string execution_type
        +validate_parameters(params) boolean
        +execute(credentials, params, trigger_data) ExecutionResult
        +get_parameter_schema() dict
    }

    class Area {
        +int id
        +int user_id
        +string name
        +string description
        +boolean is_active
        +datetime created_at
        +datetime updated_at
        +datetime last_triggered
        +int trigger_count
        +ActionConfig action_config
        +ReactionConfig reaction_config
        +dict metadata
        +activate() boolean
        +deactivate() boolean
        +test_execution() TestResult
        +get_execution_history() AreaExecution[]
    }

    class ActionConfig {
        +int area_id
        +string action_id
        +dict parameters
        +dict conditions
        +boolean is_valid
        +datetime created_at
        +validate() boolean
        +get_action() Action
    }

    class ReactionConfig {
        +int area_id
        +string reaction_id
        +dict parameters
        +dict field_mappings
        +boolean is_valid
        +datetime created_at
        +validate() boolean
        +get_reaction() Reaction
    }

    class AreaExecution {
        +int id
        +int area_id
        +datetime executed_at
        +string status
        +dict trigger_data
        +dict execution_result
        +string error_message
        +float execution_time
        +boolean success
        +get_area() Area
        +get_logs() ExecutionLog[]
    }

    class Hook {
        +int id
        +string action_id
        +int user_id
        +datetime last_check
        +int check_interval
        +boolean is_active
        +string status
        +dict last_result
        +int consecutive_failures
        +check_and_trigger() boolean
        +update_last_check(timestamp) void
        +handle_failure(error) void
    }

    class ExecutionLog {
        +int id
        +int execution_id
        +string level
        +string message
        +dict context
        +datetime timestamp
        +string component
    }

    class OAuth2Token {
        +int id
        +int user_id
        +string service_name
        +string access_token
        +string refresh_token
        +datetime expires_at
        +dict token_info
        +datetime created_at
        +boolean is_expired() boolean
        +refresh() boolean
    }

    %% Relationships
    User "1" --> "0..*" UserService : subscribes_to
    User "1" --> "0..*" Area : creates
    User "1" --> "0..*" OAuth2Token : has_tokens
    
    Service "1" --> "0..*" UserService : provides
    Service "1" --> "0..*" Action : offers
    Service "1" --> "0..*" Reaction : provides
    
    Area "1" --> "1" ActionConfig : has_action
    Area "1" --> "1" ReactionConfig : has_reaction
    Area "1" --> "0..*" AreaExecution : executes
    
    Action "1" --> "0..*" ActionConfig : configured_in
    Action "1" --> "0..*" Hook : monitored_by
    
    Reaction "1" --> "0..*" ReactionConfig : configured_in
    
    Hook "1" --> "0..*" AreaExecution : triggers
    
    AreaExecution "1" --> "0..*" ExecutionLog : generates
    
    ActionConfig "0..*" --> "1" Action : references
    ReactionConfig "0..*" --> "1" Reaction : references
```

---

## Sequence Diagrams

### 1. User Registration & Service Connection

```mermaid
sequenceDiagram
    participant U as User
    participant WC as Web Client
    participant API as API Server
    participant DB as Database
    participant OAuth as OAuth Provider
    
    Note over U,OAuth: User Registration Flow
    U->>WC: Fill registration form
    WC->>API: POST /auth/register
    API->>DB: Create user record
    API->>U: Send verification email
    U->>API: Click verification link
    API->>DB: Update user.is_verified = true
    API-->>WC: Registration complete
    
    Note over U,OAuth: Service Connection Flow
    U->>WC: Click "Connect Discord"
    WC->>API: GET /services/discord/auth-url
    API-->>WC: Return OAuth URL
    WC->>OAuth: Redirect to OAuth provider
    OAuth->>U: Show authorization page
    U->>OAuth: Approve permissions
    OAuth->>API: Callback with auth code
    API->>OAuth: Exchange code for tokens
    OAuth-->>API: Return access/refresh tokens
    API->>DB: Store user service connection
    API-->>WC: Connection successful
```

### 2. AREA Creation & Configuration

```mermaid
sequenceDiagram
    participant U as User
    participant WC as Web Client
    participant API as API Server
    participant DB as Database
    participant HS as Hook System
    
    Note over U,HS: AREA Creation Flow
    U->>WC: Open AREA Builder
    WC->>API: GET /services (get available services)
    API->>DB: Query user's connected services
    API-->>WC: Return service list with actions/reactions
    
    U->>WC: Select Action (Discord: New Message)
    U->>WC: Configure action parameters
    U->>WC: Select Reaction (Gmail: Send Email)
    U->>WC: Configure reaction parameters
    U->>WC: Set AREA name & description
    
    WC->>API: POST /areas (create AREA)
    API->>DB: Validate action/reaction configs
    API->>DB: Create Area record
    API->>DB: Create ActionConfig record
    API->>DB: Create ReactionConfig record
    API->>HS: Register new hook for action
    HS->>DB: Create Hook record
    API-->>WC: AREA created successfully
    
    Note over U,HS: AREA Activation
    U->>WC: Click "Activate AREA"
    WC->>API: PUT /areas/{id}/activate
    API->>DB: Update area.is_active = true
    API->>HS: Start monitoring hook
    HS->>HS: Schedule periodic checks
    API-->>WC: AREA activated
```

### 3. Hook Trigger & Execution Flow

```mermaid
sequenceDiagram
    participant HS as Hook System
    participant API as API Server
    participant SVC as Service API
    participant DB as Database
    participant NTF as Notification System
    participant U as User
    
    Note over HS,U: Automated Trigger Flow
    loop Every polling interval
        HS->>DB: Get active hooks to check
        HS->>DB: Get hook's last check timestamp
        HS->>SVC: Check for new events (e.g., Discord messages)
        
        alt New event detected
            SVC-->>HS: Return trigger data
            HS->>DB: Get associated AREAs
            HS->>DB: Create AreaExecution record
            
            loop For each triggered AREA
                HS->>DB: Get reaction configuration
                HS->>API: Execute reaction
                API->>SVC: Call service API (e.g., send Gmail)
                
                alt Execution successful
                    SVC-->>API: Success response
                    API->>DB: Update execution status = success
                    API->>NTF: Send success notification
                else Execution failed
                    SVC-->>API: Error response
                    API->>DB: Update execution status = failed
                    API->>DB: Log error details
                    API->>NTF: Send failure notification
                end
            end
            
            HS->>DB: Update hook.last_check timestamp
            HS->>DB: Increment trigger counters
            
        else No new events
            HS->>DB: Update hook.last_check timestamp
        end
    end
    
    Note over HS,U: User Notification
    NTF->>U: Push notification / Email
```

### 4. Error Handling & Recovery

```mermaid
sequenceDiagram
    participant HS as Hook System
    participant API as API Server
    participant SVC as Service API
    participant DB as Database
    participant ADMIN as Admin System
    
    Note over HS,ADMIN: Error Handling Flow
    HS->>SVC: Check for triggers
    SVC-->>HS: Network timeout / API error
    
    HS->>DB: Increment consecutive_failures
    HS->>DB: Log error details
    
    alt Failure count < threshold
        HS->>HS: Schedule retry with backoff
        HS->>SVC: Retry request
    else Failure count >= threshold
        HS->>DB: Set hook status = 'disabled'
        HS->>ADMIN: Send alert notification
        HS->>DB: Create system notification for user
    end
    
    Note over HS,ADMIN: Token Refresh Flow
    HS->>SVC: API call with expired token
    SVC-->>HS: 401 Unauthorized
    HS->>API: Refresh OAuth token
    API->>SVC: Call token refresh endpoint
    
    alt Token refresh successful
        SVC-->>API: New access token
        API->>DB: Update stored token
        HS->>SVC: Retry original request with new token
    else Token refresh failed
        API->>DB: Mark service connection as expired
        API->>DB: Create notification for user to reconnect
    end
```

---

## System Architecture

### High-Level Component Diagram

```mermaid
graph TB
    subgraph "Client Layer"
        WEB[Web Client<br/>Vue.js + TypeScript]
        MOBILE[Mobile Client<br/>Android APK]
    end
    
    subgraph "API Gateway"
        NGINX[Nginx<br/>Load Balancer]
    end
    
    subgraph "Application Layer"
        API[FastAPI Server<br/>Python 3.11]
        HOOKS[Hook System<br/>Background Tasks]
        AUTH[Authentication<br/>JWT + OAuth2]
    end
    
    subgraph "Service Layer"
        SVC_MGR[Service Manager]
        ACTION_ENG[Action Engine]
        REACTION_ENG[Reaction Engine]
        NOTIF[Notification System]
    end
    
    subgraph "Data Layer"
        POSTGRES[(PostgreSQL<br/>Primary Database)]
        REDIS[(Redis<br/>Cache & Sessions)]
    end
    
    subgraph "External Services"
        DISCORD[Discord API]
        GMAIL[Gmail API]
        GITHUB[GitHub API]
        ONEDRIVE[OneDrive API]
    end
    
    %% Client connections
    WEB --> NGINX
    MOBILE --> NGINX
    
    %% API Gateway
    NGINX --> API
    
    %% Application layer connections
    API --> AUTH
    API --> SVC_MGR
    API --> HOOKS
    
    %% Service layer connections
    SVC_MGR --> ACTION_ENG
    SVC_MGR --> REACTION_ENG
    HOOKS --> ACTION_ENG
    HOOKS --> REACTION_ENG
    REACTION_ENG --> NOTIF
    
    %% Data layer connections
    API --> POSTGRES
    API --> REDIS
    AUTH --> REDIS
    HOOKS --> POSTGRES
    
    %% External service connections
    ACTION_ENG --> DISCORD
    ACTION_ENG --> GMAIL
    ACTION_ENG --> GITHUB
    ACTION_ENG --> ONEDRIVE
    
    REACTION_ENG --> DISCORD
    REACTION_ENG --> GMAIL
    REACTION_ENG --> GITHUB
    REACTION_ENG --> ONEDRIVE
    
    style WEB fill:#42b883
    style MOBILE fill:#42b883
    style API fill:#ff6b6b
    style POSTGRES fill:#336791
    style REDIS fill:#dc382d
```

---

## Database Schema

### Entity Relationship Diagram

```mermaid
erDiagram
    users {
        int id PK
        string email UK
        string username UK
        string password_hash
        boolean is_verified
        boolean is_active
        datetime created_at
        datetime updated_at
    }
    
    services {
        string name PK
        string display_name
        string description
        string icon_url
        string auth_type
        json oauth_config
        boolean is_active
        datetime created_at
    }
    
    user_services {
        int id PK
        int user_id FK
        string service_name FK
        json credentials
        json configuration
        datetime connected_at
        datetime last_sync
        boolean is_active
        string status
    }
    
    actions {
        string id PK
        string service_name FK
        string name
        string display_name
        string description
        json parameters_schema
        string trigger_type
        int polling_interval
    }
    
    reactions {
        string id PK
        string service_name FK
        string name
        string display_name
        string description
        json parameters_schema
        string execution_type
    }
    
    areas {
        int id PK
        int user_id FK
        string name
        string description
        boolean is_active
        datetime created_at
        datetime updated_at
        datetime last_triggered
        int trigger_count
        json metadata
    }
    
    action_configs {
        int id PK
        int area_id FK
        string action_id FK
        json parameters
        json conditions
        boolean is_valid
        datetime created_at
    }
    
    reaction_configs {
        int id PK
        int area_id FK
        string reaction_id FK
        json parameters
        json field_mappings
        boolean is_valid
        datetime created_at
    }
    
    area_executions {
        int id PK
        int area_id FK
        datetime executed_at
        string status
        json trigger_data
        json execution_result
        string error_message
        float execution_time
        boolean success
    }
    
    hooks {
        int id PK
        string action_id FK
        int user_id FK
        datetime last_check
        int check_interval
        boolean is_active
        string status
        json last_result
        int consecutive_failures
    }
    
    oauth2_tokens {
        int id PK
        int user_id FK
        string service_name FK
        string access_token
        string refresh_token
        datetime expires_at
        json token_info
        datetime created_at
    }
    
    execution_logs {
        int id PK
        int execution_id FK
        string level
        string message
        json context
        datetime timestamp
        string component
    }
    
    %% Relationships
    users ||--o{ user_services : "subscribes to"
    users ||--o{ areas : "creates"
    users ||--o{ oauth2_tokens : "has tokens"
    users ||--o{ hooks : "owns"
    
    services ||--o{ user_services : "provides"
    services ||--o{ actions : "offers"
    services ||--o{ reactions : "provides"
    
    areas ||--|| action_configs : "has action"
    areas ||--|| reaction_configs : "has reaction"
    areas ||--o{ area_executions : "executes"
    
    actions ||--o{ action_configs : "configured in"
    actions ||--o{ hooks : "monitored by"
    
    reactions ||--o{ reaction_configs : "configured in"
    
    area_executions ||--o{ execution_logs : "generates"
```

---

## Component Relationships

### Service Integration Architecture

```mermaid
graph LR
    subgraph "Core Domain"
        USER[User]
        AREA[Area]
        ACTION[Action]
        REACTION[Reaction]
    end
    
    subgraph "Service Abstraction"
        BASE_SVC[BaseService]
        BASE_ACTION[BaseAction]
        BASE_REACTION[BaseReaction]
    end
    
    subgraph "Discord Integration"
        DISCORD_SVC[DiscordService]
        DISCORD_NEW_MSG[DiscordNewMessage]
        DISCORD_SEND_MSG[DiscordSendMessage]
    end
    
    subgraph "Gmail Integration"
        GMAIL_SVC[GmailService]
        GMAIL_NEW_EMAIL[GmailNewEmail]
        GMAIL_SEND_EMAIL[GmailSendEmail]
    end
    
    subgraph "GitHub Integration"
        GITHUB_SVC[GitHubService]
        GITHUB_NEW_ISSUE[GitHubNewIssue]
        GITHUB_CREATE_ISSUE[GitHubCreateIssue]
    end
    
    %% Inheritance relationships
    BASE_SVC --> DISCORD_SVC
    BASE_SVC --> GMAIL_SVC
    BASE_SVC --> GITHUB_SVC
    
    BASE_ACTION --> DISCORD_NEW_MSG
    BASE_ACTION --> GMAIL_NEW_EMAIL
    BASE_ACTION --> GITHUB_NEW_ISSUE
    
    BASE_REACTION --> DISCORD_SEND_MSG
    BASE_REACTION --> GMAIL_SEND_EMAIL
    BASE_REACTION --> GITHUB_CREATE_ISSUE
    
    %% Usage relationships
    USER --> AREA
    AREA --> ACTION
    AREA --> REACTION
    
    ACTION --> BASE_ACTION
    REACTION --> BASE_REACTION
    
    style BASE_SVC fill:#e1f5fe
    style BASE_ACTION fill:#f3e5f5
    style BASE_REACTION fill:#e8f5e8
```

### Hook System Flow

```mermaid
graph TD
    START[Hook System Start]
    LOAD_HOOKS[Load Active Hooks]
    CHECK_DUE{Hook Due for Check?}
    GET_ACTION[Get Action Instance]
    CHECK_TRIGGER[Check Action Trigger]
    TRIGGER_FOUND{New Trigger Data?}
    GET_AREAS[Get Associated AREAs]
    EXECUTE_REACTION[Execute Reaction]
    LOG_SUCCESS[Log Successful Execution]
    LOG_FAILURE[Log Failed Execution]
    UPDATE_HOOK[Update Hook Timestamp]
    SCHEDULE_NEXT[Schedule Next Check]
    
    START --> LOAD_HOOKS
    LOAD_HOOKS --> CHECK_DUE
    CHECK_DUE -->|Yes| GET_ACTION
    CHECK_DUE -->|No| SCHEDULE_NEXT
    GET_ACTION --> CHECK_TRIGGER
    CHECK_TRIGGER --> TRIGGER_FOUND
    TRIGGER_FOUND -->|Yes| GET_AREAS
    TRIGGER_FOUND -->|No| UPDATE_HOOK
    GET_AREAS --> EXECUTE_REACTION
    EXECUTE_REACTION -->|Success| LOG_SUCCESS
    EXECUTE_REACTION -->|Failure| LOG_FAILURE
    LOG_SUCCESS --> UPDATE_HOOK
    LOG_FAILURE --> UPDATE_HOOK
    UPDATE_HOOK --> SCHEDULE_NEXT
    SCHEDULE_NEXT --> CHECK_DUE
    
    style START fill:#4caf50
    style TRIGGER_FOUND fill:#ff9800
    style LOG_SUCCESS fill:#8bc34a
    style LOG_FAILURE fill:#f44336
```

---

## Implementation Notes

### Design Patterns Used

1. **Repository Pattern** - Data access abstraction
2. **Factory Pattern** - Service and action/reaction instantiation
3. **Observer Pattern** - Hook system for event monitoring
4. **Strategy Pattern** - Different authentication methods
5. **Builder Pattern** - AREA configuration construction

### Key Design Decisions

1. **Polymorphic Services** - All services inherit from BaseService for consistency
2. **Configurable Actions/Reactions** - JSON schema for parameter validation
3. **Async Hook System** - Non-blocking trigger checking
4. **Token Management** - Automatic OAuth2 token refresh
5. **Audit Trail** - Complete execution logging for debugging

### Scalability Considerations

1. **Horizontal Scaling** - Stateless API design
2. **Background Processing** - Separate hook system from API
3. **Caching Strategy** - Redis for sessions and frequent queries
4. **Database Optimization** - Indexed queries and connection pooling
5. **Rate Limiting** - API call throttling for external services

---

*Last updated: October 2025 | AREA Platform Team*