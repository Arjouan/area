from app.services.microsoft.teams.actions import send_teams_message
import json
from typing import Dict, Any

async def process_teams_message_reaction(message_data: Dict[str, Any], webhook_url: str | None = None):
    """
    Process a Teams message and generate an appropriate reaction
    """
    message_text = message_data.get("text", "").lower()
    sender = message_data.get("from", {}).get("name", "User")
    
    # Different reactions based on message content
    if "hello" in message_text or "hi" in message_text:
        reaction = f"👋 Hello there, {sender}! Nice to meet you!"
    elif "help" in message_text:
        reaction = f"🆘 {sender}, I'm here to help! What can I do for you?"
    elif "thank" in message_text:
        reaction = f"😊 You're welcome, {sender}! Happy to help!"
    elif "?" in message_text:
        reaction = f"🤔 Great question, {sender}! Let me think about that..."
    elif any(word in message_text for word in ["good", "great", "awesome", "excellent"]):
        reaction = f"🎉 That's fantastic, {sender}! Keep up the great work!"
    elif any(word in message_text for word in ["bad", "terrible", "awful", "problem"]):
        reaction = f"😔 Sorry to hear that, {sender}. Let's see how we can help!"
    else:
        reaction = f"🤖 Thanks for the message, {sender}! I received: '{message_data.get('text', '')}'"
    
    # Send the reaction
    result = await send_teams_message(reaction, webhook_url=webhook_url)
    
    return {
        "original_message": message_data.get("text", ""),
        "sender": sender,
        "reaction": reaction,
        "sent_successfully": result.get("status") == "success"
    }

async def send_custom_reaction(message: str, reaction_type: str = "info", webhook_url: str | None = None):
    """
    Send a custom reaction message with different styles
    """
    emoji_map = {
        "info": "ℹ️",
        "success": "✅", 
        "warning": "⚠️",
        "error": "❌",
        "celebration": "🎉",
        "thinking": "🤔",
        "robot": "🤖"
    }
    
    emoji = emoji_map.get(reaction_type, "🤖")
    formatted_message = f"{emoji} {message}"
    
    return await send_teams_message(formatted_message, webhook_url=webhook_url)