import pandas as pd
from rapidfuzz import fuzz, process


def fuzzy_match_suppliers_to_online(suppliers_df, online_df, threshold=75):
    if suppliers_df.empty or online_df.empty:
        return pd.DataFrame()

    online_names = online_df["product_name"].dropna().tolist()
    online_indices = online_df["product_name"].dropna().index.tolist()

    matches = []
    for _, srow in suppliers_df.iterrows():
        sname = str(srow.get("product_name", ""))
        if not sname or len(sname) < 5:
            continue

        result = process.extractOne(
            sname,
            online_names,
            scorer=fuzz.token_sort_ratio,
            score_cutoff=threshold,
        )
        if result:
            best_name, score, idx = result
            ol_idx = online_indices[idx]
            ol_row = online_df.loc[ol_idx]
            matches.append(
                {
                    "supplier": srow.get("_source", ""),
                    "supplier_sku": srow.get("sku", ""),
                    "supplier_name": srow.get("product_name", ""),
                    "supplier_price": srow.get("list_price", 0),
                    "online_name": ol_row.get("product_name", ""),
                    "online_price": ol_row.get("price", 0),
                    "ml_id": ol_row.get("ml_id", ""),
                    "match_type": "fuzzy_name",
                    "score": round(score, 1),
                }
            )

    return pd.DataFrame(matches)


def fuzzy_match_suppliers_to_catalog(suppliers_df, catalog_df, threshold=75):
    if suppliers_df.empty or catalog_df.empty:
        return pd.DataFrame()

    catalog_names = catalog_df["product_name"].dropna().tolist()
    catalog_indices = catalog_df["product_name"].dropna().index.tolist()

    matches = []
    for _, srow in suppliers_df.iterrows():
        sname = str(srow.get("product_name", ""))
        if not sname or len(sname) < 5:
            continue

        result = process.extractOne(
            sname,
            catalog_names,
            scorer=fuzz.token_sort_ratio,
            score_cutoff=threshold,
        )
        if result:
            best_name, score, idx = result
            cat_idx = catalog_indices[idx]
            crow = catalog_df.loc[cat_idx]
            matches.append(
                {
                    "internal_sku": crow.get("internal_sku", ""),
                    "supplier": srow.get("_source", ""),
                    "supplier_sku": srow.get("sku", ""),
                    "supplier_name": srow.get("product_name", ""),
                    "supplier_price": srow.get("list_price", 0),
                    "catalog_name": crow.get("product_name", ""),
                    "match_type": "fuzzy_name_sup_cat",
                    "score": round(score, 1),
                }
            )

    return pd.DataFrame(matches)


def fuzzy_match_catalog_to_online(catalog_df, online_df, threshold=75):
    if catalog_df.empty or online_df.empty:
        return pd.DataFrame()

    catalog_unmatched = catalog_df[
        catalog_df["ml_id"].isna() | (catalog_df["ml_id"] == "")
    ]
    if catalog_unmatched.empty:
        return pd.DataFrame()

    online_names = online_df["product_name"].dropna().tolist()
    online_indices = online_df["product_name"].dropna().index.tolist()

    matches = []
    for _, crow in catalog_unmatched.iterrows():
        cname = str(crow.get("product_name", ""))
        if not cname or len(cname) < 5:
            continue

        result = process.extractOne(
            cname,
            online_names,
            scorer=fuzz.token_sort_ratio,
            score_cutoff=threshold,
        )
        if result:
            best_name, score, idx = result
            ol_idx = online_indices[idx]
            ol_row = online_df.loc[ol_idx]
            matches.append(
                {
                    "internal_sku": crow.get("internal_sku", ""),
                    "catalog_name": crow.get("product_name", ""),
                    "online_name": ol_row.get("product_name", ""),
                    "online_price": ol_row.get("price", 0),
                    "ml_id": ol_row.get("ml_id", ""),
                    "match_type": "fuzzy_name",
                    "score": round(score, 1),
                }
            )

    return pd.DataFrame(matches)
