import hashlib
from sqlalchemy import text

from shared.utils.postgress.postgres_session import AppPostgres


# Advisory Transaction (xact) Lock is bound to transaction.
# It is automatically released when transaction ends (COMMIT, ROLLBACK or CONNECTION DROP).
# It cannot be released before transaction ends.
async def postgres_lock(
        key: str,
        postgres: AppPostgres,
):
    await postgres.exec(
        text("SELECT pg_advisory_xact_lock(:key)"),
        params={"key": pg_lock_key_str_to_int(key)},
    )


def pg_lock_key_str_to_int(lock_key_str: str) -> int:
    # Convert lock_key_str into a signed 64-bit integer for pg_advisory_xact_lock(bigint)
    digest = hashlib.sha256(lock_key_str.encode()).digest()
    return int.from_bytes(digest[:8], byteorder="big", signed=True)
