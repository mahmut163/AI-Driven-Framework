const TRY_FORMAT = new Intl.NumberFormat('tr-TR', { maximumFractionDigits: 0 });

/** 2160 -> "2.160 TL" (the format the app shows). */
export function formatPrice(amount: number): string {
  return `${TRY_FORMAT.format(amount)} TL`;
}

/** Rounds a percentage discount to whole TL: percentOf(2400, 0.1) -> 240. */
export function percentOf(amount: number, rate: number): number {
  return Math.round(amount * rate);
}
