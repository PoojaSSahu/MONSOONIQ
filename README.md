# MonsoonIQ – Daily IMD Weather Data Pipeline

Automated pipeline that fetches weather data from the **India Meteorological Department (IMD) API** and loads it into **Snowflake** every day.

---

## Project Structure

```
monsooniq/
├── config.py             # Reads all settings from environment variables
├── imd_auth.py           # IMD OAuth token fetch (with retry)
├── imd_fetch.py          # IMD endpoint fetcher (with retry + back-off)
├── snowflake_loader.py   # Snowflake DDL + INSERT + row summary
├── pipeline.py           # Main entry point – orchestrates all steps
├── requirements.txt      # Python dependencies
├── .env.example          # Template – copy to .env and fill in your values
├── .gitignore            # Ensures .env (secrets) is never committed
└── README.md
```

---

## Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure credentials
```bash
cp .env.example .env
```
Open `.env` and fill in your real Snowflake and IMD credentials.  
**Never commit `.env` to Git — it is git-ignored by default.**

### 3. Run the pipeline
```bash
python pipeline.py
```

---

## Snowflake Target Table

```sql
CREATE TABLE IF NOT EXISTS IMD_API_RAW (
    LOAD_DATE   DATE,
    API_NAME    VARCHAR,
    SOURCE_URL  VARCHAR,
    RAW_PAYLOAD VARIANT
);
```
The table is created automatically on first run if it does not exist.

---

## IMD Endpoints Ingested

| API Name           | Path                          |
|--------------------|-------------------------------|
| district_rainfall  | /api/v1/district_rainfall     |
| state_rainfall     | /api/v1/state_rainfall        |
| district_warning   | /api/v1/district_warning      |
| district_nowcast   | /api/v1/district_nowcast      |
| forecast           | /api/v1/forecast              |

---

## Retry Logic

Each endpoint is attempted up to **3 times** with exponential back-off:

| Attempt | Wait before retry |
|---------|-------------------|
| 1 → 2   | 2 seconds         |
| 2 → 3   | 4 seconds         |
| 3 → fail| 8 seconds         |

Failed endpoints are skipped at load time; successful ones are inserted into Snowflake.

---

## Security

| What | How |
|---|---|
| Credentials | Stored in `.env` (git-ignored, never pushed) |
| Template | `.env.example` committed with placeholder values only |
| Code | `config.py` reads from `os.environ` — zero hard-coded secrets |
