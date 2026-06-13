"""Lightweight logger used across the workflow."""

import logging
import os
import sys

from app.config import settings

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()


def get_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        fmt = "%(asctime)s | %(levelname)-7s | %(name)s | %(message)s"
        handler.setFormatter(logging.Formatter(fmt))
        logger.addHandler(handler)
        logger.setLevel(LOG_LEVEL)
        try:
            logger.setLevel(getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO))
        except Exception:
            pass
        logger.propagate = False
    return logger
