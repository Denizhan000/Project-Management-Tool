# WOR System – Phase 1 Implementation Blueprint

**Status:** Draft for review (answers CLAUDE.md section 13)  
**Scope:** Phase 1 – WOR Foundation only. No investment management, Power Apps, SAP or multi-factory work.  
**Date:** 2026-12-04

### How to read this document

Every item is tagged:

| Tag | Meaning |
|---|---|
| **[Confirmed]** | Stated in the specification (CLAUDE.md) |
| **[Proposal]** | A design choice made here; open to change |
| **[Needs input]** | Cannot be decided until you provide a file or an answer (see section 8) |

The SHE and Purchasing workbooks have **not** been reviewed yet. Nothing in this document defines their columns, classifications or targets. Their mappings are left as blank slots that the Source Data Assessment (backlog stage 1) will fill.

---

## 1. System architecture

### 1.1 Layers

```
 ┌──────────────────────────── SharePoint / OneDrive folder (if IT permits) ────────────────────────────┐
 │  01_Sources (read-only for the report)          02_WOR_Register (owned by the WOR coordinator)       │
 │   ├─ SHE workbook (existing, unchanged)          └─ WOR_Register.xlsx                                │
 │   ├─ Purchasing workbook (existing, unchanged)       Meetings, Actions, ActionUpdates, Escalations,  │
 │   └─ Engineering KPI workbook (existing or new)      Priorities, Decisions, Recognition, Feedback,   │
 │                                                      KPI definitions/thresholds, Agenda, Departments,│
 │  03_Snapshots (weekly frozen copies, see 1.4)        Employees, Lists                                 │
 └───────────────────────────────────────────────────────────────────────────────────────────────────────┘
                                   │  Power Query (scheduled or manual refresh)
                                   ▼
 ┌─ Power BI semantic model ──────────────────────────────────────────────────────────────────────────────┐
 │  Staging   stg_*  : raw rows + SourceFile + SourceSheet + SourceRow + ImportTimestamp (no business logic)│
 │  Validate  val_*  : type checks, mandatory fields, duplicates, invalid dates -> IsValid flag + issue rows│
 │  Model     dim_* / fact_* : standardized tables (section 2), invalid rows kept and flagged, never dropped│
 │  Measures  DAX    : all KPI formulas and RAG status, thresholds read from KPIThresholds (one place only)│
 └────────────────────────────────────────────────────────────────────────────────────────────────────────┘
                                   │
                                   ▼
                     Power BI report – six pages (section 6)
```

**[Confirmed]** Excel sources, Power Query ingestion and transformation, Power BI semantic model, DAX measures, source files never overwritten.  
**[Proposal]** The folder layout, the single `WOR_Register.xlsx` for meeting-owned data, and the stg/val/model naming.

### 1.2 Design rules applied

- **One place for each business rule.** KPI formulas live in DAX measures only. Targets and thresholds live in the `KPIThresholds` table only. Agenda durations live in the `WORAgendaItems` table only. Status lists (open/closed) live in a `Lists` table only.
- **Separation of layers.** Staging queries only read and tag. Validation queries only flag. Model queries only shape. Reports only display.
- **Invalid data is visible, not discarded.** Every row that fails a rule stays in the model with `IsValid = FALSE`, and a row is written to the validation issues table shown on the report.
- **Extensibility.** A new module (for example Phase 2 investment projects) adds its own staging, validation and model queries and its own report page. The shared tables (Meetings, Actions, Escalations, Departments, Employees, Date) do not change; `SourceModule` lists get one more value.

### 1.3 Where meeting data is entered (CLAUDE.md section 8 asks for options before building)

