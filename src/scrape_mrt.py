from datetime import date
from io import StringIO
from pathlib import Path

import pandas as pd
import requests
from bs4 import BeautifulSoup

URL = "https://en.wikipedia.org/wiki/List_of_Singapore_MRT_stations" 
HEADERS = {"User-Agent": "hdb-pipeline-learning/0.1 (personal project)"}

def download_page():
    out_dir = Path("data/raw/mrt_stations") / f"dt ={date.today()}" 
    out_dir.mkdir(parents= True, exist_ok= True)
    out_file = out_dir / "page.html"
    if not out_file.exists(): 
        resp = requests.get(URL, headers = HEADERS, timeout = 30) 
        resp.raise_for_status()
        out_file.write_text(resp.text, encoding= "utf-8") 
    return out_file

def find_col(df, word): 
    for c in df.columns: 
        if word.lower() in c.lower(): 
            return c
    raise KeyError(f"No column matching '{word}'. Columns: {list(df.columns)}")

def parse(html): 
    soup = BeautifulSoup(html, "lxml") 
    tables = soup.find_all("table", class_="wikitable") 
    print(f"Found {len(tables)} wikitables")

    operational = next(t for t in tables if "Opened" in t.get_text())

    df = pd.read_html(StringIO(str(operational)))[0]

    df.columns = [
        " ".join(dict.fromkeys(map(str,c))) if isinstance(c, tuple) else str(c) for c in df.columns
    ]

    print("Columns:", df.columns.tolist())

    out = pd.DataFrame({
        "station_name": df.iloc[:, 0].astype(str),
        "station_code": df[find_col(df, "code")].astype(str), 
        "line": df[find_col(df, "line")].astype(str)
    })

    # clean the output dataframe 
    out["station_name"] = (
        out["station_name"]
        .str.replace(r"\[.*?\]", "", regex=True)
        .str.replace(r"[^A-Za-z0-9 '\-]", "", regex=True)
        .str.strip()
    )

    # Keep only real station rows (ns10, te29 etc) 
    out = out[out["station_code"].str.contains(r"[A-Z]{2}\d", na=False)]
    return out.drop_duplicates().reset_index(drop=True)

def main():
    raw_file = download_page()
    stations = parse(raw_file.read_text(encoding="utf-8"))

    Path("data/clean").mkdir(parents=True, exist_ok=True)
    stations.to_parquet("data/clean/mrt_stations.parquet", index=False)

    # One row per station code (Bishan -> NS17, CC15)
    codes = stations[["station_name", "station_code"]].copy()
    codes["station_code"] = codes["station_code"].str.split()
    codes = codes.explode("station_code")
    codes.to_parquet("data/clean/mrt_station_codes.parquet", index=False)

    print(f"Saved {len(stations)} stations and {len(codes)} station codes")
    print(stations.head(20))
    print(codes.head(20))


if __name__ == "__main__": 
    main() 
    