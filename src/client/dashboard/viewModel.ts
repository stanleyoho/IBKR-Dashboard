import type { PortfolioState } from "../hooks/usePortfolio";

export type DashboardSystemState = "stable" | "attention" | "action-required";

export interface DashboardMetric {
  label: string;
  value: string;
}

export interface DashboardTopHolding {
  symbol: string;
  value: string;
  weight: string;
}

export interface DashboardViewModel {
  hero: {
    netAssetValue: DashboardMetric;
    cash: DashboardMetric;
    positionsCount: DashboardMetric;
    topExposure: DashboardMetric;
  };
  decisionSupport: {
    topHoldings: DashboardTopHolding[];
    allocationSummary: string;
    unrealizedPnL: string;
    concentrationWarning: string | null;
  };
  system: {
    state: DashboardSystemState;
    headline: string;
    authStatus: string;
    syncStatus: string;
    pollingStatus: string;
    lastSync: string;
    nextRefresh: string;
    staleWarning: string | null;
    recentError: string | null;
  };
}

interface DeriveDashboardViewModelInput extends PortfolioState {
  now?: string;
}

export function deriveDashboardViewModel(
  input: DeriveDashboardViewModelInput,
): DashboardViewModel {
  const positionsCount = input.positions.length;
  const netLiquidation = input.balances?.netLiquidation ?? 0;
  const cash = input.balances?.cash ?? 0;
  const recentError = input.error;
  const topHoldings = [...input.positions].sort((left, right) => right.marketValue - left.marketValue);
  const topPosition = topHoldings[0] ?? null;
  const state = deriveSystemState(input);

  return {
    hero: {
      netAssetValue: {
        label: "Net Asset Value",
        value: formatCurrency(netLiquidation),
      },
      cash: {
        label: "Cash",
        value: formatCurrency(cash),
      },
      positionsCount: {
        label: "Positions",
        value: String(positionsCount),
      },
      topExposure: {
        label: "Top Exposure",
        value:
          topPosition === null
            ? "No positions"
            : `${topPosition.symbol} · ${formatCurrency(topPosition.marketValue)}`,
      },
    },
    decisionSupport: {
      topHoldings: topHoldings.slice(0, 3).map((position) => ({
        symbol: position.symbol,
        value: formatCurrency(position.marketValue),
        weight:
          netLiquidation > 0
            ? `${((position.marketValue / netLiquidation) * 100).toFixed(1)}%`
            : "0.0%",
      })),
      allocationSummary:
        positionsCount > 0
          ? `${formatCurrency(
              topHoldings.reduce((sum, position) => sum + position.marketValue, 0),
            )} invested across ${positionsCount} holdings`
          : "No allocation yet",
      unrealizedPnL: "Unavailable with current broker payload",
      concentrationWarning:
        topPosition !== null && netLiquidation > 0 && topPosition.marketValue / netLiquidation >= 0.25
          ? `${topPosition.symbol} exceeds 25% of portfolio`
          : null,
    },
    system: {
      state,
      headline: deriveHeadline(state),
      authStatus: input.account?.authStatus ?? "unknown",
      syncStatus: recentError === null ? (input.isRefreshing ? "refreshing" : "ready") : "error",
      pollingStatus: state === "action-required" ? "stopped" : "scheduled",
      lastSync: input.account?.lastSyncedAt ?? "Never",
      nextRefresh: state === "action-required" ? "Paused until issue is resolved" : "Scheduled by polling service",
      staleWarning: deriveStaleWarning(input, state),
      recentError,
    },
  };
}

function deriveSystemState(input: DeriveDashboardViewModelInput): DashboardSystemState {
  if (input.error !== null || input.account?.authStatus === "reauth_required") {
    return "action-required";
  }

  if (input.isRefreshing) {
    return "attention";
  }

  return "stable";
}

function deriveHeadline(state: DashboardSystemState): string {
  switch (state) {
    case "stable":
      return "System healthy";
    case "attention":
      return "Refresh in progress";
    case "action-required":
      return "Re-auth required";
  }
}

function deriveStaleWarning(
  input: DeriveDashboardViewModelInput,
  state: DashboardSystemState,
): string | null {
  if (state === "action-required" && input.error !== null) {
    return "Portfolio data is no longer trustworthy until the sync issue is resolved";
  }

  return null;
}

function formatCurrency(value: number): string {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
  }).format(value);
}
