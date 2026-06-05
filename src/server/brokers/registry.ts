import type { BrokerId } from "../../shared/domain/models";
import type { BrokerAdapter } from "./types";

export interface BrokerRegistry {
  getAdapter: (brokerId: BrokerId) => BrokerAdapter | null;
}

export function createBrokerRegistry(adapters: BrokerAdapter[]): BrokerRegistry {
  const adapterMap = new Map<BrokerId, BrokerAdapter>();

  for (const adapter of adapters) {
    adapterMap.set(adapter.brokerId, adapter);
  }

  return {
    getAdapter(brokerId) {
      return adapterMap.get(brokerId) ?? null;
    },
  };
}
