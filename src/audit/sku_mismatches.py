import pandas as pd


def detect(suppliers_norm):
    findings = []

    sku_groups = suppliers_norm.groupby("sku")
    for sku, group in sku_groups:
        names = group["product_name"].unique()
        if len(names) > 1:
            findings.append(
                {
                    "sku": sku,
                    "product_names": " ||| ".join(names),
                    "sources": ", ".join(group["_source"].unique()),
                    "n_mismatches": len(names),
                }
            )

    return pd.DataFrame(findings)
