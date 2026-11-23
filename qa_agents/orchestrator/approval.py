"""Human approval policy. Every change an agent writes to the repo goes through here."""
from __future__ import annotations

import logging
from typing import Protocol

log = logging.getLogger(__name__)


class Approver(Protocol):
    def approve(self, question: str) -> bool: ...


class InteractiveApprover:
    def approve(self, question: str) -> bool:
        return input(f"      {question} [y/n]: ").strip().lower().startswith("y")


class AutoApprover:
    """For demos and experiments only. In a real project self-heal must not be auto-approved."""

    def approve(self, question: str) -> bool:
        log.info("      %s -> auto-approved (--auto-approve)", question)
        return True
