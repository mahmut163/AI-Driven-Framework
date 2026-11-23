"""LLM client.

mode = "mock"      : no model call; the agent's mock policy runs (no API key needed).
mode = "anthropic" : calls the Claude Messages API (needs the ANTHROPIC_API_KEY environment variable).
"""
from __future__ import annotations

import json
import logging
import os
import time
import urllib.error
import urllib.request
from typing import Callable

from qa_agents.core.settings import LLMSettings

log = logging.getLogger(__name__)

API_URL = "https://api.anthropic.com/v1/messages"
API_VERSION = "2023-06-01"
_RETRYABLE_STATUS = {429, 500, 502, 503, 529}


class LLMError(RuntimeError):
    pass


class LLMClient:
    def __init__(self, settings: LLMSettings) -> None:
        self._settings = settings

    @property
    def mode(self) -> str:
        return self._settings.mode

    def complete(self, system: str, user: str, *, mock: Callable[[], str] | None = None) -> str:
        if self.mode == "mock":
            if mock is None:
                raise LLMError("A mock answer is required in mock mode")
            return mock()
        if self.mode == "anthropic":
            return self._call_anthropic(system, user)
        raise LLMError(f"Bilinmeyen LLM modu: {self.mode}")

    def _call_anthropic(self, system: str, user: str) -> str:
        key = os.environ.get("ANTHROPIC_API_KEY")
        if not key:
            raise LLMError("The ANTHROPIC_API_KEY environment variable is not set")
        body = json.dumps({
            "model": self._settings.model,
            "max_tokens": self._settings.max_tokens,
            "system": system,
            "messages": [{"role": "user", "content": user}],
        }).encode("utf-8")
        headers = {"x-api-key": key, "anthropic-version": API_VERSION, "content-type": "application/json"}

        for attempt in range(1, self._settings.max_retries + 1):
            try:
                req = urllib.request.Request(API_URL, data=body, headers=headers, method="POST")
                with urllib.request.urlopen(req, timeout=120) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                return "".join(part.get("text", "") for part in data.get("content", []))
            except urllib.error.HTTPError as e:
                if e.code not in _RETRYABLE_STATUS or attempt == self._settings.max_retries:
                    raise LLMError(f"API error {e.code}: {e.read().decode('utf-8', 'replace')[:500]}") from e
                wait = 2 ** attempt
                log.warning("API returned %s, retrying in %s s (%s/%s)", e.code, wait, attempt,
                            self._settings.max_retries)
                time.sleep(wait)
        raise LLMError("API call failed")
