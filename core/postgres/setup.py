from fastapi import FastAPI

from core.config.env import POSTGRES_URL
from shared.utils.fastapi_postgress.fastapi_postgress import FastapiPostgres


def setup_postgres(app: FastAPI):
    FastapiPostgres(app, POSTGRES_URL).lifespan()
