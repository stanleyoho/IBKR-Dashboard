import type { DashboardSystemState } from "../dashboard/viewModel";

export function createSystemStatePill(state: DashboardSystemState): HTMLElement {
  const pill = document.createElement("span");
  pill.className = `system-state-pill system-state-pill--${state}`;
  pill.setAttribute("data-testid", "system-state-pill");
  pill.textContent = state.replace("-", " ");
  return pill;
}
