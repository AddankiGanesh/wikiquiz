import os
from dotenv import load_dotenv
from typing import List

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
APP_DEBUG = os.getenv("APP_DEBUG", "false").lower() == "true"
# Default CORS origins:
# - localhost / 127.0.0.1 with ports 8000 (API) and 5500 (static frontend dev server)
# - \"null\" to support file:// origins when opening index.html directly from disk
_default_allow = (
    "http://localhost:8000,http://localhost:5500,http://localhost,"
    "http://127.0.0.1:8000,http://127.0.0.1:5500,http://127.0.0.1,null"
)
_env_allow = os.getenv("ALLOW_ORIGINS", "")
# Always include defaults so local dev just works, even if ALLOW_ORIGINS is set in .env
_allow_origins_raw = f"{_env_allow},{_default_allow}" if _env_allow else _default_allow
_allow_origins = _allow_origins_raw.split(",")
ALLOW_ORIGINS: List[str] = [o.strip() for o in _allow_origins if o.strip()]

if not DATABASE_URL:
    # Allow app to start, but DB operations will fail with explicit message
    pass
