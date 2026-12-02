from fastapi import Request, FastAPI
from fastapi.exceptions import RequestValidationError

from core.api_error.utils import api_error_case_to_json_response
from core.api_errors.create_request_validation_api_error_case import \
    create_request_validation_api_error_case


# Transforms pydantic validation error response


async def request_validation_error_handler(
        request: Request,
        ex: RequestValidationError,
):
    return api_error_case_to_json_response(
        create_request_validation_api_error_case(
            error_detail=ex.errors()
        )
    )



def setup_request_validation_error_handler(app: FastAPI):
    app.add_exception_handler(
        RequestValidationError,
        request_validation_error_handler
    )
