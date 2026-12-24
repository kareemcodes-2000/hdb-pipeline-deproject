import os 
from pathlib import Path
import pandas as pd 
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()
engine = create_engine(os.environ["DATABASE_URL"])

def run_sql_file(conn, path): 
    conn.exec_driver_sql(Path(path).read_text())

def main(): 
    df = pd.read_parquet("data/clean/hdb_resale.parquet")
    stations = pd.read_parquet("data/clean/mrt_coords.parquet")
    blocks = pd.read_parquet("data/clean/block_coords.parquet") 
    print(f"Loading {len(df)} rows into staging...") 

    # engine.begin() = one transaction if anything fails, nothing is saved
    with engine.begin() as conn: 
        run_sql_file(conn, "sql/schema.sql") 
        df.to_sql("resale", conn, schema = "staging", if_exists = "replace",
                  index = False, chunksize = 10_000, method = "multi")
        run_sql_file(conn, "sql/load_warehouse.sql") 
        run_sql_file(conn, "sql/mart.sql")
        stations.to_sql("mrt_coords", conn, schema="staging", if_exists="replace", index=False)
        blocks.to_sql("block_coords", conn, schema="staging", if_exists="replace", index=False)
        run_sql_file(conn, "sql/geo.sql")
        count = conn.execute(text("SELECT COUNT(*) FROM warehouse.fact_resale")).scalar()

    print(f"Done. fact_resale has {count} rows")

if __name__ == "__main__":
    main() 