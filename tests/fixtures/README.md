# Test fixtures

**Synthetic, and deliberately small.** *Every number here is invented.*

They exist because on 19.12.2026 the real files these tests read were moved to a private
repository, and a test that needs private data fails in CI -- which is what happened.

*What these tests protect is a STRUCTURE:* that a published arrivals figure carries the window it
was measured over, and that reconciliation arithmetic holds. **Neither property needs a real
payer row to be true.**

| file | the shape it stands in for |
|---|---|
| `arrivals_2026-12-03.json` | `snapshots/arrivals_*.json` |
| `demand_census.json` | `snapshots/demand_census.json` |
| `settlement_reconciliation.json` | `docs/SETTLEMENT_RECONCILIATION.json` |
