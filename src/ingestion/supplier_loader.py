import pandas as pd
from pathlib import Path
from src.config import SUPPLIER_FILES
from src.normalizer.transformers import normalize_suppliers


def load_all():
    frames = []
    for name, filepath in SUPPLIER_FILES.items():
        if not filepath.exists():
            print(f"  Warning: {filepath} not found, skipping.")
            continue
        df = _read_supplier_csv(name, filepath)
        df["_source"] = name
        df = normalize_suppliers(df)
        frames.append(df)
        print(f"  {name}: {len(df)} rows")
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def _read_supplier_csv(name, filepath):
    sep = _detect_sep(filepath)
    try:
        return pd.read_csv(
            filepath, sep=sep, encoding="utf-8", dtype=str, keep_default_na=False
        )
    except UnicodeDecodeError:
        return pd.read_csv(
            filepath, sep=sep, encoding="latin-1", dtype=str, keep_default_na=False
        )


def _detect_sep(filepath):
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        sample = f.read(2048)
    if sample.count(";") > sample.count(","):
        return ";"
    return ","
