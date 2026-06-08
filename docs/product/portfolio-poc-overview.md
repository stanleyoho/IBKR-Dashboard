# Portfolio PoC Overview

## Product Goal

This project is a single-user portfolio visibility PoC for Interactive Brokers. The immediate goal is simple: let one operator run a local app, refresh account data on demand, and keep a path open for market-hours polling.

## Read-Only Scope

The PoC is intentionally read-only.

- It reads account balances and portfolio positions.
- It tracks sync status and auth-related operational state.
- It does not place orders.
- It does not handle transfers, funding, or account administration.

That scope keeps the product small enough to validate the integration pattern before any larger onboarding or commercial work starts.

## Broker-Agnostic Architecture

The codebase separates shared portfolio models, broker adapter contracts, sync orchestration, and persistence.

- Shared domain types define the product-owned account, balance, and position shapes.
- Broker adapters map external broker payloads into those shared types.
- The sync service owns refresh timing, persistence writes, and error capture.
- The UI reads product-shaped data instead of broker-native payloads.

This matters because IBKR is only the first broker. The same product shell is meant to support future adapters, including Taiwan-focused brokers such as Fubon, without rewriting the app around IBKR-specific models.

## Why This Supports Future Onboarding

This PoC doubles as onboarding material for the later OAuth and multi-broker phase.

- It explains the smallest useful product slice.
- It shows the operational dependency on manual IBKR authentication.
- It documents the boundary between broker-specific concerns and product-owned concerns.
- It provides a concrete artifact set for future sales, partner, or implementation conversations.

In practice, this document gives future teammates a short answer to three questions: what the product does now, what it explicitly avoids, and why the current shape is the right foundation for a larger integration program.

## Dashboard Direction

The homepage is intentionally split into four layers:

- portfolio snapshot
- decision support
- detailed positions workspace
- operational system strip

This keeps the product useful for both portfolio review and sync/auth trust checks, without turning the page into either a generic admin dashboard or a full intraday trading terminal.
