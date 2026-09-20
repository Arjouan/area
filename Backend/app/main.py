import os
from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
from sqlalchemy import String, Text, Integer, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session, sessionmaker
from app.routers import areas, users, hooks, auth, github, microsoft, teams, onedrive, outlook, steam, tomorrow
from app.models import User, Area, AppSettings
from app.core.database import Base, engine
from app.core.migrations import run_migrations
from contextlib import asynccontextmanager


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)
    
    # Start background scheduler for Steam polling
    try:
        from app.core.scheduler import start_scheduler, stop_scheduler
        start_scheduler()
    except Exception as e:
        print(f"Warning: Could not start scheduler: {e}")
        print("Install apscheduler with: pip install apscheduler")
    run_migrations()

    yield
    
    # Stop scheduler on shutdown
    try:
        from app.core.scheduler import stop_scheduler
        stop_scheduler()
    except:
        pass



app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Each imported symbol is already an APIRouter
app.include_router(users)
app.include_router(areas)
app.include_router(hooks)
app.include_router(auth)
app.include_router(github)
app.include_router(microsoft)
app.include_router(teams)
app.include_router(onedrive)
app.include_router(outlook)
app.include_router(steam)
app.include_router(tomorrow)
app.title = "Area"


@app.get("/", summary="Root message")
async def root():
    return {"message": "Hello from FastAPI"}

@app.get("/about.json", summary="Dynamic service metadata")
async def about(request: Request):
    import time

    client_ip = request.client.host if request.client else "unknown"
    now_epoch = int(time.time())

    services = [
        {
            "name": "github",
            "actions": [
                {
                    "name": "github_new_push",
                    "description": "Triggered by a GitHub repository push (configured via webhook)."
                },
            ],
            "reactions": [
                {
                    "name": "github_open_issue",
                    "description": "Opens (creates) a new issue in the repository."
                },
                {
                    "name": "create_branch",
                    "description": "Creates a new branch in the repository."
                },
                {
                    "name": "update_file",
                    "description": "Updates or creates a file in the repository."
                },
                {
                    "name": "watch_repository",
                    "description": "Watches (stars) the repository."
                },
            ],
        },
        {
            "name": "teams",
            "reactions": [
                {
                    "name": "teams_new_message",
                    "description": "Triggered when a new message is posted in a Teams channel."
                }
            ],
        },
        {
            "name": "onedrive",
            "actions": [
                {
                    "name": "onedrive_new_file",
                    "description": "Triggered when a new file is uploaded to a specified OneDrive folder."
                }
            ],
            "reactions": [
                {
                    "name": "create_onedrive_file",
                    "description": "Creates a new file in a specified OneDrive folder with given content."
                }
            ],
        },
        {
            "name": "outlook",
            "actions": [
                {
                    "name": "email_received",
                    "description": "Triggered when a new email is received in the Outlook inbox."
                },
                {
                    "name": "email_sent",
                    "description": "Triggered when an email is sent from the Outlook account."
                }
            ],
            "reactions": [
                {
                    "name": "send_outlook_email",
                    "description": "Sends an email via Outlook with customizable recipient, subject, and body."
                }
            ],
        },
        {
            "name": "steam",
            "actions": [
                {
                    "name": "steam_new_game",
                    "description": "Triggered when a new game is added to the user's Steam library."
                },
                {
                    "name": "steam_started_playing",
                    "description": "Triggered when the user starts playing a game on Steam."
                },
                {
                    "name": "steam_stopped_playing",
                    "description": "Triggered when the user stops playing a game on Steam."
                },
                {
                    "name": "steam_status_changed",
                    "description": "Triggered when the user's online status changes (e.g., comes online)."
                }
            ],
        },
        {
            "name": "tommorow",
            "actions": [
                {
                    "name": "is_raining",
                    "description": "Triggered when it starts to rain in a given city."
                },
            ],
        },
    ]

    return {
        "client": {"host": client_ip},
        "server": {
            "current_time": now_epoch,
            "services": services,
        },
    }
