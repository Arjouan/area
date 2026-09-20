# Technology choices: FastAPI + Vue

This repository uses FastAPI for the backend and Vue (Vite) for the frontend. Below is a concise rationale and a small example that shows the interaction between the two.

Why FastAPI?
- High productivity: concise, Pythonic syntax and Pydantic models for validation.
- Performance: ASGI-native and very fast for typical web APIs.
- Async-first: easy to write performant endpoints and integrate with async DB drivers.
- Great developer experience: automatic OpenAPI docs at `/docs` and interactive testing.

Why Vue (with Vite)?
- Lightweight and flexible component model with easy learning curve.
- Vite provides extremely fast dev server and HMR.
- TypeScript support is first-class and easy to opt into.
- Mature ecosystem (Pinia, vue-router) for state and routing.

Minimal example
- Backend: `Backend/main.py` contains a small Items API (`GET /items`, `GET /items/{id}`, `POST /items`). CORS is enabled for `http://localhost:5173` so the frontend can call it during development.
- Frontend: `Frontend/AREA/src/components/ApiDemo.vue` demonstrates fetching and posting items to the API. It reads `VITE_API_BASE` from the environment or defaults to `http://localhost:8000`.

How this supports the choice
- FastAPI keeps the backend code short, type-checked and documented automatically — perfect for small teams and rapid iteration.
- Vue + Vite gives a snappy frontend dev loop, making UI iteration fast while keeping bundle size small for production.

How to run locally

### Option 1: Local development
1. Start the backend (requires Python 3.10+ and FastAPI + Uvicorn):

```bash
cd Backend
python -m pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

2. Start the frontend (from `Frontend/AREA`):

```bash
cd Frontend/AREA
npm install
npm run dev
```

Open the frontend dev URL (Vite outputs it, default http://localhost:5173) and the API docs at http://localhost:8000/docs

Navigate to "API Demo" in the app to see the FastAPI ↔ Vue interaction.

### Option 2: Docker
Run both services with Docker Compose:

```bash
cd Docker
docker-compose up --build
```

- Frontend: http://localhost:8081
- Backend API: http://localhost:8000
- API docs: http://localhost:8000/docs

Notes / next steps
- For production, add a proper database (Postgres), authentication, and configure CORS and allowed origins.
- The Docker setup uses multi-stage builds for the frontend and includes nginx for serving static files.
- Backend Docker image uses Python 3.11-slim for a smaller footprint.
- Environment variables can be configured in `docker-compose.yml` or via `.env` files.

## Project structure
```
├── Backend/
│   ├── main.py           # FastAPI app with Items API
│   └── requirements.txt  # Python dependencies
├── Frontend/AREA/
│   ├── src/
│   │   ├── components/
│   │   │   └── ApiDemo.vue  # Demo component showing API integration
│   │   └── router/index.ts  # Vue Router with /api-demo route
│   └── package.json      # Node.js dependencies
├── Docker/
│   ├── Dockerfile.backend    # Backend container
│   ├── Dockerfile.frontend   # Frontend container (multi-stage)
│   └── docker-compose.yml    # Orchestration
└── TECH_CHOICES.md       # This file
```
