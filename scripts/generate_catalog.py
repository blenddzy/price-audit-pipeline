import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
import numpy as np
from src.config import RAW_DIR, ONLINE_FILE, CATALOG_FILE


INTERNAL_CATEGORIES = {
    "Herramientas Electricas": "ELE",
    "Herramientas Manuales": "MAN",
    "Medicion": "MED",
    "Accesorios": "ACC",
    "Seguridad": "SEG",
}


def assign_category(title, cat_id):
    title_lower = title.lower()
    if any(
        w in title_lower
        for w in [
            "taladro",
            "amoladora",
            "sierra",
            "lijadora",
            "caladora",
            "esmeril",
            "soldador",
            "atornillador",
        ]
    ):
        return "Herramientas Electricas"
    if any(
        w in title_lower
        for w in [
            "martillo",
            "llave",
            "pinza",
            "alicate",
            "destornillador",
            "tenaza",
            "formon",
            "lima",
            "cuchillo",
            "cutter",
            "segueta",
            "remachadora",
            "sargento",
        ]
    ):
        return "Herramientas Manuales"
    if any(
        w in title_lower
        for w in [
            "cinta metrica",
            "flexometro",
            "nivel",
            "escuadra",
            "multimetro",
            "calibre",
            "medidor",
        ]
    ):
        return "Medicion"
    if any(
        w in title_lower
        for w in [
            "broca",
            "disco",
            "grampa",
            "lija",
            "accesorio",
            "punta",
            "adaptador",
            "cargador",
            "bateria",
        ]
    ):
        return "Accesorios"
    if any(
        w in title_lower
        for w in [
            "casco",
            "guante",
            "arnes",
            "proteccion",
            "seguridad",
            "antiparra",
            "tapon",
        ]
    ):
        return "Seguridad"
    return "Herramientas Manuales"


def generate():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    ml_df = pd.read_parquet(ONLINE_FILE)
    rng = np.random.default_rng(42)

    n_catalog = min(1000, len(ml_df))
    catalog_items = ml_df.sample(n=n_catalog, random_state=rng).reset_index(drop=True)

    sku_counters = {cat: 0 for cat in INTERNAL_CATEGORIES.values()}

    rows = []
    for _, prod in catalog_items.iterrows():
        cat_name = assign_category(prod["title"], prod.get("category_id", ""))
        cat_prefix = INTERNAL_CATEGORIES.get(cat_name, "GEN")
        sku_counters[cat_prefix] += 1
        internal_sku = f"{cat_prefix}-{sku_counters[cat_prefix]:04d}"

        cost_factor = rng.uniform(0.50, 0.80)
        cost_price = round(prod["price"] * cost_factor, 2)

        margin = rng.uniform(0.15, 0.55)
        if rng.random() < 0.03:
            margin = rng.choice([rng.uniform(0.02, 0.08), rng.uniform(0.85, 1.50)])
        selling_price = round(cost_price * (1 + margin), 2)

        rows.append(
            {
                "internal_sku": internal_sku,
                "product_name": prod["title"],
                "category": cat_name,
                "ml_id": prod["ml_id"],
                "cost_price": cost_price,
                "selling_price": selling_price,
            }
        )

    df = pd.DataFrame(rows)
    df.to_csv(CATALOG_FILE, index=False, encoding="utf-8")
    print(f"Catalog: {len(df)} products -> {CATALOG_FILE}")


if __name__ == "__main__":
    generate()