| Option | How it works | Limitations |
|---|---|---|
| **A. Controlled Excel register (recommended for Phase 1)** | One `WOR_Register.xlsx` with an Excel table per entity, drop-down lists and date validation. The WOR coordinator updates it during or after the meeting. | Single editor at a time unless co-authoring on SharePoint. Change history only where we design append-only sheets (ActionUpdates, Escalations). No row-level permissions. |
| B. Microsoft Lists / SharePoint lists | One list per entity, edited through a browser form. | Depends on SharePoint licensing and IT approval. Lookups and validation are weaker than in Excel. Not yet confirmed as available. |
| C. Power Apps form | A proper data-entry app. | Phase 3 by specification. Needs licensing. Not in Phase 1. |

**[Proposal]** Option A. It matches "preserve existing Excel workflows" and needs no new licence.

### 1.4 Preserving history (the main technical constraint)

Power Query re-reads the sources on every refresh and **cannot write data back**. So history is only kept if the sources keep it. The blueprint handles this per entity:

| Data | How history is preserved |
|---|---|
| Engineering KPI actuals | Entered as **one row per KPI per week** (append-only) in the KPI workbook or register. A new week adds rows; past rows are never edited. Validation flags any duplicate KPI/week. |
| Actions | Register keeps `OriginalDueDate` and `CurrentDueDate`. Status/due-date changes are logged as rows in an append-only `ActionUpdates` sheet. |
| Escalations | Append-only: every level change is a new row (`PreviousLevel`, `CurrentLevel`, date). De-escalation is a new row, not an edit. |
| Priorities, decisions, recognition, feedback | Always tied to a `MeetingID`; rows are added, not replaced. |
| SHE and Purchasing weekly summaries (open count, new, closed, overdue) | The source workbooks show **current** state only. To report "last week vs this week" reliably we need a weekly frozen copy. **[Needs input]** Choose one: (1) the coordinator saves a dated copy of each source file into `03_Snapshots` before the meeting (manual, zero cost); (2) Power Automate copies them on a schedule (needs licence confirmation); (3) a small script copies them. Power Query then combines the snapshot folder. |
| DataImportLog | Each refresh produces the current log. A persistent history of refreshes needs the same snapshot mechanism. Phase 1 proposal: the log of the current refresh is shown on the report, and the weekly snapshot preserves it. |

### 1.5 Python vs Power Query – decided

**[Confirmed 2026-12-04]** Production uses **Power Query + DAX only**, as in spec section 6.1. Nothing extra is installed on user machines. Python may be used only as optional developer tooling (for example to profile a workbook during the Source Data Assessment), never as a required weekly step. The early Python prototype is not in this repository; its EVM formula tests can be reused as test cases for the DAX measures.

---

## 2. Proposed Phase 1 data model

All entities come from CLAUDE.md section 6.2 **[Confirmed]**. Fields marked **[Proposal]** are suggested; SHE and Purchasing fields are **[Needs input]**.

### 2.1 Relationship overview

```
                     dim_Date
                        │ (MeetingDate, DueDate, WeekStart …)
 dim_Departments ──┐    │
 dim_Employees ────┼── fact_Actions ───< fact_ActionUpdates
                   │       │  ▲ SourceModule + SourceRecordID
                   │       │  ├── fact_SHERecords
                   │       │  ├── fact_ProcurementItems
                   │       │  ├── fact_Escalations
                   │       │  ├── fact_MeetingDecisions
                   │       │  └── fact_MeetingFeedback
 dim_WORMeetings ──┼── fact_WeeklyPriorities (exactly 3 per meeting)
   │               ├── fact_MeetingDecisions ── dim_WORAgendaItems
   │               ├── fact_RecognitionLog
   │               ├── fact_MeetingFeedback
   │               └── fact_Escalations
 dim_EngineeringKPIs ──< fact_KPIActuals (KPI × week)
        └──< dim_KPIThresholds (effective-dated)
 fact_DataImportLog / fact_ValidationIssues (per source file)
```

### 2.2 Entities and key fields

