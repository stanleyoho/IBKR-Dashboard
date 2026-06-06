from __future__ import annotations

from app.domain.portfolio.repositories import PortfolioRepository
from app.domain.portfolio.schemas import (
    BalanceSnapshotRead,
    BrokerAccountRead,
    PortfolioSnapshotRead,
    PositionRead,
)


class PortfolioSnapshotService:
    def __init__(self, repository: PortfolioRepository) -> None:
        self._repository = repository

    async def get_snapshot(self) -> PortfolioSnapshotRead:
        accounts = list(await self._repository.list_broker_accounts())
        balances = []
        positions = []

        for account in accounts:
            latest_balance = await self._repository.get_latest_balance_snapshot(account.id)
            if latest_balance is not None:
                balances.append(BalanceSnapshotRead.model_validate(latest_balance))

            account_positions = await self._repository.list_positions(account.id)
            positions.extend(
                PositionRead.model_validate(position) for position in account_positions
            )

        last_synced_at = max(
            (account.last_synced_at for account in accounts if account.last_synced_at is not None),
            default=None,
        )

        return PortfolioSnapshotRead(
            accounts=[BrokerAccountRead.model_validate(account) for account in accounts],
            balances=balances,
            positions=positions,
            last_synced_at=last_synced_at,
        )
