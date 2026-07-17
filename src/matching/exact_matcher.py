import pandas as pd


def match_suppliers_to_catalog(suppliers_df, catalog_df):
    catalog_map = catalog_df.set_index("internal_sku").to_dict("index")
    matches = []

    for _, row in suppliers_df.iterrows():
        sku = str(row.get("sku", "")).strip()

        if sku in catalog_map:
            cat_row = catalog_map[sku]
            matches.append(
                {
                    "internal_sku": sku,
                    "supplier": row.get("_source", ""),
                    "supplier_name": row.get("product_name", ""),
                    "supplier_price": row.get("list_price", 0),
                    "catalog_name": cat_row.get("product_name", ""),
                    "catalog_cost": cat_row.get("cost_price", 0),
                    "catalog_selling": cat_row.get("selling_price", 0),
                    "ml_id_catalog": cat_row.get("ml_id", ""),
                    "match_type": "exact_sku",
                    "score": 1.0,
                }
            )

    return pd.DataFrame(matches)


def match_catalog_to_online(catalog_df, online_df):
    online_map = online_df.set_index("ml_id").to_dict("index")
    matches = []

    for _, row in catalog_df.iterrows():
        ml_id = str(row.get("ml_id", "")).strip()
        if ml_id and ml_id in online_map:
            ol_row = online_map[ml_id]
            matches.append(
                {
                    "internal_sku": row.get("internal_sku", ""),
                    "ml_id": ml_id,
                    "catalog_name": row.get("product_name", ""),
                    "online_name": ol_row.get("product_name", ""),
                    "catalog_selling": row.get("selling_price", 0),
                    "online_price": ol_row.get("price", 0),
                    "match_type": "exact_mlid",
                    "score": 1.0,
                }
            )

    return pd.DataFrame(matches)
