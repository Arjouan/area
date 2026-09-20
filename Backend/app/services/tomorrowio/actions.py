import httpx
from app.core.config import settings
from fastapi import Request
from sqlalchemy.orm import Session
from urllib.parse import unquote
import json
from app.core.executors import reaction
from app.schemas.users import UserRead

async def get_coordinates_for_city(city_name: str):
    url = "https://nominatim.openstreetmap.org/search"
    params = {"q": city_name, "format": "json", "limit": 1}

    async with httpx.AsyncClient() as client:
        resp = await client.get(url, params=params)
        resp.raise_for_status()
        data = resp.json()

    if not data:
        raise ValueError(f"City '{city_name}' not found")

    lat = float(data[0]["lat"])
    lon = float(data[0]["lon"])
    return lat, lon


async def create_tomorrow_webhook(db: Session,
    current_user: UserRead,
    action_config: dict
    ):
    api_key = settings.tomorrowio_api_key
    webhook_url = settings.server_external_address
    secret = settings.tomorrowio_secret
    city_name = action_config["city_name"]

    lat, lon = await get_coordinates_for_city(city_name)

    url = "https://api.tomorrow.io/v4/webhooks"
    headers = {
        "apikey": api_key,
        "Content-Type": "application/json",
    }

    data = {
        "name": f"Rain Alert for {city_name}",
        "url": f"{webhook_url}/hooks/tomorrow",
        "secret": secret,
        "triggers": [
            {
                "field": "precipitationIntensity",
                "threshold": 0,
                "direction": "above"
            }
        ],
        "location": {"lat": lat, "lon": lon}
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(url, headers=headers, json=data)
        if response.status_code >= 400:
            print("❌ Webhook creation failed:", response.text)
        response.raise_for_status()
        print("✅ Webhook successfully created!")
        return response.json()

async def receive_webhook(db: Session, request: Request):
    body = await request.body()
    print(f"🌤️ Tomorrow.io webhook received, raw body: {body}")
    
    try:
        data = json.loads(unquote(body.decode()))
        print(f"🌤️ Decoded webhook data: {json.dumps(data, indent=2)}")
    except Exception as e:
        print(f"❌ Failed to decode webhook data: {e}")
        return {"status": "error", "message": "Invalid webhook data"}
    
    alert_name = data.get("data", {}).get("alert", {}).get("name", "")
    print(f"🚨 Webhook triggered: {alert_name}")

    city = None
    if "Rain Alert for " in alert_name:
        city = alert_name.replace("Rain Alert for ", "")
        print(f"🌧️ This alert is for {city}")
    else:
        print(f"⚠️ Alert name doesn't match expected format: {alert_name}")
        # Try to extract city from data anyway
        city = data.get("city", "Unknown")
    
    if city:
        print(f"🔔 Triggering reaction for action 'is_raining' with city '{city}'")
        await reaction(db, "is_raining", {"city_name": city}, {"city": city})
    
    return {"status": "ok"}
