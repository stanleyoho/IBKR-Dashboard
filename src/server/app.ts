import Database from "better-sqlite3";
import Fastify, { type FastifyInstance } from "fastify";
import { mkdirSync } from "node:fs";
import { dirname } from "node:path";

import { createBrokerRegistry, type BrokerRegistry } from "./brokers/registry";
import { loadConfig, type AppConfig } from "./config";
import { createAccountRepository } from "./db/repositories/accountRepository";
import { createPortfolioRepository } from "./db/repositories/portfolioRepository";
import { createSyncRepository } from "./db/repositories/syncRepository";
import { schemaSql } from "./db/schema";
import { createPollingService, type PollingService } from "./services/pollingService";
import { createPortfolioSyncService } from "./services/portfolioSyncService";

interface BuildAppDependencies {
  brokerRegistry?: BrokerRegistry;
}

export async function buildApp(
  config: AppConfig = loadConfig(),
  dependencies: BuildAppDependencies = {},
): Promise<FastifyInstance> {
  const app = Fastify();
  const parentDirectory = dirname(config.databasePath);

  if (config.databasePath !== ":memory:" && parentDirectory !== ".") {
    mkdirSync(parentDirectory, { recursive: true });
  }

  const database = new Database(config.databasePath);

  database.exec(schemaSql);

  const accountRepository = createAccountRepository(database);
  const portfolioRepository = createPortfolioRepository(database);
  const syncRepository = createSyncRepository(database);
  const brokerRegistry = dependencies.brokerRegistry ?? createBrokerRegistry([]);
  const syncServices = new Map<"ibkr" | "fubon", ReturnType<typeof createPortfolioSyncService>>();
  const pollingServices: PollingService[] = [];

  for (const brokerId of ["ibkr", "fubon"] as const) {
    const adapter = brokerRegistry.getAdapter(brokerId);

    if (adapter === null) {
      continue;
    }

    const syncService = createPortfolioSyncService({
      adapter,
      accountRepository,
      portfolioRepository,
      syncRepository,
    });

    syncServices.set(brokerId, syncService);

    if (adapter.getSyncCapabilities().supportsPolling) {
      const pollingService = createPollingService({
        refresh: syncService.refresh,
      });

      pollingService.start();
      pollingServices.push(pollingService);
    }
  }

  app.addHook("onClose", async () => {
    for (const pollingService of pollingServices) {
      pollingService.stop();
    }

    database.close();
  });

  app.post<{ Body?: { brokerId?: "ibkr" | "fubon" } }>("/api/refresh", async (request, reply) => {
    const brokerId = request.body?.brokerId ?? "ibkr";
    const service = syncServices.get(brokerId);

    if (service !== undefined) {
      try {
        const result = await service.refresh("manual");

        return reply.code(200).send(result);
      } catch (error) {
        return reply.code(500).send({
          error: error instanceof Error ? error.message : "Portfolio sync failed",
        });
      }
    }

    return reply.code(503).send({
      error: "Broker not configured",
    });
  });

  return app;
}
