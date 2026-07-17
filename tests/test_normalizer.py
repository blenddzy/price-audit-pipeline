import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest
import pandas as pd
from src.normalizer.transformers import _clean_name, _parse_price


class TestCleanName:
    def test_lowercase_and_strip(self):
        assert _clean_name("  Taladro  ") == "taladro"

    def test_unicode_normalization(self):
        assert _clean_name("Martillo") == "martillo"

    def test_multiple_spaces(self):
        assert _clean_name("Taladro   Percutor") == "taladro percutor"


class TestParsePrice:
    def test_simple_number(self):
        assert _parse_price("12500.50") == 12500.50

    def test_with_currency_symbol(self):
        assert _parse_price("$ 12500.50") == 12500.50

    def test_thousands_separator_comma(self):
        assert _parse_price("1.250,50") == 1250.50

    def test_clean_zero(self):
        assert _parse_price("") == 0.0
        assert _parse_price("0") == 0.0
        assert _parse_price("nan") == 0.0
