import json
import httpx
from fastapi import Request
from app.core.config import settings

async def send_teams_message(message: str, webhook_url: str | None = None):
    target_url = webhook_url
    if not target_url:
        print("[Teams] ERROR: No Teams webhook URL provided")
        return {
            "status": "error",
            "message": "No Teams webhook URL provided."
        }
    try:
        teams_payload = {
            "@type": "MessageCard",
            "@context": "http://schema.org/extensions",
            "themeColor": "0076D7",
            "summary": "Auto-reply from AREA Bot",
            "sections": [{
                "activityTitle": "AREA Bot",
                "activitySubtitle": "Automatic Response",
                "activityImage": "https://img.icons8.com/color/96/000000/bot.png",
                "text": message,
                "markdown": True
            }]
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                target_url,
                json=teams_payload,
                headers={
                    "Content-Type": "application/json"
                },
                timeout=10.0
            )
            
            if response.status_code == 200:
                print(f"[Teams] Message sent successfully: {message}")
                return {"status": "success", "message": "Message sent to Teams"}
            else:
                print(f"[Teams] Failed to send message: {response.status_code} - {response.text}")
                return {"status": "error", "code": response.status_code, "message": response.text}
                
    except Exception as e:
        print(f"[Teams] Exception sending message: {str(e)}")
        return {"status": "error", "message": str(e)}
