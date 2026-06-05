export interface PollingMode {
  mode: "market-hours" | "off-hours";
  intervalMs: number;
}

export function getPollingMode(now: Date): PollingMode {
  const hour = now.getUTCHours();
  const inUsSession = hour >= 13 && hour < 20;

  if (inUsSession) {
    return {
      mode: "market-hours",
      intervalMs: 30_000,
    };
  }

  return {
    mode: "off-hours",
    intervalMs: 5 * 60_000,
  };
}
