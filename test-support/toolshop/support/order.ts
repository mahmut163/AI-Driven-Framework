/** Is the list in ascending order? Names are compared like the site's database does: case-insensitive. */
export function isAscending(values: readonly (string | number)[]): boolean {
  return values.every((value, i) => i === 0 || compare(values[i - 1], value) <= 0);
}

export function isDescending(values: readonly (string | number)[]): boolean {
  return values.every((value, i) => i === 0 || compare(values[i - 1], value) >= 0);
}

function compare(a: string | number, b: string | number): number {
  return typeof a === 'number' && typeof b === 'number'
    ? a - b
    : String(a).localeCompare(String(b), 'en', { sensitivity: 'base' });
}
