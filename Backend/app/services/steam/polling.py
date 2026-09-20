"""
Steam polling service - Since Steam doesn't provide webhooks,
we need to periodically check for changes in user data.
"""

from datetime import datetime
from typing import Optional, Dict, Any

import httpx
from sqlalchemy.orm import Session
from sqlalchemy.orm.attributes import flag_modified
from app.core.config import settings
from app.core.executors import reaction, check_existing_action_for_user
from app.models.users import User


async def fetch_steam_new_achievements(steam_id: str, api_key: str, appid: str) -> Optional[Dict[str, Any]]:
    """Fetch current game list for a Steam user."""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://api.steampowered.com/ISteamUserStats/GetPlayerAchievements/v1/",
                params = {
                    "key": api_key,
                    "steamid": steam_id,
                    "appid": appid
                },
                timeout=10.0
            )

            if response.status_code == 200:
                return response.json()
            else:
                print(f"[Steam Polling] API error {response.status_code} for user {steam_id}")
                return None
    except Exception as e:
        print(f"[Steam Polling] Error fetching games for {steam_id}: {e}")
        return None

async def check_new_achievements(db: Session, user: User) -> None:
    print("cheking STEAM achievement")
    stored_data = user.steam_user_data or {}
    games_data = stored_data.get("games", [])

    # Get only first entry, as there should be only one list of achievement to check per user
    area = check_existing_action_for_user(db, "steam_games_achievements_to_check", user.id)[0]
    games_id_to_check = area.action_config
    for game_id in games_id_to_check:
        request_payload = await fetch_steam_new_achievements(user.steam_id, settings.steam_api_key, game_id)
        player_stats = request_payload.get("playerstats", {})
        game_name = player_stats["gameName"]
        current_achievements = player_stats["achievements"]

        game_data = {}
        for tmp_data in games_data:
            if tmp_data["appid"] == game_id:
                game_data = tmp_data
                break
        if len(game_data) == 0:
            raise ValueError("Game not found in steam library")
        previous_achievement = []
        if "achievements" in game_data:
            previous_achievement = game_data["achievements"]
        list_new_achievements = []
        for achievement in current_achievements:
            if achievement["achieved"] == 1 and achievement not in previous_achievement:
                list_new_achievements.append(achievement)

        for new_achievement in list_new_achievements:
            print("[STEAM] new achievement : ")
            action_payload = {
                "game_name": game_name,
                "achievement": new_achievement
            }
            await reaction(db, "steam_new_achievement", {"steam_id": user.steam_id}, action_payload)

            previous_achievement.append(new_achievement)
        if game_data in games_data:
            games_data.remove(game_data)

        game_data["achievements"] = current_achievements
        games_data.append(game_data)
    stored_data["games"] = games_data
    user.steam_user_data = stored_data
    flag_modified(user, "steam_user_data")
    db.commit()


async def fetch_steam_games(steam_id: str, api_key: str) -> Optional[Dict[str, Any]]:
    """Fetch current game list for a Steam user."""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://api.steampowered.com/IPlayerService/GetOwnedGames/v1/",
                params={
                    "key": api_key,
                    "steamid": steam_id,
                    "include_appinfo": True,
                    "include_played_free_games": True
                },
                timeout=10.0
            )
            
            if response.status_code == 200:
                return response.json().get("response", {})
            else:
                print(f"[Steam Polling] API error {response.status_code} for user {steam_id}")
                return None
    except Exception as e:
        print(f"[Steam Polling] Error fetching games for {steam_id}: {e}")
        return None


async def fetch_player_summary(steam_id: str, api_key: str) -> Optional[Dict[str, Any]]:
    """Fetch current player summary (online status, game playing, etc.)."""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://api.steampowered.com/ISteamUser/GetPlayerSummaries/v2/",
                params={
                    "key": api_key,
                    "steamids": steam_id
                },
                timeout=10.0
            )
            
            if response.status_code == 200:
                players = response.json().get("response", {}).get("players", [])
                return players[0] if players else None
            else:
                print(f"[Steam Polling] API error {response.status_code} for user {steam_id}")
                return None
    except Exception as e:
        print(f"[Steam Polling] Error fetching player summary for {steam_id}: {e}")
        return None


