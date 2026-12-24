import requests 
import json 

URL = "https://data.gov.sg/api/action/datastore_search"
params = {
    "resource_id": "d_8b84c4ee58e3cfc0ece0d773c8ca6abc",
    "limit": 5, 
    #"offset": 10, #this offsets it by from the first row 
    #"filters": json.dumps({"town": "BISHAN"})
}

# Check whether i get a response of 200
resp = requests.get(URL, params = params) 
print("Status", resp.status_code) 

# To get it into a readable format - i change the json output to a python list
data = resp.json()
print("Total Rows:", data["result"]["total"]) 

for row in data["result"]["records"]:
    print(row["month"], row["town"], row["flat_type"], row["resale_price"])