// @vitest-environment jsdom

import { describe, expect, it } from "vitest";

import { createSystemHealthPanel } from "../../src/client/components/SystemHealthPanel";

describe("createSystemHealthPanel", () => {
  it("renders system-state affordances", () => {
    const panel = createSystemHealthPanel({
      state: "attention",
      headline: "Data getting stale",
      authStatus: "authenticated",
      syncStatus: "degraded",
      pollingStatus: "scheduled",
      lastSync: "2026-06-05T09:30:00.000Z",
      nextRefresh: "In 30s",
      staleWarning: "Market is open and data is 3 minutes old",
      recentError: null,
    });

    expect(panel.querySelector('[data-testid="system-state-pill"]')?.textContent).toMatch(/attention/i);
    expect(panel.textContent).toMatch(/data getting stale/i);
  });
});
