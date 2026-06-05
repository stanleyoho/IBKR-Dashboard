import type { DashboardViewModel } from "../dashboard/viewModel";

import { createSystemStatePill } from "./SystemStatePill";

function createHealthItem(label: string, value: string): HTMLElement {
  const row = document.createElement("div");
  row.className = "system-health-panel__item";

  const labelElement = document.createElement("span");
  labelElement.className = "system-health-panel__label";
  labelElement.textContent = label;

  const valueElement = document.createElement("span");
  valueElement.className = "system-health-panel__value";
  valueElement.textContent = value;

  row.append(labelElement, valueElement);
  return row;
}

export function createSystemHealthPanel(system: DashboardViewModel["system"]): HTMLElement {
  const panel = document.createElement("section");
  panel.className = "system-health-panel panel";

  const header = document.createElement("div");
  header.className = "system-health-panel__header";
  header.append(createSystemStatePill(system.state));

  const headline = document.createElement("p");
  headline.className = "system-health-panel__headline";
  headline.textContent = system.headline;

  const items = document.createElement("div");
  items.className = "system-health-panel__items";
  items.append(
    createHealthItem("Auth", system.authStatus),
    createHealthItem("Sync", system.syncStatus),
    createHealthItem("Polling", system.pollingStatus),
    createHealthItem("Last Sync", system.lastSync),
    createHealthItem("Next Refresh", system.nextRefresh),
  );

  panel.append(header, headline, items);

  if (system.staleWarning !== null) {
    const warning = document.createElement("p");
    warning.className = "system-health-panel__warning";
    warning.textContent = system.staleWarning;
    panel.append(warning);
  }

  if (system.recentError !== null) {
    const error = document.createElement("p");
    error.className = "system-health-panel__error";
    error.textContent = system.recentError;
    panel.append(error);
  }

  return panel;
}
