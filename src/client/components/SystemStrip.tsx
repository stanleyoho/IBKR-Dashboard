import type { DashboardViewModel } from "../dashboard/viewModel";

export function createSystemStrip(vm: DashboardViewModel): HTMLElement {
  const section = document.createElement("section");
  section.className = "system-strip";
  section.setAttribute("data-testid", "system-strip");

  const summaryPanel = document.createElement("article");
  summaryPanel.className = "panel";

  const title = document.createElement("h2");
  title.className = "panel__title";
  title.textContent = "Operational Notes";

  const headline = document.createElement("p");
  headline.className = "panel__summary";
  headline.textContent = vm.system.headline;

  summaryPanel.append(title, headline);

  if (vm.system.staleWarning !== null) {
    const warning = document.createElement("p");
    warning.className = "panel__warning";
    warning.textContent = vm.system.staleWarning;
    summaryPanel.append(warning);
  }

  if (vm.system.recentError !== null) {
    const error = document.createElement("p");
    error.className = "panel__error";
    error.textContent = vm.system.recentError;
    summaryPanel.append(error);
  }

  section.append(summaryPanel);
  return section;
}
