import os
import time
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv

URL = "https://www.onemap.gov.sg/api/common/elastic/search"
CACHE = Path("data/clean/geocode_cache.parquet")
TEST_TOWN = ["BISHAN", "WOODLANDS", "TAMPINES"]


def get_token():
    load_dotenv()
    resp = requests.post(
        "https://www.onemap.gov.sg/api/auth/post/getToken",
        json = {"email": os.environ["ONEMAP_EMAIL"], "password": os.environ["ONEMAP_PASSWORD"]},
        timeout = 30, 
    )
    resp.raise_for_status()
    return resp.json()["access_token"]


def search(query, token):
    """Look up one address. Returns (lat, lon), or (None, None) if not found."""
    params = {"searchVal": query, "returnGeom": "Y", "getAddrDetails": "Y", "pageNum": 1}
    headers = {"Authorization": token}
    for attempt in range(1, 6):
        resp = requests.get(URL, params=params, headers=headers, timeout=30)
        if resp.status_code == 429:
            time.sleep(10 * attempt)
            continue
        resp.raise_for_status()
        results = resp.json().get("results", [])
        if not results:
            return None, None
        return float(results[0]["LATITUDE"]), float(results[0]["LONGITUDE"])
    raise RuntimeError(f"Gave up on {query}")


def geocode_all(queries):
    """Only look up addresses we haven't looked up before (incremental)."""
    token = get_token()
    if CACHE.exists():
        cache = pd.read_parquet(CACHE)
    else:
        cache = pd.DataFrame(columns=["query", "lat", "lon"])
    done = set(cache["query"])
    todo = [q for q in queries if q not in done]
    print(f"{len(queries)} addresses, {len(todo)} not looked up yet")

    new_rows = []
    for i, q in enumerate(todo, 1):
        lat, lon = search(q, token)
        new_rows.append({"query": q, "lat": lat, "lon": lon})
        time.sleep(0.25)  # stay under OneMap's rate limit
        if i % 200 == 0 or i == len(todo):  # save progress regularly
            cache = pd.concat([cache, pd.DataFrame(new_rows)], ignore_index=True)
            cache.to_parquet(CACHE, index=False)
            new_rows = []
            print(f"  {i}/{len(todo)} done")
    return cache


def main():
    stations = pd.read_parquet("data/clean/mrt_stations.parquet")
    stations["query"] = stations["station_name"].str.upper() + " MRT STATION"

    resale = pd.read_parquet("data/clean/hdb_resale.parquet")
    blocks = resale[["town", "block", "street_name"]].drop_duplicates(["block", "street_name"])
    if TEST_TOWN:
        blocks = blocks[blocks["town"].isin(TEST_TOWN)]
    blocks["query"] = blocks["block"] + " " + blocks["street_name"]

    cache = geocode_all(list(stations["query"]) + list(blocks["query"]))

    stations = stations.merge(cache, on="query", how="left")
    blocks = blocks.merge(cache, on="query", how="left")

    for name, df in [("stations", stations), ("blocks", blocks)]:
        found = df.dropna(subset=["lat"])
        outside = found[~found["lat"].between(1.15, 1.48) | ~found["lon"].between(103.6, 104.1)]
        print(f"{name}: {len(found)}/{len(df)} found, {len(outside)} outside Singapore")

    stations.to_parquet("data/clean/mrt_coords.parquet", index=False)
    blocks.to_parquet("data/clean/block_coords.parquet", index=False)


if __name__ == "__main__":
    main()