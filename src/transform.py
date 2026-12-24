import glob 
from pathlib import Path
import pandas as pd

def latest_raw_dir():
    dirs = sorted(glob.glob("data/raw/hdb_resale/dt=*"))
    if not dirs: 
        raise SystemExit("No raw data. Run src/extract.py first.") 
    return Path(dirs[-1]) #newest date folder 

def load_raw(raw_dir):
    files = sorted(raw_dir.glob("page_*.json"))
    return pd.concat((pd.read_json(f, dtype=False) for f in files), ignore_index= True)

def clean(df):
    df = df.drop(columns = ["_id"])
    df = df.drop_duplicates()

    # Ensure texts are in a proper format 

    df["month"] = pd.to_datetime(df["month"], format = "%Y-%m")
    df["resale_price"] = df["resale_price"].astype(float)
    df["floor_area_sqm"] = df["floor_area_sqm"].astype(float)
    df["lease_commence_date"] = df["lease_commence_date"].astype(int)

    # "10 TO 12" -> storey_min=10, storey_max=12
    storeys = df["storey_range"].str.extract(r"(\d+) TO (\d+)").astype(int)
    df["storey_min"], df["storey_max"] = storeys[0], storeys[1]

    # "61 years 04 months" -> 736 months
    years = df["remaining_lease"].str.extract(r"(\d+)\s*year")[0].astype(float)
    months = df["remaining_lease"].str.extract(r"(\d+)\s*month")[0].astype(float).fillna(0)
    df["remaining_lease_months"] = (years * 10 + months).astype(int)

    # Tidy text
    df["town"] = df["town"].str.strip().str.upper()
    df["flat_type"] = df["flat_type"].str.strip().str.upper()

    # New column people will actually want
    df["price_per_sqm"] = (df["resale_price"] / df["floor_area_sqm"]).round(2)

    return df

def validate(df): 
    """Data Quality checks to make sure the pipeline runs"""
    assert len(df) > 0, "No rows after cleaning" 
    assert df["resale_price"].notna().all(), "Missing Prices"
    assert df["resale_price"].between(50_000, 3_000_000).all(), "Price out of range"
    assert df["floor_area_sqm"].between(20, 600).all(), "Floor area out of range"
    print("All checks passed") 

def main(): 
    raw_dir = latest_raw_dir()
    print("Reading", raw_dir) 
    df = clean(load_raw(raw_dir))
    validate(df) 

    out = Path("data/clean") 
    out.mkdir(parents = True, exist_ok = True) 
    df.to_parquet(out / "hdb_resale.parquet", index = False)

    print(f"Saved {len(df)} rows")
    print(df.dtypes) 

if __name__ == "__main__":
    main()