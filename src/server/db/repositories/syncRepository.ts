import Database from "better-sqlite3";

import type { BrokerId, SyncJob } from "../../../shared/domain/models";

type DatabaseInstance = InstanceType<typeof Database>;

export interface SyncRepository {
  getLatestJob: (brokerId: BrokerId) => SyncJob | null;
  upsertJob: (job: SyncJob) => void;
}

export function createSyncRepository(database: DatabaseInstance): SyncRepository {
  const getLatestJobStatement = database.prepare(
    `
      SELECT
        broker_id AS brokerId,
        status,
        trigger_source AS trigger,
        started_at AS startedAt,
        finished_at AS finishedAt,
        error_message AS errorMessage
      FROM sync_jobs
      WHERE broker_id = ?
    `,
  );

  const upsertJobStatement = database.prepare(
    `
      INSERT INTO sync_jobs (
        broker_id,
        status,
        trigger_source,
        started_at,
        finished_at,
        error_message
      ) VALUES (?, ?, ?, ?, ?, ?)
      ON CONFLICT (broker_id) DO UPDATE SET
        status = excluded.status,
        trigger_source = excluded.trigger_source,
        started_at = excluded.started_at,
        finished_at = excluded.finished_at,
        error_message = excluded.error_message
    `,
  );

  return {
    getLatestJob(brokerId) {
      return (getLatestJobStatement.get(brokerId) as SyncJob | undefined) ?? null;
    },
    upsertJob(job) {
      upsertJobStatement.run(
        job.brokerId,
        job.status,
        job.trigger,
        job.startedAt,
        job.finishedAt,
        job.errorMessage,
      );
    },
  };
}
