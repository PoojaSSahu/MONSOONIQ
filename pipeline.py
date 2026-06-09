#!/usr/bin/env python3
# =============================================================================
# MonsoonIQ – Daily Weather Data Pipeline  (main entry point)
#
# Flow:
#   1. Obtain IMD Bearer token
#   2. Fetch all configured API endpoints (with retry + back-off)
#   3. Load successful payloads into Snowflake  →  IMD_API_RAW
#   4. Print row summary
#
# Usage:
#   python pipeline.py
# =============================================================================

import sys
from imd_auth        import get_imd_token
from imd_fetch       import fetch_all_endpoints
from snowflake_loader import load_results


def main():
    print("=" * 60)
    print("  MonsoonIQ – IMD Daily Ingestion Pipeline")
    print("=" * 60)

    # Step 1 – Auth
    print("\n[pipeline] Step 1: Authenticating with IMD API …")
    try:
        token = get_imd_token()
    except RuntimeError as exc:
        print(f"[pipeline] FATAL – cannot obtain token: {exc}")
        sys.exit(1)

    # Step 2 – Fetch
    print("\n[pipeline] Step 2: Fetching IMD endpoints …")
    results = fetch_all_endpoints(token)

    success_count = sum(1 for r in results if r["success"])
    print(f"\n[pipeline] Fetch complete – {success_count}/{len(results)} endpoints succeeded.")

    # Step 3 – Load
    print("\n[pipeline] Step 3: Loading into Snowflake …")
    load_results(results)

    print("\n[pipeline] Pipeline finished successfully.")


if __name__ == "__main__":
    main()
