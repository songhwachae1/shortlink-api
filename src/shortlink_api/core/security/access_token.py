from collections.abc import Callable
from datetime import datetime, timedelta, timezone
import uuid

import jwt
from pydantic import BaseModel, ConfigDict, ValidationError

from shortlink_api.config import get_settings
from shortlink_api.core.security.keys import SigningKeyRing
from shortlink_api.errors import InvalidAccessToken

ACCESS_TOKEN_TYPE = "at+jwt"
ALGORITHM = get_settings().JWT_ALGORITHM
_REQUIRED_CLAIMS = ["sub", "iss", "iat", "exp", "jti"]


def utcnow() -> datetime:
  return datetime.now(timezone.utc)


class TokenClaims(BaseModel):
  model_config = ConfigDict(extra="ignore", frozen=True)

  sub: str
  iss: str
  iat: int
  exp: int
  jti: str
  role: str


class AccessToken:
  """Issues and verifies stateless HS256 access tokens.

  ``clock`` only controls issuance time; PyJWT checks ``exp``/``iat`` against
  the real clock during verification.
  """

  def __init__(
      self,
      keyring: SigningKeyRing,
      issuer: str,
      ttl: timedelta,
      leeway: timedelta,
      clock: Callable[[], datetime] = utcnow,
  ) -> None:
    self._keyring = keyring
    self._issuer = issuer
    self._ttl = ttl
    self._leeway = leeway
    self._clock = clock

  @classmethod
  def from_settings(cls) -> "AccessToken":
    return cls(
      keyring=SigningKeyRing.from_settings(),
      issuer=get_settings().JWT_ISSUER,
      ttl=timedelta(minutes=get_settings().ACCESS_TOKEN_TTL),
      leeway=timedelta(seconds=get_settings().CLOCK_SKEW_LEEWAY)
    )

  def issue(self, sub: str, role: str) -> tuple[str, int]:
    """Return ``(token, expires_in_seconds)``."""
    now = self._clock()
    kid, key = self._keyring.signing_key()
    claims = {
      "sub": sub,
      "iss": self._issuer,
      "iat": int(now.timestamp()),
      "exp": int((now + self._ttl).timestamp()),
      "jti": uuid.uuid4().hex,
      "role": role,
    }
    token = jwt.encode(
      claims, key, algorithm=ALGORITHM, headers={"kid": kid, "typ": ACCESS_TOKEN_TYPE}
    )
    return token, int(self._ttl.total_seconds())

  def verify(self, token:str) -> TokenClaims:
    """Validate ``token`` and return its claims. Raises only ``InvalidAccessToken``."""
    try:
      header = jwt.get_unverified_header(token)
    except jwt.InvalidTokenError as exc:
      raise InvalidAccessToken("malformed token") from exc

    if header.get("alg") != ALGORITHM:
      raise InvalidAccessToken("unexpected alg")
    if header.get("typ") != ACCESS_TOKEN_TYPE:
      raise InvalidAccessToken("unexpected typ")
    key = self._keyring.verification_key(header.get("kid"))

    try:
      payload = jwt.decode(
        token, 
        key, 
        algorithms=[ALGORITHM],
        issuer=self._issuer,
        leeway=self._leeway,
        options={"require": _REQUIRED_CLAIMS},
      )
    except jwt.InvalidTokenError as exc:
      raise InvalidAccessToken(str(exc)) from exc

    try:
      return TokenClaims.model_validate(payload)
    except ValidationError as exc:
      raise InvalidAccessToken("invalid claims") from exc