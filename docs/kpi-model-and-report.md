# Stage 5 and 8 – Engineering KPI model and the Power BI report

**Status:** Built and tested in Power BI Desktop with made-up test data (2026-12-04). For review.
**Depends on you for:** the final KPI list, owners, targets and thresholds (blueprint Q4, Q5). Nothing here invents them.

## 1. What was added

| Path | What it is |
|---|---|
| `templates/WOR_Register.xlsx` | Three new sheets: **KPIs**, **KPIThresholds**, **KPIActuals**, and the setting `KPIReportingWeekOffset` |
| `powerquery/register/KPIs.pq`, `KPIThresholds.pq`, `KPIActuals.pq` | Load, validate and shape the KPI tables |
| `powerquery/checks/chk_KPIs.pq` | Warns when an active KPI has no threshold, or no value for a held meeting's KPI week |
| `powerbi/measures.dax` | 18 new KPI measures (section "Engineering KPIs") |
| `powerbi/report_pages.py` | The 7 report pages and their visuals |
| `tools/build_pbip.py` | Builds the whole Power BI project from the files above |
| `powerbi/WOR/` | The generated Power BI project. Open `WOR.pbip` in Power BI Desktop. |

## 2. KPI model

**Catalogue.** The KPIs sheet is pre-filled with the 14 provisional KPIs from blueprint section 4, all with `Status = Proposed`, no owner and no target. Set a KPI to `Active` only when it is really measured. An active KPI must have an owner and a department (checked).

**Thresholds** (one row per change, effective-dated). Columns: KPICode, EffectiveFrom, Target, WarningThreshold, CriticalThreshold, ApprovedBy, Comment. A new target is a new row. Past weeks keep the thresholds that applied then. Checked: the order must match the KPI's direction (for "Higher is better", Target ≥ Warning ≥ Critical; reversed for "Lower is better"), and Warning and Critical are set together.

**Weekly values** (append-only). One row per KPI per week: KPICode, WeekStart (a Monday), ActualValue, Comment, EnteredBy, EnteredOn. A second row for the same KPI and week is flagged as a duplicate, so history cannot be overwritten silently.

**Status rule [Confirmed by you, 2026-12-04].** Decided in one place only, `KPIActuals.pq`:

| Status | When |
|---|---|
| Critical | worse than the CriticalThreshold |
| Warning | worse than the WarningThreshold |
| On track | otherwise |
| No threshold / No data / Info | no thresholds in force / no value that week / an information-only KPI |

"Worse" means lower for "Higher is better" KPIs and higher for "Lower is better" KPIs. The Target is shown next to each value, and a separate `TargetMet` column says whether it was reached. Previous-week value, change and trend (Improving / Worsening) are calculated the same way.

**Which week a meeting shows [Confirmed by you, 2026-12-04: offset 1].** `KPIReportingWeekOffset = 1` in Settings means a meeting shows the KPIs of the week before the meeting week (a Monday meeting reviews last week). Set it to 0 if the meeting reviews its own week.

**KPIs selected on 2026-12-04** (Status = Active in the template): ENG-X3 Overdue Engineering Actions, ENG-S1 Milestone Achievement Rate, ENG-X7 High or Critical Risks Without a Current Response (new), and the EVM KPIs ENG-C1 to ENG-C5 for every project. ENG-S1 and ENG-X7 are typed weekly by their owner in KPIActuals until you confirm where engineering keeps milestone and risk data. Owners, departments and thresholds are still needed for each.

**EVM (ENG-C1 to ENG-C5).** New register sheet **EVM**: one row per project per week with ProjectCode, ProjectName, WeekStart, PV, EV, AC (cumulative to date, from a cost-loaded baseline), BAC, EnteredBy, EnteredOn, Comment. `EVM.pq` is the only place the formulas live: SPI = EV/PV, CPI = EV/AC, SV = EV−PV, CV = EV−AC, EAC = BAC/CPI. A row with PV, EV or AC missing is flagged and gives no index; nothing is estimated. `KPIActuals.pq` adds one row per EVM KPI per week for all projects together (totals of the valid rows; EAC only when every project has a BAC), so these KPIs get the same thresholds, status, previous week and trend as the others. Typing a value for ENG-C1 to C5 or ENG-X3 in KPIActuals is flagged. Page 2 shows an "Earned value by project" table for the KPI week. A project register for investment management stays in Phase 2; ProjectCode here is only the label for the EVM breakdown.

