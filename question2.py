from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Protocol


class StatePublisher(Protocol):
    def publish_state(self, entity_name: str, state: Dict[str, object]) -> None:
        ...


@dataclass
class SnowflakePublisher:
    table_name: str

    def publish_state(self, entity_name: str, state: Dict[str, object]) -> None:
        print(f"[Snowflake] {entity_name} -> {self.table_name}: {state}")


@dataclass
class EventHubPublisher:
    hub_name: str

    def publish_state(self, entity_name: str, state: Dict[str, object]) -> None:
        print(f"[EventHub] {entity_name} -> {self.hub_name}: {state}")


class Publishable:
    """Composition component for publishing entity state changes."""

    def __init__(self, publisher: StatePublisher) -> None:
        self._publisher = publisher

    def publish(self, name: str, state: Dict[str, object]) -> None:
        self._publisher.publish_state(name, state)


class Deal:
    def __init__(self, name: str, nav: float, liquidity: float, publisher: Publishable) -> None:
        self.name = name
        self.nav = nav
        self.liquidity = liquidity
        self.publisher = publisher

    def publish_state(self) -> None:
        self.publisher.publish(self.name, {"nav": self.nav, "liquidity": self.liquidity})


class Security:
    def __init__(self, symbol: str, issuer: str, publisher: Publishable) -> None:
        self.symbol = symbol
        self.issuer = issuer
        self.publisher = publisher

    def publish_state(self) -> None:
        self.publisher.publish(self.symbol, {"issuer": self.issuer})


class Allocation:
    def __init__(self, account_id: str, amount: float, publisher: Publishable) -> None:
        self.account_id = account_id
        self.amount = amount
        self.publisher = publisher

    def publish_state(self) -> None:
        self.publisher.publish(self.account_id, {"amount": self.amount})


if __name__ == "__main__":
    snowflake = SnowflakePublisher(table_name="deal_state")
    event_hub = EventHubPublisher(hub_name="deal_updates")

    deal = Deal("Deal1", 100.0, 20.0, Publishable(snowflake))
    security = Security("XYZ", "Issuer Inc.", Publishable(event_hub))
    allocation = Allocation("acct-123", 50_000.0, Publishable(snowflake))

    deal.publish_state()
    security.publish_state()
    allocation.publish_state()
