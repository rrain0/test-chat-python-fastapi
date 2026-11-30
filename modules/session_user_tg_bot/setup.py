from fastapi import FastAPI

from modules.session_user_tg_bot.postgres.tables.tg_bot_session import PgTgBotSession


def setup_session_user_tg_bot(app: FastAPI):
    tg_bot_session_table = PgTgBotSession
