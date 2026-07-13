"""
Centralized logging configuration for the trading bot.

All API requests, responses, and errors are logged to a rotating log file
(trading_bot.log) as well as printed to the console at INFO level.
"""

import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

LOG_FILE = Path(__file__).resolve().parent.parent / "trading_bot.log"


def get_logger(name: str = "trading_bot") -> logging.Logger:
    """
    Return a configured logger instance.

    The same logger name is reused across the app so handlers are only
    attached once, avoiding duplicate log lines.
    """
    logger = logging.getLogger(name)

    if logger.handlers:
        # Logger already configured (e.g., imported multiple times).
        return logger

    logger.setLevel(logging.DEBUG)

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # File handler: full detail, rotates at 2MB, keeps 3 backups.
    file_handler = RotatingFileHandler(
        LOG_FILE, maxBytes=2 * 1024 * 1024, backupCount=3, encoding="utf-8"
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    # Console handler: less noisy, INFO and above only.
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger
