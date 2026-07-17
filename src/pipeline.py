import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import json
from src.config import (
    PROCESSED_DIR,
    REPORTS_DIR,
    SUPPLIERS_NORM,
    CATALOG_NORM,
    ONLINE_NORM,
    MATCHES_FILE,
    UNMATCHED_FILE,
    AUDIT_SUMMARY,
    DUPLICATES_REPORT,
    PRICE_SPIKES_REPORT,
    MISSING_REPORT,
    MARGIN_REPORT,
    SKU_MISMATCH_REPORT,
)


def run_pipeline():
    print("=" * 60)
    print("  PRICE AUDIT PIPELINE")
    print("=" * 60)

    # ── 1. Ingestion ──
    print("\n[1/5] Ingestion")
    from src.ingestion.supplier_loader import load_all as load_suppliers
    from src.ingestion.catalog_loader import load_catalog
    from src.ingestion.online_loader import load_online

    suppliers_raw = load_suppliers()
    catalog_raw = load_catalog()
    online_raw = load_online()

    if suppliers_raw.empty:
        print("  No supplier data. Run scripts/generate_supplier_data.py first.")
        return
    if online_raw.empty:
        print("  No online data. Run scripts/fetch_online_data.py first.")
        return

    # ── 2. Normalization ──
    print("\n[2/5] Normalization")
    from src.normalizer.transformers import normalize_catalog, normalize_online

    suppliers_norm = suppliers_raw
    catalog_norm = normalize_catalog(catalog_raw)
    online_norm = normalize_online(online_raw)

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    suppliers_norm.to_parquet(SUPPLIERS_NORM, index=False)
    catalog_norm.to_parquet(CATALOG_NORM, index=False)
    online_norm.to_parquet(ONLINE_NORM, index=False)
    print(f"  Saved normalized data -> {PROCESSED_DIR}")

    # ── 3. Matching ──
    print("\n[3/5] Matching")
    from src.matching.exact_matcher import (
        match_suppliers_to_catalog,
        match_catalog_to_online,
    )
    from src.matching.fuzzy_matcher import (
        fuzzy_match_suppliers_to_online,
        fuzzy_match_suppliers_to_catalog,
        fuzzy_match_catalog_to_online,
    )

    sup_cat_matches = match_suppliers_to_catalog(suppliers_norm, catalog_norm)
    cat_online_matches = match_catalog_to_online(catalog_norm, online_norm)
    sup_online_fuzzy = fuzzy_match_suppliers_to_online(suppliers_norm, online_norm)
    sup_cat_fuzzy = fuzzy_match_suppliers_to_catalog(suppliers_norm, catalog_norm)
    cat_online_fuzzy = fuzzy_match_catalog_to_online(catalog_norm, online_norm)

    all_matches = []
    if not sup_cat_matches.empty:
        all_matches.append(sup_cat_matches)
    if not cat_online_matches.empty:
        all_matches.append(cat_online_matches)
    if not sup_online_fuzzy.empty:
        all_matches.append(sup_online_fuzzy)
    if not sup_cat_fuzzy.empty:
        all_matches.append(sup_cat_fuzzy)
    if not cat_online_fuzzy.empty:
        all_matches.append(cat_online_fuzzy)

    matches_df = (
        pd.concat(all_matches, ignore_index=True) if all_matches else pd.DataFrame()
    )
    matches_df.to_parquet(MATCHES_FILE, index=False)
    print(f"  Total matches: {len(matches_df)}")

    # ── 4. Audit ──
    print("\n[4/5] Audit Rules")
    from src.audit.duplicates import detect as detect_dupes
    from src.audit.price_spikes import detect as detect_spikes
    from src.audit.missing_products import detect as detect_missing
    from src.audit.margin_anomalies import detect as detect_margins
    from src.audit.sku_mismatches import detect as detect_sku_mismatch

    duplicates_df = detect_dupes(suppliers_norm, catalog_norm)
    price_spikes_df = detect_spikes(suppliers_norm, online_norm, catalog_norm)
    sup_skus = (
        set(suppliers_norm["sku"].unique())
        if "sku" in suppliers_norm.columns
        else set()
    )
    fuzzy_cat_skus = (
        set(sup_cat_fuzzy["internal_sku"].unique())
        if not sup_cat_fuzzy.empty
        else set()
    )
    missing_df = detect_missing(catalog_norm, sup_skus, fuzzy_cat_skus)
    margin_df = detect_margins(catalog_norm)
    sku_mismatch_df = detect_sku_mismatch(suppliers_norm)

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    for df, path in [
        (duplicates_df, DUPLICATES_REPORT),
        (price_spikes_df, PRICE_SPIKES_REPORT),
        (missing_df, MISSING_REPORT),
        (margin_df, MARGIN_REPORT),
        (sku_mismatch_df, SKU_MISMATCH_REPORT),
    ]:
        if not df.empty:
            df.to_csv(path, index=False)
            print(f"  {path.name}: {len(df)} findings")
        else:
            df.to_csv(path, index=False)
            print(f"  {path.name}: 0 findings")

    # ── 5. Summary ──
    print("\n[5/5] Summary")
    summary = {
        "total_products_catalog": len(catalog_norm),
        "total_suppliers": suppliers_norm["_source"].nunique()
        if "_source" in suppliers_norm.columns
        else 0,
        "total_supplier_rows": len(suppliers_norm),
        "total_online_listings": len(online_norm),
        "total_matches": len(matches_df),
        "findings": {
            "duplicates": len(duplicates_df),
            "price_spikes": len(price_spikes_df),
            "missing_products": len(missing_df),
            "margin_anomalies": len(margin_df),
            "sku_mismatches": len(sku_mismatch_df),
        },
    }
    with open(AUDIT_SUMMARY, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    print(f"  Audit summary -> {AUDIT_SUMMARY}")
    print("\n" + "=" * 60)
    print("  Pipeline complete!")
    print("=" * 60)
    return summary


if __name__ == "__main__":
    import pandas as pd

    run_pipeline()
