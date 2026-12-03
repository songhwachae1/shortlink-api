import json
import os

# Settings are instantiated at import time, so the environment must be set
# before any shortlink_api module is imported. Env vars take precedence over .env.
os.environ.update(
    JWT_SIGNING_KEYS=json.dumps({"k1": "a" * 32}),
    JWT_ACTIVE_KEY_ID="k1",
    JWT_ISSUER="https://test.shortlink",
    DB_HOST="localhost",
    DB_USER="test",
    DB_PASSWORD="test",
    DB_NAME="test",
    DB_PORT="5432",
)
