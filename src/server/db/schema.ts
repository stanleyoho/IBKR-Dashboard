export const schemaSql = `
  CREATE TABLE IF NOT EXISTS broker_accounts (
    broker_id TEXT NOT NULL,
    account_id TEXT NOT NULL,
    display_name TEXT NOT NULL,
    auth_status TEXT NOT NULL,
    last_synced_at TEXT,
    PRIMARY KEY (broker_id, account_id)
  );

  CREATE TABLE IF NOT EXISTS balance_snapshots (
    broker_id TEXT NOT NULL,
    account_id TEXT NOT NULL,
    net_liquidation REAL NOT NULL,
    cash REAL NOT NULL,
    buying_power REAL NOT NULL,
    currency TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    PRIMARY KEY (broker_id, account_id)
  );

  CREATE TABLE IF NOT EXISTS positions (
    broker_id TEXT NOT NULL,
    account_id TEXT NOT NULL,
    symbol TEXT NOT NULL,
    quantity REAL NOT NULL,
    market_value REAL NOT NULL,
    currency TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    PRIMARY KEY (broker_id, account_id, symbol)
  );

  CREATE TABLE IF NOT EXISTS sync_jobs (
    broker_id TEXT NOT NULL PRIMARY KEY,
    status TEXT NOT NULL,
    trigger_source TEXT NOT NULL,
    started_at TEXT,
    finished_at TEXT,
    error_message TEXT
  );
`;
