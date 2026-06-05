export interface RefreshButtonProps {
  disabled: boolean;
  onClick: () => void;
}

export function createRefreshButton({ disabled, onClick }: RefreshButtonProps): HTMLButtonElement {
  const button = document.createElement("button");
  button.type = "button";
  button.className = "refresh-button";
  button.disabled = disabled;
  button.textContent = disabled ? "Refreshing..." : "Refresh";
  button.addEventListener("click", onClick);
  return button;
}
