export interface AppConfig {
  port: number;
  databasePath: string;
}

export function loadConfig(env: NodeJS.ProcessEnv = process.env): AppConfig {
  const port = Number.parseInt(env.PORT ?? "3001", 10);

  return {
    port: Number.isNaN(port) ? 3001 : port,
    databasePath: env.DATABASE_PATH ?? "data/portfolio.db",
  };
}
