import type {
  BalanceSnapshot,
  BrokerAccount,
  BrokerId,
  AuthSessionStatus,
  Position,
} from "../../shared/domain/models";

export interface BrokerSyncCapabilities {
  supportsManualRefresh: boolean;
  supportsPolling: boolean;
  supportsStreaming: boolean;
}

export interface RefreshPortfolioResult {
  account: BrokerAccount;
  positions: Position[];
  balances: BalanceSnapshot;
}

export interface BrokerAdapter {
  brokerId: BrokerId;
  getAuthStatus: () => Promise<AuthSessionStatus>;
  listPositions: () => Promise<Position[]>;
  getBalances: () => Promise<BalanceSnapshot>;
  refreshPortfolio: () => Promise<RefreshPortfolioResult>;
  getSyncCapabilities: () => BrokerSyncCapabilities;
}