**ENG-X3 Overdue Engineering Actions** is calculated from the shared action tracker, so nobody types it. Decided 2026-12-04 (after the external review): it counts the overdue actions of the Engineering department, from whatever WOR section they came. The department is the action's own DepartmentID (kept on the row, so a later transfer of the owner does not rewrite history), or the owner's department when that is empty. Settings[EngineeringDepartmentID] names the Engineering department; when it is empty ENG-X3 shows "No data". The RAG rule stays as confirmed: a value exactly on a threshold stays in the better band (tested with ENG-S4 at exactly its critical value, Warning). ENG-C5 is labelled "EAC (CPI-based)". EVM KPIs (SPI, CPI, SV, CV, EAC) stay Proposed until a valid cost-loaded baseline exists (spec 4.3).

## 3. Report pages

Every page has the same meeting drop-down (synced). It lists held and planned meetings, newest first, and opens on the newest one.

| Page | Agenda section | Contents |
|---|---|---|
| 1 WOR Overview | 6, 7, 8 + summary | Meeting, open/overdue actions, escalated topics, KPIs critical/warning, data quality; the three priorities and the priority check; last week's priorities open/done; recognition, feedback, decisions. SHE and Purchasing show "waiting for the workbook". |
| 2 Engineering KPIs | 2 | KPI week; counts on track / warning / critical / missing; KPI table (actual, previous week, change, trend, target, warning, critical, coloured status, owner) for active KPIs; weekly trend chart |
| 3 SHE | 1 | Placeholder until the SHE workbook is mapped |
| 4 Purchasing | 3 | Placeholder until the Purchasing workbook is mapped |
| 5 Actions & Escalations | 4, 5 | Action and escalation counts as of the meeting date; open actions table with overdue flag; escalation history; open and overdue actions by department and by owner |
| 6 WOR History | all | One row per meeting with that week's figures; actions created and completed per week; all priorities with status; all decisions |
| 7 Data Quality | – | Validation issues, import log, agenda with calculated time slots |

## 4. Test results (test register, meeting WOR-2026-W49)

All values matched what the test data was built to produce:

- KPI week 23 Nov 2026 (offset 1). ENG-S2: 84 (previous 82, +2, Improving), thresholds 95/85/75 from the second threshold row, so effective dating works, status **Warning**. ENG-S4: no value that week (previous 6), so **No data** and 1 missing value.
- Meeting W48 (KPI week 16 Nov): ENG-S4 = 6 against critical 5, so **Critical**; ENG-S2 = 82 against warning 80, so On track.
- Overdue engineering actions: 1. Validation issues: 4 (the 2 from before, the unknown KPI code ENG-ZZ, and the missing ENG-S4 value as a warning).
- Actions and escalations: open 4, overdue 1, due this week 1, overdue from previous weeks 1, completed this week 0, due date changed 1; escalations still open 2, awaiting decision 1, new 0, de-escalated 1. Priorities: 2 recorded ("needs exactly 3"); last week's 2 open, 1 done.

## 5. How to open and refresh

1. Copy `powerbi/WOR/` to the PC (it is already at `C:\Users\User\Documents\WOR\pbip\` on the test PC).
2. Open `WOR.pbip` in Power BI Desktop.
3. If the register is somewhere else: **Transform data > Edit parameters > RegisterPath**, then **Refresh**.

To change queries, measures or pages, edit the source files and run `python tools/build_pbip.py --register "<full path to WOR_Register.xlsx>"`. Desktop then offers to apply the changed files. Changes made only in Desktop are not copied back to the source files.

## 6. Open points

- ~~Confirm the status rule and `KPIReportingWeekOffset`~~ Confirmed 2026-12-04.
- Confirm which KPIs become Active, with owners, targets and thresholds (Q4, Q5).
- Pages 3 and 4 wait for the SHE and Purchasing workbooks.
- Per-project or per-department KPI breakdowns are added when the real KPI data shows they are needed.
- The **Calendar** date table (spec 6.2) is built in Power Query (`powerquery/model/Calendar.pq`). A DAX calendar was tried first and caused a circular reference on refresh. KPIActuals[WeekStart] is related to it; Actions[CreatedDate] and [CompletionDate] are related but inactive and used by the weekly trend measures.
- Owner and department charts show a "(Blank)" column for actions or KPIs without a valid owner or department. These rows are also listed as validation issues.
- The test file was saved in the Power BI Project format; `WOR_Phase1.pbix` from the earlier test is no longer needed.
