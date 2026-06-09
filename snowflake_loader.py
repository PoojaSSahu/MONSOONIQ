# =============================================================================
# MonsoonIQ – Snowflake Loader
# Creates the target table (if needed) and inserts raw API payloads
# =============================================================================

import json
import datetime
import snowflake.connector
from config import (
    SF_USER, SF_PASSWORD, SF_ACCOUNT,
    SF_WAREHOUSE, SF_DATABASE, SF_SCHEMA, SF_TABLE,
)

# DDL – exactly 4 columns as per spec
CREATE_TABLE_SQL = f"""
CREATE TABLE IF NOT EXISTS {SF_TABLE} (
    LOAD_DATE   DATE,
    API_NAME    VARCHAR,
    SOURCE_URL  VARCHAR,
    RAW_PAYLOAD VARIANT
);
"""

INSERT_SQL = f"""
INSERT INTO {SF_TABLE} (LOAD_DATE, API_NAME, SOURCE_URL, RAW_PAYLOAD)
SELECT %s, %s, %s, PARSE_JSON(%s)
"""

SUMMARY_SQL = f"""
SELECT API_NAME,
       COUNT(*)        AS ROW_COUNT,
       MAX(LOAD_DATE)  AS LAST_LOAD
FROM   {SF_TABLE}
GROUP  BY API_NAME
ORDER  BY API_NAME;
"""


def get_connection():
    """Open and return a Snowflake connection."""
    conn = snowflake.connector.connect(
        user      = SF_USER,
        password  = SF_PASSWORD,
        account   = SF_ACCOUNT,
        warehouse = SF_WAREHOUSE,
        database  = SF_DATABASE,
        schema    = SF_SCHEMA,
    )
    print("[snowflake_loader] Connection established.")
    return conn


def ensure_table(cursor):
    """Create IMD_API_RAW if it does not already exist."""
    cursor.execute(CREATE_TABLE_SQL)
    print(f"[snowflake_loader] Table {SF_TABLE} ready.")


def load_results(results: list):
    """
    Insert each successful fetch result into Snowflake.

    Parameters
    ----------
    results : list of dicts produced by imd_fetch.fetch_all_endpoints()
    """
    load_date = datetime.date.today().isoformat()
    conn = get_connection()

    try:
        cur = conn.cursor()
        ensure_table(cur)

        inserted = 0
        skipped  = 0

        for r in results:
            if not r["success"]:
                print(f"[snowflake_loader] SKIPPING {r['api_name']} (fetch failed: {r['error']})")
                skipped += 1
                continue

            payload_json = json.dumps(r["payload"])
            cur.execute(INSERT_SQL, (load_date, r["api_name"], r["source_url"], payload_json))
            print(f"[snowflake_loader] Inserted → {r['api_name']}")
            inserted += 1

        conn.commit()
        print(f"\n[snowflake_loader] Done – {inserted} rows inserted, {skipped} skipped.")

        # ── Row summary ──────────────────────────────────────────────────────
        cur.execute(SUMMARY_SQL)
        rows = cur.fetchall()
        print("\n── IMD_API_RAW row summary ──────────────────────────────")
        print(f"{'API_NAME':<25} {'ROW_COUNT':>10} {'LAST_LOAD':>12}")
        print("-" * 50)
        for row in rows:
            print(f"{row[0]:<25} {row[1]:>10} {str(row[2]):>12}")
        print("─" * 50)

    finally:
        cur.close()
        conn.close()
        print("[snowflake_loader] Connection closed.")
