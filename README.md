# Factory Weekly Operating Review (WOR) System

Digital support for the factory's weekly WOR meeting: SHE, Purchasing and Engineering KPIs, shared actions, escalations, weekly priorities and meeting history, reported in Power BI.

- **Specification:** [CLAUDE.md](CLAUDE.md) (development baseline)
- **Plan:** [docs/phase1-blueprint.md](docs/phase1-blueprint.md)
- **Built so far:** WOR register + Power Query ([docs/register-and-powerquery.md](docs/register-and-powerquery.md)), KPI model and report pages ([docs/kpi-model-and-report.md](docs/kpi-model-and-report.md)), acceptance test plan ([docs/test-plan.md](docs/test-plan.md)) and operating guide ([docs/operating-guide.md](docs/operating-guide.md)). Waiting for the SHE and Purchasing workbooks.

Phase 1 only. Investment management (Phase 2) and Power Apps, SAP, notifications and multi-factory support (Phase 3) are out of scope for now.

## Repository layout

| Path | Contents |
|---|---|
| `docs/` | Blueprint and stage documentation |
| `templates/` | Excel templates (WOR register) |
| `powerquery/` | Power Query (M) queries and functions, one file per query |
| `powerbi/` | DAX measures, report page definitions, and the generated Power BI project `powerbi/WOR/WOR.pbip` |
| `tools/` | Optional developer tools (Python), not part of the weekly process |

Setup: open `powerbi/WOR/WOR.pbip` in Power BI Desktop, set the RegisterPath parameter, refresh. Details in [docs/register-and-powerquery.md](docs/register-and-powerquery.md).
