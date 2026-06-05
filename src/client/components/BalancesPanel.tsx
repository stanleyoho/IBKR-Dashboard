import type { BalanceSnapshot } from "../../shared/domain/models";

function formatCurrency(amount: number, currency: string): string {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency,
    maximumFractionDigits: 2,
  }).format(amount);
}

export function createBalancesPanel(balance: BalanceSnapshot | null): HTMLElement {
  const section = document.createElement("section");
  section.className = "panel";

  const heading = document.createElement("h2");
  heading.className = "panel__title";
  heading.textContent = "Balances";

  section.append(heading);

  if (balance === null) {
    const empty = document.createElement("p");
    empty.className = "panel__empty";
    empty.textContent = "No balances yet.";
    section.append(empty);
    return section;
  }

  const list = document.createElement("dl");
  list.className = "metric-list";

  const items = [
    ["Net Liquidation", formatCurrency(balance.netLiquidation, balance.currency)],
    ["Cash", formatCurrency(balance.cash, balance.currency)],
    ["Buying Power", formatCurrency(balance.buyingPower, balance.currency)],
  ];

  for (const [label, value] of items) {
    const term = document.createElement("dt");
    term.textContent = label;

    const description = document.createElement("dd");
    description.textContent = value;

    list.append(term, description);
  }

  section.append(list);

  return section;
}
