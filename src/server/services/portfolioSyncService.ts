import type { BrokerAdapter, RefreshPortfolioResult } from "../brokers/types";
import type { AccountRepository } from "../db/repositories/accountRepository";
import type { PortfolioRepository } from "../db/repositories/portfolioRepository";
import type { SyncRepository } from "../db/repositories/syncRepository";

export interface PortfolioSyncService {
  refresh: (trigger: "manual" | "scheduled") => Promise<RefreshPortfolioResult>;
}

interface CreatePortfolioSyncServiceOptions {
  adapter: BrokerAdapter;
  accountRepository: AccountRepository;
  portfolioRepository: PortfolioRepository;
  syncRepository: SyncRepository;
}

export function createPortfolioSyncService({
  adapter,
  accountRepository,
  portfolioRepository,
  syncRepository,
}: CreatePortfolioSyncServiceOptions): PortfolioSyncService {
  return {
    async refresh(trigger) {
      const startedAt = new Date().toISOString();

      syncRepository.upsertJob({
        brokerId: adapter.brokerId,
        status: "running",
        trigger,
        startedAt,
        finishedAt: null,
        errorMessage: null,
      });

      try {
        const result = await adapter.refreshPortfolio();

        portfolioRepository.runInTransaction(() => {
          accountRepository.upsertAccount(result.account);
          portfolioRepository.upsertBalanceSnapshot(result.balances);
          portfolioRepository.replacePositions(
            result.account.brokerId,
            result.account.accountId,
            result.positions,
          );
        });

        syncRepository.upsertJob({
          brokerId: adapter.brokerId,
          status: "success",
          trigger,
          startedAt,
          finishedAt: new Date().toISOString(),
          errorMessage: null,
        });

        return result;
      } catch (error) {
        syncRepository.upsertJob({
          brokerId: adapter.brokerId,
          status: "error",
          trigger,
          startedAt,
          finishedAt: new Date().toISOString(),
          errorMessage: error instanceof Error ? error.message : String(error),
        });

        throw error;
      }
    },
  };
}
