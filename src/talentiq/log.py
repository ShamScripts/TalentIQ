"""Shared logging: console + rotating file under logs/."""
import logging
from logging.handlers import RotatingFileHandler

from .config import ROOT


def get_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger
    logger.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
    sh = logging.StreamHandler(); sh.setFormatter(fmt); logger.addHandler(sh)
    (ROOT / "logs").mkdir(exist_ok=True)
    fh = RotatingFileHandler(ROOT / "logs" / "talentiq.log", maxBytes=1_000_000, backupCount=3, encoding="utf-8")
    fh.setFormatter(fmt); logger.addHandler(fh)
    return logger
