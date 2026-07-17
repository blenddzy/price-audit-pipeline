import pandas as pd
from src.config import CATALOG_FILE


def load_catalog():
    if not CATALOG_FILE.exists():
        print(f"  Warning: {CATALOG_FILE} not found.")
        return pd.DataFrame()
    df = pd.read_csv(CATALOG_FILE, dtype=str, keep_default_na=False)
    print(f"  catalog: {len(df)} rows")
    num_cols = ["cost_price", "selling_price"]
    for col in num_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df
