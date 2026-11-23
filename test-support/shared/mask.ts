/**
 * Secret masking (same patterns as qa_agents/core/mask.py).
 * Every text that goes to a report, an attachment or the console passes through here.
 */
const PATTERNS: Array<[RegExp, string]> = [
  [/\b(Bearer\s+)[A-Za-z0-9._~+/=-]+/gi, '$1***'],
  [/\b(password|passwd|pwd|token|secret|authorization|cookie|session|api[_-]?key)\b(\s*[:=]\s*)\S+/gi, '$1$2***'],
  [/\beyJ[A-Za-z0-9._-]{10,}/g, '***'],
];

export function mask(value: unknown): string {
  let text = String(value ?? '');
  for (const [pattern, replacement] of PATTERNS) {
    text = text.replace(pattern, replacement);
  }
  return text;
}
