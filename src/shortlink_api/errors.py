class AuthError(Exception):
  """Base class for authentication failures. Always surfaced as HTTP 401."""


class InvalidCredentials(AuthError):
  """Unknown email or wrong password; deliberately indistinguishable."""


class InvalidAccessToken(AuthError):
  """Bad signature, expired, wrong issuer/typ/alg, or unknown/missing kid."""


class InvalidRefreshToken(AuthError):
  """Malformed refresh token, unknown/expired/revoked family, or deleted user."""
