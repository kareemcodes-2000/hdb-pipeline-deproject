import pandas as pd 

df = pd.read_parquet("data/clean/hdb_resale.parquet") 

print(df.groupby("town")["price_per_sqm"].median().sort_values(ascending = False).head(10))