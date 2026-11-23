import type { FullConfig, FullResult, Reporter, TestCase, TestResult } from '@playwright/test/reporter';
import { mkdirSync, writeFileSync } from 'node:fs';
import { join, relative } from 'node:path';
import { mask } from '../mask';

/**
 * Writes a compact summary of every REAL run to output/reports/runs/<target>/<time>.json (settings.json -> paths.run_archive).
 * qa_agents/cli/metrics.py computes flaky tests, pass rate and duration trend from this archive.
 *
 * Why a separate archive: the JSON/HTML report is overwritten on every run (--list included) and keeps no history.
 * `--list` and fully skipped runs are not archived.
 */
const SCHEMA_VERSION = 'aqd-run/v1';
const ERROR_LINES = 3;

interface Attempt {
  status: TestResult['status'];
  ms: number;
  retry: number;
  error: string;
}

interface TestEntry {
  id: string;
  project: string;
  file: string;
  title: string;
  tags: string[];
  outcome: ReturnType<TestCase['outcome']>;
  attempts: Attempt[];
  findings: string[];
}

const ANSI = new RegExp(String.fromCharCode(27) + '\\[[0-9;]*m', 'g');

function shortError(message: string | undefined): string {
  const lines = (message ?? '').replace(ANSI, '').split('\n').filter(Boolean).slice(0, ERROR_LINES);
  return mask(lines.join(' | ')).slice(0, 400);
}

export default class RunArchiveReporter implements Reporter {
  private config!: FullConfig;
  private readonly tests = new Map<string, TestEntry>();
  private executed = false;
  private startedAt = new Date();

  onBegin(config: FullConfig): void {
    this.config = config;
    this.startedAt = new Date();
  }

  onTestEnd(test: TestCase, result: TestResult): void {
    if (result.status !== 'skipped') this.executed = true;
    const project = test.parent.project()?.name ?? '';
    const file = relative(this.config.rootDir, test.location.file).replace(/\\/g, '/');
    const id = `${project}|${file}|${test.titlePath().slice(1).join(' > ')}`;
    const entry = this.tests.get(id) ?? {
      id,
      project,
      file,
      title: test.title,
      tags: test.tags,
      outcome: test.outcome(),
      attempts: [],
      findings: [],
    };
    entry.attempts.push({
      status: result.status,
      ms: result.duration,
      retry: result.retry,
      error: result.status === 'passed' || result.status === 'skipped' ? '' : shortError(result.error?.message),
    });
    entry.findings = test.annotations.filter((a) => a.type === 'finding').map((a) => mask(a.description ?? ''));
    entry.outcome = test.outcome(); // expected | unexpected | flaky | skipped
    this.tests.set(id, entry);
  }

  onEnd(result: FullResult): void {
    if (!this.executed) return;
    const dir = process.env.QA_RUN_ARCHIVE_DIR;
    if (!dir) throw new Error('QA_RUN_ARCHIVE_DIR is not set; run the tests through playwright.config.ts');
    mkdirSync(dir, { recursive: true });
    const runId = process.env.QA_RUN_ID ?? this.startedAt.toISOString().replace(/[-:]/g, '').slice(0, 15);
    const body = {
      schemaVersion: SCHEMA_VERSION,
      producer: 'run-archive-reporter',
      generatedAt: new Date().toISOString(),
      target: process.env.QA_TARGET ?? 'default',
      runId,
      // pipeline: agent pipeline rounds (code changes between them, excluded from flaky metrics) | direct: CI/manual run
      source: process.env.QA_RUN_SOURCE ?? 'direct',
      startedAt: this.startedAt.toISOString(),
      durationMs: result.duration,
      status: result.status,
      ci: process.env.CI === 'true',
      tests: [...this.tests.values()],
    };
    writeFileSync(join(dir, `${runId}.json`), JSON.stringify(body, null, 2));
  }

  printsToStdio(): boolean {
    return false;
  }
}
