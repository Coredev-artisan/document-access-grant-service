# Solution Notes

- **Architecture:** Organized into a clean, practical `api/`, `services/`, `models/`, `schemas/`, and `db/` layered structure. This separates concerns without over-engineering.
- **Async SQLAlchemy:** Used `asyncpg` with SQLAlchemy 2.0 to ensure the API handles high concurrent I/O efficiently, a common expectation in modern backend systems.
- **Soft Revokes:** Grants are revoked by setting a `revoked_at` timestamp rather than hard-deleting the row. This preserves historical data which is important for auditing document access over time.
- **Limitations:** Currently lacking real Authentication/Authorization (like JWT). `creator_id` is trusted from request payloads, and pagination is basic `offset/limit`. These are practical tradeoffs to focus on the core business logic.
- **Concurrency:** The 'only one active grant' rule is validated in the service layer. Without database-level unique constraints or row locking, this is vulnerable to race conditions under high concurrent load.
