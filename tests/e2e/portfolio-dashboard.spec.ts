import { expect, test } from "playwright/test";

test("renders hero, decision support, positions workspace, and system strip", async ({ page }) => {
  await page.route("**/api/refresh", async (route) => {
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({
        account: {
          brokerId: "ibkr",
          accountId: "DU1234567",
          displayName: "Interactive Brokers",
          authStatus: "authenticated",
          lastSyncedAt: "2026-06-05T09:30:00.000Z",
        },
        balances: {
          brokerId: "ibkr",
          accountId: "DU1234567",
          netLiquidation: 150000,
          cash: 25000,
          buyingPower: 50000,
          currency: "USD",
          updatedAt: "2026-06-05T09:30:00.000Z",
        },
        positions: [
          {
            brokerId: "ibkr",
            accountId: "DU1234567",
            symbol: "AAPL",
            quantity: 25,
            marketValue: 5050,
            currency: "USD",
            updatedAt: "2026-06-05T09:30:00.000Z",
          },
          {
            brokerId: "ibkr",
            accountId: "DU1234567",
            symbol: "MSFT",
            quantity: 10,
            marketValue: 4300,
            currency: "USD",
            updatedAt: "2026-06-05T09:30:00.000Z",
          },
        ],
      }),
    });
  });

  await page.goto("/");
  await page.getByRole("button", { name: "Refresh" }).click();

  await expect(page.getByTestId("hero-control-row")).toBeVisible();
  await expect(page.getByTestId("decision-support-row")).toBeVisible();
  await expect(page.getByTestId("positions-workspace")).toBeVisible();
  await expect(page.getByTestId("system-strip")).toBeVisible();
  await expect(page.locator(".hero-control-row")).toBeVisible();
  await expect(page.locator(".system-health-panel")).toBeVisible();
  await expect(
    page.locator(
      ".system-state-pill--stable, .system-state-pill--attention, .system-state-pill--action-required",
    ),
  ).toHaveCount(1);
});

test("shows action-required system state when refresh fails", async ({ page }) => {
  await page.route("**/api/refresh", async (route) => {
    await route.fulfill({
      status: 500,
      contentType: "application/json",
      body: JSON.stringify({ error: "IBKR session expired" }),
    });
  });

  await page.goto("/");
  await page.getByRole("button", { name: "Refresh" }).click();

  await expect(page.getByTestId("system-state-pill")).toHaveText(/action required/i);
  await expect(page.getByTestId("system-strip")).toContainText(/ibkr session expired/i);
});
