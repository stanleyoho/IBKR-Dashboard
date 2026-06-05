import type { DashboardViewModel } from "../dashboard/viewModel";

function createMetricCard(label: string, value: string): HTMLElement {
  const card = document.createElement("article");
  card.className = "hero-metric-card";

  const labelElement = document.createElement("p");
  labelElement.className = "hero-metric-card__label";
  labelElement.textContent = label;

  const valueElement = document.createElement("p");
  valueElement.className = "hero-metric-card__value";
  valueElement.textContent = value;

  card.append(labelElement, valueElement);
  return card;
}

function createControlItem(label: string, value: string): HTMLElement {
  const row = document.createElement("div");
  row.className = "hero-control-item";

  const labelElement = document.createElement("span");
  labelElement.className = "hero-control-item__label";
  labelElement.textContent = label;

  const valueElement = document.createElement("span");
  valueElement.className = "hero-control-item__value";
  valueElement.textContent = value;

  row.append(labelElement, valueElement);
  return row;
}

export function createHeroControlRow(
  vm: DashboardViewModel,
  refreshButton: HTMLElement,
): HTMLElement {
  const section = document.createElement("section");
  section.className = "hero-control-row";
  section.setAttribute("data-testid", "hero-control-row");

  const metrics = document.createElement("div");
  metrics.className = "hero-metrics";

  for (const metric of [
    vm.hero.netAssetValue,
    vm.hero.cash,
    vm.hero.positionsCount,
    vm.hero.topExposure,
  ]) {
    metrics.append(createMetricCard(metric.label, metric.value));
  }

  const controls = document.createElement("aside");
  controls.className = "hero-controls panel";

  const title = document.createElement("h2");
  title.className = "panel__title";
  title.textContent = "System Health";

  const items = document.createElement("div");
  items.className = "hero-controls__items";
  items.append(
    createControlItem("Auth", vm.system.authStatus),
    createControlItem("Sync", vm.system.syncStatus),
    createControlItem("Polling", vm.system.pollingStatus),
    createControlItem("Last Sync", vm.system.lastSync),
    createControlItem("Next Refresh", vm.system.nextRefresh),
  );

  controls.append(title, refreshButton, items);
  section.append(metrics, controls);

  return section;
}
