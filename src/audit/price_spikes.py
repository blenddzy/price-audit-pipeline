import pandas as pd
from src.config import PRICE_SPIKE_THRESHOLD


def detect(suppliers_norm, online_norm, catalog_norm):
    findings = []

    online_price_map = {}
    for _, row in online_norm.iterrows():
        name = str(row.get("product_name", "")).lower().strip()
        if name:
            online_price_map[name] = row.get("price", 0)

    for _, srow in suppliers_norm.iterrows():
        sname = str(srow.get("product_name", "")).lower().strip()
        sprice = srow.get("list_price", 0)
        if not sname or sprice <= 0:
            continue

        online_price = online_price_map.get(sname, None)
        if online_price is None or online_price <= 0:
            continue

        diff_pct = abs(sprice - online_price) / online_price
        if diff_pct > PRICE_SPIKE_THRESHOLD:
            findings.append(
                {
                    "source": srow.get("_source", ""),
                    "sku": srow.get("sku", ""),
                    "product_name": srow.get("product_name", ""),
                    "supplier_price": round(sprice, 2),
                    "online_price": round(online_price, 2),
                    "deviation_pct": round(
                        (sprice - online_price) / online_price * 100, 1
                    ),
                    "direction": "above" if sprice > online_price else "below",
                }
            )

    return pd.DataFrame(findings)
