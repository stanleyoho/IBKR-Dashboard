# codex-ib-check

Single-user, broker-agnostic portfolio sync PoC for Interactive Brokers first, with room for future broker adapters such as Fubon.

以 Interactive Brokers 為第一個 connector、並預留未來擴充富邦等券商的單人用 broker-agnostic 投資組合同步 PoC。

## Overview / 專案摘要

This repository is a local-first portfolio dashboard PoC. It focuses on a narrow read-only slice:

- refresh portfolio positions on demand
- display latest balances and sync status
- support market-hours polling through broker adapters
- keep broker-specific logic behind a shared adapter boundary

這個 repo 是一個以本機為主的投資組合 dashboard PoC，目前只處理明確收斂的唯讀範圍：

- 手動刷新持股資料
- 顯示最新餘額與同步狀態
- 透過 broker adapter 支援交易時段 polling
- 把券商差異封裝在共享 adapter 邊界後面

## Current Status / 目前狀態

Implemented today:

- broker-agnostic domain models for accounts, balances, and positions
- `IBKRAdapter` integration scaffold and sync orchestration
- manual `Refresh` flow from UI to `/api/refresh`
- polling service wiring for brokers that support polling
- local SQLite persistence
- redesigned dual-core portfolio dashboard UI
- Dockerfile, `docker-compose.yml`, and an IBKR auth runbook

目前已完成：

- broker-agnostic 的帳戶、餘額、持股 domain model
- `IBKRAdapter` 與同步流程骨架
- 從 UI 到 `/api/refresh` 的手動 `Refresh` 流程
- 對支援 polling 的 broker 接上 polling service
- 本機 SQLite 持久化
- 重新設計後的雙核心 portfolio dashboard UI
- Dockerfile、`docker-compose.yml` 與 IBKR auth runbook

The current dashboard direction centers on:

- a dual-core homepage with `portfolio snapshot + system health`
- a decision-support row for top holdings, allocation, and concentration cues
- monitoring states for `stable`, `attention`, and `action-required`

目前 dashboard 主線包括：

- 以 `portfolio snapshot + system health` 為核心的雙欄首頁
- 顯示前幾大持倉、配置摘要與集中度提示的 decision-support row
- `stable`、`attention`、`action-required` 三段監控狀態

Current verification status:

- `npm run typecheck` passed
- `npm run test` passed
- `npm run test:e2e` passed
- `npm run build` passed
- `docker compose up --build` is documented, but not smoke-tested on this machine because the local `docker` CLI is not installed yet

目前驗證狀態：

- `npm run typecheck` 已通過
- `npm run test` 已通過
- `npm run test:e2e` 已通過
- `npm run build` 已通過
- `docker compose up --build` 已有文件與設定，但因這台機器尚未安裝本地 `docker` CLI，還沒完成 smoke test

## Architecture / 架構摘要

The PoC is a modular monolith with broker-specific logic isolated behind adapters.

- `src/shared`: shared domain models and market-hours logic
- `src/server`: Fastify app, sync services, broker registry, SQLite repositories
- `src/client`: dashboard UI, refresh flow, and API client
- `docs/`: product overview and IBKR auth workflow documentation

這個 PoC 採模組化單體，券商差異收斂在 adapter 後面。

- `src/shared`：共享 domain model 與 market-hours 邏輯
- `src/server`：Fastify app、同步服務、broker registry、SQLite repository
- `src/client`：dashboard UI、refresh 流程與 API client
- `docs/`：產品摘要與 IBKR auth workflow 文件

The current default runtime shape is:

- UI: `http://localhost:3000`
- API: `http://localhost:3001`
- SQLite DB: `data/portfolio.db`

目前預設執行形態：

- UI：`http://localhost:3000`
- API：`http://localhost:3001`
- SQLite DB：`data/portfolio.db`

## Local Development / 本機開發

### Prerequisites / 前置需求

- Node.js 22+
- npm

If you want to run the documented container workflow later:

- Docker Desktop or equivalent Docker engine
- IBKR Client Portal Gateway on the same host machine

若之後要跑文件中的 container workflow，還需要：

- Docker Desktop 或同等 Docker engine
- 與 container 同主機的 IBKR Client Portal Gateway

### Install and run / 安裝與啟動

```bash
npm install
npm run dev
```

This starts:

- Vite client on `http://localhost:3000`
- a watched server process, but the current `src/server/index.ts` is still a bootstrap placeholder

這會啟動：

- `http://localhost:3000` 的 Vite client
- 一個會監看的 server process，但目前的 `src/server/index.ts` 仍是 bootstrap placeholder

For now, `npm run dev` is useful for client iteration and general local editing, not a full end-to-end runtime path.

目前 `npm run dev` 比較適合前端迭代與一般本機編修，還不是完整的端到端執行路徑。

### Build / 建置

```bash
npm run build
```

## Verification / 驗證

Run the same checks currently used for this PoC:

```bash
npm run typecheck
npm run test
npm run test:e2e
npm run build
```

目前這個 PoC 的主要驗證指令就是：

```bash
npm run typecheck
npm run test
npm run test:e2e
npm run build
```

## Known Limitations / 已知限制

- The IBKR flow is still constrained by manual session authentication requirements.
- The current server entrypoint is still a bootstrap placeholder; the built Docker workflow uses the built server app directly.
- `IBKRAdapter` is scaffolded for the product slice and future integration work, not a production-ready live brokerage integration.
- `FubonAdapter` is not implemented yet.
- Docker workflow docs exist, but the compose flow has not been smoke-tested on this machine yet.

目前已知限制：

- IBKR 流程仍受限於人工 session 驗證限制。
- 目前 `src/server/index.ts` 仍是 bootstrap placeholder；Docker workflow 直接使用 build 後的 server app。
- `IBKRAdapter` 目前是為產品切片與後續整合預留的 scaffold，還不是 production-ready 的 live brokerage integration。
- `FubonAdapter` 尚未實作。
- Docker workflow 雖然已有文件，但在這台機器上尚未完成 compose smoke test。

## Docs / 延伸文件

- [Portfolio PoC Overview](docs/product/portfolio-poc-overview.md)
- [IBKR Auth Flow Runbook](docs/runbooks/ibkr-auth-flow.md)

## Future Direction / 後續方向

- complete real IBKR session-backed integration work
- add a real `FubonAdapter`
- harden polling and auth-state handling around live broker sessions
- finish Docker smoke testing once the local Docker CLI is available

後續方向：

- 補上真正接到 IBKR session 的整合
- 新增實際可用的 `FubonAdapter`
- 強化 live broker session 下的 polling 與 auth-state handling
- 等本機 Docker CLI 可用後完成 Docker smoke test
