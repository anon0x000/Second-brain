import { test, expect } from "@playwright/test";
import path from "path";
import fs from "fs";

const OUT = path.join(process.cwd(), "e2e/screenshots");
fs.mkdirSync(OUT, { recursive: true });

test.setTimeout(60000);

/**
 * Auth flow smoke tests. Set TEST_EMAIL and TEST_PASSWORD in your
 * environment or a .env.test file before running these tests.
 */
test("signup flow", async ({ page }) => {
  const email = process.env.TEST_EMAIL ?? "test@example.com";
  const password = process.env.TEST_PASSWORD ?? "testpassword123";

  await page.goto("/signup");
  await page.waitForSelector('button[type="submit"]');

  await page.fill('[placeholder="Ada Lovelace"]', "Test User");
  await page.fill('[placeholder="you@example.com"]', email);
  await page.fill('[placeholder="Min. 8 characters"]', password);
  await page.screenshot({ path: `${OUT}/auth-01-signup-filled.png` });

  await page.click('button[type="submit"]');
  await page.waitForTimeout(4000);
  await page.screenshot({ path: `${OUT}/auth-02-signup-result.png` });
});

test("login flow", async ({ page }) => {
  const email = process.env.TEST_EMAIL ?? "test@example.com";
  const password = process.env.TEST_PASSWORD ?? "testpassword123";

  await page.goto("/login");
  await page.waitForSelector('button[type="submit"]');

  await page.fill('[placeholder="you@example.com"]', email);
  await page.fill('[placeholder="••••••••"]', password);
  await page.screenshot({ path: `${OUT}/auth-03-login-filled.png` });

  await page.click('button[type="submit"]');
  await page.waitForTimeout(5000);
  await page.screenshot({ path: `${OUT}/auth-04-login-result.png` });
  console.log("Final URL:", page.url());
});
