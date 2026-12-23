import { expect, test } from "@playwright/test";

test.beforeEach(async ({ page }) => {
  await page.route("**/auth/me", (route) =>
    route.fulfill({
      json: {
        id: 22,
        email: "test@example.org",
        name: "Test",
        role: "Analyst",
        expires_at: new Date(Date.now() + 3600000).toISOString(),
      },
    }),
  );
});

const boroughs = [{ borough: "QUEENS", count: 17 }];

test("mobile navigation, refresh and independent section recovery", async ({
  page,
}) => {
  await page.setViewportSize({ width: 375, height: 800 });
  let unavailable = true;
  await page.route("**/analytics/**", (route) => route.fulfill({ json: [] }));
  await page.route("**/analytics/boroughs", (route) =>
    route.fulfill({ json: boroughs }),
  );
  await page.route("**/analytics/agencies", (route) =>
    unavailable
      ? route.fulfill({ status: 503 })
      : route.fulfill({ json: [{ agency: "DOT", count: 7 }] }),
  );
  await page.goto("/");
  await expect(page).toHaveURL(/\/overview$/);
  await page.getByRole("button", { name: "Menu" }).press("Enter");
  await page.locator("nav").getByText("Explore").press("Enter");
  await expect(page.locator("nav")).toBeHidden();
  await expect(page.getByText("No complaint types available.")).toBeVisible();
  await expect(page.getByRole("alert")).toContainText("agencies");
  await page.getByRole("button", { name: "Table" }).click();
  await expect(page.getByRole("table")).toContainText("QUEENS");
  unavailable = false;
  await page.getByText("Retry").click();
  await expect(page.getByText("DOT")).toBeVisible();
  await expect(page.getByRole("table")).toBeVisible();
  await page.reload();
  await expect(page.getByText("QUEENS")).toBeVisible();
});

test("prediction follows complaint type and day, and edits invalidate results", async ({
  page,
}) => {
  await page.route("**/analytics/boroughs", (route) =>
    route.fulfill({ json: boroughs }),
  );
  await page.route("**/metadata/complaint-types", (route) =>
    route.fulfill({
      json: [
        { complaint_type: "Noise", agencies: ["NYPD", "DEP"] },
        { complaint_type: "Street", agencies: ["DOT"] },
      ],
    }),
  );
  await page.route("**/predict", (route) =>
    route.fulfill({
      json: {
        predicted_category: "Same Day",
        confidence: 0.81,
        model: "Test",
      },
    }),
  );
  await page.goto("/predictions");
  await page.getByLabel("Complaint type").selectOption("Street");
  await expect(page.getByLabel("Agency")).toHaveValue("DOT");
  for (const day of ["Monday", "Sunday"]) {
    await page.getByLabel("Day of week").selectOption(day);
    await expect(page.getByText(/Model probability/)).toHaveCount(0);
    const sent = page.waitForRequest(
      (r) => r.url().endsWith("/predict") && r.method() === "POST",
    );
    await page.getByRole("button", { name: "Predict" }).click();
    expect((await sent).postDataJSON()).toMatchObject({
      agency: "DOT",
      complaint_type: "Street",
      weekend_flag: day === "Sunday",
    });
    await expect(page.getByText(/Model probability/)).toContainText("81.0%");
  }
});
