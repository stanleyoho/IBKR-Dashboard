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

test("shows refresh controls and sync/auth summary", async ({ page }) => {
  await page.route("**/api/refresh", async (route) => {
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({
        account: {
          brokerId: "ibkr",
          accountId: "DU123456",
          displayName: "Primary IBKR Account",
          authStatus: "authenticated",
          lastSyncedAt: "2026-06-04T02:00:00.000Z",
        },
        balances: {
          brokerId: "ibkr",
          accountId: "DU123456",
          netLiquidation: 2500,
          cash: 1000,
          buyingPower: 5000,
          currency: "USD",
          updatedAt: "2026-06-04T02:00:00.000Z",
        },
        positions: [
          {
            brokerId: "ibkr",
            accountId: "DU123456",
            symbol: "AAPL",
            quantity: 10,
            marketValue: 1800.5,
            currency: "USD",
            updatedAt: "2026-06-04T02:00:00.000Z",
          },
        ],
      }),
    });
  });

  await page.goto(BASE_URL);

  await expect(page.getByRole("button", { name: "Refresh" })).toBeVisible();
  await expect(page.getByText("Auth Status")).toBeVisible();
  await expect(page.getByText("Last Sync")).toBeVisible();

  await page.getByRole("button", { name: "Refresh" }).click();

  await expect(page.getByText("authenticated")).toBeVisible();
  await expect(page.getByText("Primary IBKR Account")).toBeVisible();
  await expect(page.getByText("AAPL")).toBeVisible();
});
