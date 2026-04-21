/**
 * Playwright auth setup — logs in once, saves session to e2e/.auth/user.json.
 * All tests that depend on this project reuse the cookie without re-logging in.
 */
import { test as setup, expect } from "@playwright/test";
import path from "path";

export const AUTH_FILE = path.join(process.cwd(), "e2e/.auth/user.json");

/**
 * Logs in once and saves the session to e2e/.auth/user.json.
 * All dependent test projects reuse the session without re-logging in.
 *
 * Set credentials in your environment or a .env.test file:
 *   TEST_EMAIL=you@example.com
 *   TEST_PASSWORD=yourpassword
 */
setup("authenticate", async ({ page }) => {
  const email = process.env.TEST_EMAIL;
  const password = process.env.TEST_PASSWORD;

  if (!email || !password) {
    throw new Error(
      "TEST_EMAIL and TEST_PASSWORD must be set.\n" +
      "Copy .env.test.example → .env.test and fill in your credentials."
    );
  }

  await page.goto("/login");
  await page.waitForSelector('button[type="submit"]');

  await page.fill('[placeholder="you@example.com"]', email);
  await page.fill('[placeholder="••••••••"]', password);
  await page.click('button[type="submit"]');

  await page.waitForURL("**/brain", { timeout: 15000 });
  expect(page.url()).toContain("/brain");

  await page.context().storageState({ path: AUTH_FILE });
});