| Entity | Key | Main fields | Source | Tag |
|---|---|---|---|---|
| WORMeetings | MeetingID (e.g. `WOR-2026-W49`) | MeetingDate, WeekStart, Chair, Status (Planned/Held/Cancelled), StartTime | Register | Proposal |
| WORAgendaItems | SectionNo (1–8) | SectionName (TR), SectionNameEN, DurationMin, Purpose, ReportPage, EffectiveFrom | Register | Confirmed sections, configurable durations |
| Departments | DepartmentID | DepartmentName, Active | Register | Needs input (list) |
| Employees | EmployeeID | DisplayName, DepartmentID, Active | Register | Needs input (list); store names/roles only, no unnecessary personal data |
| EngineeringKPIs | KPICode | Name, Description, Category, Formula (text), Unit, Direction (higher/lower is better), DepartmentID, OwnerID, Frequency, DataSource, Active | Register | Proposal |
| KPIThresholds | KPICode + EffectiveFrom | Target, WarningThreshold, CriticalThreshold | Register | Values = Needs input (no targets invented) |
| KPIActuals | KPICode + WeekStart (+ ScopeID if per project/department) | ActualValue *or* base measures (e.g. PV, EV, AC), Comment, EnteredBy, EnteredOn | Engineering workbook / register | Proposal (shape depends on existing reporting) |
| SHERecords | Source ID from workbook | Columns from the SHE workbook, plus SourceFile, SourceRow, ImportTimestamp, IsValid | SHE workbook | **Needs input** |
| ProcurementItems | Source ID from workbook | Columns from the Purchasing workbook, plus SourceFile, SourceRow, ImportTimestamp, IsValid | Purchasing workbook | **Needs input** |
| Actions | ActionID | Title, Description, SourceModule, SourceRecordID, DepartmentID, OwnerID, CreatedDate, OriginalDueDate, CurrentDueDate, CompletionDate, Status, Priority, LatestComment, MeetingID | Register | Confirmed fields (4.4) |
| ActionUpdates | ActionID + UpdateDate | FieldChanged (Status/DueDate), OldValue, NewValue, MeetingID, Comment | Register (append-only) | Proposal, supports "preserve changes" |
| Escalations | EscalationID + EventDate | RelatedActionID / SourceModule + SourceRecordID, SourceDepartmentID, PreviousLevel, CurrentLevel, Reason, EscalationDate, DecisionOwnerID, RequiredDecision, Status, DeEscalationDate, MeetingID | Register (append-only events) | Confirmed fields (4.5) |
| WeeklyPriorities | PriorityID | MeetingID, Rank (1–3), Description, DepartmentID, OwnerID, ExpectedCompletionDate, Status, RelatedActionID | Register | Confirmed (4.6) |
| RecognitionLog | RecognitionID | RecognitionDate, PersonOrTeam, DepartmentID, Description, MeetingID | Register | Confirmed (4.7) |
| MeetingFeedback | FeedbackID | FeedbackType, Description, DepartmentID, OwnerID, MeetingID, FollowUpActionID | Register | Confirmed (4.7) |
| MeetingDecisions | DecisionID | MeetingID, SectionNo, Description, DecisionOwnerID, DecisionDate, RelatedActionID | Register | Confirmed (4.8) |
| DataImportLog | ImportID | SourceFile, ImportTimestamp, RecordsProcessed, RecordsAccepted, RecordsRejected, ErrorSummary, ImportStatus | Generated by Power Query | Confirmed (7) |
| ValidationIssues | – | SourceFile, Entity, SourceRow, Rule, Severity, Message | Generated by Power Query | Proposal |
| Date | Date | Week (ISO), WeekStart, Month, Year | DAX/Power Query | Confirmed |

### 2.3 Data quality rules (generic, applied to every source)

