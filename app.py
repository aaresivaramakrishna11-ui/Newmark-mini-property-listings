from __future__ import annotations

import datetime
from deal_models import (
    AuditLogListener,
    LegacyDeal,
    PrivateDeal,
    PublicDeal,
    RefactoredDeal,
    SnowflakeListener,
    UIListener,
)


def main() -> None:
    print("Deploying a professional design for deal eligibility, composition, and observer patterns.")

    ui = UIListener()
    audit = AuditLogListener()
    snowflake_listener = SnowflakeListener()

    private_deal = PrivateDeal(
        name="Private Opportunity",
        nav=12.4,
        liquidity=9.5,
        lockup_end=datetime.date.today() - datetime.timedelta(days=1),
    )

    public_deal = PublicDeal(
        name="Public Offering",
        nav=15.0,
        liquidity=11.0,
    )

    private_deal.subscribe(ui.handle)
    private_deal.subscribe(audit.handle)
    private_deal.subscribe(snowflake_listener.handle)

    public_deal.subscribe(ui.handle)
    public_deal.subscribe(audit.handle)
    public_deal.subscribe(snowflake_listener.handle)

    print("Private deal eligible?", private_deal.is_eligible(nav=10.0, liquidity_threshold=8.0))
    print("Public deal eligible?", public_deal.is_eligible(nav=10.0, liquidity_threshold=8.0))

    private_deal.update_nav(13.0)
    public_deal.update_liquidity(12.0)

    refactored_deal = RefactoredDeal(name="Refactored Equity", nav=20.0, liquidity=12.0)
    refactored_deal.update(nav=21.0, liquidity=13.0)
    print(refactored_deal)

    legacy = LegacyDeal(name="Legacy Equity", nav=5.0, liquidity=2.0)
    legacy.mutate(nav=6.0, liquidity=3.5, destination="legacy_output.csv")
    print("Legacy deal mutated, written to legacy_output.csv")

    print("Composition example: publishers deliver state without inheritance coupling.")


if __name__ == "__main__":
    main()
