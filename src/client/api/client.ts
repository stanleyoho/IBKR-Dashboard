import type {
  BalanceSnapshot,
  BrokerAccount,
  Position,
} from "../../shared/domain/models";

export interface PortfolioSnapshot {
  account: BrokerAccount;
  balances: BalanceSnapshot;
  positions: Position[];
}

export interface PortfolioClient {
  refreshPortfolio: (brokerId?: BrokerAccount["brokerId"]) => Promise<PortfolioSnapshot>;
}

function resolveApiBaseUrl(): string {
  const configuredBaseUrl = import.meta.env.VITE_API_BASE_URL;

  if (configuredBaseUrl !== undefined && configuredBaseUrl !== "") {
    return configuredBaseUrl.replace(/\/$/, "");
  }

  if (typeof window !== "undefined") {
    if (window.location.protocol === "file:") {
      return "http://127.0.0.1:3001";
    }

    return `${window.location.protocol}//${window.location.hostname}:3001`;
  }

  return "http://localhost:3001";
}

async function parseJsonResponse(response: Response) {
  const payload = (await response.json()) as { error?: string };

  if (!response.ok) {
    throw new Error(payload.error ?? "Request failed");
  }

  return payload;
}

export function createPortfolioClient(): PortfolioClient {
  const apiBaseUrl = resolveApiBaseUrl();

  return {
    async refreshPortfolio(brokerId = "ibkr") {
      const response = await fetch(`${apiBaseUrl}/api/refresh`, {
        method: "POST",
        headers: {
          "content-type": "application/json",
        },
        body: JSON.stringify({ brokerId }),
      });

      return (await parseJsonResponse(response)) as PortfolioSnapshot;
    },
  };
}

export const portfolioClient = createPortfolioClient();
