from datetime import datetime, timezone

from app.core.redis import redis_client


def _blacklist_key(jti: str) -> str:
    return f"revoked_token:{jti}"


async def revoke_token(jti: str, exp: int) -> None:
    """Blacklists a token's jti until its natural expiry (exp is a unix timestamp)."""
    ttl_seconds = max(exp - int(datetime.now(timezone.utc).timestamp()), 1)
    await redis_client.set(_blacklist_key(jti), "1", ex=ttl_seconds)


async def is_token_revoked(jti: str) -> bool:
    return bool(await redis_client.exists(_blacklist_key(jti)))
