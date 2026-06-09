# =============================================================================
# MonsoonIQ – Central Configuration
# Reads ALL credentials from environment variables (loaded from .env locally)
# Never hard-code secrets here – this file is tracked by Git
# =============================================================================

import os
from dotenv import load_dotenv

# Load .env file when running locally (ignored in CI/CD if env vars are already set)
load_dotenv()

# ── Snowflake ──────────────────────────────────────────────────────────────
SF_USER      = os.environ["SF_USER"]
SF_PASSWORD  = os.environ["SF_PASSWORD"]
SF_ACCOUNT   = os.environ["SF_ACCOUNT"]
SF_WAREHOUSE = os.environ["SF_WAREHOUSE"]
SF_DATABASE  = os.environ["SF_DATABASE"]
SF_SCHEMA    = os.environ["SF_SCHEMA"]
SF_TABLE     = "IMD_API_RAW"

# ── IMD API ────────────────────────────────────────────────────────────────
IMD_API_KEY   = os.environ["IMD_API_KEY"]
IMD_EMAIL     = os.environ["IMD_EMAIL"]
IMD_PASSWORD  = os.environ["IMD_PASSWORD"]

IMD_TOKEN_URL = "https://api.imd.gov.in/api/oauth/token.php"
IMD_BASE_URL  = "https://api.imd.gov.in/api/v1"

# Endpoints to ingest (name → path)
IMD_ENDPOINTS = {
    "district_rainfall" : "/district_rainfall",
    "state_rainfall"    : "/state_rainfall",
    "district_warning"  : "/district_warning",
    "district_nowcast"  : "/district_nowcast",
    "forecast"          : "/forecast",
}

# ── Retry settings ─────────────────────────────────────────────────────────
RETRY_MAX      = 3          # maximum attempts per endpoint
RETRY_BACKOFF  = [2, 4, 8]  # wait seconds between retries
