import traceback

from fastapi import APIRouter, Request, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.token import get_current_user
from app.models.users import User
from app.schemas.users import UserRead
from app.services.steam import auth
from app.services.steam import polling

router = APIRouter(prefix="/steam", tags=["steam"])

@router.get("/auth-url")
async def steam_auth_url(
    request: Request,
    current_user: UserRead = Depends(get_current_user)
):
    """Get Steam OpenID authentication URL for the current authenticated user"""
    return await auth.build_auth_url(request, current_user)

@router.get("/auth")
async def steam_auth(
    request: Request,
    current_user: UserRead = Depends(get_current_user)
):
    """Initiate Steam OpenID authentication for the current authenticated user"""
    return await auth.auth_steam(request, current_user)


@router.get("/callback")
async def steam_callback(request: Request, db: Session = Depends(get_db)):
    """Handle Steam OpenID callback"""
    return await auth.callback(request, db)

@router.put("/refresh")
async def refresh_steam_user_data(
    current_user: UserRead = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Refresh the user's Steam profile data."""
    return await auth.refresh_steam_user_data(db, current_user)

@router.get("/status")
async def steam_status(
    current_user: UserRead = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get Steam connection status and profile data"""
    return await auth.get_status(db, current_user)


@router.post("/disconnect")
async def steam_disconnect(
    current_user: UserRead = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Disconnect Steam account"""
    return await auth.disconnect(db, current_user)


@router.get("/games")
async def get_steam_games(
    current_user: UserRead = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get list of games owned by the current user"""
    return await auth.get_user_games(db, current_user)


@router.post("/poll/trigger")
async def trigger_steam_polling(
    current_user: UserRead = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Manually trigger Steam polling for the current user (useful for testing)"""
    user = db.query(User).filter(User.email == current_user.email).first()
    if not user:
        return {"status": "error", "message": "User not found"}
    
    if not user.steam_id:
        return {"status": "error", "message": "Steam not connected"}

    try:
        # Manually check for changes
        await polling.check_new_games(db, user)
        await polling.check_playing_status(db, user)
        await polling.check_online_status(db, user)
        await polling.check_new_achievements(db, user)
        
        return {
            "status": "success",
            "message": "Manual polling completed",
            "user": current_user.email
        }
    except Exception as e:
        tb = traceback.format_exc()
        return {"status": "error", "message": tb}


@router.post("/poll/all")
async def trigger_all_steam_polling(
    current_user: UserRead = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Manually trigger Steam polling for ALL users (admin only)"""
    # Check if user is admin
    user = db.query(User).filter(User.email == current_user.email).first()
    if not user or not user.is_admin:
        return {"status": "error", "message": "Admin access required"}
    
    try:
        await polling.poll_steam_changes(db)
        return {
            "status": "success",
            "message": "Manual polling completed for all users"
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


@router.get("/poll/status")
async def get_polling_status(
    current_user: UserRead = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get the current polling status and stored Steam data for debugging"""
    user = db.query(User).filter(User.email == current_user.email).first()
    if not user:
        return {"status": "error", "message": "User not found"}

    if not user.steam_id:
        return {
            "connected": False,
            "message": "Steam not connected"
        }
    
    stored_data = user.steam_user_data or {}
    
    return {
        "connected": True,
        "steam_id": user.steam_id,
        "has_api_key": True,
        "stored_data": {
            "game_count": stored_data.get("game_count", 0),
            "current_game": {
                "id": stored_data.get("current_gameid"),
                "name": stored_data.get("current_game_name")
            },
            "persona_state": stored_data.get("personastate"),
            "last_games_update": "Check games endpoint for full list"
        }
    }
