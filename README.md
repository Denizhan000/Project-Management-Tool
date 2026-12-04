# Factory Weekly Operating Review (WOR) System

Digital support for the factory's weekly WOR meeting: SHE, Purchasing and Engineering KPIs, shared actions, escalations, weekly priorities and meeting history, reported in Power BI.

- **Specification:** [CLAUDE.md](CLAUDE.md) (development baseline)
- **Current stage:** Phase 1 Implementation Blueprint, see [docs/phase1-blueprint.md](docs/phase1-blueprint.md)

Phase 1 only. Investment management (Phase 2) and Power Apps, SAP, notifications and multi-factory support (Phase 3) are out of scope for now.

## Repository layout

| Path | Contents |
|---|---|
| `docs/` | Blueprint and stage documentation |
| `templates/` | Excel templates (WOR register) |
| `powerquery/` | Power Query (M) queries and functions, one file per query |
| `powerbi/` | DAX measures |
| `tools/` | Optional developer tools (Python), not part of the weekly process |

Setup: [docs/register-and-powerquery.md](docs/register-and-powerquery.md)
