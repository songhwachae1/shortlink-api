from datetime import datetime, timedelta, timezone
from typing import Any
import hashlib
import hmac
import re
import secrets
import uuid

import jwt

from shortlink_api.config import get_settings


ALG = get_settings().JWT_ALGORITHM
ACCESS_TOKEN_TTL = timedelta(minutes=get_settings().ACCESS_TOKEN_TTL)
REFRESH_TOKEN_TTL = timedelta(days=get_settings().REFRESH_TOKEN_TTL)
CLOCK_SKEW_LEEWAY = timedelta(seconds=get_settings().CLOCK_SKEW_LEEWAY)
ISSUER = get_settings().JWT_ISSUER
