from __future__ import annotations

from dataclasses import dataclass


class BadDeal:
    """A class that mixes public state, no validation, and side effects."""

    def __init__(self, name: str, nav: float, liquidity: float) -> None:
        self.name = name
        self.nav = nav
        self.liquidity = liquidity
        self.status = "draft"

    def mutate(self, nav: float, liquidity: float, destination: str) -> None:
        # Direct mutation without validation
        self.nav = nav
        self.liquidity = liquidity
        self.status = "mutated"
        # I/O side effect mixed into business logic
        with open(destination, "w", encoding="utf-8") as stream:
            stream.write(f"{self.name},{self.nav},{self.liquidity},{self.status}\n")


@dataclass
class DealState:
    name: str
    nav: float
    liquidity: float
    status: str = "draft"

    def update(self, nav: float, liquidity: float) -> None:
        self._validate(nav, liquidity)
        self.nav = nav
        self.liquidity = liquidity
        self.status = "updated"

    def _validate(self, nav: float, liquidity: float) -> None:
        if nav < 0:
            raise ValueError("NAV must be >= 0")
        if liquidity < 0:
            raise ValueError("Liquidity must be >= 0")


class DealPersistence:
    def __init__(self, destination: str) -> None:
        self.destination = destination

    def save(self, deal: DealState) -> None:
        with open(self.destination, "a", encoding="utf-8") as stream:
            stream.write(f"{deal.name},{deal.nav},{deal.liquidity},{deal.status}\n")


if __name__ == "__main__":
    bad = BadDeal("LegacyDeal", 10.0, 5.0)
    bad.mutate(12.0, 6.0, "bad_output.csv")

    good = DealState("RefactoredDeal", 10.0, 5.0)
    good.update(12.0, 6.0)
    persistence = DealPersistence(destination="good_output.csv")
    persistence.save(good)
    print(good)
