"""
Run this script to generate a sample stock-like dataset for testing.
Usage: python generate_sample_data.py
"""
import csv
import math
import random
from datetime import date, timedelta

random.seed(42)

start = date(2018, 1, 1)
end   = date(2024, 12, 31)

price = 150.0
rows = []
d = start
while d <= end:
    if d.weekday() < 5:          # weekdays only
        drift  =  0.0003
        vol    =  0.015
        change = drift + vol * random.gauss(0, 1)
        price  = max(10, price * (1 + change))

        open_  = round(price * random.uniform(0.995, 1.005), 2)
        high   = round(price * random.uniform(1.000, 1.020), 2)
        low    = round(price * random.uniform(0.980, 1.000), 2)
        close  = round(price, 2)
        volume = random.randint(5_000_000, 50_000_000)
        adj    = round(close * 0.98, 2)      # simplified adj. close

        rows.append([d.strftime("%Y-%m-%d"), open_, high, low, close, adj, volume])
    d += timedelta(days=1)

filename = "sample_stock_data.csv"
with open(filename, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["date", "open", "high", "low", "close", "adj_close", "volume"])
    writer.writerows(rows)

print(f"✓ Generated {len(rows)} rows → {filename}")
print("  Upload this file in the app to test the full pipeline.")
