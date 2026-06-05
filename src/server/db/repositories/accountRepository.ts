import Database from "better-sqlite3";

import type { BrokerAccount, BrokerId } from "../../../shared/domain/models";

type DatabaseInstance = InstanceType<typeof Database>;

export interface AccountRepository {
  getAccount: (brokerId: BrokerId, accountId: string) => BrokerAccount | null;
  upsertAccount: (account: BrokerAccount) => void;
}

export function createAccountRepository(database: DatabaseInstance): AccountRepository {
  const getAccountStatement = database.prepare(
    `
      SELECT
        broker_id AS brokerId,
        account_id AS accountId,
        display_name AS displayName,
        auth_status AS authStatus,
        last_synced_at AS lastSyncedAt
      FROM broker_accounts
      WHERE broker_id = ? AND account_id = ?
    `,
  );

  const upsertAccountStatement = database.prepare(
    `
      INSERT INTO broker_accounts (
        broker_id,
        account_id,
        display_name,
        auth_status,
        last_synced_at
      ) VALUES (?, ?, ?, ?, ?)
      ON CONFLICT (broker_id, account_id) DO UPDATE SET
        display_name = excluded.display_name,
        auth_status = excluded.auth_status,
        last_synced_at = excluded.last_synced_at
    `,
  );

  return {
    getAccount(brokerId, accountId) {
      return (getAccountStatement.get(brokerId, accountId) as BrokerAccount | undefined) ?? null;
    },
    upsertAccount(account) {
      upsertAccountStatement.run(
        account.brokerId,
        account.accountId,
        account.displayName,
        account.authStatus,
        account.lastSyncedAt,
      );
    },
  };
}
