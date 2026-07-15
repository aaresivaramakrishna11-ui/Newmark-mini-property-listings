from __future__ import annotations

import datetime
from abc import ABC, abstractmethod
from typing import Any, Callable, Dict, List


class DealSubject:
    def __init__(self, name: str, nav: float, liquidity: float) -> None:
        self.name = name
        self.nav = nav
        self.liquidity = liquidity
        self._subscribers: List[Callable[[Dict[str, Any]], None]] = []

    def subscribe(self, callback: Callable[[Dict[str, Any]], None]) -> None:
        if callback not in self._subscribers:
            self._subscribers.append(callback)

    def unsubscribe(self, callback: Callable[[Dict[str, Any]], None]) -> None:
        if callback in self._subscribers:
            self._subscribers.remove(callback)

    def _notify(self, payload: Dict[str, Any]) -> None:
        for subscriber in self._subscribers:
            subscriber(payload)

    def update_nav(self, nav: float) -> None:
        self.nav = nav
        event = self._build_event("nav_updated")
        self._notify(event)

    def update_liquidity(self, liquidity: float) -> None:
        self.liquidity = liquidity
        event = self._build_event("liquidity_updated")
        self._notify(event)

    def _build_event(self, status: str) -> Dict[str, Any]:
        return {
            "type": "deal.updated",
            "name": self.name,
            "status": status,
            "nav": self.nav,
            "liquidity": self.liquidity,
            "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
        }


class Listener(ABC):
    @abstractmethod
    def handle(self, event: Dict[str, Any]) -> None:
        ...


class UIListener(Listener):
    def handle(self, event: Dict[str, Any]) -> None:
        print(f"[UI] Deal {event['name']} refreshed: {event['status']}")


class AuditLogListener(Listener):
    def handle(self, event: Dict[str, Any]) -> None:
        print(f"[Audit] Recorded {event['name']} state change: {event['status']}")


class SnowflakeListener(Listener):
    def handle(self, event: Dict[str, Any]) -> None:
        print(f"[Snowflake] Persisted event for {event['name']}")


if __name__ == "__main__":
    deal = DealSubject(name="ObserverDeal", nav=30.0, liquidity=20.0)

    ui_listener = UIListener()
    audit_listener = AuditLogListener()
    snowflake_listener = SnowflakeListener()

    deal.subscribe(ui_listener.handle)
    deal.subscribe(audit_listener.handle)
    deal.subscribe(snowflake_listener.handle)

    deal.update_nav(31.0)
    deal.update_liquidity(21.0)