| Rule | Check | Outcome |
|---|---|---|
| Mandatory | Required field empty | Row kept, IsValid = FALSE, issue logged |
| Type | Value not convertible to the expected type | Value set to null, issue logged with the original text |
| Invalid date | Unparseable, or outside a plausible range | Issue logged |
| Date order | e.g. completion before creation | Issue logged |
| Duplicate key | Same ID twice in a source | Both rows kept and flagged |
| Referential | MeetingID / ActionID / KPICode not found | Issue logged |
| Allowed values | Status or list value not in Lists table | Issue logged |
| Priorities | Not exactly 3 priorities, or ranks not 1/2/3, for a held meeting | Issue logged |
| KPI history | Same KPICode + WeekStart entered twice | Issue logged (protects history) |
| Agenda | Durations do not add up to the meeting length | Issue logged |

**No duplicate actions on refresh:** actions are created only in the register with a fixed ActionID. If the SHE or Purchasing workbooks carry their own action columns, those rows get a deterministic ID built from `SourceModule + SourceRecordID`, so a refresh re-produces the same ID and never a second copy. Final rule depends on whether the workbooks have a stable ID **[Needs input]**.

---

## 3. The eight-section WOR structure

**[Confirmed]** section names, order, purpose and stated durations. **[Proposal]** report mapping and default schedule.

| # | Section | Purpose | Stated duration | Proposed slot (11:00 start) | Data used | Report page |
|---|---|---|---:|---|---|---|
| 1 | SHE Konuları | Weekly SHE topics review | 15 | 11:00–11:15 | SHERecords, Actions (SHE) | 3 – SHE |
| 2 | GÖSTERGELER | Engineering Weekly KPIs review | 13 | 11:15–11:28 | KPIActuals, KPIThresholds | 2 – Engineering KPIs |
| 3 | Satınalma Konuları | Contracts and purchasing review | 10 | 11:28–11:38 | ProcurementItems, Actions (Purchasing) | 4 – Purchasing |
| 4 | Aksiyon Planı | Review actions due | 10 | 11:38–11:48 | Actions, ActionUpdates | 5 – Actions & Escalations |
| 5 | Yükseltilecek konular | Escalated and de-escalated topics | 3 | 11:48–11:51 | Escalations | 5 – Actions & Escalations |
| 6 | Önceliklendirme | This week's three priorities | 3 | 11:51–11:54 | WeeklyPriorities | 1 – Overview |
| 7 | Takdir ve İleribildirim | Recognition | 3 | 11:54–11:57 | RecognitionLog | 1 – Overview / 6 – History |
| 8 | Geribildirim & Toplantı Etkinliği | Support requests, information transfer | 3 | 11:57–12:00 | MeetingFeedback | 1 – Overview / 6 – History |
| | **Total** | | **60** | | | |

- Durations are stored in `WORAgendaItems.DurationMin` and are editable. Slot times are calculated from the meeting start time plus cumulative durations, so the old inconsistent slots (e.g. SHE 11:00–11:10 against a stated 15 minutes) cannot recur.
- A validation rule flags the agenda if durations do not add up to the meeting length.
- **[Needs input]** Confirm the stated durations (15/13/10/10/3/3/3/3) are the ones to use, and the meeting start time.
- Note: the spec's six report pages have no dedicated place for sections 7 and 8. **[Proposal]** show this week's recognition and feedback on the Overview page, with full history on page 6.

---

## 4. Engineering KPI catalogue – PROVISIONAL

> **Provisional.** None of these KPIs is claimed to be measured today. No targets or thresholds are proposed; all are **[Needs input]**. The final catalogue will be agreed after reviewing the engineering reporting process (backlog stage 2). PMI does not publish one mandatory KPI list; these follow PMI / PMBOK performance-domain principles (schedule, cost, scope, risk, quality).

