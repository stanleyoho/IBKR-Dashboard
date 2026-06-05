import { describe, expect, it } from "vitest";

import type { BalanceSnapshot, Position } from "../../src/shared/domain/models";

describe("IBKR adapter shared contracts", () => {
  it("supports the planned position and balance shapes", () => {
    const position: Position = {
      brokerId: "ibkr",
      accountId: "DU123456",
      symbol: "AAPL",
      quantity: 10,
      marketValue: 1800.5,
      currency: "USD",
      updatedAt: "2026-06-04T00:00:00.000Z",
    };

    const balance: BalanceSnapshot = {
      brokerId: "ibkr",
      accountId: "DU123456",
      netLiquidation: 2500,
      cash: 1000,
      buyingPower: 5000,
      currency: "USD",
      updatedAt: "2026-06-04T00:00:00.000Z",
    };

    expect(position.symbol).toBe("AAPL");
    expect(balance.netLiquidation).toBe(2500);
  });
});
