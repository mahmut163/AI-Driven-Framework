/** A text of exactly `length` characters that starts with `prefix` (padded with 'x', cut if too long). */
export function textOfLength(length: number, prefix = 'e2e '): string {
  return prefix.padEnd(length, 'x').slice(0, length);
}

/** The same text with upper and lower case letters swapped ('Qa7!x' -> 'qA7!X'). */
export function swapCase(text: string): string {
  return [...text].map((c) => (c === c.toUpperCase() ? c.toLowerCase() : c.toUpperCase())).join('');
}
