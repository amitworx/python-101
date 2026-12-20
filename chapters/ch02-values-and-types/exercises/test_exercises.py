from decimal import Decimal as D
from pathlib import Path

from ex1_temperature import c_to_f, describe
from ex2_price_list import PRODUCTS, price_list
from ex3_float_vs_decimal import add_tenths_decimal, add_tenths_float
from ex4_hints import age_next_year, full_name
from ex5_round_up import round_up_share
from mypy import api


def test_temperature():
    assert c_to_f(-40) == -40
    assert describe(37) == "37.0 °C = 98.6 °F"


def test_price_list_total_line():
    assert price_list(PRODUCTS).splitlines()[-1] == "Total                21,138.50"


def test_float_vs_decimal():
    assert add_tenths_float() != 1.0
    assert add_tenths_decimal() == D("1.0")


def test_hints_pass_mypy():
    assert full_name("Ada", "Lovelace") == "Ada Lovelace"
    assert age_next_year(1) == 2
    path = Path(__file__).parent / "ex4_hints.py"
    _, _, status = api.run([str(path), "--strict", "--no-incremental"])
    assert status == 0


def test_round_up_share():
    assert round_up_share(D("2695.00"), 3) == (D("900"), D("5.00"))
