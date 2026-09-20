from pydantic import BaseModel


class OutlookSubscriptionCreate(BaseModel):
    mailbox_folder: str = "inbox"  # "inbox", "sentitems", or specific folder ID

class OutlookSendEmail(BaseModel):
    to_recipients: list[str]
    subject: str
    body: str
    body_type: str = "Text"