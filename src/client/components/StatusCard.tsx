export interface StatusCardProps {
  label: string;
  value: string;
}

export function createStatusCard({ label, value }: StatusCardProps): HTMLElement {
  const card = document.createElement("section");
  card.className = "status-card";

  const title = document.createElement("h2");
  title.className = "status-card__label";
  title.textContent = label;

  const content = document.createElement("p");
  content.className = "status-card__value";
  content.textContent = value;

  card.append(title, content);

  return card;
}
