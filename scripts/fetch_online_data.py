import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import httpx
import pandas as pd
import time
import random
import numpy as np
from src.config import (
    RAW_DIR,
    ML_API_BASE,
    ML_SITE,
    ML_CATEGORY,
    ML_SEARCH_LIMIT,
    ML_TARGET_PRODUCTS,
    ONLINE_FILE,
)

SEARCH_TERMS = [
    "taladro",
    "martillo",
    "llave",
    "destornillador",
    "sierra",
    "amoladora",
    "cinta metrica",
    "pinza",
    "nivel",
    "alicate",
    "llave inglesa",
    "broca",
    "disco de corte",
    "lijadora",
    "cepillo",
    "tenaza",
    "remachadora",
    "atornillador",
    "caladora",
    "esmeril",
    "grampa",
    "sargento",
    "formon",
    "lima",
    "escuadra",
    "flexometro",
    "multimetro",
    "pinza amperometrica",
    "llave allen",
    "segueta",
    "cuchillo",
    "cutter",
    "pistola silicona",
    "soldador",
]

SYNTHETIC_BRANDS = [
    "Stanley",
    "Bosch",
    "Black+Decker",
    "Makita",
    "Dewalt",
    "Skil",
    "Einhell",
    "Lusqtoff",
    "Tramontina",
    "Bahco",
    "Milwaukee",
    "Philips",
    "Knipex",
    "Wera",
    "Stihl",
    "Husqvarna",
    "Total Tools",
    "Genwerk",
    "Pretul",
    "Belzer",
    "Irwin",
    "Fischer",
]

SYNTHETIC_TEMPLATES = [
    ("taladro", "Taladro {brand} {model} {power} {extra}", 5000, 35000),
    ("martillo", "Martillo {brand} {model} {weight}g {extra}", 1500, 8000),
    ("llave", "Juego de Llaves {brand} {model} {size}pzas {extra}", 2000, 15000),
    ("destornillador", "Destornillador {brand} {model} {size}mm {extra}", 500, 5000),
    ("sierra", "Sierra {brand} {model} {power} {extra}", 5000, 45000),
    ("amoladora", "Amoladora {brand} {model} {power}W {extra}", 8000, 35000),
    ("cinta metrica", "Cinta Metrica {brand} {model} {size}m {extra}", 300, 3000),
    ("pinza", 'Pinza {brand} {model} {size}" {extra}', 800, 6000),
    ("nivel", 'Nivel {brand} {model} {size}" {extra}', 500, 5000),
    ("alicate", 'Alicate {brand} {model} {size}" {extra}', 600, 5000),
    ("broca", "Juego de Brocas {brand} {model} {size}pzas {extra}", 1000, 8000),
    ("disco de corte", 'Disco de Corte {brand} {model} {size}" {extra}', 200, 2500),
    ("lijadora", "Lijadora {brand} {model} {power}W {extra}", 8000, 30000),
    ("multimetro", "Multimetro {brand} {model} {extra}", 2000, 15000),
    ("llave allen", "Juego Llaves Allen {brand} {model} {size}pzas {extra}", 500, 5000),
    ("soldador", "Soldador {brand} {model} {power}W {extra}", 3000, 25000),
    ("cutter", "Cutter {brand} {model} {extra}", 200, 2000),
    (
        "pistola silicona",
        "Pistola Silicona {brand} {model} {power}W {extra}",
        500,
        5000,
    ),
    ("caladora", "Caladora {brand} {model} {power}W {extra}", 7000, 30000),
    ("cepillo", "Cepillo {brand} {model} {power}W {extra}", 6000, 25000),
]

MODELS = {
    "Stanley": ["FatMax", "Pro", "Expert", "Classic"],
    "Bosch": ["Professional", "Universal", "Advanced", "Easy"],
    "Black+Decker": ["Pro", "Home", "Expert", "Max"],
    "Makita": ["XGT", "LXT", "MT", "D"],
    "Dewalt": ["Atomic", "XRP", "Max", "Premium"],
    "Skil": ["Matic", "Pro", "Craft", "Master"],
    "Einhell": ["Classic", "Expert", "Power X"],
    "Lusqtoff": ["Pro", "Master", "Industrial"],
    "Tramontina": ["Pro", "Master", "Professional"],
    "Bahco": ["Ergo", "Pro", "Allround"],
    "Milwaukee": ["M18", "M12", "MX FUEL"],
    "Knipex": ["Comfort", "Professional", "Industrial"],
    "Wera": ["Kraftform", "Tool-Check", "Zyklop"],
    "Total Tools": ["Pro", "Master", "Industrial"],
    "Genwerk": ["Pro", "Master", "Heavy Duty"],
    "Pretul": ["Basico", "Pro", "Premium"],
    "Irwin": ["Vise-Grip", "Marathon", "Unibit"],
    "Fischer": ["Pro", "DuoPower", "Thermax"],
}


