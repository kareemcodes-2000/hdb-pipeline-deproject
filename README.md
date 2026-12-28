# HDB Resale Data Pipeline

![tests]([PASTE-YOUR-BADGE-URL-HERE](https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSAbOCVT5vvGP3J-VtjNDqJRiLIFs67fwtBf-UjRo1JIPD4WWT4FebM3JE&s=10))

End-to-end data pipeline for ~245k Singapore HDB resale transactions:
ingestion, cleaning, a PostgreSQL star schema, analytics marts,
geospatial enrichment (distance to nearest MRT) and a REST API.
Orchestrated with Airflow, containerised with Docker, tested in CI.

## Architecture

```mermaid
flowchart LR
    API[data.gov.sg API] -->|extract| RAW[(Raw JSON<br/>dt= partitions)]
    WIKI[Wikipedia MRT list] -->|scrape| RAW
    RAW -->|transform + validate| CLEAN[(Clean Parquet)]
    CLEAN -->|geocode| ONEMAP[OneMap API]
    CLEAN -->|load| WH[(Postgres + PostGIS<br/>star schema)]
    WH --> MART[(Marts: monthly prices,<br/>nearest MRT)]
    MART --> FAST[FastAPI]
    AF[Airflow] -.orchestrates.-> RAW
```

## Tech stack
Python (pandas, requests, BeautifulSoup), PostgreSQL + PostGIS, SQLAlchemy,
FastAPI, Airflow, Docker Compose, pytest, GitHub Actions

## Data model
- `warehouse.fact_resale`: one row per transaction
- `warehouse.dim_town`, `warehouse.dim_flat_type`: dimensions
- `mart.monthly_town_prices`: median price, MoM change, rolling 3-month average
- `mart.block_nearest_mrt`: each block's nearest MRT station and distance

## Run it
1. Create `.env` with `ONEMAP_EMAIL` and `ONEMAP_PASSWORD`
2. `docker compose up -d --build`
3. `docker compose run --rm pipeline`
4. API docs: http://localhost:8000/docs · Airflow: http://localhost:8080

## Design decisions
- **Raw → clean → warehouse → mart layers** so any step can be re-run without re-fetching
- **Idempotent steps**: same-day extracts overwrite, the load is a transactional full refresh
- **Incremental geocoding** with a cache, so only new addresses hit the API
- **Data quality checks** stop bad data before it reaches the warehouse

## Limitations and next steps
- Distance is straight-line, not walking distance (next: route to station exits)
- MoM change is NULL where a month has no sales
- Full refresh suits this data size; at scale, switch to incremental loads
