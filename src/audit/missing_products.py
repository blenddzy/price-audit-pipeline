import pandas as pd


def detect(catalog_norm, sup_sku_set, fuzzy_matched_skus=None):
    covered_skus = set(sup_sku_set)
    if fuzzy_matched_skus:
        covered_skus.update(fuzzy_matched_skus)

    findings = []
    for _, row in catalog_norm.iterrows():
        sku = str(row.get("internal_sku", "")).strip()
        if sku and sku not in covered_skus:
            findings.append(
                {
                    "internal_sku": sku,
                    "product_name": row.get("product_name", ""),
                    "category": row.get("category", ""),
                    "cost_price": row.get("cost_price", 0),
                    "selling_price": row.get("selling_price", 0),
                }
            )
    return pd.DataFrame(findings)
