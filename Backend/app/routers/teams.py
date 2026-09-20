from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.token import get_current_user
from app.schemas.users import UserRead
from app.services.microsoft.teams import actions as teams_actions
from app.services.microsoft.teams import reactions as teams_reactions
from app.schemas.teams import TeamsMessagePayload, TeamsReactionPayload, TeamsTestReactionPayload

router = APIRouter(prefix="/microsoft/teams", tags=["teams"])


@router.post("/send-message")
async def send_teams_message(
    payload: TeamsMessagePayload,
    current_user: UserRead = Depends(get_current_user)
):
    """Manually send a message to a Teams webhook."""
    return await teams_actions.send_teams_message(
        payload.message,
        webhook_url=payload.webhook_url
    )


@router.post("/send-reaction")
async def send_teams_reaction(
    payload: TeamsReactionPayload,
    current_user: UserRead = Depends(get_current_user)
):
    """Send a custom reaction message to Teams."""
    return await teams_reactions.send_custom_reaction(
        payload.message,
        reaction_type=payload.reaction_type,
        webhook_url=payload.webhook_url
    )
