import sys
import pandas as pd

pd.set_option("display.max_columns", None)  # show every column
pd.set_option("display.width", 200)

df = pd.read_parquet(sys.argv[1])
print(df.shape)
print(df.dtypes)
print(df.head(20))