from fastapi import status

from shared.backend.core.api_error.api_error_case import ApiErrorCase


request_validation_api_error_case = ApiErrorCase(
    status_code=status.HTTP_400_BAD_REQUEST,
    error_code="INPUT_DATA_VALIDATION_ERROR",
)
