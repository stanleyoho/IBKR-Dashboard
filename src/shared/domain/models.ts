export type BrokerId = "ibkr" | "fubon";

export type AuthSessionStatus =
  | "authenticated"
  | "reauth_required"
  | "degraded"
  | "disconnected";

export interface BrokerAccount {
  brokerId: BrokerId;
  accountId: string;
  displayName: string;
  authStatus: AuthSessionStatus;
  lastSyncedAt: string | null;
}

export interface Position {
  brokerId: BrokerId;
  accountId: string;
  symbol: string;
  quantity: number;
  marketValue: number;
  currency: string;
  updatedAt: string;
}

export interface BalanceSnapshot {
  brokerId: BrokerId;
  accountId: string;
  netLiquidation: number;
  cash: number;
  buyingPower: number;
  currency: string;
  updatedAt: string;
}

export interface SyncJob {
  brokerId: BrokerId;
  status: "idle" | "running" | "success" | "error";
  trigger: "manual" | "scheduled";
  startedAt: string | null;
  finishedAt: string | null;
  errorMessage: string | null;
}
