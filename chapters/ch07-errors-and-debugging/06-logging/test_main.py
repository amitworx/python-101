import logging

from main import process_orders


def test_logs_warning_and_exception(caplog):
    orders = [
        {"id": 1, "qty": 2, "price": 10.0},
        {"id": 2, "qty": 0, "price": 5.0},
        {"id": 3, "qty": 1, "price": "x"},
    ]
    with caplog.at_level(logging.DEBUG):
        total = process_orders(orders)
    assert total == 20.0
    levels = [r.levelname for r in caplog.records]
    assert levels.count("WARNING") == 1
    assert levels.count("ERROR") == 1
    assert "processed 3 orders, total 20.00" in caplog.text