def generate_synthetic_products(n=5000):
    rng = np.random.default_rng(42)
    py_rng = random.Random(42)
    products = []

    for i in range(n):
        cat, template, price_min, price_max = py_rng.choice(SYNTHETIC_TEMPLATES)
        brand = py_rng.choice(SYNTHETIC_BRANDS)
        model_list = MODELS.get(brand, ["Pro", "Classic", "Professional"])
        model = py_rng.choice(model_list)
        power = py_rng.choice(
            [300, 500, 600, 750, 800, 1000, 1100, 1200, 1500, 1800, 2000]
        )
        size = py_rng.choice([3, 4, 5, 6, 7, 8, 10, 12, 15, 20, 25, 30])
        weight = py_rng.choice(
            [100, 200, 300, 400, 500, 600, 800, 1000, 1200, 1500, 2000]
        )
        extras = [
            "",
            " + Accesorios",
            " Color",
            " Profesional",
            " Industrial",
            " + Estuche",
        ]
        extra = py_rng.choice(extras)

        title = template.format(
            brand=brand,
            model=model,
            model2=model,
            power=power,
            size=size,
            weight=weight,
            extra=extra,
        )
        title = title.replace("  ", " ").strip()
        if title.endswith(","):
            title = title[:-1]

        price = round(py_rng.uniform(price_min, price_max) * rng.uniform(0.8, 1.2), 2)

        products.append(
            {
                "ml_id": f"MLA{synthetic_id(i)}",
                "title": title,
                "price": max(price, 100),
                "currency": "ARS",
                "condition": "new" if py_rng.random() < 0.95 else "used",
                "category_id": ML_CATEGORY,
                "seller_id": py_rng.randint(100000, 999999),
                "available_quantity": py_rng.randint(1, 500),
                "permalink": f"https://www.mercadolibre.com.ar/p/{synthetic_id(i)}",
                "thumbnail": f"https://http2.mlstatic.com/D_{synthetic_id(i)}-O.jpg",
            }
        )
    return products


def synthetic_id(i):
    return str(100000000 + i)


def fetch_products(client, term, max_pages=5):
    products = []
    for offset in range(0, max_pages * ML_SEARCH_LIMIT, ML_SEARCH_LIMIT):
        url = f"{ML_API_BASE}/sites/{ML_SITE}/search"
        params = {
            "q": term,
            "category": ML_CATEGORY,
            "limit": ML_SEARCH_LIMIT,
            "offset": offset,
        }
        try:
            resp = client.get(url, params=params, timeout=15)
            resp.raise_for_status()
            data = resp.json()
            results = data.get("results", [])
            if not results:
                break
            for item in results:
                products.append(
                    {
                        "ml_id": item["id"],
                        "title": item["title"],
                        "price": float(item["price"]),
                        "currency": item.get("currency_id", "ARS"),
                        "condition": item.get("condition", "new"),
                        "category_id": item.get("category_id", ""),
                        "seller_id": item.get("seller", {}).get("id", 0)
                        if isinstance(item.get("seller"), dict)
                        else 0,
                        "available_quantity": item.get("available_quantity", 0),
                        "permalink": item.get("permalink", ""),
                        "thumbnail": item.get("thumbnail", ""),
                    }
                )
            time.sleep(0.3)
        except Exception:
            time.sleep(1)
            break
    return products


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    all_products = []
    seen_ids = set()

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "application/json",
    }

    # Try ML API first
    api_ok = False
    try:
        with httpx.Client(headers=headers, follow_redirects=True, timeout=10) as client:
            test = client.get(f"{ML_API_BASE}/sites/{ML_SITE}/search?q=test&limit=1")
            api_ok = test.status_code == 200
    except Exception:
        api_ok = False

    if api_ok:
        print("ML API reachable, fetching real data...")
        with httpx.Client(headers=headers, follow_redirects=True) as client:
            random.shuffle(SEARCH_TERMS)
            for term in SEARCH_TERMS:
                if len(all_products) >= ML_TARGET_PRODUCTS:
                    break
                print(
                    f"  Fetching: '{term}' ({len(all_products)}/{ML_TARGET_PRODUCTS})"
                )
                term_products = fetch_products(client, term)
                for p in term_products:
                    if p["ml_id"] not in seen_ids:
                        seen_ids.add(p["ml_id"])
                        all_products.append(p)
    else:
        print("ML API not reachable. Generating synthetic product data...")
        all_products = generate_synthetic_products(ML_TARGET_PRODUCTS)

    df = pd.DataFrame(all_products)
    df.drop_duplicates(subset=["ml_id"], inplace=True)
    df.reset_index(drop=True, inplace=True)
    df.to_parquet(ONLINE_FILE, index=False)
    print(f"Saved {len(df)} products -> {ONLINE_FILE}")


if __name__ == "__main__":
    main()
