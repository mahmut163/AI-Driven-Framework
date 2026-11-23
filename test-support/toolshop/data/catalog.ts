export interface Specification {
  name: string;
  /** Value and unit as the page shows them together, e.g. '200mm', '2years'. */
  text: string;
}

export interface Product {
  name: string;
  price: number;
  category?: string;
  brand?: string;
  co2Rating?: string;
  /** Rentals are priced per hour and get a discount together with a bought product (rules.rentalComboDiscountPercent). */
  isRental?: boolean;
  specifications?: Specification[];
}

/** Products used in tests (the site's seed data). Ids change when the site resets, so tests use names. */
export const products = {
  clawHammer: { name: 'Claw Hammer', price: 11.48, co2Rating: 'D' },
  /** An eco-friendly product (CO2 rating B). */
  safetyGoggles: { name: 'Safety Goggles', price: 24.26, co2Rating: 'B' },
  /** A rental (Rentals category). */
  excavator: { name: 'Excavator', price: 136.5, isRental: true },
  thorHammer: { name: 'Thor Hammer', price: 11.14 },
  combinationPliers: {
    name: 'Combination Pliers',
    price: 14.15,
    category: 'Pliers',
    brand: 'ForgeFlex Tools',
    co2Rating: 'D',
    specifications: [
      { name: 'Handle Material', text: 'Bi-component' },
      { name: 'Length', text: '200mm' },
      { name: 'Material', text: 'Chrome Vanadium Steel' },
      { name: 'Warranty', text: '2years' },
      { name: 'Weight', text: '340g' },
    ],
  },
  /** Seeded as out of stock. */
  longNosePliers: { name: 'Long Nose Pliers', price: 14.24, category: 'Pliers' },
  pliers: { name: 'Pliers', price: 12.01 },
  boltCutters: { name: 'Bolt Cutters', price: 48.41 },
  slipJointPliers: { name: 'Slip Joint Pliers', price: 9.17 },
} satisfies Record<string, Product>;

/** Specification rows the two compared pliers share / differ in (see products.combinationPliers). */
export const comparedPliers = {
  sameSpecifications: ['Handle Material', 'Material', 'Warranty'],
  differentSpecifications: ['Length', 'Weight'],
};

/** Search test term: returns several products (Claw Hammer, ... with Shock Reduction Grip, ...). */
export const searchTerms = { clawHammer: 'Claw Hammer', pliers: 'pliers', tooShort: 'pl', noMatch: 'e2e-no-such-tool' };

/**
 * Labels of the catalog's filters. Lists and counts (which products a filter shows, how many pages) are NOT kept
 * here: the public site is shared, other visitors add products and change categories, and the data resets every
 * hour. Tests read them from the API at run time (ToolshopApi.listing / searchNames).
 */
export const catalog = {
  pliersCategory: { label: 'Pliers' },
  handTools: {
    label: 'Hand Tools',
    subcategories: ['Hammer', 'Hand Saw', 'Wrench', 'Screwdriver', 'Pliers', 'Chisels', 'Measures'],
  },
  /** The smaller brand: all its products fit on one page. */
  smallBrand: { label: 'MightyCraft Hardware' },
  ecoFilterLabel: 'Show only eco-friendly products',
};

/** A product id that does not exist (ids are 26-character ULIDs). */
export const unknownProductId = '01AAAAAAAAAAAAAAAAAAAAAAAA';
