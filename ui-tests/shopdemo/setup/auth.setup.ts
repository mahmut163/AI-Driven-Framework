import { test as setup, expect } from '../fixtures';
import { authStatePath } from '../../shared/test-base';
import { users } from '@test-support/shopdemo/data/users';

/**
 * Logs in once at the start of the run and saves the session; tests that need a login start with it.
 * The tags keep this step from being skipped in --grep subsets too (smoke/regression).
 */
setup('standard user session is prepared', { tag: ['@smoke', '@regression'] }, async ({ page, loginPage }) => {
  await loginPage.open();
  await loginPage.loginAs(users.standard);
  await expect(page).toHaveURL(/\/products\//);
  await page.context().storageState({ path: authStatePath() });
});
