from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
SUPPLIER_DIR = RAW_DIR / "suppliers"
PROCESSED_DIR = DATA_DIR / "processed"
REPORTS_DIR = DATA_DIR / "reports"

# ML API
ML_SITE = "MLA"
ML_CATEGORY = "MLA1574"  # Herramientas
ML_API_BASE = "https://api.mercadolibre.com"
ML_SEARCH_LIMIT = 50
ML_TARGET_PRODUCTS = 5000

# Supplier files
SUPPLIER_FILES = {
    "ferremax": SUPPLIER_DIR / "proveedor_a_ferremax.csv",
    "toolpro": SUPPLIER_DIR / "proveedor_b_toolpro.csv",
    "construcenter": SUPPLIER_DIR / "proveedor_c_construcenter.csv",
    "handytools": SUPPLIER_DIR / "proveedor_d_handytools.csv",
    "megatool": SUPPLIER_DIR / "proveedor_e_megatool.csv",
    "distrx": SUPPLIER_DIR / "proveedor_f_distrx.csv",
}

CATALOG_FILE = RAW_DIR / "internal_catalog.csv"
ONLINE_FILE = RAW_DIR / "online_listings.parquet"

# Normalized outputs
SUPPLIERS_NORM = PROCESSED_DIR / "suppliers_normalized.parquet"
CATALOG_NORM = PROCESSED_DIR / "catalog_normalized.parquet"
ONLINE_NORM = PROCESSED_DIR / "online_normalized.parquet"
MATCHES_FILE = PROCESSED_DIR / "matches.parquet"
UNMATCHED_FILE = PROCESSED_DIR / "unmatched.parquet"

# Report outputs
AUDIT_SUMMARY = REPORTS_DIR / "audit_summary.json"
DUPLICATES_REPORT = REPORTS_DIR / "duplicates.csv"
PRICE_SPIKES_REPORT = REPORTS_DIR / "price_spikes.csv"
MISSING_REPORT = REPORTS_DIR / "missing_products.csv"
MARGIN_REPORT = REPORTS_DIR / "margin_anomalies.csv"
SKU_MISMATCH_REPORT = REPORTS_DIR / "sku_mismatches.csv"

# Audit thresholds
PRICE_SPIKE_THRESHOLD = 0.50  # 50% deviation from ML price
MARGIN_MIN = 0.10  # 10% minimum margin
MARGIN_MAX = 0.80  # 80% maximum margin
DUPLICATE_PRICE_DIFF = 0.20  # 20% price difference for duplicates

# Categories mapping (ML -> internal)
ML_CATEGORIES = {
    "MLA1574": "Herramientas",
}
