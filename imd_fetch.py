# =============================================================================
# MonsoonIQ – IMD API Data Fetcher
# Fetches all configured endpoints with retry + exponential back-off
# =============================================================================

import time
import requests
from config import IMD_BASE_URL, IMD_API_KEY, IMD_ENDPOINTS, RETRY_MAX, RETRY_BACKOFF


def fetch_endpoint(endpoint_name: str, endpoint_path: str, token: str) -> dict:
    """
    Fetch a single IMD endpoint.

    Returns a dict:
      {
        "api_name"   : str,
        "source_url" : str,
        "payload"    : dict | list | None,
        "success"    : bool,
        "error"      : str | None
      }
    """
    url = f"{IMD_BASE_URL}{endpoint_path}"
    headers = {
        "Authorization": f"Bearer {token}",
        "X-API-KEY": IMD_API_KEY,
        "Accept": "application/json",
    }

    result = {
        "api_name"  : endpoint_name,
        "source_url": url,
        "payload"   : None,
        "success"   : False,
        "error"     : None,
    }

    for attempt in range(1, RETRY_MAX + 1):
        try:
            print(f"[imd_fetch] {endpoint_name} – attempt {attempt}/{RETRY_MAX}  →  {url}")
            resp = requests.get(url, headers=headers, timeout=60)
            resp.raise_for_status()
            result["payload"] = resp.json()
            result["success"] = True
            print(f"[imd_fetch] {endpoint_name} – SUCCESS (HTTP {resp.status_code})")
            return result
        except Exception as exc:
            result["error"] = str(exc)
            print(f"[imd_fetch] {endpoint_name} – attempt {attempt} FAILED: {exc}")
            if attempt < RETRY_MAX:
                wait = RETRY_BACKOFF[attempt - 1]
                print(f"[imd_fetch] Retrying in {wait}s …")
                time.sleep(wait)

    print(f"[imd_fetch] {endpoint_name} – ALL RETRIES EXHAUSTED, marking as failed.")
    return result


def fetch_all_endpoints(token: str) -> list:
    """
    Fetch every endpoint defined in IMD_ENDPOINTS.
    Returns a list of result dicts (one per endpoint).
    """
    results = []
    for name, path in IMD_ENDPOINTS.items():
        results.append(fetch_endpoint(name, path, token))
    return results
