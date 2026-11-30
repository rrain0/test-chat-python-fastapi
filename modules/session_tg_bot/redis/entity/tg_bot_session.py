from pydantic import BaseModel

from shared.utils.pydantics.datetime_as_iso_z import DatetimeAsIsoZ
from shared.utils.pydantics.uuid_as_string import UuidAsStr


class RdTgBotSession(BaseModel):
    id: UuidAsStr
    created_at: DatetimeAsIsoZ
    session_expires_at: DatetimeAsIsoZ
    user_id: UuidAsStr
    tg_user_id: int
    last_active_at: DatetimeAsIsoZ
