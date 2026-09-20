# AREA web client

Frontend for the Area51 automation platform. The app is built with Vue 3, TypeScript, Pinia, and Vue Router using Vite as the bundler.

## Application structure

- `layouts/` – top-level shells (`AppShell`, `PublicLayout`, `AuthLayout`) that split authenticated, marketing, and auth experiences.
- `views/` – route-driven screens for dashboard, services, areas, admin, settings, authentication, and error handling.
- `components/` – shared UI pieces (to be expanded).
- `stores/` – Pinia state containers (auth/services/areas stores forthcoming).
- `api/` (planned) – REST client layer that will wrap the backend endpoints once available.

### Primary routes

| Route | Purpose | Layout |
| --- | --- | --- |
| `/` | Dashboard overview | AppShell |
| `/services` | Service catalogue | AppShell |
| `/services/:id` | Service actions & reactions detail | AppShell |
| `/areas` | Areas list | AppShell |
| `/areas/new` | AREA builder wizard | AppShell |
| `/settings/profile` | Profile & preferences | AppShell |
| `/admin/users` | Workspace admin | AppShell |
| `/welcome` | Marketing landing page | PublicLayout |
| `/login` | Sign in | AuthLayout |
| `/register` | Sign up | AuthLayout |
| `/confirm-account` | Post-registration instructions | AuthLayout |

## Local development

Install dependencies the first time you clone the repo:

```bash
npm install
```

Run the dev server with hot module replacement:

```bash
npm run dev
```

Type-check and create an optimized production build:

```bash
npm run build
```

Run ESLint autofixers:

```bash
npm run lint
```

## Next steps

- Wire the mocked forms to the real REST API (auth, services, areas) and move placeholder data into Pinia stores.
- Add automated tests (Vitest for unit/component, Cypress or Playwright for E2E flows).
- Extend the documentation with sequence/class diagrams and contribute guidelines (`HOWTOCONTRIBUTE.md`).
- Integrate the frontend container into the `docker-compose.yml` stack once the backend/mobile deliverables are ready.
