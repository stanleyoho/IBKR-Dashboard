import { ReauthRequiredError } from "../../shared/domain/errors";
import { getPollingMode } from "../../shared/markets/marketHours";

export interface PollingService {
  start: () => void;
  stop: () => void;
}

interface CreatePollingServiceOptions {
  refresh: (trigger: "scheduled") => Promise<unknown>;
  now?: () => Date;
  schedule?: (callback: () => void, delay: number) => ReturnType<typeof setTimeout>;
  cancel?: (timer: ReturnType<typeof setTimeout>) => void;
}

export function createPollingService({
  refresh,
  now = () => new Date(),
  schedule = (callback, delay) => setTimeout(callback, delay),
  cancel = (timer) => clearTimeout(timer),
}: CreatePollingServiceOptions): PollingService {
  let timer: ReturnType<typeof setTimeout> | null = null;
  let active = false;

  const scheduleNext = () => {
    if (!active) {
      return;
    }

    const { intervalMs } = getPollingMode(now());

    timer = schedule(run, intervalMs);
  };

  const run = async () => {
    timer = null;

    try {
      await refresh("scheduled");
    } catch (error) {
      if (error instanceof ReauthRequiredError) {
        active = false;
        return;
      }
    }

    scheduleNext();
  };

  return {
    start() {
      if (active) {
        return;
      }

      active = true;
      scheduleNext();
    },
    stop() {
      active = false;

      if (timer !== null) {
        cancel(timer);
        timer = null;
      }
    },
  };
}
