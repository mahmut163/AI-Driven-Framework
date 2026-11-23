# AGENTS.md — project rules for AI coding assistants

These rules apply to **every AI tool** working in this repo (Claude Code, Copilot, Cursor, etc.) and to the
project's own agents. The detailed guide for people is `CONTRIBUTING.md` (in Turkish).

## Project

Playwright (TypeScript) test framework + a Python agent pipeline:
test generator → runner → rule-based classification → triage agent → self-heal / bug + evidence → report.
Agent quality is measured with `evals/`. The single source of settings is `config/settings.json`.
Code, test titles, logs and reports are in English; the team docs (README, CONTRIBUTING) are in Turkish.

## Hard rules

1. **Never touch human-written code automatically.** Agents write only to the `output/workspace/` copy and only inside
   the folders in `allowed_write_paths`. Code reaches the repo only via `--promote` + human approval + `git diff`.
2. **Classify first, fix second.** Order: environment → test data → locator → app bug
   (`qa_agents/core/failure_rules.py`). No self-heal and no bug for environment or data problems.
3. **Self-heal only for a broken locator**, and only when the new locator matches **exactly one visible
   element**. Exactly one line changes. Auth, backend, data, permission or assertion failures are never "fixed".
4. **AI verdicts cannot override rules.** The triage agent may refine a verdict, but it cannot say
   "locator changed" when the rule did not say "locator". Verdicts below the confidence threshold go to a human.
5. **Bugs need evidence.** Every new bug comes with trace, screenshot, video and error context under
   `output/reports/evidence/<target>/<BUG>/`. Never a second bug for the same root cause.
6. **Secrets are never written anywhere.** Traces, reports, bugs, evidence and logs go through `qa_agents/core/mask.py` /
   `test-support/shared/mask.ts`. A test that logs a password/token/cookie is rejected by the quality gate.
7. **Every machine output carries a stamp:** `schemaVersion`, `producer`, `generatedAt` (`qa_agents/core/contracts.py`).

## Test writing rules (people and agents)

- Selector priority: `getByTestId` (if present) → `#id` → `getByRole` / `getByLabel` → meaningful text.
  No XPath, `nth(...)` or CSS classes.
- Locators are one-line `readonly` fields in page objects; tests hold no locators or literal values.
- Forbidden: `test.only`, `waitForTimeout`, `page.pause()`, `TODO`/placeholders, a bare `body` visibility
  check, `as any`, logging secrets. (`qa_agents/core/quality_gates.py` rejects these automatically.)
- Tests are independent and run fully parallel. Toolshop has no shared session: a test that needs a login uses its own
  account (`signedInCustomer`). Targets with `shared_session: true` (shopdemo) log in via `setup/auth.setup.ts`.
- **What a test checks goes through the UI; its set-up goes through the API** (`test-support/<target>/api/`, data fixtures
  such as `newCustomer`). The login module always types email and password into the form; only the accounts it
  needs of its own are registered through the API. A failed set-up call reads "Test data setup failed" and is
  classified as test data / environment, never as a product bug.
- Every `describe` is tagged `@regression`; critical-path tests also get `@smoke`.
- Test titles are English sentences describing behaviour. Expected UI text comes from `data/messages.ts`
  (in whatever language the application uses).
- Every automated test has a manual scenario with the same title: `test-design/<target>/scenarios/<ID>.json` (source) +
  generated `<ID>.md`. Edit the JSON, then `npm run scenarios`; never edit the `.md`.
- JS errors and 5xx responses on the page do not fail a test; they go to the report as "findings"
  (`ui-tests/shared/test-base.ts`).

## REST API tests

- `api-tests/<target>/specs` holds hand-written API tests (Playwright `request`, project `api`, `npm run test:<target>:api`).
- They import test data from `test-support/<target>/data`; never hard-code values or use the shared demo accounts.
- The generator agent does not write or read them; their stories live in `test-design/<target>/stories/api/`.

## Before / after a change

```bash
npm run test:framework   # framework unit tests
npm run scenarios:check      # scenarios valid, .md up to date, 1:1 with the tests
npm run check                          # TypeScript + ESLint + Prettier
npm run evals                        # for prompt / agent changes: before and after
```

When adding a target, page or component, see `CONTRIBUTING.md` → "Yeni sayfa / component eklerken".
