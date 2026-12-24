# HDB Resale Data Pipeline

An end-to-end data pipeline for Singapore HDB resale prices.

## What it does
- **Extract:** pulls ~245k resale transactions from the data.gov.sg API
- **Transform:** cleans and validates the data with pandas, saves Parquet
- **Load:** loads a star schema into PostgreSQL, plus a monthly price mart
- **Geo:** scrapes MRT stations, geocodes with OneMap, calculates distance to the nearest MRT with PostGIS
- **Serve:** FastAPI endpoints for town prices and trends

## How to run
1. `pip install -r requirements.txt`
2. Create a `.env` with `DATABASE_URL` and `ONEMAP_TOKEN`
3. `python run_pipeline.py`
4. `fastapi dev src/api.py` → open http://127.0.0.1:8000/docs