| Code | KPI | Category | Formula (proposed) | Unit | Better | Data required | Calculate only if |
|---|---|---|---|---|---|---|---|
| ENG-S1 | Milestone Achievement Rate | Schedule | Milestones achieved on or before baseline date in period ÷ milestones due in period | % | Higher | Milestone list with baseline and actual dates | A milestone baseline exists |
| ENG-S2 | Engineering Deliverable Completion | Schedule | Deliverables completed ÷ deliverables planned to date | % | Higher | Deliverable register with planned and actual completion | A deliverable list exists |
| ENG-S3 | Planned vs Actual Progress | Schedule | Actual % complete − planned % complete | pp | Higher | Planned and actual progress per project, measured the same way | Progress method is defined (not ad hoc estimates) |
| ENG-S4 | Overdue Engineering Deliverables | Schedule | Count of deliverables past due date and not complete | count | Lower | Deliverable register | A deliverable list exists |
| ENG-C1 | SPI – Schedule Performance Index | Cost/EVM | EV ÷ PV | ratio | Higher | PV and EV from a cost-loaded baseline | **Valid EVM baseline exists** (spec 4.3) |
| ENG-C2 | CPI – Cost Performance Index | Cost/EVM | EV ÷ AC | ratio | Higher | EV and AC | Valid EVM baseline + actual costs |
| ENG-C3 | SV – Schedule Variance | Cost/EVM | EV − PV | currency | Higher | PV, EV | Same as SPI |
| ENG-C4 | CV – Cost Variance | Cost/EVM | EV − AC | currency | Higher | EV, AC | Same as CPI |
| ENG-C5 | EAC – Estimate at Completion | Cost/EVM | BAC ÷ CPI (typical-variance method; method to confirm) | currency | Info | BAC, CPI | Same as CPI + BAC known |
| ENG-X1 | Scope Change Rate | Execution | Approved scope changes in period ÷ baseline scope items (or count per period) | % or count | Lower | Change request log | A change log exists |
| ENG-X2 | Open Critical Risks | Execution | Count of open risks rated critical | count | Lower | Risk register with rating | A risk register exists |
| ENG-X3 | Overdue Engineering Actions | Execution | Count of open actions with SourceModule = Engineering and CurrentDueDate < today | count | Lower | Shared Actions table | Available once Actions is live (no new source) |
| ENG-X4 | Engineering Deliverable Quality | Quality | e.g. deliverables accepted first time ÷ deliverables submitted | % | Higher | Review/acceptance log | Definition agreed with engineering |
| ENG-X5 | Outstanding Technical Issues | Execution | Count of open technical issues | count | Lower | Technical issue log | A log exists |

Each KPI will carry the attributes required by spec 4.3: name, description, formula, unit, responsible department, owner, target, warning threshold, critical threshold, weekly actual, previous-week value, trend and status. Status logic **[Confirmed 2026-12-04]**: Critical (red) when worse than the critical threshold, Warning (amber) when worse than the warning threshold, otherwise On track (green); "worse" follows the KPI direction. Each meeting shows the previous week's KPIs (see docs/kpi-model-and-report.md). Thresholds are effective-dated so changing a target does not rewrite past statuses.

**Ready now without new data:** only ENG-X3 (from the shared action tracker). All others depend on what engineering already records.

---

## 5. Excel source assessment checklist (SHE and Purchasing)

To be completed for each workbook in backlog stage 1. Output: a Source Data Assessment per workbook, then the source-to-target mapping.

### 5.1 File and ownership
- [ ] File name, location (local, network share, SharePoint/OneDrive) and who can edit it
- [ ] Data owner (person/role) and who updates it, how often, and when relative to the WOR meeting
- [ ] Is the file replaced each week (new file name) or updated in place?
- [ ] Are there macros, external links, protected sheets or password protection?
- [ ] Is there confidential or personal data that should not appear in the report?

### 5.2 Structure
- [ ] List of worksheets and what each contains
- [ ] Are records in formatted Excel Tables, or in plain ranges?
- [ ] Header row position; merged cells; multi-row headers; totals or notes rows inside the data
- [ ] One record per row? Any records split across rows or columns (e.g. one column per week)?
- [ ] Hidden rows/columns or filters that change the meaning of the data

