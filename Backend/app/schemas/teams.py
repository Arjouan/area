from pydantic import BaseModel

class TeamsMessagePayload(BaseModel):
    message: str
    webhook_url: str | None = None


class TeamsReactionPayload(BaseModel):
    message: str
    reaction_type: str = "info"
    webhook_url: str | None = None


class TeamsTestReactionPayload(BaseModel):
    test_message: str = "Hello from AREA!"
    sender: str = "Test User"
    webhook_url: str | None = None