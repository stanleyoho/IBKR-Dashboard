import { describe, expect, it } from "vitest";

import { buildApp } from "../../src/server/app";

describe("POST /api/refresh", () => {
  it("returns 503 when broker is not configured", async () => {
    const app = await buildApp({
      port: 3001,
      databasePath: ":memory:",
    });

    try {
      const response = await app.inject({
        method: "POST",
        url: "/api/refresh",
      });

      expect(response.statusCode).toBe(503);
      expect(response.json()).toEqual({
        error: "Broker not configured",
      });
    } finally {
      await app.close();
    }
  });
});
