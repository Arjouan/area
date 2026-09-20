from pydantic import BaseModel

class GithubWebhookCreate(BaseModel):
    repo_owner : str
    repo_name : str