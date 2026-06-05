import { describe, expect, it, vi } from "vitest";

import { createPortfolioSyncService } from "../../src/server/services/portfolioSyncService";
import type { BrokerAdapter } from "../../src/server/brokers/types";
import type {
  BalanceSnapshot,
  BrokerAccount,
  Position,
  SyncJob,
} from "../../src/shared/domain/models";

function createRefreshResult() {
  const account: BrokerAccount = {
    brokerId: "ibkr",
    accountId: "DU123456",
    displayName: "Primary IBKR Account",
    authStatus: "authenticated",
    lastSyncedAt: "2026-06-04T02:00:00.000Z",
  };

  const balances: BalanceSnapshot = {
    brokerId: "ibkr",
    accountId: "DU123456",
    netLiquidation: 2500,
    cash: 1000,
    buyingPower: 5000,
    currency: "USD",
    updatedAt: "2026-06-04T02:00:00.000Z",
  };

  const positions: Position[] = [
    {
      brokerId: "ibkr",
      accountId: "DU123456",
      symbol: "AAPL",
      quantity: 10,
      marketValue: 1800.5,
      currency: "USD",
      updatedAt: "2026-06-04T02:00:00.000Z",
    },
  ];

  return { account, balances, positions };
}

function createAdapter(): BrokerAdapter {
  const refreshResult = createRefreshResult();

  return {
    brokerId: "ibkr",
    getAuthStatus: vi.fn().mockResolvedValue("authenticated"),
    listPositions: vi.fn().mockResolvedValue(refreshResult.positions),
    getBalances: vi.fn().mockResolvedValue(refreshResult.balances),
    refreshPortfolio: vi.fn().mockResolvedValue(refreshResult),
    getSyncCapabilities: vi.fn().mockReturnValue({
      supportsManualRefresh: true,
      supportsPolling: false,
      supportsStreaming: false,
    }),
  };
}

describe("createPortfolioSyncService", () => {
  it("marks sync started, persists refreshed portfolio data, and records success", async () => {
    const adapter = createAdapter();
    const upsertJob = vi.fn();
    const upsertAccount = vi.fn();
    const upsertBalanceSnapshot = vi.fn();
    const replacePositions = vi.fn();

    const service = createPortfolioSyncService({
      adapter,
      syncRepository: {
        getLatestJob: vi.fn(),
        upsertJob,
      },
      accountRepository: {
        getAccount: vi.fn(),
        upsertAccount,
      },
      portfolioRepository: {
        listPositions: vi.fn(),
        runInTransaction: vi.fn((callback: () => void) => callback()),
        replacePositions,
        getBalanceSnapshot: vi.fn(),
        upsertBalanceSnapshot,
      },
    });

    const result = await service.refresh("manual");

    expect(adapter.refreshPortfolio).toHaveBeenCalledTimes(1);
    expect(upsertJob).toHaveBeenCalledTimes(2);
    expect(upsertJob.mock.calls[0][0]).toMatchObject<Partial<SyncJob>>({
      brokerId: "ibkr",
      status: "running",
      trigger: "manual",
      finishedAt: null,
      errorMessage: null,
    });
    expect(upsertAccount).toHaveBeenCalledWith(result.account);
    expect(upsertBalanceSnapshot).toHaveBeenCalledWith(result.balances);
    expect(replacePositions).toHaveBeenCalledWith("ibkr", "DU123456", result.positions);
    expect(upsertJob.mock.calls[1][0]).toMatchObject<Partial<SyncJob>>({
      brokerId: "ibkr",
      status: "success",
      trigger: "manual",
      errorMessage: null,
    });
  });

  it("records a sync error and rethrows the adapter failure", async () => {
    const adapter = createAdapter();
    const upsertJob = vi.fn();
    const error = new Error("ibkr unavailable");

    vi.mocked(adapter.refreshPortfolio).mockRejectedValueOnce(error);

    const service = createPortfolioSyncService({
      adapter,
      syncRepository: {
        getLatestJob: vi.fn(),
        upsertJob,
      },
      accountRepository: {
        getAccount: vi.fn(),
        upsertAccount: vi.fn(),
      },
      portfolioRepository: {
        listPositions: vi.fn(),
        runInTransaction: vi.fn((callback: () => void) => callback()),
        replacePositions: vi.fn(),
        getBalanceSnapshot: vi.fn(),
        upsertBalanceSnapshot: vi.fn(),
      },
    });

    await expect(service.refresh("manual")).rejects.toThrow("ibkr unavailable");
    expect(upsertJob).toHaveBeenCalledTimes(2);
    expect(upsertJob.mock.calls[1][0]).toMatchObject<Partial<SyncJob>>({
      brokerId: "ibkr",
      status: "error",
      trigger: "manual",
      errorMessage: "ibkr unavailable",
    });
  });
});
