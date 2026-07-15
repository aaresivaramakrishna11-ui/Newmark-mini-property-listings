from __future__ import annotations

import datetime
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Protocol


class Observable:
    """A lightweight observable implementation for state change notifications."""

    def __init__(self) -> None:
        self._subscribers: List[Callable[[Dict[str, Any]], None]] = []

    def subscribe(self, handler: Callable[[Dict[str, Any]], None]) -> None:
        if handler not in self._subscribers:
            self._subscribers.append(handler)

    def unsubscribe(self, handler: Callable[[Dict[str, Any]], None]) -> None:
        if handler in self._subscribers:
            self._subscribers.remove(handler)

    def notify(self, event: Dict[str, Any]) -> None:
        for handler in list(self._subscribers):
            handler(event)


class Deal(ABC, Observable):
    """Base deal type with common validation and observable state."""

    def __init__(self, name: str, nav: float, liquidity: float) -> None:
        super().__init__()
        self.name = name
        self.nav = nav
        self.liquidity = liquidity
        self.status = "draft"

    @abstractmethod
    def is_eligible(self, nav: float, liquidity_threshold: float) -> bool:
        raise NotImplementedError

    def update_nav(self, nav: float) -> None:
        self.nav = nav
        self.status = "nav_updated"
        self.notify(self._build_event())

    def update_liquidity(self, liquidity: float) -> None:
        self.liquidity = liquidity
        self.status = "liquidity_updated"
        self.notify(self._build_event())

    def _build_event(self) -> Dict[str, Any]:
        return {
            "type": "deal.state_changed",
            "name": self.name,
            "status": self.status,
            "nav": self.nav,
            "liquidity": self.liquidity,
            "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
        }


class PrivateDeal(Deal):
    """Private deals require both liquidity and lockup expiry validation."""

    def __init__(
        self,
        name: str,
        nav: float,
        liquidity: float,
        lockup_end: datetime.date,
    ) -> None:
        super().__init__(name, nav, liquidity)
        self.lockup_end = lockup_end

    def is_eligible(self, nav: float, liquidity_threshold: float) -> bool:
        lockup_ok = datetime.date.today() >= self.lockup_end
        liquidity_ok = self.liquidity >= liquidity_threshold
        nav_ok = self.nav >= nav
        return lockup_ok and liquidity_ok and nav_ok


class PublicDeal(Deal):
    """Public deals validate eligibility only by NAV and liquidity threshold."""

    def is_eligible(self, nav: float, liquidity_threshold: float) -> bool:
        return self.nav >= nav and self.liquidity >= liquidity_threshold


class StatePublisher(Protocol):
    def publish_state(self, entity_name: str, state: Dict[str, Any]) -> None:
        ...


@dataclass
class SnowflakeWriter:
    """Writes a snapshot of state changes to Snowflake."""
    target_table: str

    def publish_state(self, entity_name: str, state: Dict[str, Any]) -> None:
        print(f"[SnowflakeWriter] {entity_name} -> {self.target_table}: {state}")


@dataclass
class EventHubPublisher:
    """Sends a state change event to an event hub."""
    hub_name: str

    def publish_state(self, entity_name: str, state: Dict[str, Any]) -> None:
        print(f"[EventHubPublisher] {entity_name} -> {self.hub_name}: {state}")


@dataclass
class StatefulEntity:
    """Composition wrapper for publishing state changes from any domain object."""
    name: str
    publisher: StatePublisher

    def publish(self, state: Dict[str, Any]) -> None:
        self.publisher.publish_state(self.name, state)


class DealStateBroadcaster:
    """A reusable helper that sends state changes to multiple publishers."""

    def __init__(self, publishers: List[StatePublisher]) -> None:
        self._publishers = publishers

    def publish(self, entity_name: str, state: Dict[str, Any]) -> None:
        for publisher in self._publishers:
            publisher.publish_state(entity_name, state)


class UIListener:
    def __init__(self) -> None:
        self.events: List[Dict[str, Any]] = []

    def handle(self, event: Dict[str, Any]) -> None:
        self.events.append(event)
        print(f"[UI] refreshed deal view for {event['name']} with status {event['status']}")


class AuditLogListener:
    def __init__(self) -> None:
        self.records: List[Dict[str, Any]] = []

    def handle(self, event: Dict[str, Any]) -> None:
        self.records.append(event)
        print(f"[AuditLog] logged event for {event['name']}: {event['status']}")


class SnowflakeListener:
    def handle(self, event: Dict[str, Any]) -> None:
        print(f"[SnowflakeListener] persisted deal event for {event['name']}")


@dataclass
class LegacyDeal:
    """Legacy class with poor encapsulation and mixed responsibilities."""
    name: str
    nav: float
    liquidity: float
    status: str = field(default="draft")

    def mutate(self, nav: float, liquidity: float, destination: str) -> None:
        # This is intentionally bad practice and shown for refactor comparison.
        self.nav = nav
        self.liquidity = liquidity
        self.status = "mutated"
        with open(destination, "w", encoding="utf-8") as output_file:
            output_file.write(f"{self.name},{self.nav},{self.liquidity},{self.status}\n")


@dataclass
class RefactoredDeal:
    """Encapsulates validation, state changes, and side effects separately."""
    name: str
    nav: float
    liquidity: float
    status: str = field(default="draft")

    def update(self, nav: float, liquidity: float) -> None:
        self._validate_nav(nav)
        self._validate_liquidity(liquidity)
        self.nav = nav
        self.liquidity = liquidity
        self.status = "updated"

    def _validate_nav(self, nav: float) -> None:
        if nav < 0:
            raise ValueError("NAV must be non-negative")

    def _validate_liquidity(self, liquidity: float) -> None:
        if liquidity < 0:
            raise ValueError("Liquidity must be non-negative")


@dataclass
class StateSink:
    destination: str

    def write(self, deal: RefactoredDeal) -> None:
        with open(self.destination, "a", encoding="utf-8") as output_file:
            output_file.write(f"{deal.name},{deal.nav},{deal.liquidity},{deal.status}\n")
