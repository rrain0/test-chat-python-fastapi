from uuid import UUID

from pydantic import BaseModel


class UserAuth(BaseModel):
    session_id: UUID
    user_id: UUID
