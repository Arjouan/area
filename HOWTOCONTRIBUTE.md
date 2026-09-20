# 🤝 How to Contribute to AREA

> Guide for extending the Action–Reaction Platform by adding services, actions, and reactions while keeping quality high.

---

## 1. Contribution Checklist

- [ ] Project builds locally (`docker compose up --build` or local stack).
- [ ] Secrets configured in `Backend/.env.local` and **not** committed.
- [ ] New code covered by automated tests (or justified otherwise).
- [ ] Documentation updated (README, docs/, API references) when behaviour changes.
- [ ] Conventional commits and small, reviewable pull requests.

---

## 2. Development Environment

### 2.1 Clone & Tooling
```bash
git clone https://github.com/EpitechPGE3-2025/G-DEV-500-MAR-5-1-area-2.git
cd G-DEV-500-MAR-5-1-area-2
```
Recommended tooling:
- Python 3.11, `pipx`, `poetry` (optional).
- Node.js 20 LTS, `pnpm` or `npm`.
- Docker Desktop / Podman.
- VS Code with Python, Pylance, and Vue tooling extensions.

### 2.2 Backend Setup (FastAPI)
```bash
cd Backend
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env .env.local             # create your own secret file and edit values
export DATABASE_URL="postgresql://area:area@localhost:5432/area"
uvicorn app.main:app --reload --port 8080
```

### 2.3 Frontend Setup (Vue 3)
```bash
cd Frontend/AREA
npm install
cp env env.local               # optional; override VITE_API_BASE if needed
npm run dev -- --host
```
The dev server defaults to http://localhost:5173 and proxies API calls to http://localhost:8080 (see `src/services/api.ts`).

### 2.4 Database for Local Runs
```bash
docker run --name area-db -e POSTGRES_USER=area -e POSTGRES_PASSWORD=area \
  -e POSTGRES_DB=area -p 5432:5432 -d postgres:16-alpine
```
Alternatively run the full stack with Docker Compose (see README Quick Start).

---

## 3. Running With Docker Compose
```bash
cd Docker
docker compose up --build -d
```
Services launched:
- `server` (FastAPI) → http://localhost:8080
- `client_web` (Vue + Nginx) → http://localhost:8081
- `client_mobile` (sample APK served via shared volume)
- `db` (PostgreSQL) exposed on host port 5433

Stop and remove resources with `docker compose down -v`.

---

## 4. Adding a New Service
The codebase already includes integrations for GitHub, Microsoft 365 (Graph, Outlook, Teams, OneDrive), Tomorrow.io, and Steam. Follow this template to add another service:

1. **Backend configuration**
  - Create a package under `Backend/app/services/<service_name>/` with `__init__.py`, `actions.py`, `reactions.py`, and optional helper modules (authentication, subscription, polling).
  - Register the package in `Backend/app/services/__init__.py` via the service registry or factory function.
  - Expose REST endpoints in `Backend/app/routers/<service_name>.py` if the service needs dedicated routes. Wire the router in `app/main.py`.

2. **Authentication & Tokens**
  - Store credentials using the Pydantic settings in `Backend/app/core/config.py`. Add new fields when needed.
  - Implement OAuth helpers (see `services/microsoft/auth.py` and `services/github/actions.py` for patterns).
  - Update the scheduler or polling modules if the service emits background events.

3. **Database models**
  - Extend `Backend/app/models/settings.py` or create a new model capturing service-specific configuration for users.
  - Add CRUD helpers in `Backend/app/crud/` as necessary.

4. **Frontend integration**
  - Define types in `Frontend/AREA/src/types/index.ts`.
  - Update stores (`src/stores/services.ts`) to surface available actions/reactions.
  - Add views or forms in `src/views/services/` to configure the new service.

5. **Documentation & tests**
  - Document API usage in `docs/API_COMMANDS.md`.
  - Add backend unit tests (`Backend/tests/`) and frontend component/store tests when applicable.

---

## 5. Adding Actions & Reactions
1. **Backend implementation**
  - Define functions or classes inside the appropriate service module (`services/<service>/actions.py` / `reactions.py`).
  - Ensure each action returns metadata describing required parameters (see GitHub/Tomorrow.io examples).
  - Register handlers inside `Backend/app/services/__init__.py` and any dispatcher used by the scheduler (`app/core/scheduler.py`).

