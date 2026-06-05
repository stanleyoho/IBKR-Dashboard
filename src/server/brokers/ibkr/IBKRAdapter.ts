import type { BrokerAdapter, RefreshPortfolioResult } from "../types";
import type { IBKRClient } from "./ibkrClient";

export function createIBKRAdapter(client: IBKRClient): BrokerAdapter {
  async function getSnapshot() {
    return client.getPortfolioSnapshot();
  }

  return {
    brokerId: "ibkr",
    async getAuthStatus() {
      return client.getAuthStatus();
    },
    async listPositions() {
      const snapshot = await getSnapshot();

      return snapshot.positions;
    },
    async getBalances() {
      const snapshot = await getSnapshot();

      return snapshot.balances;
    },
    async refreshPortfolio(): Promise<RefreshPortfolioResult> {
      const snapshot = await getSnapshot();

      return {
        account: snapshot.account,
        balances: snapshot.balances,
        positions: snapshot.positions,
      };
    },
    getSyncCapabilities() {
      return {
        supportsManualRefresh: true,
        supportsPolling: false,
        supportsStreaming: false,
      };
    },
  };
}
