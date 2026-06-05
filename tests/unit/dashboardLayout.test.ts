// @vitest-environment jsdom

import { describe, expect, it } from "vitest";

import { createApp } from "../../src/client/App";

describe("dashboard layout", () => {
  it("renders the four redesign sections", () => {
    const app = createApp();

    expect(app.querySelector('[data-testid="hero-control-row"]')).not.toBeNull();
    expect(app.querySelector('[data-testid="decision-support-row"]')).not.toBeNull();
    expect(app.querySelector('[data-testid="positions-workspace"]')).not.toBeNull();
    expect(app.querySelector('[data-testid="system-strip"]')).not.toBeNull();
  });
});
