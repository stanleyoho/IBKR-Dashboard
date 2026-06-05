import type { Position } from "../../shared/domain/models";

function formatCurrency(amount: number, currency: string): string {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency,
    maximumFractionDigits: 2,
  }).format(amount);
}

export function createPositionsTable(positions: Position[]): HTMLElement {
  const section = document.createElement("section");
  section.className = "panel";

  const heading = document.createElement("h2");
  heading.className = "panel__title";
  heading.textContent = "Positions";

  section.append(heading);

  if (positions.length === 0) {
    const empty = document.createElement("p");
    empty.className = "panel__empty";
    empty.textContent = "No positions yet.";
    section.append(empty);
    return section;
  }

  const table = document.createElement("table");
  table.className = "positions-table";

  const thead = document.createElement("thead");
  thead.innerHTML = `
    <tr>
      <th>Symbol</th>
      <th>Quantity</th>
      <th>Market Value</th>
    </tr>
  `;

  const tbody = document.createElement("tbody");

  for (const position of positions) {
    const row = document.createElement("tr");

    const symbolCell = document.createElement("td");
    symbolCell.textContent = position.symbol;

    const quantityCell = document.createElement("td");
    quantityCell.textContent = String(position.quantity);

    const marketValueCell = document.createElement("td");
    marketValueCell.textContent = formatCurrency(position.marketValue, position.currency);

    row.append(symbolCell, quantityCell, marketValueCell);
    tbody.append(row);
  }

  table.append(thead, tbody);
  section.append(table);

  return section;
}
