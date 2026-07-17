import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest
import pandas as pd
from src.audit.duplicates import detect as detect_dupes
from src.audit.price_spikes import detect as detect_spikes
from src.audit.missing_products import detect as detect_missing
from src.audit.margin_anomalies import detect as detect_margins
from src.audit.sku_mismatches import detect as detect_sku_mismatch
from src.matching.exact_matcher import (
    match_suppliers_to_catalog,
    match_catalog_to_online,
)


class TestDuplicates:
    def test_no_duplicates(self):
        sup = pd.DataFrame(
            {
                "_source": ["a", "a"],
                "sku": ["S1", "S2"],
                "product_name": ["taladro", "martillo"],
                "list_price": [100.0, 50.0],
            }
        )
        cat = pd.DataFrame()
        result = detect_dupes(sup, cat)
        assert len(result) == 0

    def test_detects_duplicate(self):
        sup = pd.DataFrame(
            {
                "_source": ["a", "a"],
                "sku": ["S1", "S2"],
                "product_name": ["taladro", "taladro"],
                "list_price": [100.0, 60.0],
            }
        )
        cat = pd.DataFrame()
        result = detect_dupes(sup, cat)
        assert len(result) > 0


class TestPriceSpikes:
    def test_no_spikes(self):
        sup = pd.DataFrame(
            {
                "_source": ["a"],
                "sku": ["S1"],
                "product_name": ["taladro percutor 600w"],
                "list_price": [100.0],
            }
        )
        online = pd.DataFrame(
            {
                "product_name": ["taladro percutor 600w"],
                "price": [95.0],
            }
        )
        cat = pd.DataFrame()
        result = detect_spikes(sup, online, cat)
        assert len(result) == 0

    def test_detects_spike(self):
        sup = pd.DataFrame(
            {
                "_source": ["a"],
                "sku": ["S1"],
                "product_name": ["taladro percutor 600w"],
                "list_price": [200.0],
            }
        )
        online = pd.DataFrame(
            {
                "product_name": ["taladro percutor 600w"],
                "price": [100.0],
            }
        )
        cat = pd.DataFrame()
        result = detect_spikes(sup, online, cat)
        assert len(result) > 0
        assert result.iloc[0]["direction"] == "above"


class TestMissing:
    def test_all_covered(self):
        cat = pd.DataFrame(
            {
                "internal_sku": ["S1"],
                "product_name": ["taladro"],
                "cost_price": [50],
                "selling_price": [100],
            }
        )
        sup_skus = {"S1"}
        result = detect_missing(cat, sup_skus)
        assert len(result) == 0

    def test_detects_missing(self):
        cat = pd.DataFrame(
            {
                "internal_sku": ["S1", "S2"],
                "product_name": ["a", "b"],
                "cost_price": [10, 20],
                "selling_price": [20, 40],
            }
        )
        sup_skus = {"S1"}
        result = detect_missing(cat, sup_skus)
        assert len(result) == 1
        assert result.iloc[0]["internal_sku"] == "S2"


class TestMargins:
    def test_normal_margin(self):
        cat = pd.DataFrame(
            {
                "internal_sku": ["S1"],
                "product_name": ["taladro"],
                "category": ["x"],
                "cost_price": [50.0],
                "selling_price": [70.0],
            }
        )
        result = detect_margins(cat)
        assert len(result) == 0

    def test_below_minimum(self):
        cat = pd.DataFrame(
            {
                "internal_sku": ["S1"],
                "product_name": ["taladro"],
                "category": ["x"],
                "cost_price": [100.0],
                "selling_price": [102.0],
            }
        )
        result = detect_margins(cat)
        assert len(result) > 0
        assert result.iloc[0]["issue"] == "below_minimum"


class TestSkuMismatch:
    def test_no_mismatch(self):
        sup = pd.DataFrame(
            {
                "sku": ["S1", "S2"],
                "product_name": ["taladro", "martillo"],
                "_source": ["a", "a"],
            }
        )
        result = detect_sku_mismatch(sup)
        assert len(result) == 0

    def test_detects_mismatch(self):
        sup = pd.DataFrame(
            {
                "sku": ["S1", "S1"],
                "product_name": ["taladro", "martillo"],
                "_source": ["a", "b"],
            }
        )
        result = detect_sku_mismatch(sup)
        assert len(result) == 1
