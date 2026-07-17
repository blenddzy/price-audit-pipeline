# 🔧 Price Audit Pipeline

**Auditoría de precios y catálogo multi-fuente con detección de anomalías.**

Un pipeline de datos que toma listas de precios de proveedores, un catálogo interno y publicaciones de Mercado Libre, los normaliza, los cruza y detecta 5 tipos de anomalías: duplicados, saltos de precio, faltantes, márgenes fuera de rango y SKUs mal mapeados.

---

## 🇦🇷 Español

### El problema real

En cualquier empresa que comercialice productos, el área de compras/abastecimiento recibe listas de precios de **múltiples proveedores**, cada uno con **formatos distintos** (columnas en español/inglés, separadores coma/punto, precios con símbolos). A su vez, el equipo comercial tiene un **catálogo interno** con costos y precios de venta, y monitoriza **precios online** para mantener competitividad.

El resultado suele ser: duplicados, productos faltantes, márgenes que se van de rango, y SKUs que mapean a productos distintos según quién los cargue.

### Qué hace este proyecto

1. **Ingesta** datos de 3 fuentes:
   - **6 proveedores** con CSVs de formatos distintos (y anomalías intencionales)
   - **Catálogo interno** con SKUs, costos y precios de venta
   - **Mercado Libre API** (categoría Herramientas) como referencia de precios online
2. **Normaliza** monedas, unidades, nombres de columna y formatos de precio
3. **Cruza** las fuentes mediante matching exacto (SKU, ML ID) y difuso (nombre por `rapidfuzz`)
4. **Audita** aplicando 5 reglas de negocio
5. **Visualiza** los hallazgos en un dashboard interactivo con Streamlit

### Stack

| Herramienta | Uso |
|---|---|
| Python 3.11+ | Lenguaje base |
| pandas | Manipulación de datos |
| httpx | Cliente HTTP para ML API |
| rapidfuzz | Fuzzy matching de productos |
| Streamlit | Dashboard interactivo |
| plotly | Gráficos interactivos |
| pytest | Tests unitarios |

### Pipeline

```
ML API (online) ──┐
                   ├──▶ Ingestion ──▶ Normalization ──▶ Matching ──▶ Audit ──▶ Dashboard
Supplier CSVs ────┘
Internal Catalog ─┘
```

### Anomalías detectadas

| Regla | Threshold | Descripción |
|---|---|---|
| **Duplicados** | >20% diff | Mismo producto en ≥2 fuentes con precios distintos |
| **Price spikes** | >50% vs ML | Precio proveedor se desvía del precio de referencia online |
| **Faltantes** | — | Producto del catálogo sin cobertura de ningún proveedor |
| **Margen** | <10% o >80% | Margen bruto fuera del rango saludable |
| **SKU mismatch** | — | Mismo SKU apunta a productos distintos según el proveedor |

### Setup

```bash
# Clonar
git clone https://github.com/tu-usuario/price-audit-pipeline.git
cd price-audit-pipeline

# Instalar dependencias
pip install -e .

# 1. Fetch datos reales de Mercado Libre (~5000 productos de Herramientas)
python scripts/fetch_online_data.py

# 2. Generar datos sintéticos (6 proveedores con anomalías + catálogo)
python scripts/generate_supplier_data.py
python scripts/generate_catalog.py

# 3. Ejecutar pipeline completo
python -m src.pipeline

# 4. Abrir dashboard
streamlit run src/dashboard/app.py

# 5. Correr tests
pytest tests/ -v
```

O usando el Makefile:
```bash
make fetch     # Step 1
make generate  # Step 2
make pipeline  # Step 3
make dashboard # Step 4
make test      # Step 5
make all       # Steps 1-3
```

### Estructura

```
price-audit-pipeline/
├── src/
│   ├── ingestion/        # Lectura de fuentes (CSV, Parquet, API)
│   ├── normalizer/       # Estandarización de schemas y precios
│   ├── matching/         # Cruce exacto y difuso entre fuentes
│   ├── audit/            # 5 reglas de detección de anomalías
│   └── dashboard/        # Streamlit app
├── scripts/              # Generación de datos
├── data/                 # Datos raw, procesados y reportes
└── tests/                # Tests unitarios
```

---

## 🇺🇸 English

### The Real Problem

Companies that sell products receive price lists from **multiple suppliers**, each in **different formats** (Spanish/English columns, comma/dot separators, prices with symbols). Meanwhile, the commercial team maintains an **internal catalog** with costs and selling prices, and monitors **online prices** to stay competitive.

The result: duplicates, missing products, out-of-range margins, and SKUs that map to different products depending on who loaded them.

### What This Project Does

1. **Ingests** from 3 sources:
   - **6 suppliers** with different CSV formats (with intentional anomalies)
   - **Internal catalog** with SKUs, costs and sell prices
   - **Mercado Libre API** (Tools category) as online price reference
2. **Normalizes** currencies, units, column names and price formats
3. **Matches** sources via exact (SKU, ML ID) and fuzzy (`rapidfuzz`) methods
4. **Audits** with 5 business rules
5. **Visualizes** findings in an interactive Streamlit dashboard

### Detected Anomalies

| Rule | Threshold | Description |
|---|---|---|
| **Duplicates** | >20% diff | Same product in ≥2 sources with different prices |
| **Price spikes** | >50% vs ML | Supplier price deviates from online reference |
| **Missing** | — | Catalog product with no supplier coverage |
| **Margin** | <10% or >80% | Gross margin outside healthy range |
| **SKU mismatch** | — | Same SKU points to different products per supplier |

### Quick Start

```bash
pip install -e .
python scripts/fetch_online_data.py
python scripts/generate_supplier_data.py
python scripts/generate_catalog.py
python -m src.pipeline
streamlit run src/dashboard/app.py
pytest tests/ -v
```

---

## 📄 License

MIT
