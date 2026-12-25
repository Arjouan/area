# 🚀 Action-Reaction Platform (AREA)

Automation hub that links third-party services through custom **AREAs** (Action ➡️ Reaction). Ship new workflows fast across a FastAPI backend, Vue front-end, and companion Android client.

[![Project Status](https://img.shields.io/badge/Status-In%20Development-yellow.svg)](#roadmap) [![Tech Stack](https://img.shields.io/badge/Stack-FastAPI%20|%20Vue.js%20|%20Docker-blue.svg)](#tech-stack)

---

| Build an automation | Browse the services |
|---|---|
| ![Automation builder: choosing the service that starts the workflow](docs/images/builder.webp) | ![Services page: GitHub, Microsoft Teams, OneDrive, Outlook, Steam and Tomorrow.io](docs/images/services.webp) |

---

## Why AREA
- Build event-driven automations spanning GitHub, Microsoft 365, Tomorrow.io, Steam, and more.
- Manage users, OAuth credentials, hooks, and background schedulers from a single backend.
- Offer responsive web UI plus an Android companion launcher.

Key platform diagrams live in `docs/ARCHITECTURE_DIAGRAMS.md` (system, sequence, database). Testing approach is detailed in `docs/TESTING_STRATEGY.md` and `docs/TESTING_IMPLEMENTATION_SUMMARY.md`.

---

## Architecture at a Glance
| Component | Tech | Port | Notes |
|-----------|------|------|-------|
| Web client | Vue 3 + Vite + Nginx | 8081 | Built from `Frontend/AREA` |
| REST API | FastAPI (Python 3.11) | 8080 | Hosts services, hooks, schedulers |
| Database | PostgreSQL 16 | 5433 (host) / 5432 (container) | Persisted via `db-data` volume |
| Android | Java/Kotlin WebView shell | — | Launches the hosted UI |

---

## Quick Start (Docker)
1. **Clone**
   ```bash
   git clone https://github.com/EpitechPGE3-2025/G-DEV-500-MAR-5-1-area-2.git
   cd G-DEV-500-MAR-5-1-area-2
   ```
2. **Prepare secrets**
   - Copy `Backend/.env` to `Backend/.env.local` (or create a fresh file).
   - Fill these required keys:
     ```env
     GITHUB_CLIENT_ID=
     GITHUB_CLIENT_SECRET=
     MICROSOFT_CLIENT_ID=
     MICROSOFT_CLIENT_SECRET=
     SERVER_EXTERNAL_ADDRESS=http://localhost:8080
     TOMORROWIO_API_KEY=
     TOMORROWIO_SECRET=
     STEAM_API_KEY=
     ```
   - The backend image copies this file during build; keep real secrets outside version control.
3. **Launch stack**
   ```bash
   cd Docker
   docker compose up --build -d
   ```
4. **Browse**
   - Web UI: http://localhost:8081
   - API docs: http://localhost:8080/docs
   - Health info: http://localhost:8080/about.json
   - PostgreSQL: `postgresql://area:area@localhost:5433/area`
5. **Expose externally (optional)**
   ```bash
   # Fedora instructions live in docs/CONTRIBUTOR_FAQ.md
   ngrok http 8080   # or tunnel 8081 for the web app
   ```

> Stop everything with `docker compose down -v` to remove containers, network, and named volumes.

---

## Local Development (without Compose)
- **Backend**
  ```bash
  cd Backend
  python -m venv .venv && source .venv/bin/activate
  pip install -r requirements.txt
  export DATABASE_URL="postgresql://area:area@localhost:5432/area"
  uvicorn app.main:app --reload --host 0.0.0.0 --port 8080
  ```
- **Frontend**
  ```bash
  cd Frontend/AREA
  npm install
  npm run dev -- --host
  ```
- **Database**
  ```bash
  docker run --name area-db -e POSTGRES_USER=area -e POSTGRES_PASSWORD=area \
    -e POSTGRES_DB=area -p 5432:5432 -d postgres:16-alpine
  ```

For common troubleshooting (Docker, ngrok, OAuth callbacks) see `docs/CONTRIBUTOR_FAQ.md`.

---

## Testing & Quality
- Testing strategy: `docs/TESTING_STRATEGY.md`
- Latest implementation summary & coverage status: `docs/TESTING_IMPLEMENTATION_SUMMARY.md`
- Backend tests (Pytest):
  ```bash
  cd Backend
  pytest
  ```
- Frontend tests (Vitest):
  ```bash
  cd Frontend/AREA
  npm run test
  ```
- Planned CI pipeline described in `docs/TESTING_STRATEGY.md#cicd-pipeline`.

---

## Developer Documentation Map
| Topic | Location |
|-------|----------|
| Contribution workflow & branching | `HOWTOCONTRIBUTE.md` |
| API command reference | `docs/API_COMMANDS.md` |
| Architecture diagrams | `docs/ARCHITECTURE_DIAGRAMS.md` |
| Documentation roadmap | `docs/DOCUMENTATION_PLAN.md` |
| Contributor FAQ (env, tooling) | `docs/CONTRIBUTOR_FAQ.md` |
| Release process | `docs/RELEASE_PROCESS.md` |

---

## Contributing
Follow the checklist, coding standards, and review process in `HOWTOCONTRIBUTE.md`. Highlights:
- Feature branches use `feature/<short-description>` naming.
- Keep PRs focused (<300 LOC) with docs/tests updated.
- Run linting (`flake8`, `black`, `npm run lint`) before pushing.

Open issues and roadmap items live on GitHub Projects. Discuss new ideas before implementation.

---

## Project Structure
```
G-DEV-500-MAR-5-1-area-2/
├── Android/                 # APK wrapper and Gradle project
├── Backend/                 # FastAPI app (services, hooks, schedulers)
│   ├── app/                 # Application modules
│   ├── tests/               # Pytest suites
│   └── requirements.txt
├── Frontend/AREA/           # Vue 3 SPA served via Nginx in production
│   ├── src/                 # Components, views, stores
│   └── public/
├── Docker/                  # docker compose + Dockerfiles
├── docs/                    # Architecture, testing, FAQ, release docs
├── HOWTOCONTRIBUTE.md
├── README.md
└── TECH_CHOICES.md
```

---

## Roadmap (Excerpt)
- ✅ Docker stack, GitHub/Microsoft/Tomorrow.io integrations, Steam polling, background scheduler.
- � Harden OAuth flows, add additional service connectors, expand unit/integration coverage.
- 🔜 Automate Android build artifacts and document release workflow.

Questions? Check `docs/CONTRIBUTOR_FAQ.md` or open a GitHub Discussion.

## ✨ Features

### 🔐 User Management
- **Registration & Authentication** with email/password
- **OAuth2 Integration** (Google, GitHub, Facebook)
- **JWT-based** secure authentication
- **Account verification** system

### 🔗 Service Integration
Connect and manage multiple services:
- **Email Services** (Gmail, Outlook)
- **Cloud Storage** (OneDrive, Dropbox)
- **Social Media** (Twitter, Facebook, Instagram)
- **Development Tools** (GitHub, GitLab)
- **Time-based Triggers** (Scheduler, Timer)

### ⚡ AREA Builder
- **Visual workflow creator** for linking Actions to Reactions
- **Real-time testing** of your automations
- **Conditional logic** support
- **Multiple trigger types** (instant, scheduled, conditional)

### 🪝 Smart Hooks System
- **Continuous monitoring** of connected services
- **Intelligent event detection** and filtering
- **Automatic trigger execution** with error handling
- **Detailed execution logs** and debugging

### 🌐 Multi-Platform Access
- **Web Application** (React/Vue.js)
- **Mobile App** (Android APK available)
- **REST API** for third-party integrations

---

## 🛠 Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **SQLAlchemy** - Database ORM
- **PostgreSQL** - Primary database
- **JWT** - Authentication tokens
- **OAuth2** - Third-party authentication

### Frontend
- **Vue.js 3** - Progressive web framework
- **TypeScript** - Type-safe JavaScript
- **Vite** - Fast build tool
- **Pinia** - State management
- **Vue Router** - Client-side routing

### DevOps & Infrastructure
- **Docker & Docker Compose** - Containerization
- **PostgreSQL** - Database service
- **CORS** - Cross-origin resource sharing
- **Environment-based configuration**

---

## 🏗 Architecture

The AREA Platform follows a layered architecture with clear separation of concerns:

```
┌─────────────────────────────────────────────────────────────┐
│                    Action-Reaction Platform                  │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐    ┌──────────────┐    ┌─────────────────┐ │
│  │  Web Client │    │ Mobile Client│    │   Admin Panel   │ │
│  │   (Vue.js)  │    │  (Android)   │    │                 │ │
│  │    :8081    │    │    (.apk)    │    │                 │ │
│  └─────┬───────┘    └──────┬───────┘    └─────────┬───────┘ │
│        │                   │                      │         │
│        └───────────────────┼──────────────────────┘         │
│                            │                                │
│  ┌─────────────────────────┼────────────────────────────────┤
│  │              REST API Server (FastAPI)                   │
│  │                      :8080                               │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────────┐  │
│  │  │    Auth     │  │   Services   │  │      AREA       │  │
│  │  │   Module    │  │   Manager    │  │    Engine       │  │
│  │  └─────────────┘  └─────────────┘  └─────────────────┘  │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────────┐  │
│  │  │    Hooks    │  │   OAuth2    │  │   Notifications │  │
│  │  │   System    │  │  Integration │  │     System      │  │
│  │  └─────────────┘  └─────────────┘  └─────────────────┘  │
│  └─────────────────────────┼────────────────────────────────┤
│                            │                                │
│  ┌─────────────────────────┼────────────────────────────────┤
│  │              PostgreSQL Database                         │
│  │                      :5432                               │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────────┐  │
│  │  │    Users    │  │   Services   │  │      AREAs      │  │
│  │  └─────────────┘  └─────────────┘  └─────────────────┘  │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────────┐  │
│  │  │   Actions   │  │  Reactions   │  │      Logs       │  │
│  │  └─────────────┘  └─────────────┘  └─────────────────┘  │
│  └──────────────────────────────────────────────────────────┤
└─────────────────────────────────────────────────────────────┘
```

### 📊 Detailed Architecture Diagrams

For comprehensive system documentation including UML class diagrams, sequence diagrams, and database schema, see:

**[📋 Architecture Diagrams Documentation](docs/ARCHITECTURE_DIAGRAMS.md)**

This includes:
- **UML Class Diagram** - Core domain model (User, Service, Area, Action, Reaction)
- **Sequence Diagrams** - Process flows (registration, AREA creation, trigger execution)  
- **System Architecture** - Component relationships and data flow
- **Database Schema** - Complete entity relationship diagram

### Component Description

| Component | Technology | Port | Description |
|-----------|------------|------|-------------|
| **Web Client** | Vue.js + TypeScript | 8081 | User interface for web browsers |
| **Mobile Client** | Android (APK) | - | Mobile application for Android devices |
| **API Server** | FastAPI + Python | 8080 | Core business logic and REST API |
| **Database** | PostgreSQL | 5432 | Data persistence and relationships |

---

## 🚀 Quick Start

### ✅ Setup Checklist

- [x] **How to install dependencies** - See [Development section](#-development) for detailed steps
- [x] **Run project with Docker** - One-command setup below
- [x] **Example API usage** - Complete examples in [API Documentation](#-api-documentation)

### Prerequisites

- **Docker** and **Docker Compose** installed
- **Git** for version control
- **Node.js 20+** (for local development)
- **Python 3.11+** (for local development)

### One-Command Setup

```bash
# Clone the repository
git clone https://github.com/EpitechPGE3-2025/G-DEV-500-MAR-5-1-area-2.git
cd G-DEV-500-MAR-5-1-area-2

# Start the entire application stack
docker-compose -f Docker/docker-compose.yml up --build
```

### Access the Application

Once the containers are running:

- 🌐 **Web Application**: http://localhost:8081
- 📱 **Mobile APK Download**: http://localhost:8081/client.apk
- 🔗 **API Server**: http://localhost:8080
- 📊 **API Status**: http://localhost:8080/about.json

### First Steps

1. **Register** a new account at http://localhost:8081/register
2. **Login** to access the dashboard
3. **Connect Services** from the services catalog
4. **Create your first AREA** automation
5. **Monitor** your automations in the dashboard

---

## 📚 API Documentation

### Core Endpoints

#### Authentication
```http
POST /auth/register          # User registration
POST /auth/login             # User login
POST /auth/oauth/{provider}  # OAuth login
GET  /auth/profile          # Get user profile
```

#### Services Management
```http
GET  /services              # List available services
POST /services/subscribe    # Subscribe to a service
GET  /services/user         # Get user's subscribed services
```

#### AREA Management
```http
GET    /areas               # List user's AREAs
POST   /areas               # Create new AREA
PUT    /areas/{id}          # Update AREA
DELETE /areas/{id}          # Delete AREA
POST   /areas/{id}/test     # Test AREA execution
```

#### System Information
```http
GET /about.json             # Server status and capabilities
GET /health                 # Health check endpoint
```

### Response Format

All API responses follow this structure:

```json
{
  "success": true,
  "data": {
    // Response data here
  },
  "message": "Operation completed successfully",
  "timestamp": "2024-10-06T12:00:00Z"
}
```

### About.json Structure

The `/about.json` endpoint returns server capabilities:

```json
{
  "client": {
    "host": "10.101.53.35"
  },
  "server": {
    "current_time": 1696608000,
    "services": [
      {
        "name": "gmail",
        "actions": [
          {
            "name": "new_email",
            "description": "Triggered when a new email is received"
          }
        ],
        "reactions": [
          {
            "name": "send_email",
            "description": "Send an email to specified recipient"
          }
        ]
      }
    ]
  }
}
```

---

## 💻 Development

### Local Development Setup

#### Backend Development

```bash
# Navigate to backend directory
cd Backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
export DATABASE_URL="postgresql://area:area@localhost:5432/area"

# Run development server
uvicorn main:app --reload --host 0.0.0.0 --port 8080
```

#### Frontend Development

```bash
# Navigate to frontend directory
cd Frontend/AREA

# Install dependencies
npm install

# Start development server
npm run dev
```

#### Database Setup

```bash
# Start PostgreSQL with Docker
docker run --name area-db -e POSTGRES_USER=area -e POSTGRES_PASSWORD=area -e POSTGRES_DB=area -p 5432:5432 -d postgres:15

# Run database migrations (when implemented)
python Backend/migrations/run_migrations.py
```

### Project Structure

```
G-DEV-500-MAR-5-1-area-2/
├── 📁 Backend/                 # FastAPI server
│   ├── main.py                # Application entry point
│   ├── requirements.txt       # Python dependencies
│   ├── about.json            # Server information
│   └── __pycache__/          # Python cache
├── 📁 Frontend/AREA/          # Vue.js web client
│   ├── src/                  # Source code
│   │   ├── components/       # Vue components
│   │   ├── views/           # Page components
│   │   ├── router/          # Routing configuration
│   │   └── stores/          # State management
│   ├── public/              # Static assets
│   └── package.json         # Node.js dependencies
├── 📁 Docker/                 # Docker configuration
│   ├── docker-compose.yml    # Service orchestration
│   ├── Dockerfile.backend    # Backend container
│   └── Dockerfile.frontend   # Frontend container
├── README.md                 # This file
├── TECH_CHOICES.md          # Technical decisions
└── HOWTOCONTRIBUTE.md       # Contribution guide
```

### Coding Standards

- **Python**: Follow PEP 8, use type hints
- **TypeScript**: Use ESLint and Prettier configs
- **Commits**: Follow conventional commit format
- **Testing**: Write tests for new features
- **Documentation**: Update docs for API changes

---

## 📍 Roadmap

### Phase 1: Foundation (✅ Completed - Sept 15-22)
- [x] Project setup and tech stack selection
- [x] Docker environment configuration
- [x] Basic FastAPI server with `/about.json`
- [x] Vue.js frontend scaffolding
- [x] Database schema design

### Phase 2: MVP Development (🔄 In Progress - Sept 23 - Oct 15)
- [x] User registration and authentication
- [x] JWT token implementation
- [ ] OAuth2 integration (Google, GitHub)
- [ ] Service subscription system
- [ ] Basic AREA creation
- [ ] First service integration (Timer)

### Phase 3: Feature Expansion (📅 Planned - Oct 16-28)
- [ ] Multiple service integrations (Gmail, OneDrive, GitHub)
- [ ] Advanced AREA builder with conditions
- [ ] Mobile app development
- [ ] Real-time notifications
- [ ] Activity monitoring and logs
- [ ] API rate limiting and security

### Phase 4: Polish & Production (📅 Planned - Oct 29 - Nov 2)
- [ ] Performance optimization
- [ ] Comprehensive testing
- [ ] Security audit
- [ ] Final documentation
- [ ] Deployment preparation

### Service Integration Timeline

| Service | Actions | Reactions | Status | Target |
|---------|---------|-----------|---------|---------|
| **Timer** | Schedule triggers, Time-based events | Delayed actions | 🔄 In Progress | Milestone 2 |
| **Gmail** | New email, Email with attachment | Send email, Auto-reply | 📅 Planned | Phase 3 |
| **GitHub** | New issue, PR created, Push event | Create issue, Comment | 📅 Planned | Phase 3 |
| **OneDrive** | New file, File shared | Upload file, Create folder | 📅 Planned | Phase 3 |
| **Discord** | New message, User joined | Send message, Create channel | 📅 Planned | Phase 3 |

---

## 🤝 Contributing

We welcome contributions! Please see our [HOWTOCONTRIBUTE.md](HOWTOCONTRIBUTE.md) for detailed guidelines.

### Quick Contribution Guide

1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/amazing-feature`)
3. **Commit** your changes (`git commit -m 'Add amazing feature'`)
4. **Push** to the branch (`git push origin feature/amazing-feature`)
5. **Open** a Pull Request

### Adding New Services

To add a new service integration:

1. Create service configuration in `Backend/services/`
2. Implement actions and reactions
3. Add frontend components in `Frontend/src/components/services/`
4. Update the service catalog
5. Write tests and documentation

---

## 👥 Team

This project is developed as part of the Epitech curriculum by:

- **Project Lead**: Team coordination and architecture
- **Backend Developer**: FastAPI, database, and API development
- **Frontend Developer**: Vue.js web application
- **Mobile Developer**: Android application development
- **DevOps Engineer**: Docker, deployment, and infrastructure

### Academic Context

- **Institution**: Epitech
- **Course**: G-DEV-500-MAR-5-1
- **Duration**: September 15 - November 2, 2025
- **Objective**: Create a production-ready automation platform

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🔗 Links

- **Project Repository**: [GitHub](https://github.com/EpitechPGE3-2025/G-DEV-500-MAR-5-1-area-2)
- **Live Demo**: Coming soon
- **API Documentation**: http://localhost:8080/docs (when running locally)
- **Technical Decisions**: [TECH_CHOICES.md](TECH_CHOICES.md)

---

## 🆘 Support

Need help? Here are your options:

- 📖 Check the [HOWTOCONTRIBUTE.md](HOWTOCONTRIBUTE.md) guide
- 🐛 [Open an issue](https://github.com/EpitechPGE3-2025/G-DEV-500-MAR-5-1-area-2/issues) for bugs
- 💡 [Start a discussion](https://github.com/EpitechPGE3-2025/G-DEV-500-MAR-5-1-area-2/discussions) for questions
- 📧 Contact the team through the project channels

---

*Made with ❤️ by the Epitech AREA Team*”

This project includes:
- 🌐 A **web client** (React)
- 📱 A **mobile client** (React Native / Flutter)
- 🖥️ A **backend server** (Node.js / FastAPI / Spring Boot)
- 🐳 A **Dockerized environment** for local and production deployment

---

## 🧱 Architecture Overview

The project is built around **three main components**, orchestrated via **Docker Compose**:

| Service | Description | Port |
|----------|--------------|------|
| `server` | Application server exposing a REST API | `8080` |
| `client_web` | Web client to interact with the API | `8081` |
| `client_mobile` | Mobile client (Android build available via `/client.apk`) | — |

Each service runs independently but communicates through shared volumes and network bridges.

---

## 🧩 Core Features

### 👤 User Management
- Registration, login (username/password or OAuth2)
- Account verification and token-based authentication (JWT)

### 🔗 Services
Users can subscribe to external services like:
- Gmail
- OneDrive
- GitHub
- Timer

Each service exposes:
- **Actions** (triggers, e.g., “New email received”)
- **Reactions** (responses, e.g., “Save file to OneDrive”)

### ⚡ AREA Builder
Create custom automations by linking an Action to a Reaction.

> Example:  
> Gmail → “New email with attachment”  
> OneDrive → “Save attachment in folder /mails”

### 🪝 Hooks
Hooks constantly monitor connected services to detect events and trigger the corresponding reactions automatically.

---

## 🧠 Architecture Diagram

to be added...
