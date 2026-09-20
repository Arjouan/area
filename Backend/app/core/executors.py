import json
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.areas import Area
from app.models.users import User
from app.services.github.reactions import create_issue, create_branch, update_file, watch_repository
from app.services.microsoft.teams.actions import send_teams_message
from app.services.microsoft.outlook import reactions as outlook_reactions
from app.services.microsoft.onedrive.reactions import create_new_file

async def send_mail(db: Session, config: dict, action_payload: dict | None, current_user: User):
        to_recipients = config.get("to_recipients")
        # Support legacy single email field
        if not to_recipients:
            to_email = config.get("to_email")
            if to_email:
                to_recipients = [to_email]
        
        subject = config.get("subject")
        body = config.get("body")
        body_type = config.get("body_type", "Text")

        if not to_recipients:
            print("Missing 'to_recipients' or 'to_email' in reaction_config")
            return

        if not subject:
            subject = "AREA Notification"

        if not body:
            body = "An action was triggered in your AREA workflow."

        # Check if user has Microsoft token
        if not current_user.microsoft_user_token:
            print(f"User {current_user.email} has no Microsoft token, cannot send email")
            return

        print(f"[DEBUG] Using Microsoft token (length: {len(current_user.microsoft_user_token)}) for user {current_user.email}")
        
        # Prefer action payload for template formatting, fall back to empty dict
        template_context = action_payload or {}

        try:
            formatted_subject = subject.format(**template_context)
            formatted_body = body.format(**template_context)
        except (KeyError, ValueError) as e:
            print(f"Template formatting error: {e}, using raw text")
            formatted_subject = subject
            formatted_body = body

        print(f"Sending Outlook email to {to_recipients}: {formatted_subject}")
        
        try:
            await outlook_reactions.send_email(
                access_token=current_user.microsoft_user_token,
                to_recipients=to_recipients,
                subject=formatted_subject,
                body=formatted_body,
                body_type=body_type
            )
            print(f"Email sent successfully to {to_recipients}")
        except Exception as e:
            print(f"Failed to send email: {e}")
        
        return


async def teams_message(db: Session, config: dict, action_payload: dict | None, current_user: User):
    message = config.get("message")
    webhook_url = config.get("webhook_url")

    if not webhook_url:
        print("Missing Teams webhook URL in reaction_config")
        return

    if not message:
        message = "AREA notification triggered, but no message provided."

    # Prefer action payload data for templating (e.g., {file_name}, {creator_name})
    template_context = action_payload or {}
    try:
        formatted_message = message.format(**template_context)
    except (KeyError, ValueError) as e:
        print(f"Template formatting error: {e}, using raw message")
        formatted_message = message

    print(f"sending Teams message: {formatted_message}")
    await send_teams_message(formatted_message, webhook_url=webhook_url)

def check_existing_action_for_user(db: Session, action_name: str, user_id: str) -> list:
    areas = db.query(Area).filter(
        Area.action == action_name,
        Area.user_id == user_id
    ).all()
    return areas

async def reaction(db: Session, action_name: str, action_config: dict, action_payload: dict = None):
    # Query for areas matching the action name and config
    areas = db.query(Area).filter(
        Area.action == action_name,
        Area.action_config == action_config
    ).all()

    if not areas:
        print(f"No AREA configured for action '{action_name}'")
        return

    # Execute reaction for each matching area
    for area in areas:
        # Get the user who owns this area
        current_user = db.query(User).filter(User.id == area.user_id).first()
        if not current_user:
            print(f"User not found for area {area.id}")
            continue

        config = area.reaction_config or {}
        if isinstance(config, str):  # Defensive: JSONB sometimes deserialises as text
            try:
                config = json.loads(config)
            except json.JSONDecodeError:
                config = {}
        
        reaction_handlers = {
            "github_open_issue": create_issue,
            "teams_new_message": teams_message,
            "send_teams_message": teams_message,  # Legacy support
            "create_onedrive_file": create_new_file,
            "send_outlook_email": send_mail,
            "create_branch": create_branch,
            "update_file": update_file,
            "watch_repository": watch_repository
        }
        handler = reaction_handlers.get(area.reaction)

        if handler:
            try:
                template_context = action_payload or action_config or {}
                await handler(db, config, template_context, current_user)
                print(f"Executed reaction '{area.reaction}' for area {area.id}")
            except Exception as e:
                print(f"[ERROR] Failed to execute reaction '{area.reaction}' for area {area.id}: {e}")
                import traceback
                traceback.print_exc()
        else:
            print(f"Unsupported reaction '{area.reaction}' for area {area.id}")
