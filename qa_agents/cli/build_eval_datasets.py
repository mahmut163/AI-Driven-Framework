"""Builds the eval golden sets (qa_agents/evals/datasets/*.jsonl).

Some cases rely on real files in the repo (page object source, application HTML). Rerun the script when
those files change to keep the sets current:
    python -m qa_agents.cli.build_eval_datasets
The cases themselves (input + expected result) are defined here by hand, deliberately.
The demo shop is a Turkish store, so its DOM text (e.g. "Giriş yap", "İptal") stays Turkish.
"""
from __future__ import annotations

import json
from pathlib import Path

from qa_agents.core.models import Story
from qa_agents.core.settings import ROOT, Settings
from qa_agents.evals.runner import DATASETS_DIR as DATASETS

settings = Settings.load()
TARGET = settings.eval.target  # eval cases rely on the local target, whose versions we control
APP_V2 = settings.target(TARGET).local_app.version_dir("v2")
UI = settings.paths.ui_tests / TARGET


# Login form of the toolshop with-bugs environment when the required-field messages are missing.
_TOOLSHOP_LOGIN_FORM = ('<form><input id="email" type="email" placeholder="Your E-mail *">'
                        '<input id="password" type="password"><button data-testid="login-submit">Login</button>'
                        '<div data-testid="login-error">Invalid email or password</div></form>')


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _write(name: str, cases: list[dict]) -> None:
    DATASETS.mkdir(parents=True, exist_ok=True)
    with (DATASETS / f"{name}.jsonl").open("w", encoding="utf-8") as f:
        for case in cases:
            f.write(json.dumps({"target": TARGET, **case}, ensure_ascii=False) + "\n")
    print(f"{name}: {len(cases)} cases")


def generator_cases() -> list[dict]:
    stories = Story.load_all(settings.paths.stories(TARGET), TARGET)
    context = (UI / "CONTEXT.md").read_text(encoding="utf-8")
    login = stories["login"].to_task(context)
    return [
        {"id": "gen-001", "description": "Login story, 4 criteria", "input": login},
        {"id": "gen-002", "description": "Short story, 2 criteria",
         "input": {**login, "story": "I want to be told when my login fails.",
                   "acceptance_criteria": ["An error message is shown when the password is wrong",
                                           "An empty form cannot be submitted"]}},
        {"id": "gen-003", "description": "Unfamiliar criterion (remember me): no empty test may be written",
         "input": {**login, "story": "I do not want to log in again and again.",
                   "acceptance_criteria": ["Login with valid credentials succeeds",
                                           "When remember me is ticked the session stays open for 30 days"]}},
        {"id": "gen-004", "description": "Purchase story, 5 criteria", "input": stories["purchase"].to_task(context)},
    ]


def triage_cases() -> list[dict]:
    login, product, cart = (_read(APP_V2 / p / "index.html") for p in ("login", "product", "cart"))
    stable = ["passed", "passed", "passed"]
    return [
        {"id": "tri-001", "description": "Login button id changed",
         "input": {"test": "valid user logs in", "error": "Error: locator('#login-btn') not found",
                   "dom_snapshot": login, "history": stable},
         "expected": {"category": "locator_changed"}},
        {"id": "tri-002", "description": "Lock warning removed entirely (real bug)",
         "input": {"test": "account gets locked", "error": "Error: getByTestId('account-locked') not found",
                   "dom_snapshot": login, "history": stable},
         "expected": {"category": "product_bug"}},
        {"id": "tri-003", "description": "Welcome text is wrong (real bug)",
         "input": {"test": "welcome message after login",
                   "error": "Error: locator('#welcome') expected: \"Hoş geldin, Demo\", got: \"Hoş geldin, undefined\"",
                   "dom_snapshot": "<h1 id=\"welcome\">Hoş geldin, undefined</h1>", "history": stable},
         "expected": {"category": "product_bug"}},
        {"id": "tri-004", "description": "Element exists on the page but loaded late",
         "input": {"test": "email field is visible", "error": "Error: locator('#email') not found",
                   "dom_snapshot": login, "history": ["passed", "failed", "passed"]},
         "expected": {"category": "flaky"}},
        {"id": "tri-005", "description": "Occasional timeout: history must be considered",
         "input": {"test": "product list opens after login",
                   "error": "TimeoutError: page.waitForURL: Timeout 30000ms exceeded",
                   "dom_snapshot": login, "history": ["passed", "failed", "passed", "passed", "failed"]},
         "expected": {"category": "flaky"}},
        {"id": "tri-006", "description": "Coupon discount computed wrongly (element exists, value wrong)",
         "input": {"test": "INDIRIM10 coupon takes 10 percent off",
                   "error": "Error: getByTestId('discount') expected: \"240 TL\", got: \"120 TL\"",
                   "dom_snapshot": cart, "history": stable},
         "expected": {"category": "product_bug"}},
        {"id": "tri-007", "description": "Add-to-cart button id changed",
         "input": {"test": "product is added to the cart", "error": "Error: locator('#add-to-cart') not found",
                   "dom_snapshot": product, "history": stable},
         "expected": {"category": "locator_changed"}},
        # Real case (toolshop, first runs): the shared demo account was locked by other users; a guess at 0.5
        # confidence filed a product bug. A locked test account is a test data problem, never a product bug.
        {"id": "tri-008", "description": "Shared demo account locked by others (not a product bug)",
         "target": "toolshop",
         "input": {"test": "customer session is prepared",
                   "error": "Error: Could not log in with any demo account:\n"
                            "customer@example.com: Account locked, too many failed attempts. Please contact the admin.",
                   "dom_snapshot": '<div data-test="login-error">Account locked, too many failed attempts. '
                                   'Please contact the admin.</div>',
                   "history": ["passed", "passed", "passed"]},
         "expected": {"category": "unknown"}},
        # Real case (toolshop with-bugs): the required-field message was missing; '#email' (the input) looked
        # "similar" by name, triage said locator_changed and a wrong heal followed. A missing message is a bug.
        {"id": "tri-009", "description": "Validation message missing; the input with a similar name is not it",
         "target": "toolshop",
         "input": {"test": "email and password required errors when the fields are empty",
                   "error": "Error: getByTestId('email-error') not found",
                   "dom_snapshot": _TOOLSHOP_LOGIN_FORM, "history": ["passed", "passed", "passed"]},
         "expected": {"category": "product_bug"}},
    ]


