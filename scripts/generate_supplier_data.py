import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
import numpy as np
import random
import math
from src.config import RAW_DIR, SUPPLIER_DIR, ONLINE_FILE


def load_ml_products():
    if not ONLINE_FILE.exists():
        print("No ML data found. Run fetch_online_data.py first.")
        return pd.DataFrame()
    return pd.read_parquet(ONLINE_FILE)


def pick_products(df, n, exclude_ids=None, rng=None):
    exclude_ids = exclude_ids or set()
    available = df[~df["ml_id"].isin(exclude_ids)]
    if len(available) < n:
        available = df
    return available.sample(n=min(n, len(available)), random_state=rng).reset_index(
        drop=True
    )


def base_name(title):
    return title.split("(")[0].split("-")[0].strip().lower()[:40]


def inject_anomalies(df, anomaly_type, seed):
    np_rng = np.random.default_rng(seed)
    df = df.copy()
    if anomaly_type == "duplicates":
        dup = df.sample(n=min(10, len(df)), random_state=seed).copy()
        dup["sku"] = dup["sku"] + "-DUP"
        dup["list_price"] = dup["list_price"] * np_rng.uniform(1.15, 1.45, len(dup))
        df = pd.concat([df, dup], ignore_index=True)

    elif anomaly_type == "price_spikes":
        spike = df.sample(n=min(8, len(df)), random_state=seed).copy()
        spike["list_price"] = spike["list_price"] * np_rng.uniform(
            1.60, 2.0, len(spike)
        )
        for i in range(len(spike)):
            idx = df[df["sku"] == spike.iloc[i]["sku"]].index
            if len(idx):
                df.loc[idx[0], "list_price"] = spike.iloc[i]["list_price"]

    elif anomaly_type == "bad_skus":
        bad = df.sample(n=min(5, len(df)), random_state=seed).copy()
        bad["sku"] = "INVALID-" + bad["sku"]
        df = pd.concat([df, bad], ignore_index=True)

    elif anomaly_type == "format_issues":
        df["list_price"] = df["list_price"].apply(
            lambda x: f"$ {x:,.2f}".replace(".", ",") if pd.notna(x) else x
        )
        df["stock"] = df["stock"].apply(lambda x: f"{x:.0f} unidades")

    elif anomaly_type == "sku_mismatch":
        mismatches = df.sample(n=min(3, len(df)), random_state=seed).copy()
        for i in range(len(mismatches)):
            t = mismatches.iloc[i]["product_name"]
            mismatches.iloc[i, mismatches.columns.get_loc("product_name")] = (
                t + " (MODELO ANTIGUO)" if "MODELO" not in t.upper() else t
            )
        for i in range(len(mismatches)):
            idx = df[df["sku"] == mismatches.iloc[i]["sku"]].index
            if len(idx):
                df.loc[idx[0], "product_name"] = mismatches.iloc[i]["product_name"]

    return df


