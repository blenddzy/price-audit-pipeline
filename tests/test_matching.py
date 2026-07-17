import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest
import pandas as pd
from src.matching.exact_matcher import (
    match_suppliers_to_catalog,
    match_catalog_to_online,
)


class TestSupplierToCatalog:
    def test_exact_sku_match(self):
        sup = pd.DataFrame(
            {
                "_source": ["a"],
                "sku": ["S1"],
                "product_name": ["taladro"],
                "list_price": [100.0],
            }
        )
        cat = pd.DataFrame(
            {
                "internal_sku": ["S1"],
                "product_name": ["taladro"],
                "cost_price": [60.0],
                "selling_price": [100.0],
                "ml_id": ["MLA001"],
            }
        )
        result = match_suppliers_to_catalog(sup, cat)
        assert len(result) == 1
        assert result.iloc[0]["internal_sku"] == "S1"

    def test_no_match(self):
        sup = pd.DataFrame(
            {
                "_source": ["a"],
                "sku": ["S1"],
                "product_name": ["taladro"],
                "list_price": [100.0],
            }
        )
        cat = pd.DataFrame(
            {
                "internal_sku": ["S2"],
                "product_name": ["martillo"],
                "cost_price": [30.0],
                "selling_price": [60.0],
                "ml_id": [""],
            }
        )
        result = match_suppliers_to_catalog(sup, cat)
        assert len(result) == 0


class TestCatalogToOnline:
    def test_exact_mlid_match(self):
        cat = pd.DataFrame(
            {
                "internal_sku": ["S1"],
                "product_name": ["taladro"],
                "selling_price": [100.0],
                "ml_id": ["MLA001"],
            }
        )
        online = pd.DataFrame(
            {
                "ml_id": ["MLA001"],
                "product_name": ["taladro percutor"],
                "price": [120.0],
            }
        )
        result = match_catalog_to_online(cat, online)
        assert len(result) == 1
        assert result.iloc[0]["ml_id"] == "MLA001"

    def test_no_match(self):
        cat = pd.DataFrame(
            {
                "internal_sku": ["S1"],
                "product_name": ["taladro"],
                "selling_price": [100.0],
                "ml_id": [""],
            }
        )
        online = pd.DataFrame(
            {
                "ml_id": ["MLA001"],
                "product_name": ["taladro"],
                "price": [120.0],
            }
        )
        result = match_catalog_to_online(cat, online)
        assert len(result) == 0
