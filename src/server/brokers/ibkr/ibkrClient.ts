import type {
  AuthSessionStatus,
  BalanceSnapshot,
  BrokerAccount,
  Position,
} from "../../../shared/domain/models";

export interface IBKRPortfolioSnapshot {
  account: BrokerAccount;
  balances: BalanceSnapshot;
  positions: Position[];
}

export interface IBKRClient {
  getAuthStatus: () => Promise<AuthSessionStatus>;
  getPortfolioSnapshot: () => Promise<IBKRPortfolioSnapshot>;
}

export function createIBKRClient(): IBKRClient {
  return {
    async getAuthStatus() {
      return "authenticated";
    },
    async getPortfolioSnapshot() {
      const updatedAt = new Date().toISOString();

      return {
        account: {
          brokerId: "ibkr",
          accountId: "DU123456",
          displayName: "IBKR Demo Account",
          authStatus: "authenticated",
          lastSyncedAt: updatedAt,
        },
        balances: {
          brokerId: "ibkr",
          accountId: "DU123456",
          netLiquidation: 2500,
          cash: 1000,
          buyingPower: 5000,
          currency: "USD",
          updatedAt,
        },
        positions: [
          {
            brokerId: "ibkr",
            accountId: "DU123456",
            symbol: "AAPL",
            quantity: 10,
            marketValue: 1800.5,
            currency: "USD",
            updatedAt,
          },
        ],
      };
    },
  };
}
