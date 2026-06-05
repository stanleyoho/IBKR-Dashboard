import { spawn, type ChildProcessWithoutNullStreams } from "node:child_process";
import { expect, test } from "playwright/test";

const PORT = 4173;
const BASE_URL = `http://127.0.0.1:${PORT}`;

let viteServer: ChildProcessWithoutNullStreams | null = null;

async function waitForServer(url: string): Promise<void> {
  const deadline = Date.now() + 20_000;

  while (Date.now() < deadline) {
    try {
      const response = await fetch(url);

      if (response.ok) {
        return;
      }
    } catch {
      // Retry until the Vite dev server is ready.
    }

    await new Promise((resolve) => setTimeout(resolve, 250));
  }

  throw new Error(`Timed out waiting for ${url}`);
}

test.beforeAll(async () => {
  viteServer = spawn(
    process.platform === "win32" ? "npx.cmd" : "npx",
    ["vite", "--host", "127.0.0.1", "--port", String(PORT)],
    {
      cwd: process.cwd(),
      stdio: "pipe",
    },
  );

  viteServer.stderr.on("data", (chunk) => {
    process.stderr.write(chunk);
  });

  await waitForServer(BASE_URL);
});

test.afterAll(() => {
  viteServer?.kill("SIGTERM");
  viteServer = null;
});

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

  await page.goto(BASE_URL);
  await page.getByRole("button", { name: "Refresh" }).click();

  await expect(page.getByTestId("hero-control-row")).toBeVisible();
  await expect(page.getByTestId("decision-support-row")).toBeVisible();
  await expect(page.getByTestId("positions-workspace")).toBeVisible();
  await expect(page.getByTestId("system-strip")).toBeVisible();
});

test("shows action-required system state when refresh fails", async ({ page }) => {
  await page.route("**/api/refresh", async (route) => {
    await route.fulfill({
      status: 500,
      contentType: "application/json",
      body: JSON.stringify({ error: "IBKR session expired" }),
    });
  });

  await page.goto(BASE_URL);
  await page.getByRole("button", { name: "Refresh" }).click();

  await expect(page.getByTestId("system-state-pill")).toHaveText(/action required/i);
  await expect(page.getByTestId("system-strip")).toContainText(/ibkr session expired/i);
});
