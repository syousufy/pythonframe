"""
logger.py
---------
Centralised logging setup for the framework.
"""
import logging
import os
from datetime import datetime

from config.config_reader import get_logs_dir


def get_logger(name: str = 'Framework') -> logging.Logger:
    """Return a configured logger that writes to file + console."""
    logger = logging.getLogger(name)

    if logger.handlers:          # avoid duplicate handlers on re-import
        return logger

    logger.setLevel(logging.DEBUG)

    # ---- file handler ----
    log_file = os.path.join(
        get_logs_dir(),
        f"run_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    )
    fh = logging.FileHandler(log_file, encoding='utf-8')
    fh.setLevel(logging.DEBUG)

    # ---- console handler ----
    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)

    fmt = logging.Formatter(
        '%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',
        datefmt='%H:%M:%S'
    )
    fh.setFormatter(fmt)
    ch.setFormatter(fmt)

    logger.addHandler(fh)
    logger.addHandler(ch)
    return logger
