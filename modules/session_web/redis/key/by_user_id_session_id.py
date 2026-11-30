from uuid import UUID


def rd_key_web_session_by_user_id_session_id(user_id: UUID, session_id: UUID):
    return (
        f"session:web"
        f":user_id:{str(user_id)}"
        f":session_id:{str(session_id)}"
    )
