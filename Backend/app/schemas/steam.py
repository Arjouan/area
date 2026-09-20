from pydantic import BaseModel

class SteamAPIKeyPayload(BaseModel):
    api_key: str