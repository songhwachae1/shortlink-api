from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType

from shortlink_api.config import Settings, get_settings
from shortlink_api.errors import InvalidAccessToken


@dataclass(frozen=True)
class SigningKeyRing:
  active_kid: str
  keys: Mapping[str, bytes] = field(repr=False)

  def __post_init__(self) -> None:
    if self.active_kid not in self.keys:
      raise ValueError("active_kid must be one of the configured keys")

  @classmethod
  def from_settings(cls, s: Settings | None = None) -> "SigningKeyRing":
    s = s or get_settings()
    keys = {kid: secret.get_secret_value().encode() for kid, secret in s.JWT_SIGNING_KEYS.items()}
    return cls(active_kid=s.JWT_ACTIVE_KEY_ID, keys = MappingProxyType(keys))

  def signing_key(self) -> tuple[str, bytes]:
    return self.active_kid, self.keys[self.active_kid]

  def verification_key(self, kid: object) -> bytes:
    if not isinstance(kid, str) or kid not in self.keys:
      raise InvalidAccessToken("unknown or missing kid")
    return self.keys[kid]
