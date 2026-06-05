import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { createPollingService } from "../../src/server/services/pollingService";
import { getPollingMode } from "../../src/shared/markets/marketHours";
import { ReauthRequiredError } from "../../src/shared/domain/errors";

describe("getPollingMode", () => {
  it("uses high-frequency polling during market hours", () => {
    expect(getPollingMode(new Date("2026-06-04T14:00:00.000Z"))).toEqual({
      intervalMs: 30_000,
      mode: "market-hours",
    });
  });

  it("uses low-frequency polling outside market hours", () => {
    expect(getPollingMode(new Date("2026-06-04T22:00:00.000Z"))).toEqual({
      intervalMs: 300_000,
      mode: "off-hours",
    });
  });
});

describe("createPollingService", () => {
  beforeEach(() => {
    vi.useFakeTimers();
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  it("refreshes on schedule and reschedules using the latest polling mode", async () => {
    const refresh = vi.fn().mockResolvedValue(undefined);
    const now = vi
      .fn()
      .mockReturnValueOnce(new Date("2026-06-04T14:00:00.000Z"))
      .mockReturnValueOnce(new Date("2026-06-04T22:00:00.000Z"));

    const pollingService = createPollingService({
      refresh,
      now,
    });

    pollingService.start();

    await vi.advanceTimersByTimeAsync(30_000);

    expect(refresh).toHaveBeenCalledTimes(1);
    expect(refresh).toHaveBeenCalledWith("scheduled");

    await vi.advanceTimersByTimeAsync(299_999);
    expect(refresh).toHaveBeenCalledTimes(1);

    pollingService.stop();
  });

  it("stops polling after a re-authentication error", async () => {
    const refresh = vi.fn().mockRejectedValue(new ReauthRequiredError());
    const pollingService = createPollingService({
      refresh,
      now: () => new Date("2026-06-04T14:00:00.000Z"),
    });

    pollingService.start();

    await vi.advanceTimersByTimeAsync(30_000);

    expect(refresh).toHaveBeenCalledTimes(1);
    expect(vi.getTimerCount()).toBe(0);
  });
});
