import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { test, type Page } from '@playwright/test';

/**
 * Screen inventory: everything a screen offers the user (headings, fields with their labels and choices, buttons,
 * links, help texts, test ids), written as JSON so a run can be compared with the reviewed baseline
 * (python -m qa_agents.cli.inventory diff <target>). Deterministic: no LLM, no judgement, the same page gives the
 * same file. Texts that change from visitor to visitor (product names, prices, greetings) are not collected:
 * only structure and static texts, so a difference means the screen itself changed.
 */
export interface ScreenOptions {
  /** CSS selector of the screen's root. Default: the routed component (the element after <router-outlet>). */
  root?: string;
  /** CSS selectors of parts whose content belongs to the shared site's data (product lists, brand lists, ...). */
  volatile?: string[];
}

export interface InventoryItem {
  key: string;
  kind: 'heading' | 'column' | 'field' | 'button' | 'link' | 'text' | 'element';
  [property: string]: unknown;
}

export async function captureInventory(page: Page, screen: string, options: ScreenOptions = {}): Promise<void> {
  const dir = process.env.QA_INVENTORY_DIR;
  if (!dir) throw new Error('QA_INVENTORY_DIR is not set: run the inventory with --layer=inventory');
  const testId = String(test.info().project.use.testIdAttribute ?? 'data-testid');
  const items = await page.evaluate(collect, { root: options.root ?? null, volatile: options.volatile ?? [], testId });
  const url = new URL(page.url());
  const doc = {
    schemaVersion: 'aqd-inventory/v1',
    producer: 'inventory',
    generatedAt: new Date().toISOString(),
    target: process.env.QA_TARGET,
    screen,
    path: withoutIds(url.pathname + url.hash),
    items,
  };
  mkdirSync(dir, { recursive: true });
  writeFileSync(join(dir, `${screen}.json`), `${JSON.stringify(doc, null, 2)}\n`, 'utf-8');
}

/** Record ids (26-character ULIDs on the Toolshop) change with every data reset: replaced by ':id'. */
function withoutIds(text: string): string {
  return text.replace(/\b[0-9A-Za-z]{26}\b/g, ':id');
}

/** Runs in the browser: must not use anything from this module's scope. */
function collect({ root, volatile, testId }: { root: string | null; volatile: string[]; testId: string }) {
  const base = root ? document.querySelector(root) : document.querySelector('router-outlet')?.nextElementSibling;
  if (!base) throw new Error(`Inventory: no screen root (${root ?? 'element after <router-outlet>'})`);
  const clean = (text: string | null | undefined) => (text ?? '').replace(/\s+/g, ' ').trim();
  const noIds = (text: string) => text.replace(/\b[0-9A-Za-z]{26}\b/g, ':id');
  const skip = (el: Element) => volatile.some((selector) => el.closest(selector));
  const shown = (el: Element) => (el as HTMLElement).getClientRects().length > 0;
  const nameOf = (el: Element) => {
    const labelled = el.getAttribute('aria-labelledby');
    const labels = 'labels' in el ? [...((el as HTMLInputElement).labels ?? [])].map((l) => l.textContent) : [];
    return clean(
      el.getAttribute('aria-label') ||
        labels.join(' ') ||
        (labelled
          ? labelled
              .split(' ')
              .map((id) => document.getElementById(id)?.textContent)
              .join(' ')
          : '') ||
        el.getAttribute('title'),
    );
  };
  const items: Record<string, unknown>[] = [];
  const keys = new Set<string>();
  const taken = new Set<Element>();
  const add = (el: Element, item: Record<string, unknown>) => {
    taken.add(el);
    let key = String(item.key);
    for (let n = 2; keys.has(key); n++) key = `${item.key}#${n}`;
    keys.add(key);
    items.push(Object.fromEntries(Object.entries({ ...item, key }).filter(([, v]) => v !== undefined && v !== '')));
  };
  const candidates = (selector: string) => [...base.querySelectorAll(selector)].filter((el) => shown(el) && !skip(el));

  for (const el of candidates('h1, h2, h3, h4, h5, h6')) {
    const text = clean(el.textContent);
    add(el, { key: `heading:${text}`, kind: 'heading', level: Number(el.tagName[1]), text });
  }
  for (const el of candidates('thead th')) {
    const text = clean(el.textContent);
    add(el, { key: `column:${text || '(empty)'}`, kind: 'column', text });
  }
  const buttonTypes = ['submit', 'button', 'reset', 'image'];
  for (const el of candidates('input:not([type=hidden]), select, textarea')) {
    const input = el as HTMLInputElement;
    if (buttonTypes.includes(input.type)) continue;
    const id = el.getAttribute(testId);
    const options = el instanceof HTMLSelectElement ? [...el.options].map((o) => clean(o.textContent)) : undefined;
    add(el, {
      key: `field:${id || input.id || input.name || nameOf(el)}`,
      kind: 'field',
      testId: id ?? undefined,
      type: input.type,
      label: nameOf(el),
      placeholder: input.placeholder || undefined,
      required: input.required || el.getAttribute('aria-required') === 'true' || undefined,
      maxLength: input.maxLength > 0 ? input.maxLength : undefined,
      // Long lists (countries) are kept as a count: their content is data, their size is structure.
      options: options && options.length <= 40 ? options : undefined,
      optionCount: options && options.length > 40 ? options.length : undefined,
    });
  }
  for (const el of candidates('button, input[type=submit], input[type=button], [role=button], a.btn')) {
    if (taken.has(el)) continue;
    const id = el.getAttribute(testId);
    const text = clean(
      (el as HTMLInputElement).value && el.tagName === 'INPUT' ? (el as HTMLInputElement).value : el.textContent,
    );
    const name = nameOf(el);
    // A button without text or accessible name is read as just "button" by a screen reader: flagged for the report.
    const unnamed = !text && !name;
    add(el, {
      key: `button:${id || text || name || `unnamed ${el.tagName.toLowerCase()}.${el.className.split(' ').join('.')}`}`,
      kind: 'button',
      testId: id ?? undefined,
      text,
      name: name || undefined,
      unnamed: unnamed || undefined,
      disabled: (el as HTMLButtonElement).disabled || el.getAttribute('aria-disabled') === 'true' || undefined,
    });
  }
  for (const el of candidates('a[href]')) {
    if (taken.has(el)) continue;
    const id = el.getAttribute(testId);
    const text = clean(el.textContent);
    add(el, {
      key: `link:${id || text}`,
      kind: 'link',
      testId: id ?? undefined,
      text,
      href: noIds(el.getAttribute('href') ?? ''),
    });
  }
  for (const el of candidates('small, .form-text, .text-muted')) {
    if (taken.has(el)) continue;
    const text = clean(el.textContent);
    if (!text || text.length > 300) continue;
    const id = el.getAttribute(testId);
    add(el, { key: `text:${id || text.slice(0, 60)}`, kind: 'text', testId: id ?? undefined, text });
  }
  for (const el of candidates(`[${testId}]`)) {
    if (taken.has(el)) continue;
    // Only the id and the tag: the text of a test-id element is usually data (names, prices, counts).
    add(el, {
      key: `element:${el.getAttribute(testId)}`,
      kind: 'element',
      testId: el.getAttribute(testId),
      tag: el.tagName.toLowerCase(),
    });
  }
  return items;
}
