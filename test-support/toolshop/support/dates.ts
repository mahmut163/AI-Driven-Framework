/** ISO date (YYYY-MM-DD) of the day `years` years and `extraDays` days before today. */
export function isoDateYearsAgo(years: number, extraDays = 0): string {
  const date = new Date();
  date.setFullYear(date.getFullYear() - years);
  date.setDate(date.getDate() - extraDays);
  return date.toISOString().slice(0, 10);
}

/** A card expiry date (MM/YYYY) `months` months from today: 0 = this month, 1 = next month, -1 = last month. */
export function cardExpiry(months: number, today: Date = new Date()): string {
  const date = new Date(today.getFullYear(), today.getMonth() + months, 1);
  return `${String(date.getMonth() + 1).padStart(2, '0')}/${date.getFullYear()}`;
}
