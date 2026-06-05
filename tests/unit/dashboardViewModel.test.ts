import { describe, expect, it } from "vitest";

import { deriveDashboardViewModel } from "../../src/client/dashboard/viewModel";

describe("deriveDashboardViewModel", () => {
  it("builds hero metrics and top exposure from portfolio state", () => {
    const vm = deriveDashboardViewModel({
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
      isRefreshing: false,
      error: null,
      now: "2026-06-05T09:31:00.000Z",
    });

    expect(vm.hero.netAssetValue.value).toBe("$150,000.00");
    expect(vm.hero.positionsCount.value).toBe("2");
    expect(vm.hero.topExposure.value).toContain("AAPL");
  });

  it("returns action-required when auth is invalid or refresh has failed", () => {
    const vm = deriveDashboardViewModel({
      account: null,
      balances: null,
      positions: [],
      isRefreshing: false,
      error: "IBKR session expired",
      now: "2026-06-05T09:31:00.000Z",
    });

    expect(vm.system.state).toBe("action-required");
    expect(vm.system.headline).toMatch(/re-auth/i);
  });
});