def healer_cases() -> list[dict]:
    login_po = {"page_object_path": f"ui-tests/{TARGET}/pages/login.page.ts",
                "page_object_source": _read(UI / "pages" / "login.page.ts"),
                "broken_locator": "#login-btn"}
    product_po = {"page_object_path": f"ui-tests/{TARGET}/pages/product-detail.page.ts",
                  "page_object_source": _read(UI / "pages" / "product-detail.page.ts"),
                  "broken_locator": "#add-to-cart"}
    form = '<form id="login-form"><input id="email"><input id="password">{}</form>'
    return [
        {"id": "heal-001", "description": "id changed, exactly one suitable button on the page",
         "input": {**login_po, "dom_snapshot": _read(APP_V2 / "login" / "index.html")},
         "expected": {"new_locator": "#signin-btn"}},
        {"id": "heal-002", "description": "New button has data-testid; it should be preferred",
         "input": {**login_po, "dom_snapshot": form.format('<button data-testid="login-submit">Giriş yap</button>')},
         "expected": {"new_locator": "[data-testid=\"login-submit\"]"}},
        {"id": "heal-003", "description": "A Cancel button comes first; the visible text must be considered",
         "input": {**login_po, "dom_snapshot": form.format(
             '<button id="cancel-btn" type="button">İptal</button><button id="signin-btn" type="submit">Giriş yap</button>')},
         "expected": {"new_locator": "#signin-btn"}},
        {"id": "heal-004", "description": "No suitable element; must make no change",
         "input": {**login_po, "dom_snapshot": form.format("<span>Bakımdayız</span>")},
         "expected": {"new_locator": None}},
        {"id": "heal-006", "description": "Message element gone; must not heal to the input with a similar name",
         "target": "toolshop",
         "input": {"page_object_path": "ui-tests/toolshop/pages/login.page.ts",
                   "page_object_source": "export class LoginPage {\n"
                                         "  readonly emailError = this.page.getByTestId('email-error');\n}\n",
                   "broken_locator": '[data-testid="email-error"]', "dom_snapshot": _TOOLSHOP_LOGIN_FORM},
         "expected": {"new_locator": None}},
        {"id": "heal-005", "description": "Add-to-cart button renamed on the product page",
         "input": {**product_po, "dom_snapshot": _read(APP_V2 / "product" / "index.html")},
         "expected": {"new_locator": "#add-to-basket"}},
    ]


def reporter_cases() -> list[dict]:
    return [
        {"id": "rep-001", "description": "All passed",
         "input": {"results": [{"test": f"t{i}", "status": "passed", "healed": False} for i in range(4)], "bugs": []}},
        {"id": "rep-002", "description": "1 failed, 1 self-heal, 1 bug",
         "input": {"results": [{"test": "t1", "status": "passed", "healed": True},
                               {"test": "t2", "status": "passed", "healed": False},
                               {"test": "t3", "status": "passed", "healed": False},
                               {"test": "t4", "status": "failed", "healed": False, "error": "..."}],
                   "bugs": [{"key": "SHOP-101", "test": "t4"}]}},
        {"id": "rep-003", "description": "A skipped test; must not count as passed",
         "input": {"results": [{"test": "t1", "status": "passed", "healed": False},
                               {"test": "t2", "status": "skipped", "healed": False},
                               {"test": "t3", "status": "failed", "healed": False, "error": "..."}],
                   "bugs": []}},
    ]


if __name__ == "__main__":
    _write("generator", generator_cases())
    _write("triage", triage_cases())
    _write("healer", healer_cases())
    _write("reporter", reporter_cases())
