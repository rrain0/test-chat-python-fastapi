from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class BackApiMsgTextSent(BaseModel):
    id: UUID
    chat_id: UUID
    sent_at: datetime
    text_content: str
