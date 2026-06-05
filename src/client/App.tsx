import type { PortfolioState } from "./hooks/usePortfolio";

import { createBalancesPanel } from "./components/BalancesPanel";
import { createPositionsTable } from "./components/PositionsTable";
import { createRefreshButton } from "./components/RefreshButton";
import { createStatusCard } from "./components/StatusCard";
import { createPortfolioStore } from "./hooks/usePortfolio";

export interface AppOptions {
  brokerId?: "ibkr" | "fubon";
}

function formatLastSync(value: string | null): string {
  if (value === null) {
    return "Never";
  }

  return new Date(value).toLocaleString("en-US", {
    dateStyle: "medium",
    timeStyle: "short",
  });
}

function renderAppState(container: HTMLElement, state: PortfolioState, refresh: () => Promise<void>) {
  container.replaceChildren();

  const page = document.createElement("main");
  page.className = "app-shell";

  const header = document.createElement("header");
  header.className = "app-header";

  const titleBlock = document.createElement("div");
  titleBlock.className = "app-header__copy";

  const title = document.createElement("h1");
  title.textContent = "Portfolio Dashboard";

  const subtitle = document.createElement("p");
  subtitle.textContent = state.account?.displayName ?? "Broker-agnostic portfolio sync monitor";

  titleBlock.append(title, subtitle);
  header.append(titleBlock);
  header.append(
    createRefreshButton({
      disabled: state.isRefreshing,
      onClick: () => {
        void refresh();
      },
    }),
  );

  const statusGrid = document.createElement("section");
  statusGrid.className = "status-grid";
  statusGrid.append(
    createStatusCard({
      label: "Auth Status",
      value: state.account?.authStatus ?? "unknown",
    }),
    createStatusCard({
      label: "Last Sync",
      value: formatLastSync(state.account?.lastSyncedAt ?? null),
    }),
    createStatusCard({
      label: "Broker",
      value: state.account?.brokerId ?? "not connected",
    }),
  );

  page.append(header, statusGrid);

  if (state.error !== null) {
    const errorBanner = document.createElement("p");
    errorBanner.className = "error-banner";
    errorBanner.textContent = state.error;
    page.append(errorBanner);
  }

  const contentGrid = document.createElement("section");
  contentGrid.className = "content-grid";
  contentGrid.append(createBalancesPanel(state.balances), createPositionsTable(state.positions));

  page.append(contentGrid);
  container.append(page);
}

export function createApp({ brokerId = "ibkr" }: AppOptions = {}): HTMLElement {
  const container = document.createElement("div");
  const store = createPortfolioStore({ brokerId });

  const render = (state: PortfolioState) => {
    renderAppState(container, state, store.refresh);
  };

  store.subscribe(render);
  render(store.getState());

  return container;
}
