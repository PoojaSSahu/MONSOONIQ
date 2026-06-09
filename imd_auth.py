# =============================================================================
# MonsoonIQ – IMD OAuth Token Manager
# =============================================================================

import time
import requests
from config import IMD_TOKEN_URL, IMD_EMAIL, IMD_PASSWORD, IMD_API_KEY, RETRY_MAX, RETRY_BACKOFF


def get_imd_token() -> str:
    """
    Fetch a Bearer JWT token from the IMD OAuth endpoint.
    Retries up to RETRY_MAX times with exponential back-off.
    Raises RuntimeError if all attempts fail.
    """
    payload = {"email": IMD_EMAIL, "password": IMD_PASSWORD}
    headers = {"Content-Type": "application/json", "X-API-KEY": IMD_API_KEY}

    for attempt in range(1, RETRY_MAX + 1):
        try:
            resp = requests.post(IMD_TOKEN_URL, json=payload, headers=headers, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            token = data.get("token") or data.get("access_token") or data.get("jwt")
            if not token:
                raise ValueError(f"Token key not found in response: {list(data.keys())}")
            print(f"[imd_auth] Token obtained successfully (attempt {attempt})")
            return token
        except Exception as exc:
            print(f"[imd_auth] Attempt {attempt}/{RETRY_MAX} failed: {exc}")
            if attempt < RETRY_MAX:
                wait = RETRY_BACKOFF[attempt - 1]
                print(f"[imd_auth] Retrying in {wait}s …")
                time.sleep(wait)

    raise RuntimeError("[imd_auth] All token-fetch attempts exhausted.")