2. **Schemas & validation**
  - Add Pydantic schemas in `Backend/app/schemas/<service>.py` to validate user input.
  - Update `Backend/app/routers/areas.py` to accept the new action/reaction identifiers.

3. **Frontend builder**
  - Extend `Frontend/AREA/src/stores/areas.ts` to list the action/reaction.
  - Provide configuration components or forms under `src/components/area-builder/` when the action requires parameters.

4. **Testing**
  - Backend: add Pytest coverage for happy paths, validation errors, and side-effects (HTTP mocks, scheduler jobs).
  - Frontend: add Vitest coverage for new components and Pinia store mutations.

---

## 6. Branching, Commits & PRs
- Branch naming: `feature/<short-description>`, `fix/<bug>`, `docs/<topic>`.
- Use [Conventional Commits](https://www.conventionalcommits.org/) such as `feat(services): add github issue reaction`.
- Keep PRs under ~300 lines and focused on one topic.
- Fill the PR template (description, testing evidence, related issues).
- Require ✅ on: lint, tests, and reviewer approval before merging.

---

## 7. Code & Style Standards
- **Python**: PEP 8, type hints, `flake8`, `black`, `isort`.
- **TypeScript/Vue**: ESLint + Prettier (`npm run lint`). Prefer the Composition API and strict typing.
- **Secrets**: Never commit real tokens. Use `.env.local` or VS Code secrets.
- **Logging**: Prefer structured logging via existing utilities; avoid `print`.
- **Scheduler hooks**: Register jobs in `app/core/scheduler.py` and guard network errors.

---

## 8. Testing Expectations
- Backend unit tests live in `Backend/tests/`. Run with `pytest` or `pytest -k <name>`.
- Frontend unit tests use Vitest: `npm run test`.
- For integration tests that require the database, use fixtures in `Backend/tests/conftest.py`.
- Document manual test steps in the PR description when automated coverage is impractical.

---

## 9. Documentation Requirements
- Update `README.md` when setup steps or ports change.
- Keep `docs/API_COMMANDS.md` aligned with router changes.
- Log architecture updates in `docs/ARCHITECTURE_DIAGRAMS.md` (Mermaid diagrams) and export images when necessary.
- Update `docs/DOCUMENTATION_PLAN.md` checkboxes upon completion of a docs task.
- Record release-impacting changes in `docs/RELEASE_PROCESS.md` (see also Contributor FAQ).

---

Thanks for helping improve AREA! Reach out in the GitHub Discussions board if you need clarification before starting a feature.
# 🤝 How to Contribute to AREA Platform

> *Guide for extending the Action-Reaction Platform with new services, actions, and reactions*

---

## 📋 Table of Contents

- [Contributing Checklist](#-contributing-checklist)
- [Development Setup](#-development-setup)
- [Adding a Service](#-adding-a-service)
- [Adding Actions & Reactions](#-adding-actions--reactions)
- [Branching & PR Guidelines](#-branching--pr-guidelines)
- [Code Standards](#-code-standards)
- [Testing Guidelines](#-testing-guidelines)
- [Documentation Requirements](#-documentation-requirements)

---

## ✅ Contributing Checklist

Before you start contributing, make sure you can complete these tasks:

- [x] **How to add a service** - Complete guide with examples below
- [x] **How to add an Action/Reaction** - Step-by-step implementation process
- [x] **Branching & PR guidelines** - Git workflow and review process

---

## 🛠 Development Setup

### Prerequisites

1. **Clone the repository**
   ```bash
   git clone https://github.com/EpitechPGE3-2025/G-DEV-500-MAR-5-1-area-2.git
   cd G-DEV-500-MAR-5-1-area-2
   ```

2. **Set up development environment**
   ```bash
   # Backend setup
   cd Backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   
   # Frontend setup
   cd ../Frontend/AREA
   npm install
   ```

3. **Start development services**
   ```bash
   # Start database
   docker run --name area-db -e POSTGRES_USER=area -e POSTGRES_PASSWORD=area -e POSTGRES_DB=area -p 5432:5432 -d postgres:15
   
   # Start backend (in Backend/ directory)
   uvicorn main:app --reload --host 0.0.0.0 --port 8080
   
   # Start frontend (in Frontend/AREA/ directory)
   npm run dev
   ```

---

## 🔌 Adding a Service

### Step 1: Service Configuration

Create a new service configuration file in `Backend/services/`:

```python
# Backend/services/discord_service.py
from typing import Dict, List, Any
from .base_service import BaseService

class DiscordService(BaseService):
    def __init__(self):
        super().__init__(
            name="discord",
            display_name="Discord",
            description="Connect and automate Discord activities",
            icon="discord-icon",
            auth_type="oauth2",
            oauth_config={
                "authorization_url": "https://discord.com/api/oauth2/authorize",
                "token_url": "https://discord.com/api/oauth2/token",
                "scopes": ["identify", "guilds", "bot"]
            }
        )
    
    def validate_connection(self, credentials: Dict[str, Any]) -> bool:
        """Validate Discord API connection"""
        # Implementation here
        return True
    
    def get_available_actions(self) -> List[Dict[str, Any]]:
        return [
            {
                "name": "new_message",
                "display_name": "New Message",
                "description": "Triggered when a new message is posted",
                "parameters": [
                    {
                        "name": "channel_id",
                        "type": "string",
                        "required": True,
                        "description": "Discord channel ID to monitor"
                    }
                ]
            },
            {
                "name": "user_joined",
                "display_name": "User Joined",
                "description": "Triggered when a user joins the server",
                "parameters": []
            }
        ]
    
    def get_available_reactions(self) -> List[Dict[str, Any]]:
        """Return list of available reactions for this service"""
        return [
            {
                "name": "send_message",
                "display_name": "Send Message",
                "description": "Send a message to a Discord channel",
                "parameters": [
                    {
                        "name": "channel_id",
                        "type": "string",
                        "required": True,
                        "description": "Target channel ID"
                    },
                    {
                        "name": "message",
                        "type": "string",
                        "required": True,
                        "description": "Message content to send"
                    }
                ]
            }
        ]
```

### Step 2: Register the Service

Add your service to the service registry in `Backend/services/__init__.py`:

```python
# Backend/services/__init__.py
from .discord_service import DiscordService
from .gmail_service import GmailService
from .timer_service import TimerService

# Service registry
AVAILABLE_SERVICES = {
    "discord": DiscordService(),
    "gmail": GmailService(),
    "timer": TimerService(),
}

def get_service(service_name: str):
    """Get service instance by name"""
    return AVAILABLE_SERVICES.get(service_name)

def list_all_services():
    """Get all available services"""
    return list(AVAILABLE_SERVICES.values())
```

### Step 3: Frontend Service Component

Create a Vue component for the service in `Frontend/src/components/services/`:

```vue
<!-- Frontend/src/components/services/DiscordServiceCard.vue -->
<template>
  <div class="service-card discord-service">
    <div class="service-header">
      <img :src="iconUrl" alt="Discord" class="service-icon" />
      <h3>Discord</h3>
    </div>
    
    <div class="service-description">
      <p>Connect and automate Discord activities</p>
    </div>
    
    <div class="service-actions">
      <button 
        v-if="!isConnected" 
        @click="connectService" 
        class="btn btn-primary"
      >
        Connect Discord
      </button>
      
      <div v-else class="connected-status">
        <span class="status-indicator connected"></span>
        Connected to {{ serverName }}
      </div>
    </div>
    
    <div class="service-capabilities">
      <div class="capabilities-section">
        <h4>Actions (Triggers)</h4>
        <ul>
          <li>New message posted</li>
          <li>User joined server</li>
        </ul>
      </div>
      
      <div class="capabilities-section">
        <h4>Reactions (Responses)</h4>
        <ul>
          <li>Send message</li>
          <li>Add reaction</li>
        </ul>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useServiceStore } from '@/stores/services'

const serviceStore = useServiceStore()

const isConnected = computed(() => 
  serviceStore.isServiceConnected('discord')
)

const serverName = ref('My Discord Server')

const connectService = async () => {
  try {
    await serviceStore.connectService('discord')
  } catch (error) {
    console.error('Failed to connect Discord:', error)
  }
}
</script>

<style scoped>
.service-card {
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  padding: 1rem;
  margin: 1rem 0;
}

.discord-service {
  border-color: #5865f2;
}

.service-header {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 1rem;
}

.service-icon {
  width: 32px;
  height: 32px;
}

.connected-status {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  color: #28a745;
}

.status-indicator {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background-color: #28a745;
}
</style>
```

### Step 4: Update Service Catalog

Add the new service to the services catalog in `Frontend/src/views/services/ServicesCatalogView.vue`:

```typescript
// Add to the services list
const services = ref([
  // ... existing services
  {
    name: 'discord',
    component: DiscordServiceCard,
    category: 'communication'
  }
])
```

---

## ⚡ Adding Actions & Reactions

### Step 1: Implement Action Class

Create an action class in `Backend/actions/`:

```python
# Backend/actions/discord_new_message.py
from typing import Dict, Any, Optional
from .base_action import BaseAction
import discord
import asyncio

class DiscordNewMessageAction(BaseAction):
    def __init__(self):
        super().__init__(
            service_name="discord",
            action_name="new_message",
            display_name="New Message Posted",
            description="Triggers when a new message is posted in a Discord channel"
        )
    
    def validate_parameters(self, parameters: Dict[str, Any]) -> bool:
        """Validate action parameters"""
        required_params = ["channel_id"]
        return all(param in parameters for param in required_params)
    
    async def check_trigger(
        self, 
        user_credentials: Dict[str, Any], 
        parameters: Dict[str, Any],
        last_check: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Check if the action should trigger
        Returns trigger data if condition is met, None otherwise
        """
        try:
            # Initialize Discord client with user credentials
            client = discord.Client()
            
            # Get channel and check for new messages
            channel_id = parameters["channel_id"]
            channel = client.get_channel(int(channel_id))
            
            if not channel:
                return None
            
            # Get messages since last check
            messages = []
            async for message in channel.history(limit=10):
                if last_check and message.created_at.isoformat() <= last_check:
                    break
                messages.append(message)
            
            if messages:
                # Return trigger data for the most recent message
                latest_message = messages[0]
                return {
                    "trigger_time": latest_message.created_at.isoformat(),
                    "trigger_data": {
                        "message_id": str(latest_message.id),
                        "content": latest_message.content,
                        "author": str(latest_message.author),
                        "channel_id": str(channel_id),
                        "timestamp": latest_message.created_at.isoformat()
                    }
                }
            
            return None
            
        except Exception as e:
            print(f"Error checking Discord messages: {e}")
            return None
```

### Step 2: Implement Reaction Class

Create a reaction class in `Backend/reactions/`:

```python
# Backend/reactions/discord_send_message.py
from typing import Dict, Any
from .base_reaction import BaseReaction
import discord
import asyncio

class DiscordSendMessageReaction(BaseReaction):
    def __init__(self):
        super().__init__(
            service_name="discord",
            reaction_name="send_message",
            display_name="Send Message",
            description="Send a message to a Discord channel"
        )
    
    def validate_parameters(self, parameters: Dict[str, Any]) -> bool:
        """Validate reaction parameters"""
        required_params = ["channel_id", "message"]
        return all(param in parameters for param in required_params)
    
    async def execute(
        self,
        user_credentials: Dict[str, Any],
        parameters: Dict[str, Any],
        trigger_data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Execute the reaction
        Returns execution result
        """
        try:
            # Initialize Discord client
            client = discord.Client()
            
            # Get target channel
            channel_id = parameters["channel_id"]
            channel = client.get_channel(int(channel_id))
            
            if not channel:
                return {
                    "success": False,
                    "error": f"Channel {channel_id} not found"
                }
            
            # Prepare message content (can use trigger data)
            message_content = parameters["message"]
            
            # Replace placeholders with trigger data if available
            if trigger_data:
                message_content = self.replace_placeholders(
                    message_content, 
                    trigger_data
                )
            
            # Send message
            sent_message = await channel.send(message_content)
            
            return {
                "success": True,
                "result": {
                    "message_id": str(sent_message.id),
                    "content": sent_message.content,
                    "timestamp": sent_message.created_at.isoformat()
                }
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def replace_placeholders(self, message: str, trigger_data: Dict[str, Any]) -> str:
        """Replace placeholders in message with trigger data"""
        placeholders = {
            "{author}": trigger_data.get("author", "Unknown"),
            "{content}": trigger_data.get("content", ""),
            "{timestamp}": trigger_data.get("timestamp", "")
        }
        
        for placeholder, value in placeholders.items():
            message = message.replace(placeholder, str(value))
        
        return message
```

### Step 3: Register Actions & Reactions

Update the registries in `Backend/actions/__init__.py` and `Backend/reactions/__init__.py`:

```python
# Backend/actions/__init__.py
from .discord_new_message import DiscordNewMessageAction
from .gmail_new_email import GmailNewEmailAction

ACTION_REGISTRY = {
    "discord.new_message": DiscordNewMessageAction(),
    "gmail.new_email": GmailNewEmailAction(),
}

# Backend/reactions/__init__.py
from .discord_send_message import DiscordSendMessageReaction
from .gmail_send_email import GmailSendEmailReaction

REACTION_REGISTRY = {
    "discord.send_message": DiscordSendMessageReaction(),
    "gmail.send_email": GmailSendEmailReaction(),
}
```

### Step 4: Frontend Action/Reaction Components

Create Vue components for configuring actions and reactions:

```vue
<!-- Frontend/src/components/area-builder/actions/DiscordNewMessageConfig.vue -->
<template>
  <div class="action-config discord-new-message">
    <h4>Discord - New Message</h4>
    <p>Trigger when a new message is posted in a channel</p>
    
    <div class="config-field">
      <label for="channel-id">Discord Channel ID</label>
      <input 
        id="channel-id"
        v-model="config.channel_id"
        type="text"
        placeholder="123456789012345678"
        @input="updateConfig"
      />
      <small>Right-click channel → Copy ID (Developer Mode required)</small>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'

const emit = defineEmits(['update-config'])

const config = ref({
  channel_id: ''
})

const updateConfig = () => {
  emit('update-config', config.value)
}

watch(config, updateConfig, { deep: true })
</script>
```

---

## 🌿 Branching & PR Guidelines

### Branch Naming Convention

Use the following naming patterns for branches:

```bash
# Feature branches
feature/add-discord-service
feature/implement-gmail-oauth
feature/area-builder-ui

# Bug fixes
fix/authentication-token-refresh
fix/docker-compose-ports
fix/service-connection-error

# Hotfixes
hotfix/critical-security-patch
hotfix/database-connection-timeout

# Documentation
docs/update-api-documentation
docs/add-service-integration-guide
```

### Development Workflow

1. **Create Feature Branch**
   ```bash
   git checkout main
   git pull origin main
   git checkout -b feature/your-feature-name
   ```

2. **Make Changes**
   - Follow code standards (see below)
   - Write tests for new functionality
   - Update documentation as needed

3. **Commit Changes**
   ```bash
   git add .
   git commit -m "feat: add Discord service integration
   
   - Implement Discord OAuth2 authentication
   - Add new message trigger action
   - Add send message reaction
   - Update service catalog with Discord card
   
   Closes #123"
   ```

4. **Push and Create PR**
   ```bash
   git push origin feature/your-feature-name
   ```

### Commit Message Format

Follow [Conventional Commits](https://www.conventionalcommits.org/) specification:

```
type(scope): description

[optional body]

[optional footer]
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

**Examples:**
```bash
feat(services): add Discord service integration
fix(auth): resolve JWT token expiration issue
docs(api): update endpoint documentation
test(actions): add unit tests for Gmail actions
```

### Pull Request Guidelines

#### PR Title Format
```
[Type] Brief description of changes
```

Examples:
- `[Feature] Add Discord service integration`
- `[Fix] Resolve OAuth2 token refresh issue`
- `[Docs] Update API documentation`

#### PR Description Template

```markdown
## Description
Brief description of what this PR does.

## Type of Change
- [ ] Bug fix (non-breaking change which fixes an issue)
- [ ] New feature (non-breaking change which adds functionality)
- [ ] Breaking change (fix or feature that would cause existing functionality to not work as expected)
- [ ] Documentation update

## Changes Made
- List specific changes
- Include technical details
- Mention any breaking changes

## Testing
- [ ] Unit tests added/updated
- [ ] Integration tests pass
- [ ] Manual testing completed

## Checklist
- [ ] Code follows project style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] Tests added for new functionality
- [ ] All tests pass
- [ ] No breaking changes (or clearly documented)

## Screenshots (if applicable)
Add screenshots for UI changes.

## Related Issues
Closes #123
Relates to #456
```

#### Review Process

1. **Automated Checks**
   - All tests must pass
   - Code coverage requirements met
   - Linting checks pass

2. **Manual Review**
   - At least 1 team member review required
   - Code quality and standards check
   - Architecture and design review

3. **Approval Criteria**
   - ✅ All automated checks pass
   - ✅ Code review approved
   - ✅ Documentation updated
   - ✅ No merge conflicts

---

## 📝 Code Standards

### Python (Backend)

```python
# Use type hints
def create_area(user_id: int, config: Dict[str, Any]) -> Area:
    pass

# Follow PEP 8
class ServiceManager:
    def __init__(self):
        self.services: Dict[str, BaseService] = {}
    
    def register_service(self, service: BaseService) -> None:
        self.services[service.name] = service

# Use docstrings
def validate_area_config(config: Dict[str, Any]) -> bool:
    """
    Validate AREA configuration parameters.
    
    Args:
        config: Configuration dictionary containing action and reaction setup
        
    Returns:
        bool: True if configuration is valid, False otherwise
        
    Raises:
        ValidationError: If required parameters are missing
    """
    pass
```

### TypeScript (Frontend)

```typescript
// Use proper typing
interface ServiceConfig {
  name: string;
  displayName: string;
  connected: boolean;
  actions: ActionDefinition[];
  reactions: ReactionDefinition[];
}

// Use composition API
export default defineComponent({
  name: 'ServiceCard',
  setup() {
    const serviceStore = useServiceStore()
    
    const connectService = async (serviceName: string): Promise<void> => {
      try {
        await serviceStore.connectService(serviceName)
      } catch (error) {
        console.error('Service connection failed:', error)
      }
    }
    
    return {
      connectService
    }
  }
})
```

### File Organization

```
Backend/
├── services/          # Service implementations
├── actions/           # Action implementations  
├── reactions/         # Reaction implementations
├── models/            # Database models
├── auth/              # Authentication logic
├── hooks/             # Hook system
└── tests/             # Test files

Frontend/src/
├── components/
│   ├── services/      # Service-specific components
│   ├── area-builder/  # AREA creation components
│   └── common/        # Shared components
├── views/             # Page components
├── stores/            # Pinia stores
├── router/            # Vue Router config
└── types/             # TypeScript type definitions
```

---

## 🧪 Testing Guidelines

### Backend Tests

```python
# Backend/tests/test_discord_service.py
import pytest
from unittest.mock import Mock, patch
from services.discord_service import DiscordService

class TestDiscordService:
    def setup_method(self):
        self.service = DiscordService()
    
    def test_service_initialization(self):
        assert self.service.name == "discord"
        assert self.service.display_name == "Discord"
        assert self.service.auth_type == "oauth2"
    
    @patch('discord.Client')
    async def test_validate_connection(self, mock_client):
        # Mock Discord API response
        mock_client.return_value.user = Mock(id=123456789)
        
        credentials = {"access_token": "fake_token"}
        result = await self.service.validate_connection(credentials)
        
        assert result is True
    
    def test_get_available_actions(self):
        actions = self.service.get_available_actions()
        
        assert len(actions) > 0
        assert any(action["name"] == "new_message" for action in actions)
```

### Frontend Tests

```typescript
// Frontend/src/components/__tests__/DiscordServiceCard.spec.ts
import { describe, it, expect, vi } from 'vitest'
import { mount } from '@vue/test-utils'
import { createPinia } from 'pinia'
import DiscordServiceCard from '../services/DiscordServiceCard.vue'

describe('DiscordServiceCard', () => {
  it('renders service information correctly', () => {
    const wrapper = mount(DiscordServiceCard, {
      global: {
        plugins: [createPinia()]
      }
    })
    
    expect(wrapper.find('h3').text()).toBe('Discord')
    expect(wrapper.find('.service-description p').text())
      .toBe('Connect and automate Discord activities')
  })
  
  it('shows connect button when not connected', () => {
    const wrapper = mount(DiscordServiceCard, {
      global: {
        plugins: [createPinia()]
      }
    })
    
    expect(wrapper.find('.btn-primary').text()).toBe('Connect Discord')
    expect(wrapper.find('.connected-status').exists()).toBe(false)
  })
})
```

### Running Tests

```bash
# Backend tests
cd Backend
pytest tests/ -v --cov=.

# Frontend tests  
cd Frontend/AREA
npm run test
npm run test:coverage
```

---

## 📚 Documentation Requirements

### API Documentation

Update the API documentation when adding new endpoints:

```python
# Backend/main.py
@app.post("/services/{service_name}/connect", response_model=ServiceConnectionResponse)
async def connect_service(
    service_name: str,
    connection_data: ServiceConnectionRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Connect user to a service using OAuth2 or API key.
    
    Args:
        service_name: Name of the service to connect
        connection_data: Authentication credentials and configuration
        current_user: Currently authenticated user
    
    Returns:
        ServiceConnectionResponse: Connection status and service information
        
    Raises:
        HTTPException: If service not found or connection fails
    """
    pass
```

### README Updates

When adding a new service, update the main README.md:

1. Add service to the supported services list
2. Update the service integration timeline table
3. Add examples using the new service

### Component Documentation

Document Vue components with proper JSDoc:

```vue
<script setup lang="ts">
/**
 * ServiceCard component for displaying and managing service connections
 * 
 * @component
 * @example
 * <ServiceCard 
 *   :service="discordService"
 *   @connect="handleServiceConnection"
 * />
 */

interface Props {
  /** Service configuration object */
  service: ServiceConfig
  /** Whether the service is currently connected */
  connected?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  connected: false
})
</script>
```

---

## 🚀 Deployment Considerations

### Environment Variables

When adding new services, document required environment variables:

```bash
# .env.example
# Discord Integration
DISCORD_CLIENT_ID=your_discord_client_id
DISCORD_CLIENT_SECRET=your_discord_client_secret
DISCORD_REDIRECT_URI=http://localhost:8080/auth/discord/callback

# Gmail Integration  
GMAIL_CLIENT_ID=your_gmail_client_id
GMAIL_CLIENT_SECRET=your_gmail_client_secret
```

### Docker Configuration

Update Docker files if new dependencies are required:

```dockerfile
# Docker/Dockerfile.backend
RUN pip install discord.py google-auth google-auth-oauthlib google-auth-httplib2
```

---

## 🆘 Getting Help

### Resources

- **Project Documentation**: [README.md](README.md)
- **Architecture Diagrams**: [docs/ARCHITECTURE_DIAGRAMS.md](docs/ARCHITECTURE_DIAGRAMS.md)
- **API Reference**: http://localhost:8080/docs (when running locally)
- **Code Examples**: Check existing services in `Backend/services/`
- **Frontend Examples**: Check `Frontend/src/components/services/`

### Contact

- **GitHub Issues**: [Create an issue](https://github.com/EpitechPGE3-2025/G-DEV-500-MAR-5-1-area-2/issues)
- **GitHub Discussions**: [Start a discussion](https://github.com/EpitechPGE3-2025/G-DEV-500-MAR-5-1-area-2/discussions)
- **Team Communication**: Project Discord/Slack channels

### Common Issues

#### Service Integration Problems
- Check OAuth2 configuration and credentials
- Verify API endpoints and authentication flow
- Test with service's official API documentation

#### Frontend Component Issues
- Ensure proper TypeScript types are defined
- Check Vue composition API usage
- Verify Pinia store integration

#### Testing Failures
- Mock external API calls properly
- Use appropriate test fixtures
- Check async/await handling in tests

---

*Thank you for contributing to the AREA Platform! Your help makes this project better for everyone.* 🙏