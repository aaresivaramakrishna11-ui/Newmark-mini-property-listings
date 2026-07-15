# Deal Design Examples

This project demonstrates a professional Python design for technical screening scenarios.

## Included patterns

1. **Class hierarchy and polymorphism**
   - `Deal` is an abstract base class.
   - `PrivateDeal` and `PublicDeal` each implement `is_eligible(nav, liquidity_threshold)` differently.

2. **Composition vs. inheritance**
   - Shared publishing behavior is implemented via composition.
   - `SnowflakeWriter`, `EventHubPublisher`, and `DealStateBroadcaster` are reusable components.
   - This avoids rigid inheritance hierarchies and preserves single responsibility.

3. **Encapsulation and single responsibility**
   - `LegacyDeal` shows a bad design with public state and I/O inside a mutator.
   - `RefactoredDeal` separates validation, state mutation, and persistence.

4. **Observer pattern for UI and event listeners**
   - `Observable` supports subscribers that react to state changes.
   - `UIListener`, `AuditLogListener`, and `SnowflakeListener` are decoupled from `Deal`.

## Run the example

```powershell
cd C:\Users\sivar\deal_design
python app.py
```

## Screening answer files

- `question1.py` — class hierarchy and polymorphism design
- `question2.py` — composition vs inheritance for publishing state
- `question3.py` — refactor for encapsulation and single responsibility
- `question4.py` — observer pattern for UI, audit, and Snowflake updates

## Git branch

The work is committed on branch `screening-answers`.

## Notes

- This solution uses Python 3 type hints and dataclasses for clarity.
- The `Observable` pattern is intentionally lightweight and production-ready.
- The composition example can be extended to support Security and Allocation entities by sharing the same publisher objects.
