import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st
import pandas as pd
import plotly.express as px
import json
from src.config import (
    SUPPLIERS_NORM,
    CATALOG_NORM,
    ONLINE_NORM,
    MATCHES_FILE,
    AUDIT_SUMMARY,
    REPORTS_DIR,
    DUPLICATES_REPORT,
    PRICE_SPIKES_REPORT,
    MISSING_REPORT,
    MARGIN_REPORT,
    SKU_MISMATCH_REPORT,
)


st.set_page_config(page_title="Price Audit Pipeline", layout="wide")
st.title("🔧 Price Audit Pipeline — Herramientas")


def load_data():
    data = {}
    for name, path, fmt in [
        ("suppliers", SUPPLIERS_NORM, "parquet"),
        ("catalog", CATALOG_NORM, "parquet"),
        ("online", ONLINE_NORM, "parquet"),
        ("matches", MATCHES_FILE, "parquet"),
    ]:
        try:
            data[name] = (
                pd.read_parquet(path) if fmt == "parquet" else pd.read_csv(path)
            )
        except Exception:
            data[name] = pd.DataFrame()

    reports = {}
    for name, path in [
        ("duplicates", DUPLICATES_REPORT),
        ("price_spikes", PRICE_SPIKES_REPORT),
        ("missing", MISSING_REPORT),
        ("margin", MARGIN_REPORT),
        ("sku_mismatch", SKU_MISMATCH_REPORT),
    ]:
        try:
            reports[name] = pd.read_csv(path)
        except Exception:
            reports[name] = pd.DataFrame()

    try:
        with open(AUDIT_SUMMARY) as f:
            data["summary"] = json.load(f)
    except Exception:
        data["summary"] = {}

    return data, reports


data, reports = load_data()


# ── TAB ──
tab_names = [
    "Resumen",
    "Duplicados",
    "Saltos de Precio",
    "Faltantes",
    "Márgenes",
    "SKU Mal Mapeados",
    "Explorador",
]
tabs = st.tabs(tab_names)

# ===================== RESUMEN =====================
with tabs[0]:
    st.header("Resumen de Auditoría")
    summary = data.get("summary", {})

    if summary:
        findings = summary.get("findings", {})
        total_findings = sum(findings.values())
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Productos en catálogo", summary.get("total_products_catalog", 0))
        col2.metric("Proveedores", summary.get("total_suppliers", 0))
        col3.metric("Listings online", summary.get("total_online_listings", 0))
        col4.metric("Total anomalías", total_findings, delta_color="inverse")

        if findings:
            fig = px.pie(
                names=list(findings.keys()),
                values=list(findings.values()),
                title="Anomalías por tipo",
                color_discrete_sequence=px.colors.qualitative.Set3,
            )
            st.plotly_chart(fig, use_container_width=True)

            st.subheader("Detalle por tipo")
            fdf = pd.DataFrame(
                [
                    {"Tipo": k.replace("_", " ").title(), "Cantidad": v}
                    for k, v in findings.items()
                ]
            )
            st.dataframe(fdf, use_container_width=True, hide_index=True)
    else:
        st.warning("Ejecutá el pipeline primero: `python -m src.pipeline`")

# ===================== DUPLICADOS =====================
with tabs[1]:
    st.header("Productos Duplicados")
    df = reports.get("duplicates", pd.DataFrame())
    if not df.empty:
        st.dataframe(df, use_container_width=True, hide_index=True)
        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button("Descargar CSV", csv, "duplicates.csv", "text/csv")
    else:
        st.info("No se encontraron duplicados.")

# ===================== PRICE SPIKES =====================
with tabs[2]:
    st.header("Saltos de Precio vs. Online")
    df = reports.get("price_spikes", pd.DataFrame())
    if not df.empty:
        st.dataframe(df, use_container_width=True, hide_index=True)
        fig = px.scatter(
            df,
            x="online_price",
            y="supplier_price",
            color="source",
            hover_data=["product_name"],
            title="Precio Online vs. Proveedor (outliers)",
            labels={
                "online_price": "Precio ML ($)",
                "supplier_price": "Precio Proveedor ($)",
            },
        )
        fig.add_hline(y=0, line_dash="dash", line_color="gray")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No se detectaron saltos de precio.")

# ===================== FALTANTES =====================
with tabs[3]:
    st.header("Productos Faltantes (sin cobertura de proveedores)")
    df = reports.get("missing", pd.DataFrame())
    if not df.empty:
        severity = df.copy()
        severity["severity"] = severity["selling_price"].apply(
            lambda x: (
                "🟢 Baja" if x < 5000 else ("🟡 Media" if x < 15000 else "🔴 Alta")
            )
        )
        st.dataframe(severity, use_container_width=True, hide_index=True)
    else:
        st.info("Todos los productos del catálogo tienen cobertura.")

# ===================== MARGENES =====================
with tabs[4]:
    st.header("Anomalías de Margen")
    df = reports.get("margin", pd.DataFrame())
    if not df.empty:
        st.dataframe(df, use_container_width=True, hide_index=True)
        fig = px.histogram(
            df,
            x="margin_pct",
            color="issue",
            nbins=30,
            title="Distribución de márgenes anómalos",
            labels={"margin_pct": "Margen (%)"},
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No se detectaron anomalías de margen.")

    # Full catalog margin distribution
    cat = data.get("catalog", pd.DataFrame())
    if not cat.empty and "cost_price" in cat.columns and "selling_price" in cat.columns:
        cat = cat[(cat["cost_price"] > 0) & (cat["selling_price"] > 0)].copy()
        cat["margin_pct"] = (
            (cat["selling_price"] - cat["cost_price"]) / cat["cost_price"] * 100
        )
        fig2 = px.histogram(
            cat,
            x="margin_pct",
            nbins=50,
            title="Distribución de márgenes del catálogo completo",
            labels={"margin_pct": "Margen (%)"},
        )
        fig2.add_vline(
            x=10, line_dash="dash", line_color="red", annotation_text="Mín 10%"
        )
        fig2.add_vline(
            x=80, line_dash="dash", line_color="red", annotation_text="Máx 80%"
        )
        st.plotly_chart(fig2, use_container_width=True)

# ===================== SKU MISMATCH =====================
with tabs[5]:
    st.header("SKUs Mal Mapeados")
    df = reports.get("sku_mismatch", pd.DataFrame())
    if not df.empty:
        for _, row in df.iterrows():
            with st.expander(f"SKU: {row['sku']} — {row['sources']}"):
                names = row["product_names"].split(" ||| ")
                for n in names:
                    st.write(f"  -> {n}")
    else:
        st.info("No se detectaron SKUs mal mapeados.")

# ===================== EXPLORADOR =====================
with tabs[6]:
    st.header("Explorador de Datos")

    src_choice = st.selectbox(
        "Fuente",
        ["Proveedores", "Catálogo Interno", "Online (ML)", "Matches"],
    )

    name_map = {
        "Proveedores": "suppliers",
        "Catálogo Interno": "catalog",
        "Online (ML)": "online",
        "Matches": "matches",
    }
    df = data.get(name_map[src_choice], pd.DataFrame())
    if not df.empty:
        search = st.text_input("Buscar por nombre de producto")
        if search:
            mask = (
                df.astype(str)
                .apply(lambda x: x.str.contains(search, case=False, na=False))
                .any(axis=1)
            )
            df = df[mask]
        st.dataframe(df, use_container_width=True, hide_index=True)
        st.caption(f"{len(df)} filas")
    else:
        st.warning(f"No hay datos para {src_choice}. Ejecutá el pipeline primero.")
