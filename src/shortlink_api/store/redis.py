from datetime import timedelta

from redis.asyncio import Redis

from shortlink_api.store.base import RefreshTokenStore, RotationResult


class RedisRefreshTokenStore(RefreshTokenStore):
  def __init__(self, redis: "Redis") -> None:
    self._redis = redis

  async def create_family(
      self, family_id: str, user_id: int, secret_hash: str, ttl: timedelta
  ) -> None:
    raise NotImplementedError

  async def rotate(
      self, family_id: str, presented_hash: str, new_hash: str, ttl: timedelta
  ) -> RotationResult:
    raise NotImplementedError

  async def revoke_family(self, family_id: str) -> None:
    raise NotImplementedError

  async def revoke_all_for_user(self, user_id: int) -> int:
    raise NotImplementedError
  