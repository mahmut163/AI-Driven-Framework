// ESLint configuration (flat config). Run: npm run lint
import js from '@eslint/js';
import tseslint from 'typescript-eslint';
import playwright from 'eslint-plugin-playwright';

export default tseslint.config(
  {
    ignores: ['node_modules/', 'output/', 'app/'],
  },
  js.configs.recommended,
  ...tseslint.configs.recommended,
  {
    // The Node launcher (test-support/run.mjs) runs outside the browser and the test runner.
    files: ['test-support/**/*.mjs'],
    languageOptions: { globals: { process: 'readonly', console: 'readonly' } },
  },
  {
    files: ['ui-tests/**/*.ts', 'api-tests/**/*.ts', 'test-support/**/*.ts'],
    ...playwright.configs['flat/recommended'],
    rules: {
      ...playwright.configs['flat/recommended'].rules,
      // No fixed waits or focused tests in tests.
      'playwright/no-wait-for-timeout': 'error',
      'playwright/no-focused-test': 'error',
      'playwright/no-page-pause': 'error',
      // Locators live in page objects; tests never use raw page.locator.
      'playwright/no-raw-locators': 'error',
    },
  },
  {
    // Page objects and components exist to define locators.
    files: ['ui-tests/**/pages/**/*.ts', 'ui-tests/**/components/**/*.ts', 'ui-tests/shared/**/*.ts'],
    rules: { 'playwright/no-raw-locators': 'off' },
  },
  {
    // Session setup is a preparation step, not a test.
    files: ['ui-tests/**/setup/*.setup.ts'],
    rules: { 'playwright/expect-expect': 'off' },
  },
);
