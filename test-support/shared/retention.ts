import { readdirSync, rmSync, statSync } from 'node:fs';
import { join } from 'node:path';

/** Run folder name: YYYYMMDD-HHMMSS-<pid> (created by playwright.config.ts). */
const RUN_DIR = /^\d{8}-\d{6}-\d+$/;

export function newRunId(now = new Date()): string {
  const p2 = (n: number) => String(n).padStart(2, '0');
  const date = `${now.getFullYear()}${p2(now.getMonth() + 1)}${p2(now.getDate())}`;
  const time = `${p2(now.getHours())}${p2(now.getMinutes())}${p2(now.getSeconds())}`;
  return `${date}-${time}-${process.pid}`;
}

/**
 * Keeps the newest `keep` run folders under `root` and deletes the rest.
 * Never touches folders younger than `minAgeMs`: another run may be writing there. Errors never stop the run.
 */
export function pruneRuns(root: string, keep: number, minAgeMs: number): number {
  let runs: string[];
  try {
    runs = readdirSync(root, { withFileTypes: true })
      .filter((d) => d.isDirectory() && RUN_DIR.test(d.name))
      .map((d) => d.name)
      .sort()
      .reverse(); // names start with a timestamp: newest first
  } catch {
    return 0; // folder does not exist yet
  }
  let removed = 0;
  for (const name of runs.slice(keep)) {
    const dir = join(root, name);
    try {
      if (Date.now() - statSync(dir).mtimeMs < minAgeMs) continue;
      rmSync(dir, { recursive: true, force: true });
      removed++;
    } catch {
      // locked file etc.: retried on the next run
    }
  }
  return removed;
}