SUPPLIER_CONFIGS = [
    {
        "name": "ferremax",
        "filename": "proveedor_a_ferremax.csv",
        "n_products": 300,
        "sep": ";",
        "encoding": "latin-1",
        "columns": {
            "sku": "SKU",
            "product_name": "PRODUCTO",
            "list_price": "PRECIO_LISTA",
            "currency": "MONEDA",
            "category": "CATEGORIA",
            "stock": "STOCK",
        },
        "anomaly": "duplicates",
        "rng_seed": 42,
        "price_factor": 0.95,
    },
    {
        "name": "toolpro",
        "filename": "proveedor_b_toolpro.csv",
        "n_products": 280,
        "sep": ",",
        "encoding": "utf-8",
        "columns": {
            "sku": "sku",
            "product_name": "product_name",
            "list_price": "list_price",
            "currency": "currency",
            "category": "category",
            "stock": "stock",
        },
        "anomaly": "price_spikes",
        "rng_seed": 73,
        "price_factor": 1.05,
    },
    {
        "name": "construcenter",
        "filename": "proveedor_c_construcenter.csv",
        "n_products": 250,
        "sep": ";",
        "encoding": "latin-1",
        "columns": {
            "sku": "SKU",
            "product_name": "DESCRIPCION",
            "list_price": "PRECIO",
            "currency": "MONEDA",
            "category": "RUBRO",
            "stock": "STOCK",
        },
        "anomaly": "bad_skus",
        "rng_seed": 17,
        "price_factor": 0.90,
    },
    {
        "name": "handytools",
        "filename": "proveedor_d_handytools.csv",
        "n_products": 200,
        "sep": ",",
        "encoding": "utf-8",
        "columns": {
            "sku": "SKU",
            "product_name": "producto",
            "list_price": "PRICE",
            "currency": "currency",
            "category": "Category",
            "stock": "stock",
        },
        "anomaly": "format_issues",
        "rng_seed": 31,
        "price_factor": 1.10,
    },
    {
        "name": "megatool",
        "filename": "proveedor_e_megatool.csv",
        "n_products": 220,
        "sep": ";",
        "encoding": "latin-1",
        "columns": {
            "sku": "SKU",
            "product_name": "poducto",
            "list_price": "precio_lista",
            "currency": "moneda",
            "category": "CAT",
            "stock": "stock",
        },
        "anomaly": "sku_mismatch",
        "rng_seed": 55,
        "price_factor": 0.85,
    },
    {
        "name": "distrx",
        "filename": "proveedor_f_distrx.csv",
        "n_products": 240,
        "sep": ",",
        "encoding": "utf-8",
        "columns": {
            "sku": "sku",
            "product_name": "product_name",
            "list_price": "list_price",
            "currency": "currency",
            "category": "category",
            "stock": "stock_quantity",
        },
        "anomaly": None,
        "rng_seed": 88,
        "price_factor": 1.0,
    },
]


def generate():
    SUPPLIER_DIR.mkdir(parents=True, exist_ok=True)
    ml_df = load_ml_products()
    if ml_df.empty:
        raise SystemExit("No ML data available.")

    used_ids = set()

    for cfg in SUPPLIER_CONFIGS:
        rng = np.random.default_rng(cfg["rng_seed"])
        py_rng = random.Random(cfg["rng_seed"])
        n = min(cfg["n_products"], len(ml_df))
        products = ml_df.sample(n=n, random_state=rng).reset_index(drop=True)

        supplier_name = cfg["name"]
        prefix = supplier_name[:2].upper()
        col = cfg["columns"]

        rows = []
        for _, prod in products.iterrows():
            base = base_name(prod["title"])
            sku = f"{prefix}-{py_rng.randint(1000, 9999)}"
            price = round(
                prod["price"] * cfg["price_factor"] * rng.uniform(0.85, 1.15), 2
            )
            rows.append(
                {
                    col["sku"]: sku,
                    col["product_name"]: prod["title"],
                    col["list_price"]: price,
                    col["currency"]: "ARS",
                    col["category"]: prod.get("category_id", "Herramientas"),
                    col["stock"]: int(
                        max(1, prod["available_quantity"] * rng.uniform(0.5, 1.5))
                    ),
                }
            )
            used_ids.add(prod["ml_id"])

        df = pd.DataFrame(rows)

        if cfg["anomaly"]:
            col_map = {v: k for k, v in cfg["columns"].items()}
            df_std = df.rename(columns=col_map)
            df_std = inject_anomalies(df_std, cfg["anomaly"], cfg["rng_seed"])
            df = df_std.rename(columns={v: k for k, v in cfg["columns"].items()})

        filepath = SUPPLIER_DIR / cfg["filename"]
        df.to_csv(filepath, sep=cfg["sep"], index=False, encoding=cfg["encoding"])
        print(f"  {supplier_name}: {len(df)} products -> {filepath.name}")


if __name__ == "__main__":
    generate()
