from dataclasses import dataclass, field
import hashlib
import hmac
import re
import secrets
import uuid

from shortlink_api.errors import InvalidRefreshToken


_FORMAT = re.compile(r"[0-9a-f]{32}\.[A-Za-z0-9_-]{43}")


@dataclass(frozen=True)
class RefreshToken:
  """Opaque refresh token ``<family_id>.<secret>`` — not a JWT.

  Only ``hash_secret(secret)`` is ever persisted.
  """

  family_id: str
  secret: str = field(repr=False)

  def __str__(self) -> str:
    return f"{self.family_id}.{self.secret}"

  @classmethod
  def parse(cls, raw: str) -> "RefreshToken":
    if not isinstance(raw, str) or not _FORMAT.fullmatch(raw):
      raise InvalidRefreshToken("malformed refresh token")
    family_id, secret = raw.split(".", 1)
    return cls(family_id, secret=secret)

  @classmethod
  def generate(cls, family_id: str | None = None) -> "RefreshToken":
    """New token; starts a new family unless ``family_id`` is given (rotation)."""
    return cls(family_id=family_id or uuid.uuid4().hex, secret=secrets.token_urlsafe(32))


def hash_secret(secret: str) -> str:
  return hashlib.sha256(secret.encode()).hexdigest()


def secret_matches(secret: str, expected_hash: str) -> bool:
  return hmac.compare_digest(hash_secret(secret), expected_hash)