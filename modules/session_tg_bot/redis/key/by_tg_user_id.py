

def rd_key_tg_bot_session_by_tg_user_id(tg_user_id: int):
    return (
        f"session:tg_bot"
        f":tg_user_id:{str(tg_user_id)}"
    )
