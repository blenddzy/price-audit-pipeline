import pandas as pd
import re
import unicodedata


def normalize_suppliers(df):
    df = df.copy()

    col_map = _build_column_map(df.columns.tolist())
    df.rename(columns=col_map, inplace=True)

    for col in ["sku", "product_name", "currency", "category"]:
        if col not in df.columns:
            df[col] = ""

    df["product_name"] = df["product_name"].astype(str).apply(_clean_name)

    if "list_price" not in df.columns:
        df["list_price"] = 0.0

    price_raw = df.pop("list_price").astype(str)
    df["list_price"] = price_raw.apply(_parse_price)

    df["currency"] = df["currency"].astype(str).str.strip().str.upper()
    ars_mask = df["currency"].isin(["", "ARS", "$", "PESOS", "AR$"])
    df.loc[ars_mask, "currency"] = "ARS"
    df.loc[~ars_mask, "currency"] = "ARS"

    if "stock" not in df.columns:
        df["stock"] = 0
    df["stock"] = pd.to_numeric(df["stock"], errors="coerce").fillna(0).astype(int)

    return df


def normalize_catalog(df):
    df = df.copy()
    if "product_name" in df.columns:
        df["product_name"] = df["product_name"].astype(str).apply(_clean_name)
    return df


def normalize_online(df):
    df = df.copy()
    if "title" in df.columns:
        df["product_name"] = df["title"].astype(str).apply(_clean_name)
    return df


def _build_column_map(cols):
    mapping = {}
    for col in cols:
        c = col.lower().strip()
        if c in ("sku", "código", "codigo", "id_producto", "producto_id"):
            mapping[col] = "sku"
        elif c in (
            "product_name",
            "producto",
            "product",
            "descripcion",
            "descripción",
            "nombre",
            "poducto",
            "titulo",
            "title",
        ):
            mapping[col] = "product_name"
        elif c in (
            "list_price",
            "precio_lista",
            "price",
            "precio",
            "precio de lista",
            "precio lista",
        ):
            mapping[col] = "list_price"
        elif c in ("currency", "moneda", "divisa"):
            mapping[col] = "currency"
        elif c in (
            "category",
            "categoria",
            "categoría",
            "rubro",
            "cat",
            "categories",
            "category_id",
        ):
            mapping[col] = "category"
        elif c in (
            "stock",
            "stock_quantity",
            "cantidad",
            "inventory",
            "existencia",
            "existencias",
        ):
            mapping[col] = "stock"
    return mapping


def _clean_name(name):
    name = unicodedata.normalize("NFKD", name)
    name = name.encode("ascii", "ignore").decode("ascii")
    name = re.sub(r"\s+", " ", name).strip().lower()
    return name


def _parse_price(raw):
    if not raw or raw in ("", "nan", "none", "0"):
        return 0.0
    raw = raw.strip()
    raw = raw.replace("$", "").replace("US$", "").replace("u$s", "").strip()
    if "." in raw and "," in raw and raw.rfind(",") > raw.rfind("."):
        raw = raw.replace(".", "").replace(",", ".")
    else:
        raw = raw.replace(",", ".")
    raw = re.sub(r"[^\d.]", "", raw)
    try:
        val = float(raw)
        return val if val > 0 else 0.0
    except ValueError:
        return 0.0
