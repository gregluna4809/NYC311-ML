import { test, expect, type Page } from "@playwright/test";
import { randomUUID } from "node:crypto";

test("a rejected session never renders analytics or follows external redirects", async ({
  page,
}) => {
  let calls = 0;
  await page.route("**/analytics/**", (route) => {
    calls++;
    return route.abort();
  });
  await page.route("**/auth/me", (route) =>
    route.fulfill({ status: 401, json: {} }),
  );
  await page.goto("/overview");
  await expect(
    page.getByRole("heading", { name: "Welcome back" }),
  ).toBeVisible();
  expect(calls).toBe(0);
  await page.goto("/login?next=https://example.org");
  await page.route("**/auth/login", (route) =>
    route.fulfill({
      json: {
        id: 1,
        name: "Guest",
        role: "Analyst",
        expires_at: new Date(Date.now() + 1500).toISOString(),
      },
    }),
  );
  await signIn(page, "reader@example.org", randomUUID());
  await expect(page).toHaveURL(/\/overview$/);
  await expect(page.getByText(/Your session ended/)).toBeVisible();
});

async function signIn(page: Page, email: string, password: string) {
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password", { exact: true }).fill(password);
  await page.getByRole("button", { name: "Sign in" }).click();
}
async function setPassword(page: Page, password: string) {
  await page.getByLabel("New password").fill(password);
  await page.getByLabel("Confirm password").fill(password);
}

if (process.env.NYC311_E2E_PASSWORD) {
  test("real administrator invites an analyst who signs in and recovers access", async ({
    page,
    browser,
  }) => {
    const email = randomUUID() + "@example.org";
    const password = randomUUID();
    await page.goto("/admin/users");
    await signIn(page, "owner@example.org", randomUUID());
    await expect(page.getByRole("alert")).toContainText(
      "Incorrect email or password",
    );
    await signIn(page, "owner@example.org", process.env.NYC311_E2E_PASSWORD!);
    await expect(page).toHaveURL(/\/admin\/users$/);
    await page.getByLabel("Email").fill(email);
    await page.getByRole("button", { name: "Create invitation" }).click();
    const reader = await browser.newPage({
      viewport: { width: 375, height: 800 },
    });
    const link = page.getByLabel("Private link");
    await reader.goto(await link.inputValue());
    await expect(reader).toHaveURL(/\/accept$/);
    await reader.getByLabel("Display name").fill("Reader");
    await setPassword(reader, password);
    await reader.getByRole("button", { name: "Accept invitation" }).click();
    await expect(reader.getByText(/Account activated/)).toBeVisible();
    await reader.goto(new URL("/explore", page.url()).href);
    await signIn(reader, email, password);
    await expect(reader).toHaveURL(/\/explore$/);
    await expect(reader.getByText("QUEENS")).toBeVisible();
    await reader.getByRole("button", { name: "Menu" }).click();
    await expect(reader.getByRole("link", { name: "Users" })).toHaveCount(0);
    await reader.getByRole("link", { name: /Account/ }).click();
    await expect(reader.getByText(email)).toBeVisible();
    await page.getByText("Dismiss").click();
    await page.getByText("Refresh users").click();
    await page
      .locator(".person")
      .filter({ hasText: email })
      .getByText("Reset link")
      .click();
    const recovery = await browser.newPage();
    await recovery.goto(await link.inputValue());
    const replacement = randomUUID();
    await setPassword(recovery, replacement);
    await recovery.getByRole("button", { name: "Reset password" }).click();
    await expect(recovery.getByText(/Password updated/)).toBeVisible();
    await reader.reload();
    await expect(reader).toHaveURL(/\/login$/);
    await signIn(reader, email, replacement);
    await expect(reader).toHaveURL(/\/account$/);
    await reader.getByRole("button", { name: "Menu" }).click();
    await reader.getByText("Sign out").click();
    await expect(reader).toHaveURL(/\/login$/);
    await reader.close();
    await recovery.close();
  });
}

test("keyboard users can reveal a password and retry a failed login", async ({
  page,
}) => {
  let attempts = 0;
  await page.route("**/auth/me", (route) =>
    route.fulfill({ status: 401, json: {} }),
  );
  await page.route("**/auth/login", (route) =>
    ++attempts === 1
      ? route.fulfill({
          status: 401,
          json: { detail: "Incorrect email or password." },
        })
      : route.fulfill({
          json: {
            id: 5,
            name: "Reader",
            email: "reader@example.org",
            role: "Analyst",
            expires_at: new Date(Date.now() + 3600000).toISOString(),
          },
        }),
  );
  await page.goto("/account");
  await expect(page).toHaveTitle("Sign in · NYC311 Analytics");
  await expect(page.getByText(/signed out/i)).toHaveCount(0);
  await page.getByLabel("Email").fill("reader@example.org");
  const password = page.getByLabel("Password", { exact: true });
  await password.fill(randomUUID());
  await password.press("Tab");
  await expect(
    page.getByRole("button", { name: "Show password" }),
  ).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(password).toHaveAttribute("type", "text");
  await page.getByRole("button", { name: "Hide password" }).press("Space");
  await expect(password).toHaveAttribute("type", "password");
  expect(attempts).toBe(0);
  await password.press("Enter");
  await expect(page.getByRole("alert")).toContainText(
    "Incorrect email or password.",
  );
  await password.fill(randomUUID());
  await password.press("Enter");
  await expect(page).toHaveURL(/\/account$/);
  await expect(page.getByText("reader@example.org")).toBeVisible();
});
