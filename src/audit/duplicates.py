import pandas as pd
from src.config import DUPLICATE_PRICE_DIFF


def detect(suppliers_norm, catalog_norm):
    findings = []

    # Within each supplier: same product name, different SKUs
    for source in suppliers_norm["_source"].unique():
        subset = suppliers_norm[suppliers_norm["_source"] == source]
        dups = subset[subset.duplicated(subset=["product_name"], keep=False)]
        if not dups.empty:
            for name, group in dups.groupby("product_name"):
                prices = group["list_price"].unique()
                if len(prices) > 1:
                    max_p = max(prices)
                    min_p = min(prices)
                    if max_p > 0 and (max_p - min_p) / max_p > DUPLICATE_PRICE_DIFF:
                        findings.append(
                            {
                                "source": source,
                                "product_name": name,
                                "type": "intra_supplier_duplicate",
                                "skus": ", ".join(group["sku"].unique()),
                                "prices": ", ".join(
                                    f"${p:.2f}" for p in sorted(prices)
                                ),
                                "price_diff_pct": round(
                                    (max_p - min_p) / max_p * 100, 1
                                ),
                            }
                        )

    # Across suppliers: same product name from different sources
    all_names = (
        suppliers_norm.groupby("product_name")["_source"].apply(set).reset_index()
    )
    all_names["n_sources"] = all_names["_source"].apply(len)
    cross = all_names[all_names["n_sources"] > 1]
    for _, row in cross.iterrows():
        subset = suppliers_norm[suppliers_norm["product_name"] == row["product_name"]]
        prices = subset["list_price"].dropna()
        if len(prices) > 1:
            max_p = prices.max()
            min_p = prices.min()
            if (max_p - min_p) / max_p > DUPLICATE_PRICE_DIFF:
                sources_detail = (
                    subset.groupby("_source")["list_price"].first().to_dict()
                )
                findings.append(
                    {
                        "source": ", ".join(sorted(row["_source"])),
                        "product_name": row["product_name"],
                        "type": "cross_supplier_duplicate",
                        "skus": ", ".join(subset["sku"].unique()),
                        "prices": ", ".join(f"${p:.2f}" for p in sorted(prices)),
                        "price_diff_pct": round((max_p - min_p) / max_p * 100, 1),
                    }
                )

    return pd.DataFrame(findings)
