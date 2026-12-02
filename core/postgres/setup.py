from fastapi import FastAPI

from core.config.env import POSTGRES_URL
from shared.utils.fastapi_postgress.fastapi_postgress import FastAPIPostgres


def setup_postgres(app: FastAPI):
    FastAPIPostgres(app, POSTGRES_URL).lifespan()
