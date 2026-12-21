"""Exercise 7.4: send log messages to a file as well as the screen."""

import logging
from pathlib import Path


def make_logger(name: str, log_file: Path) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    logger.handlers.clear()
    screen = logging.StreamHandler()
    screen.setLevel(logging.WARNING)
    file = logging.FileHandler(log_file, encoding="utf-8")
    file.setLevel(logging.DEBUG)
    file.setFormatter(logging.Formatter("%(levelname)s:%(message)s"))
    logger.addHandler(screen)
    logger.addHandler(file)
    return logger
