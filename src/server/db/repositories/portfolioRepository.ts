import Database from "better-sqlite3";

import type { BalanceSnapshot, BrokerId, Position } from "../../../shared/domain/models";

type DatabaseInstance = InstanceType<typeof Database>;

export interface PortfolioRepository {
  listPositions: (brokerId: BrokerId, accountId: string) => Position[];
  runInTransaction: (callback: () => void) => void;
  replacePositions: (brokerId: BrokerId, accountId: string, positions: Position[]) => void;
  getBalanceSnapshot: (brokerId: BrokerId, accountId: string) => BalanceSnapshot | null;
  upsertBalanceSnapshot: (snapshot: BalanceSnapshot) => void;
}

export function createPortfolioRepository(database: DatabaseInstance): PortfolioRepository {
  const listPositionsStatement = database.prepare(
    `
      SELECT
        broker_id AS brokerId,
        account_id AS accountId,
        symbol,
        quantity,
        market_value AS marketValue,
        currency,
        updated_at AS updatedAt
      FROM positions
      WHERE broker_id = ? AND account_id = ?
      ORDER BY symbol
    `,
  );

  const deletePositionsStatement = database.prepare(
    "DELETE FROM positions WHERE broker_id = ? AND account_id = ?",
  );

  const insertPositionStatement = database.prepare(
    `
      INSERT INTO positions (
        broker_id,
        account_id,
        symbol,
        quantity,
        market_value,
        currency,
        updated_at
      ) VALUES (?, ?, ?, ?, ?, ?, ?)
    `,
  );

  const getBalanceStatement = database.prepare(
    `
      SELECT
        broker_id AS brokerId,
        account_id AS accountId,
        net_liquidation AS netLiquidation,
        cash,
        buying_power AS buyingPower,
        currency,
        updated_at AS updatedAt
      FROM balance_snapshots
      WHERE broker_id = ? AND account_id = ?
    `,
  );

  const upsertBalanceStatement = database.prepare(
    `
      INSERT INTO balance_snapshots (
        broker_id,
        account_id,
        net_liquidation,
        cash,
        buying_power,
        currency,
        updated_at
      ) VALUES (?, ?, ?, ?, ?, ?, ?)
      ON CONFLICT (broker_id, account_id) DO UPDATE SET
        net_liquidation = excluded.net_liquidation,
        cash = excluded.cash,
        buying_power = excluded.buying_power,
        currency = excluded.currency,
        updated_at = excluded.updated_at
    `,
  );

  const replacePositionsTransaction = database.transaction(
    (brokerId: BrokerId, accountId: string, positions: Position[]) => {
      deletePositionsStatement.run(brokerId, accountId);

      for (const position of positions) {
        insertPositionStatement.run(
          position.brokerId,
          position.accountId,
          position.symbol,
          position.quantity,
          position.marketValue,
          position.currency,
          position.updatedAt,
        );
      }
    },
  );

  const runInTransactionStatement = database.transaction((callback: () => void) => callback());

  return {
    listPositions(brokerId, accountId) {
      return listPositionsStatement.all(brokerId, accountId) as Position[];
    },
    runInTransaction(callback) {
      runInTransactionStatement(callback);
    },
    replacePositions(brokerId, accountId, positions) {
      replacePositionsTransaction(brokerId, accountId, positions);
    },
    getBalanceSnapshot(brokerId, accountId) {
      return (getBalanceStatement.get(brokerId, accountId) as BalanceSnapshot | undefined) ?? null;
    },
    upsertBalanceSnapshot(snapshot) {
      upsertBalanceStatement.run(
        snapshot.brokerId,
        snapshot.accountId,
        snapshot.netLiquidation,
        snapshot.cash,
        snapshot.buyingPower,
        snapshot.currency,
        snapshot.updatedAt,
      );
    },
  };
}