### 5.3 Columns and types
- [ ] Full column list with sample values
- [ ] Data type per column; dates stored as dates or as text; mixed types in a column
- [ ] Free-text vs controlled lists (status, category, severity, department, supplier…); list of actual values used
- [ ] Which columns are calculated by formulas

### 5.4 Identifiers and history
- [ ] Is there a unique, stable record ID? Is it ever reused or renumbered?
- [ ] If not, which combination of columns could identify a record safely (to be validated before use)
- [ ] Are closed records kept or deleted? Are past values overwritten?
- [ ] Is there an "opened date" and a "closed date" (needed for new/closed-this-week and trends)?

### 5.5 Quality
- [ ] Duplicate rows/IDs; empty mandatory fields; invalid or future dates; inconsistent spelling of people/departments
- [ ] Count of rows, and how many would fail each data quality rule (section 2.3)

### 5.6 Module-specific questions
**SHE**
- [ ] How is a record classified (incident, near miss, observation, audit finding…) – actual values only
- [ ] How is criticality expressed, and what counts as "critical" in practice
- [ ] Are corrective actions in the same sheet, a separate sheet, or elsewhere? Owner and due date present?
- [ ] Which records are discussed in the WOR today, and how are they selected?

**Purchasing**
- [ ] What is a "record": purchase request, PO, contract, PO line, or a topic list?
- [ ] Which status values exist; which mean "awaiting approval", "open", "closed"
- [ ] Which planned and actual dates exist (required, promised, delivered, approval)
- [ ] Is there a lead-time or long-lead indicator? Contract topics in the same file?
- [ ] Which items are discussed in the WOR today, and how are they selected?

---

## 6. Proposed Power BI page structure

**[Confirmed]** the six pages from spec section 5. **[Proposal]** contents and slicers. Every page has a Meeting/Week slicer so any past meeting can be viewed as it was (subject to snapshots, 1.4) and a data-quality badge linking to the issues table.

| Page | Agenda sections | Main visuals |
|---|---|---|
| 1 – WOR Overview | 6, 7, 8 (+ summary of 1–5) | Meeting date and overall status; SHE, KPI and Purchasing summary cards; overdue actions count; escalated topics count; **the three weekly priorities** shown large; this week's recognition and feedback; data-quality badge |
| 2 – Engineering KPIs | 2 | KPI table (actual, previous week, target, warning, critical, status); weekly trend per KPI; breakdown by project/department where data supports it |
| 3 – SHE | 1 | Open, critical, overdue; new and closed this week; closure trend; list of records flagged for discussion (indicators finalised after workbook review) |
| 4 – Purchasing | 3 | Status breakdown; contract topics; pending approvals; delayed items; overdue actions; items needing escalation (indicators finalised after workbook review) |
| 5 – Actions & Escalations | 4, 5 | Open / overdue / due this week; by department and owner; escalation list: new, still escalated, de-escalated this week, awaiting decision |
| 6 – WOR History | all | Meeting list; historical KPIs; SHE and Purchasing weekly summaries (from snapshots); decisions; priorities and whether they were completed; escalation history; action completion trend |
| (hidden) Data Quality | – | DataImportLog and ValidationIssues, for the coordinator before each meeting |

Style: one neutral theme, RAG colours only for status, no decorative visuals.

---

## 7. Phased development backlog

Each stage ends with a review by you before the next starts (spec section 12).

