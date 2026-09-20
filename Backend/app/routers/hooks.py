from fastapi import APIRouter, Request, Form, Depends
import json
from urllib.parse import unquote
from app.services.github.actions import github_hook_action
from app.services.tomorrowio.actions import receive_webhook
from sqlalchemy.orm import Session
from app.core.database import get_db 

router = APIRouter(prefix="/hooks", tags=["hooks"])

@router.post("/github")
async def github_hook(request: Request, db: Session = Depends(get_db)):
    return await github_hook_action(request, db)

@router.post("/tomorrow")
async def tommorow_hook(request: Request, db: Session = Depends(get_db)):
    return await receive_webhook(db, request)

@router.post("/tomorrow/test")
async def test_tomorrow_hook(city: str = "Paris", db: Session = Depends(get_db)):
    """Test endpoint to simulate a real Tomorrow.io webhook payload for testing"""
    print(f"🧪 TEST: Simulating Tomorrow.io webhook for city: {city}")
    
    # Create a fake Request object with real Tomorrow.io webhook payload structure
    from fastapi import Request
    import json
    
    # This is what Tomorrow.io actually sends
    fake_webhook_payload = {
        "data": {
            "alert": {
                "name": f"Rain Alert for {city}",
                "severity": "moderate",
                "certainty": "likely"
            },
            "location": {
                "lat": 0,
                "lon": 0
            },
            "values": {
                "precipitationIntensity": 1.5
            }
        }
    }
    
    # Create a mock request with the webhook payload
    class MockRequest:
        async def body(self):
            return json.dumps(fake_webhook_payload).encode('utf-8')
    
    mock_request = MockRequest()
    
    # Call the actual webhook handler (this tests the full flow)
    result = await receive_webhook(db, mock_request)
    
    return {"status": "test completed", "city": city, "webhook_result": result}