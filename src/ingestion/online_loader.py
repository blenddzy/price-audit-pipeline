import pandas as pd
from src.config import ONLINE_FILE


def load_online():
    if not ONLINE_FILE.exists():
        print(f"  Warning: {ONLINE_FILE} not found.")
        return pd.DataFrame()
    df = pd.read_parquet(ONLINE_FILE)
    print(f"  online: {len(df)} rows")
    return df