| Stage | Deliverable | Depends on | Status |
|---|---|---|---|
| 0 | This blueprint + CLAUDE.md in the repo | – | **This PR** |
| 1 | Source Data Assessment for SHE and Purchasing (filled checklist, section 5) and for any existing Engineering KPI file | Workbooks from you (Q2–Q4) | Blocked on files |
| 2 | KPI Definition Document (final catalogue, owners, formulas; targets entered by you) | Stage 1 engineering review, Q5 | Blocked |
| 3 | Data model: diagram, entity and field definitions, source-to-target mapping, data quality rules (finalised) | Stage 1 | Blocked |
| 4a | `WOR_Register.xlsx` template (meetings, actions, action updates, escalations, priorities, decisions, recognition, feedback, agenda, departments, employees, lists). KPI tables move to stage 5. | Q6, Q7 | **Built, for review** (docs/register-and-powerquery.md) |
| 4b | Power Query: shared functions (load table, add source/timestamp columns, validation, import log) + register queries + first DAX measures (actions, escalations, priorities) | Blueprint approval | **Built and tested in Power BI Desktop with test data (2026-12-04); for review** |
| 4c | Power Query: SHE and Purchasing ingestion + validation | Stage 3 | Blocked |
| 5 | KPI model: KPIActuals ingestion, thresholds, DAX measures, previous-week and trend | Stage 2 | **Built as a configurable model and tested with test data (2026-12-04)**. Final KPIs, owners and targets still need stage 2. See docs/kpi-model-and-report.md |
| 6 | Action Management: register ingestion, overdue logic, links to SHE/Purchasing records, no-duplicate rule | 4a, 4c | – |
| 7 | WOR management: meetings, agenda, escalations history, three priorities, recognition, feedback, decisions | 4a | – |
| 8 | Power BI report, six pages + data quality page | 5–7 | **First version built and tested with test data (2026-12-04)**. SHE and Purchasing pages are placeholders until 4c. |
| 9 | Test and validation against spec section 10 step 9 and the 15 acceptance criteria; operating and maintenance guide | 8 | **Drafted**: docs/test-plan.md (38 automatic checks), docs/operating-guide.md. Real-data tests blocked on the workbooks |

Testing approach **[Proposal]**: a small anonymised test copy of each source with known expected counts; documented test cases per acceptance criterion; reconciliation checks (row counts and totals in Power BI vs. the source workbook) shown on the Data Quality page.

---

## 8. Information and files required from you

| # | Question / file | Why it is needed | Blocks |
|---|---|---|---|
| Q1 | ~~Power Query + DAX only, or keep Python?~~ **Answered: Power Query + DAX only** | – | – |
| Q2 | The SHE workbook (or an anonymised copy with the real structure) | Section 5 assessment, mapping | 1, 3, 4c |
| Q3 | The Purchasing workbook (or anonymised copy) | Same | 1, 3, 4c |
| Q4 | Any existing Engineering KPI workbook or report template, and whether engineering has cost-loaded baselines (PV/EV/AC) | Decides which KPIs are possible; EVM KPIs only with valid data | 2, 5 |
| Q5 | KPI owners, targets, warning and critical thresholds (after the catalogue is agreed) | Never invented | 5 |
| Q6 | Department list and the people/roles who own actions | Departments and Employees reference tables | 4a |
| Q7 | Who enters meeting data (priorities, decisions, actions) and when; confirm the Excel register option (1.3) | Data-entry design | 4a |
| Q8 | Storage: is SharePoint or OneDrive available and permitted for these files? | Refresh path and permissions | 4b |
| Q9 | Power BI licensing available (Desktop only, Pro, Premium/Fabric) and whether scheduled refresh / gateway is possible | Refresh and sharing design; not assumed | 8 |
| Q10 | Snapshot method for weekly history: manual copy, Power Automate (licence?), or script (1.4) | Week-on-week SHE/Purchasing trends, import history | 6, 8 |
| Q11 | Confirm agenda durations (15/13/10/10/3/3/3/3), meeting start time and day | Agenda configuration | 7 |
| Q12 | Escalation levels used today (how many, who decides at each) | Escalation table | 7 |
| Q13 | Sample of one past WOR meeting (minutes or slides), if available | Check the report matches the real meeting | 8 |
