from fastapi import status, APIRouter

from shared.utils.fastapi_postgress.fastapi_postgress import AsyncPostgresDep
from modules.auth_user.api_errors.create_unauthorized_user_exception import create_unauthorized_user_exception
from modules.user.mappers.pg_to_back_api_user import pg_to_back_api_user
from modules.user.postgres.repo.get_by_id import pg_get_user_by_id
from modules.auth_user.providers.provide_user_auth import ProvideUserAuthDep
from shared.backend.modules.user.api_model.user import BackApiUser


router_user_current_get = APIRouter(prefix="/api/user/current")


@router_user_current_get.get(
    path="",
    status_code=status.HTTP_200_OK,
    response_model=BackApiUser,
)
async def user_current_get(
        user_auth: ProvideUserAuthDep,
        postgres: AsyncPostgresDep,
):
    pg_user = await pg_get_user_by_id(user_auth.user_id, postgres)

    # User can be deleted between checking session and retrieving full user
    if not pg_user:
        raise create_unauthorized_user_exception()

    return pg_to_back_api_user(pg_user)
