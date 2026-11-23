"""Logging configuration for console output."""
from __future__ import annotations

import logging
import sys


def configure_logging(verbose: bool = False) -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # so non-ASCII characters print correctly on the Windows console
    except (AttributeError, ValueError):
        pass
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter("%(message)s"))
    root = logging.getLogger()
    root.handlers[:] = [handler]
    root.setLevel(logging.DEBUG if verbose else logging.INFO)
