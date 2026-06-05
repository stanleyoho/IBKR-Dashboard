import type {
  BalanceSnapshot,
  BrokerAccount,
  Position,
} from "../../shared/domain/models";

import {
  portfolioClient,
  type PortfolioClient,
  type PortfolioSnapshot,
} from "../api/client";

export interface PortfolioState {
  account: BrokerAccount | null;
  balances: BalanceSnapshot | null;
  positions: Position[];
  isRefreshing: boolean;
  error: string | null;
}

type Listener = (state: PortfolioState) => void;

export interface PortfolioStore {
  getState: () => PortfolioState;
  refresh: () => Promise<void>;
  subscribe: (listener: Listener) => () => void;
}

export interface CreatePortfolioStoreOptions {
  brokerId?: BrokerAccount["brokerId"];
  client?: PortfolioClient;
}

const initialState: PortfolioState = {
  account: null,
  balances: null,
  positions: [],
  isRefreshing: false,
  error: null,
};

function applySnapshot(state: PortfolioState, snapshot: PortfolioSnapshot): PortfolioState {
  return {
    ...state,
    account: snapshot.account,
    balances: snapshot.balances,
    positions: snapshot.positions,
  };
}

export function createPortfolioStore({
  brokerId = "ibkr",
  client = portfolioClient,
}: CreatePortfolioStoreOptions = {}): PortfolioStore {
  let state = initialState;
  const listeners = new Set<Listener>();

  const notify = () => {
    for (const listener of listeners) {
      listener(state);
    }
  };

  const setState = (nextState: PortfolioState) => {
    state = nextState;
    notify();
  };

  return {
    getState() {
      return state;
    },
    async refresh() {
      setState({
        ...state,
        isRefreshing: true,
        error: null,
      });

      try {
        const snapshot = await client.refreshPortfolio(brokerId);

        setState({
          ...applySnapshot(state, snapshot),
          isRefreshing: false,
          error: null,
        });
      } catch (error) {
        setState({
          ...state,
          isRefreshing: false,
          error: error instanceof Error ? error.message : "Refresh failed",
        });
      }
    },
    subscribe(listener) {
      listeners.add(listener);

      return () => {
        listeners.delete(listener);
      };
    },
  };
}
