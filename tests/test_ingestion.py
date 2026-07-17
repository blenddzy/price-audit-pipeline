import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest
import pandas as pd
import tempfile
import os
from src.ingestion.supplier_loader import _detect_sep, _read_supplier_csv
from src.ingestion.catalog_loader import load_catalog


class TestDetectSep:
    def test_detect_comma(self):
        tmp = tempfile.mktemp(suffix=".csv")
        with open(tmp, "w", encoding="utf-8") as f:
            f.write("sku,name,price\n1,2,3\n")
        sep = _detect_sep(tmp)
        assert sep == ","
        os.unlink(tmp)

    def test_detect_semicolon(self):
        tmp = tempfile.mktemp(suffix=".csv")
        with open(tmp, "w", encoding="utf-8") as f:
            f.write("sku;name;price\n1;2;3\n")
        sep = _detect_sep(tmp)
        assert sep == ";"
        os.unlink(tmp)


class TestReadSupplier:
    def test_read_csv(self):
        tmp = tempfile.mktemp(suffix=".csv")
        with open(tmp, "w", encoding="utf-8") as f:
            f.write("sku,product_name,list_price\nS1,Taladro,100\n")
        df = _read_supplier_csv("test", tmp)
        assert len(df) == 1
        assert df["sku"].iloc[0] == "S1"
        os.unlink(tmp)
