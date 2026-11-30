from fastapi import FastAPI

from modules.session_user_web.postgres.tables.web_session import PgWebSession



def setup_session_user_web(app: FastAPI):
    web_session_table = PgWebSession
