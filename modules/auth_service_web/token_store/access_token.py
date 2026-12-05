from fastapi import Request


def get_web_access_token(request: Request):
    auth_header = request.headers.get("Authorization")

    if not auth_header:
        return None
    if not auth_header.startswith("Bearer "):
        return None

    access_jwt_raw = auth_header[len("Bearer "):]

    if not access_jwt_raw:
        return None
    if not access_jwt_raw.startswith("web_"):
        return None

    return access_jwt_raw
