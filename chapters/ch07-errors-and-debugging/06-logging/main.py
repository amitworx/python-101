"""Chapter 7.6: logging instead of print.

Run it, then try a more detailed level:
    uv run chapters/ch07-errors-and-debugging/06-logging/main.py
    LOG_LEVEL=DEBUG uv run chapters/ch07-errors-and-debugging/06-logging/main.py
(On Windows PowerShell:  $env:LOG_LEVEL="DEBUG"; uv run ...)
"""

import logging
import os

logger = logging.getLogger(__name__)  # one named logger per module


def process_orders(orders: list[dict]) -> float:
    total = 0.0
    for order in orders:
        logger.debug("processing %s", order)
        if order["qty"] <= 0:
            logger.warning("skipping order %s: quantity %s", order["id"], order["qty"])
            continue
        try:
            total += order["qty"] * order["price"]
        except TypeError:
            logger.exception("bad price in order %s", order["id"])
    logger.info("processed %d orders, total %.2f", len(orders), total)
    return total


def setup_logging() -> None:
    logging.basicConfig(
        level=os.environ.get("LOG_LEVEL", "INFO"),
        format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )


def main() -> None:
    setup_logging()
    orders = [
        {"id": 1, "qty": 2, "price": 499.0},
        {"id": 2, "qty": 0, "price": 99.0},
        {"id": 3, "qty": 1, "price": "free"},
        {"id": 4, "qty": 3, "price": 150.0},
    ]
    process_orders(orders)


if __name__ == "__main__":
    main()
