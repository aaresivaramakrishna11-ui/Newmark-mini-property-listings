from __future__ import annotations

import datetime
from abc import ABC, abstractmethod


class Deal(ABC):
    """Base deal interface defining eligibility behavior."""

    def __init__(self, name: str, nav: float, liquidity: float) -> None:
        self.name = name
        self.nav = nav
        self.liquidity = liquidity

    @abstractmethod
    def is_eligible(self, nav: float, liquidity_threshold: float) -> bool:
        raise NotImplementedError


class PrivateDeal(Deal):
    """Private deals add lockup expiry validation to eligibility."""

    def __init__(self, name: str, nav: float, liquidity: float, lockup_end: datetime.date) -> None:
        super().__init__(name, nav, liquidity)
        self.lockup_end = lockup_end

    def is_eligible(self, nav: float, liquidity_threshold: float) -> bool:
        lockup_ok = datetime.date.today() >= self.lockup_end
        liquidity_ok = self.liquidity >= liquidity_threshold
        nav_ok = self.nav >= nav
        return lockup_ok and liquidity_ok and nav_ok


class PublicDeal(Deal):
    """Public deals only require NAV and liquidity checks."""

    def is_eligible(self, nav: float, liquidity_threshold: float) -> bool:
        return self.nav >= nav and self.liquidity >= liquidity_threshold


if __name__ == "__main__":
    private = PrivateDeal(
        name="Private Alpha",
        nav=10.0,
        liquidity=8.0,
        lockup_end=datetime.date.today() - datetime.timedelta(days=1),
    )
    public = PublicDeal(name="Public Beta", nav=12.0, liquidity=10.0)

    print("Private eligible:", private.is_eligible(9.0, 7.0))
    print("Public eligible:", public.is_eligible(11.0, 9.0))
