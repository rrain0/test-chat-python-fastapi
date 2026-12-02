from fastapi import FastAPI

from modules.auth_user_web.endpoints.signup_post import router_auth_user_web_signup_post
from modules.auth_user_web.endpoints.login_post import router_auth_user_web_login_post
from modules.auth_user_web.endpoints.refresh_post import router_auth_user_web_refresh
from modules.auth_user_web.endpoints.logout_post import router_auth_user_web_logout_post


def setup_auth_user_web(app: FastAPI):
    app.include_router(router_auth_user_web_signup_post)
    app.include_router(router_auth_user_web_login_post)
    app.include_router(router_auth_user_web_refresh)
    app.include_router(router_auth_user_web_logout_post)
