import type { DashboardViewModel } from "../dashboard/viewModel";

import { createSystemHealthPanel } from "./SystemHealthPanel";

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
  controls.className = "hero-controls";
  controls.append(refreshButton, createSystemHealthPanel(vm.system));
  section.append(metrics, controls);

  return section;
}
