import type { PortfolioState } from "./hooks/usePortfolio";

import { createDecisionSupportRow } from "./components/DecisionSupportRow";
import { createHeroControlRow } from "./components/HeroControlRow";
import { createSystemStrip } from "./components/SystemStrip";
import { createBalancesPanel } from "./components/BalancesPanel";
import { createPositionsTable } from "./components/PositionsTable";
import { createRefreshButton } from "./components/RefreshButton";
import { deriveDashboardViewModel } from "./dashboard/viewModel";
import { createPortfolioStore } from "./hooks/usePortfolio";

function renderAppState(container: HTMLElement, state: PortfolioState, refresh: () => Promise<void>) {
  container.replaceChildren();
  const vm = deriveDashboardViewModel(state);

  const page = document.createElement("main");
  page.className = "app-shell";
  page.append(
    createHeroControlRow(
      vm,
      createRefreshButton({
        disabled: state.isRefreshing,
        onClick: () => {
          void refresh();
        },
      }),
    ),
    createDecisionSupportRow(vm),
    createPositionsWorkspace(state),
    createSystemStrip(vm),
  );
  container.append(page);
}

function createPositionsWorkspace(state: PortfolioState): HTMLElement {
  const section = document.createElement("section");
  section.className = "positions-workspace";
  section.setAttribute("data-testid", "positions-workspace");

  const title = document.createElement("h2");
  title.className = "panel__title";
  title.textContent = state.account?.displayName ?? "Portfolio Workspace";

  const content = document.createElement("div");
  content.className = "content-grid";
  content.append(createBalancesPanel(state.balances), createPositionsTable(state.positions));

  section.append(title, content);
  return section;
}

export interface AppOptions {
  brokerId?: "ibkr" | "fubon";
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
