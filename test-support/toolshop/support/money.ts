/** 22.96 -> "$22.96" (the format the site shows). */
export function formatPrice(amount: number): string {
  return `$${amount.toFixed(2)}`;
}

/** 22.96 -> "$ 22.96": the invoice details page puts a space after the dollar sign. */
export function formatInvoiceAmount(amount: number): string {
  return `$ ${amount.toFixed(2)}`;
}

/** Rounds to whole cents the way the site displays amounts (half up). */
export function roundCents(amount: number): number {
  return Math.round((amount + Number.EPSILON) * 100) / 100;
}

/** A percentage discount on an amount, as the cart computes it: { discount, total } in whole cents. */
export function applyDiscount(amount: number, percent: number): { discount: number; total: number } {
  const discount = (amount * percent) / 100;
  return { discount: roundCents(discount), total: roundCents(amount - discount) };
}

/** Unit price x quantity without rounding errors: lineTotal(11.48, 2) -> 22.96 */
export function lineTotal(unitPrice: number, quantity: number): number {
  return Math.round(unitPrice * 100 * quantity) / 100;
}
