from typing import Any

from core.api_errors.request_validation import request_validation_api_error_case


def create_request_validation_api_error_case(
        error_msg: str = "",
        error_detail: Any = None,
):
    error_case = request_validation_api_error_case.model_copy()
    error_case.error_msg = error_msg
    error_case.error_detail = error_detail
    return error_case
