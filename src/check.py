import glob 
import pandas as pd 

files = sorted(glob.glob("data/raw/hdb_resale/dt=*/page_*.json"))
df = pd.concat(pd.read_json(f, dtype = False) for f in files) 

print(len(df), "rows") 
print(df.head())
print(df.dtypes)