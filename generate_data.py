import pandas as pd
import numpy as np
from datetime import datetime, timedelta

np.random.seed(42)
n = 1000
dates = [datetime(2026, 1, 1) + timedelta(minutes=i) for i in range(n)]

ITEMS = [
    "PROD_001_SMARTPHONE", "PROD_002_LAPTOP", "PROD_003_HEADPHONES",
    "PROD_004_CASE", "PROD_005_CHARGER", "PROD_006_MOUSE",
    "PROD_007_KEYBOARD", "PROD_008_CONSOLE", "PROD_009_SPEAKER",
    "PROD_010_POWERBANK"
]
CATEGORIES = ["electronics", "accessory", "gaming", "audio"]

df = pd.DataFrame({
    "user_id": [f"USR_{i%50+1:04d}" for i in range(n)],
    "item_id": np.random.choice(ITEMS, n),
    "timestamp": dates,
    "price": np.random.uniform(100, 50000, n),
    "user_age": np.random.randint(16, 70, n),
    "category": np.random.choice(CATEGORIES, n),
    "is_purchased": np.random.choice([0, 1], n, p=[0.8, 0.2])
})

df.loc[10:15, "user_age"] = np.nan
df = pd.concat([df, df.iloc[20:25]], ignore_index=True)

df.to_csv("data/raw/ecommerce_events.csv", index=False)
print("Dataset created: data/raw/ecommerce_events.csv")