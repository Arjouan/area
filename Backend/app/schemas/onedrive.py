from pydantic import BaseModel


class OneDriveSubscriptionCreate(BaseModel):
    folder_path: str = "root"  # "root" or specific folder ID


class OneDriveSubscriptionDelete(BaseModel):
    subscription_id: str
