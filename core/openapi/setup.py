from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi
from fastapi.routing import iter_route_contexts

from core.api_error.utils import api_error_case_add_to_openapi_responses_examples
from core.api_errors.create_request_validation_api_error_case import \
    create_request_validation_api_error_case
from modules.auth_service_tg_bot.providers.provide_tg_bot_service_auth import provide_tg_bot_service_auth
from modules.auth_user.providers.provide_user_auth import provide_user_auth
from modules.auth_user_tg_bot.providers.provide_tg_bot_user_auth import provide_tg_bot_user_auth
from modules.auth_user_web.providers.provide_web_user_auth import provide_web_user_auth
from shared.backend.modules.auth_service.api_errors.unauthorized_service import unauthorized_service_error_case
from shared.backend.modules.auth_user.api_errors.unauthorized_user import unauthorized_user_error_case


def global_openapi_setup(app: FastAPI):
    # Если схема уже сгенерирована, возвращаем её (кэширование FastAPI)
    if app.openapi_schema:
        return app.openapi_schema

    # Генерируем стандартную схему
    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        openapi_version=app.openapi_version,
        description=app.description,
        routes=app.routes,
    )


    for path in openapi_schema["paths"].values():
        for method in path.values():
            responses = method.get("responses", { })

            # Заменяем 422 Validation Error на 400 Bad Request во всех роутах схемы
            if "422" in responses:
                http422 = responses["422"]
                if http422["description"] == "Validation Error":
                    responses.pop("422")
                    validation_error_case = create_request_validation_api_error_case(
                        error_detail=[
                            {
                                "loc": [
                                    "string",
                                    0
                                ],
                                "msg": "string",
                                "type": "string",
                                "input": "string",
                                "ctx": {}
                            }
                        ]
                    )
                    api_error_case_add_to_openapi_responses_examples(
                        validation_error_case,
                        responses,
                    )



    # Проходимся по всем роутам приложения
    for route_context in iter_route_contexts(app.routes):
        route = route_context.route  # Получаем сам объект APIRoute

        if hasattr(route, "dependant") and route.dependant:

            # Собираем зависимости
            dependencies = [d.call for d in route.dependant.dependencies if d.call]

            if hasattr(route, "dependencies"):
                dependencies.extend([d.dependency for d in route.dependencies if d.dependency])


            # Проверяем, привязана ли функция авторизации provide_app_session к эндпоинту

            has_provide_user_auth = (
                provide_user_auth in dependencies or provide_user_auth == route.dependant.call
            )
            has_provide_web_user_auth = (
                provide_web_user_auth in dependencies or provide_web_user_auth == route.dependant.call
            )
            has_provide_tg_bot_user_auth = (
                provide_tg_bot_user_auth in dependencies or provide_tg_bot_user_auth == route.dependant.call
            )
            has_provide_tg_bot_service_auth = (
                provide_tg_bot_service_auth in dependencies or provide_tg_bot_service_auth == route.dependant.call
            )

            has_provide_user_auth = (
                has_provide_user_auth or has_provide_web_user_auth or has_provide_tg_bot_user_auth
            )
            has_provide_service_auth = (
                has_provide_user_auth or has_provide_tg_bot_service_auth
            )

            if has_provide_user_auth or has_provide_service_auth:

                # Инициализируем словарь ответов для методов (GET, POST и т.д.), если его нет
                for method in route.methods:
                    method_lower = method.lower()
                    path_format = route_context.path_format

                    # Проверяем, существует ли путь в схеме
                    if path_format in openapi_schema["paths"]:
                        path_node = openapi_schema["paths"][path_format]

                        if method_lower in path_node:
                            responses = path_node[method_lower].setdefault("responses", {})

                            if has_provide_user_auth:
                                api_error_case_add_to_openapi_responses_examples(
                                    unauthorized_user_error_case,
                                    responses,
                                )
                            if has_provide_service_auth:
                                api_error_case_add_to_openapi_responses_examples(
                                    unauthorized_service_error_case,
                                    responses,
                                )


    app.openapi_schema = openapi_schema
    return app.openapi_schema


def setup_openapi(app: FastAPI):
    app.openapi = lambda: global_openapi_setup(app)
