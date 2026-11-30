from fastapi import FastAPI

from modules.auth_user_web.endpoints.logout_post import router_auth_user_web_logout_post
from modules.auth_user_web.endpoints.login_post import router_auth_user_web_login_post
from modules.auth_user_web.endpoints.refresh_post import router_auth_user_web_refresh


def setup_auth_user_web(app: FastAPI):
    app.include_router(router_auth_user_web_login_post)
    app.include_router(router_auth_user_web_refresh)
    app.include_router(router_auth_user_web_logout_post)
