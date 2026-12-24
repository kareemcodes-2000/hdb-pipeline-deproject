import json
import time 
from datetime import date
from pathlib import Path 

import requests 

URL = "https://data.gov.sg/api/action/datastore_search"
RESOURCE_ID = "d_8b84c4ee58e3cfc0ece0d773c8ca6abc"
PAGE_SIZE = 10000

def fetch_page(offset, max_retries = 5): 

    params = {"resource_id": RESOURCE_ID, "limit": PAGE_SIZE, "offset": offset}
    for attempt in range(1, max_retries+1): 
        resp = requests.get(URL, params = params, timeout = 30) 
        if resp.status_code == 200: 
            return resp.json()["result"] 
        if resp.status_code == 429: 
            wait = 10 * attempt
            print(f" rate limited, waiting {wait}s (attempt {attempt})")
            time.sleep(wait) 
            continue
        resp.raise_for_status() 

    raise RuntimeError(f"Gave up on offset {offset} after {max_retries} tries") 

def main(): 
    out_dir = Path("data/raw/hdb_resale") / f"dt ={date.today()}" 
    out_dir.mkdir(parents= True, exist_ok= True) 

    offset = 0 
    page = 0 
    while True: 
        result = fetch_page(offset)
        records = result["records"] 
        if not records: # empty page - everything has been extracted 
            break 

        out_file = out_dir / f"page_{page:03d}.json"
        out_file.write_text(json.dumps(records))

        offset += len(records) 
        page += 1

        print(f"page {page}: {len(records)} rows ({offset}/{result["total"]})")
        time.sleep(1)

    print(f"Done: {offset} rows saved to {out_dir}")


if __name__ == "__main__":
    main()