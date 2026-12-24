import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from sqlalchemy import create_engine, text

load_dotenv()
engine = create_engine(os.environ["DATABASE_URL"]) 

app = FastAPI(title = "HDB Resale API") 

@app.get("/") 
def health(): 
    """Simple check that API is running"""
    return {"status": "OK"} 

@app.get("/towns")
def list_towns(): 
    with engine.connect() as conn: 
        rows = conn.execute(text("SELECT town_name FROM warehouse.dim_town ORDER BY town_name"))
        return [r.town_name for r in rows]

@app.get("/towns/{town}/prices") 
def town_prices(town: str, year: int = 2025):
    sql = text("""
        SELECT ft.flat_type,
               COUNT(*) AS sales,
               ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY f.resale_price)::numeric) AS median_price
        FROM warehouse.fact_resale f
        JOIN warehouse.dim_town t       USING (town_id)
        JOIN warehouse.dim_flat_type ft USING (flat_type_id)
        WHERE t.town_name = :town
          AND EXTRACT(YEAR FROM f.month) = :year
        GROUP BY ft.flat_type
        ORDER BY ft.flat_type
    """)
    with engine.connect() as conn: 
        rows = conn.execute(sql, {"town": town.upper(), "year": year}).mappings().all()

        if not rows: 
            raise HTTPException(status_code = 404, detail = f"No sales found for {town} in {year}")

        return [dict(r) for r in rows]

@app.get("/towns/{town}/trend")
def town_trend(town: str, year: int = 2025, flat_type:str | None = None): 
    sql = text("""
    SELECT m.flat_type, m.month, m.sales, m.median_price, m.mom_change_pct, m.rolling_3m_price 
    FROM mart.monthly_town_prices m
    WHERE m.town = :town AND EXTRACT(year FROM m.month) = :year AND (m.flat_type = :flat_type OR :flat_type IS NULL)
    ORDER BY m.flat_type, m.month
    """)

    with engine.connect() as conn: 
        rows = conn.execute(sql, {"town": town.upper(), "year": year, "flat_type": flat_type.upper() if flat_type else None}).mappings().all()

        if not rows: 
            raise HTTPException(status_code = 404, detail = f"No sales found for {town} in {year}")

        return [dict(r) for r in rows]