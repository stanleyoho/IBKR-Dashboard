import type { DashboardViewModel } from "../dashboard/viewModel";

function createSummaryPanel(titleText: string, bodyText: string): HTMLElement {
  const panel = document.createElement("article");
  panel.className = "panel";

  const title = document.createElement("h2");
  title.className = "panel__title";
  title.textContent = titleText;

  const body = document.createElement("p");
  body.className = "panel__summary";
  body.textContent = bodyText;

  panel.append(title, body);
  return panel;
}

export function createDecisionSupportRow(vm: DashboardViewModel): HTMLElement {
  const section = document.createElement("section");
  section.className = "decision-support-row";
  section.setAttribute("data-testid", "decision-support-row");

  const topHoldingsPanel = document.createElement("article");
  topHoldingsPanel.className = "panel";

  const topHoldingsTitle = document.createElement("h2");
  topHoldingsTitle.className = "panel__title";
  topHoldingsTitle.textContent = "Top Holdings";

  topHoldingsPanel.append(topHoldingsTitle);

  if (vm.decisionSupport.topHoldings.length === 0) {
    const empty = document.createElement("p");
    empty.className = "panel__empty";
    empty.textContent = "No positions yet.";
    topHoldingsPanel.append(empty);
  } else {
    const list = document.createElement("ul");
    list.className = "top-holdings-list";

    for (const holding of vm.decisionSupport.topHoldings) {
      const item = document.createElement("li");
      item.className = "top-holdings-list__item";
      item.textContent = `${holding.symbol} · ${holding.value} · ${holding.weight}`;
      list.append(item);
    }

    topHoldingsPanel.append(list);
  }

  const allocationPanel = createSummaryPanel("Allocation", vm.decisionSupport.allocationSummary);
  const pnlPanel = createSummaryPanel("Unrealized P&L", vm.decisionSupport.unrealizedPnL);
  const concentrationPanel = createSummaryPanel(
    "Concentration",
    vm.decisionSupport.concentrationWarning ?? "No concentration warning",
  );

  section.append(topHoldingsPanel, allocationPanel, pnlPanel, concentrationPanel);
  return section;
}
