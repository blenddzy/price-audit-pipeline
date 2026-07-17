import pandas as pd
from src.config import MARGIN_MIN, MARGIN_MAX


def detect(catalog_norm):
    findings = []

    for _, row in catalog_norm.iterrows():
        cost = row.get("cost_price", 0)
        sell = row.get("selling_price", 0)
        if cost <= 0 or sell <= 0:
            continue

        margin = (sell - cost) / cost

        if margin < MARGIN_MIN or margin > MARGIN_MAX:
            findings.append(
                {
                    "internal_sku": row.get("internal_sku", ""),
                    "product_name": row.get("product_name", ""),
                    "category": row.get("category", ""),
                    "cost_price": round(cost, 2),
                    "selling_price": round(sell, 2),
                    "margin_pct": round(margin * 100, 1),
                    "issue": "below_minimum"
                    if margin < MARGIN_MIN
                    else "above_maximum",
                }
            )

    return pd.DataFrame(findings)
