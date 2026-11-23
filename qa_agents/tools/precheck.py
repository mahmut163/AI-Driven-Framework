"""Environment check used before tests run (npm run precheck, and the pipeline for remote targets).

Read-only: creates no data, does not log in. Checks:
  1. Does the entry page open (HTTP 2xx/3xx, within the time limit)?
  2. Does it return the expected app (is the target's `ready_marker` text in the HTML)? A maintenance or error
     page is caught here even when it returns 200.
Before checking, wait_for_data_reset() lets a scheduled data reload of the site pass (targets.<t>.data_reset).
"""
from __future__ import annotations

import os
import time
from datetime import datetime, timezone
from typing import Callable
import urllib.error
import urllib.request
from dataclasses import dataclass

from qa_agents.core.settings import Target


@dataclass(frozen=True)
class CheckResult:
    name: str
    passed: bool
    detail: str


def wait_for_data_reset(target: Target, now: Callable[[], datetime] = lambda: datetime.now(timezone.utc),
                        sleep: Callable[[float], None] = time.sleep, say: Callable[[str], None] = print) -> float:
    """Waits while the site is about to reload or is reloading its data; returns the seconds waited.

    QA_IGNORE_DATA_RESET=1 skips the wait (e.g. a quick local run of a few read-only tests).
    """
    if target.data_reset is None or os.environ.get("QA_IGNORE_DATA_RESET") == "1":
        return 0.0
    seconds = target.data_reset.seconds_to_wait(now())
    if seconds > 0:
        say(f"{target.name} reloads its data on the hour; waiting {seconds:.0f} s until the reload has settled "
            "(a run across it breaks halfway; QA_IGNORE_DATA_RESET=1 skips this).")
        sleep(seconds)
    return seconds


def login_url(target: Target, base_url: str) -> str:
    # The local demo app has its login page under /login/; remote sites use the root page.
    return f"{base_url.rstrip('/')}/login/" if target.is_local else base_url


# Python's default client name (Python-urllib) is blocked by bot protection such as Cloudflare; present as a browser.
_HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
                          "Chrome/131.0 Safari/537.36 agentic-qa-demo-precheck",
            "Accept": "text/html,application/xhtml+xml"}
# The site is up but closed to this client: bot protection, authentication or rate limiting. This does not
# mean the environment is down; the precheck cannot decide here and does not stop the tests (a browser may pass).
_INCONCLUSIVE = {401, 403, 429}


def run_checks(target: Target, base_url: str, timeout_s: int) -> list[CheckResult]:
    url = login_url(target, base_url)
    started = time.perf_counter()
    try:
        request = urllib.request.Request(url, headers=_HEADERS)
        with urllib.request.urlopen(request, timeout=timeout_s) as response:  # noqa: S310 (http/https only)
            status, body = response.status, response.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        if e.code in _INCONCLUSIVE:
            return [CheckResult("page opens", True, f"{url} -> HTTP {e.code}: the site is up but blocks this client "
                                                   "(bot protection/auth); inconclusive, tests will run")]
        return [CheckResult("page opens", False, f"{url} -> HTTP {e.code}")]
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        return [CheckResult("page opens", False, f"{url} -> {getattr(e, 'reason', e)}")]
    elapsed = time.perf_counter() - started
    checks = [CheckResult("page opens", 200 <= status < 400, f"{url} -> HTTP {status} ({elapsed:.1f} s)")]
    # In single-page apps (Angular/React) the initial HTML is an empty shell, so a target-specific marker is
    # searched for (e.g. the page title). A maintenance or error page is caught here even when it returns 200.
    if target.ready_marker:
        found = target.ready_marker in body
        detail = "found" if found else "missing (maybe a maintenance/error page)"
        checks.append(CheckResult("expected app responds", found, f"'{target.ready_marker}' {detail} on the page"))
    return checks
