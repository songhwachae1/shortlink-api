from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import timedelta
from enum import StrEnum


class RotationResult(StrEnum):
  ROTATED = "rotated"
  REUSED = "reused"  # family existed but hash was stale; family is now revoked
  NOT_FOUND = "not_found"  # family missing, expired or already revoked


class RefreshTokenStore(ABC):
  """Persistence contract for refresh-token families."""

  @abstractmethod
  async def create_family(
    self, family_id: str, user_id: int, secret_hash: str, ttl: timedelta
  ) -> None:
    """Store a new family and index it under ``user_id``."""

  @abstractmethod
  async def rotate(
    self, family_id: str, presented_hash: str, new_hash: str, ttl: timedelta
  ) -> RotationResult:
    """Atomically compare-and-swap the family's current hash and reset its TTL.

    - hash matches      -> ROTATED
    - hash mismatches   -> revoke the family, REUSED
    - family missing    -> NOT_FOUND
    """

  @abstractmethod
  async def revoke_family(self, family_id: str) -> None:
    """Delete the family. Idempotent."""

  @abstractmethod
  async def revoke_all_for_user(self, user_id: int) -> int:
    """Delete every family of ``user_id``; return how many were revoked."""