async def check_new_games(db: Session, user: User) -> None:
    """Check if user has new games and trigger reactions."""
    if not user.steam_id:
        return
    
    current_games = await fetch_steam_games(user.steam_id, settings.steam_api_key)
    if not current_games:
        return
    
    # Get stored game count from user data
    stored_data = user.steam_user_data or {}
    previous_game_count = stored_data.get("game_count", 0)
    current_game_count = current_games.get("game_count", 0)
    
    # Detect new games
    if current_game_count > previous_game_count:
        print(f"[Steam Polling] User {user.email} has {current_game_count - previous_game_count} new game(s)")
        
        # Get the new games (compare with stored games list)
        current_game_list = {game["appid"]: game for game in current_games.get("games", [])}
        previous_game_list = stored_data.get("games", [])
        previous_appids = {game["appid"] for game in previous_game_list}
        
        new_games = [game for appid, game in current_game_list.items() if appid not in previous_appids]
        
        # Trigger reaction for each new game
        for game in new_games:
            action_payload = {
                "game_name": game.get("name", "Unknown Game"),
                "app_id": game.get("appid"),
                "playtime_forever": game.get("playtime_forever", 0),
                "img_icon_url": game.get("img_icon_url", ""),
                "detected_at": datetime.utcnow().isoformat()
            }

            print(f"[Steam Polling] New game detected: {action_payload['game_name']}")
            await reaction(db, "steam_new_game", {"steam_id": user.steam_id}, action_payload)
        
        # Update stored game data
        stored_data["game_count"] = current_game_count
        stored_data["games"] = list(current_game_list.values())
        user.steam_user_data = stored_data
        db.commit()

async def check_playing_status(db: Session, user: User) -> None:
    """Check if user started playing a game and trigger reactions."""
    if not user.steam_id:
        return
    
    player_summary = await fetch_player_summary(user.steam_id, settings.steam_api_key)
    if not player_summary:
        return
    
    # Get stored playing status
    stored_data = user.steam_user_data or {}
    previous_gameid = stored_data.get("current_gameid")
    current_gameid = player_summary.get("gameid")
    
    print(f"[Steam Polling DEBUG] User {user.email}: previous_gameid={previous_gameid}, current_gameid={current_gameid}")

    # Detect when user starts playing a game
    if current_gameid and current_gameid != previous_gameid:
        game_name = player_summary.get("gameextrainfo", f"Game {current_gameid}")
        print(f"[Steam Polling] User {user.email} started playing: {game_name}")
        
        action_payload = {
            "game_name": game_name,
            "game_id": current_gameid,
            "player_name": player_summary.get("personaname", "Unknown"),
            "profile_url": player_summary.get("profileurl", ""),
            "started_at": datetime.utcnow().isoformat()
        }

        await reaction(db, "steam_started_playing", {"steam_id": user.steam_id}, action_payload)

        # Update stored status
        stored_data["current_gameid"] = current_gameid
        stored_data["current_game_name"] = game_name
        user.steam_user_data = stored_data
        flag_modified(user, "steam_user_data")
        db.commit()
    
    # Detect when user stops playing
    elif not current_gameid and previous_gameid:
        previous_game_name = stored_data.get("current_game_name", f"Game {previous_gameid}")
        print(f"[Steam Polling] User {user.email} stopped playing: {previous_game_name}")
        
        action_payload = {
            "game_name": previous_game_name,
            "game_id": previous_gameid,
            "player_name": player_summary.get("personaname", "Unknown"),
            "stopped_at": datetime.utcnow().isoformat()
        }

        await reaction(db, "steam_stopped_playing", {"steam_id": user.steam_id}, action_payload)

        stored_data["current_gameid"] = None
        stored_data["current_game_name"] = None
        user.steam_user_data = stored_data
        flag_modified(user, "steam_user_data")
        db.commit()


async def check_online_status(db: Session, user: User) -> None:
    """Check if user's online status changed and trigger reactions."""
    if not user.steam_id:
        return
    
    player_summary = await fetch_player_summary(user.steam_id, settings.steam_api_key)
    if not player_summary:
        return

    stored_data = user.steam_user_data or {}
    previous_state = stored_data.get("personastate")
    current_state = player_summary.get("personastate")

    if previous_state is not None and previous_state != current_state:
        if previous_state == 0 and current_state != 0:
            print(f"[Steam Polling] User {user.email} came online")
            status = "online"
        elif previous_state != 0 and current_state == 0:
            print(f"[Steam Polling] User {user.email} went offline")
            status = "offline"
        else:
            print(f"[Steam Polling] User {user.email} status changed from {previous_state} to {current_state}")
            status = "status_changed"
        
        action_payload = {
            "player_name": player_summary.get("personaname", "Unknown"),
            "profile_url": player_summary.get("profileurl", ""),
            "status": status,
            "previous_state": previous_state,
            "current_state": current_state,
            "timestamp": datetime.utcnow().isoformat()
        }

        await reaction(db, "steam_status_changed", {"steam_id": user.steam_id}, action_payload)

    stored_data["personastate"] = current_state
    user.steam_user_data = stored_data
    flag_modified(user, "steam_user_data")
    db.commit()


async def poll_steam_changes(db: Session) -> None:
    """Poll all users with Steam connected and check for changes."""
    print("[Steam Polling] Starting polling cycle...")

    users = db.query(User).filter(
        User.steam_id.isnot(None)
    ).all()
    
    print(f"[Steam Polling] Found {len(users)} users with Steam connected")
    
    for user in users:
        try:
            await check_new_games(db, user)
            await check_playing_status(db, user)
            await check_online_status(db, user)

            await check_new_achievements(db, user)
        except Exception as e:
            print(f"[Steam Polling] Error checking user {user.email}: {e}")
    
    print("[Steam Polling] Polling cycle complete")
