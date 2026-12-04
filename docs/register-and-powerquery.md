# Stage 4a/4b – WOR Register, shared Power Query and first DAX measures

**Status:** For review. Built from the blueprint (docs/phase1-blueprint.md). It does not depend on the SHE or Purchasing workbooks.
**Platform:** Excel + Power Query + DAX only (decided 2026-12-04). Python is used only for two developer tools in `tools/`. It is never part of the weekly process.

## 1. What this stage contains

| Path | What it is |
|---|---|
| `templates/WOR_Register.xlsx` | The controlled workbook for meeting-owned data. It has one Excel table per entity, drop-downs and date checks. |
| `powerquery/RegisterPath.pq` | Power BI parameter that holds the register's file path |
| `powerquery/functions/` | Reusable functions: read a table, validate it, add a rule, list values, settings, issues, import log |
| `powerquery/register/` | One query per register table (staging, validation and shaping) |
| `powerquery/checks/` | Rules that apply to a whole table: the agenda adds up, and each held meeting has exactly 3 priorities |
| `powerquery/output/` | `ValidationIssues` and `DataImportLog` for the Data Quality page |
| `powerbi/measures.dax` | Measures for actions, escalations, priorities and data quality |
| `tools/build_register_template.py` | Developer tool that regenerates the template |
| `tools/check_consistency.py` | Developer check that the queries and the template use the same table and column names |

**Not in this stage:** SHE and Purchasing ingestion (stage 4c) waits for the workbooks. The KPI model (stage 5) waits for the KPI catalogue to be agreed. The report pages come in stage 8.

## 2. The register (`WOR_Register.xlsx`)

| Sheet / table | Entity (spec 6.2) | Notes |
|---|---|---|
| Settings / tblSettings | – | MeetingStartTime (11:00), MeetingLengthMin (60), MeetingWeekday (blank). Confirm these (blueprint Q11). |
| Agenda / tblAgenda | WORAgendaItems | The 8 sections from the spec, with the stated durations 15/13/10/10/3/3/3/3. They are editable. |
| Lists / tblLists | – | Allowed values. `IsClosed = Yes` marks the closed statuses. This is the only place "closed" is defined. |
| Departments, Employees | Departments, Employees | Empty. Fill these first (blueprint Q6). |
| Meetings | WORMeetings | One row per meeting. Suggested ID format: `WOR-2026-W49`. |
| Actions | Actions | All fields from spec 4.4. |
| ActionUpdates | (history of Actions) | Append-only log of status and due-date changes |
| Escalations | Escalations | Append-only event log. Each level change adds a row with the same EscalationID. |
| Priorities | WeeklyPriorities | Rank is limited to 1–3. A check enforces exactly 3 per held meeting. |
| Decisions, Recognition, Feedback | MeetingDecisions, RecognitionLog, MeetingFeedback | Feedback becomes an action through FollowUpActionID. |

The values in Lists are spec values where the spec gives them. Action statuses are Open, In Progress, On Hold, Completed and Cancelled. The other lists are **proposals** that you can edit: action priority, escalation status, priority status and feedback type.

## 3. Setting it up in Power BI Desktop

1. Copy `templates/WOR_Register.xlsx` to its working location, for example `…\02_WOR_Register\WOR_Register.xlsx`. Fill Departments and Employees.
2. In Power BI Desktop, open **Transform data**, then **Manage Parameters**, then **New**. Name it `RegisterPath`, choose type Text and enter the full path.
3. For every other `.pq` file, create a blank query: **New Source**, **Blank Query**, **Advanced Editor**. Paste the file's content and rename the query to the file name, for example `fnValidate` or `Actions`. Create them in this order: `functions/`, then `register/` (Settings, Lists, Departments, Employees, Meetings, Agenda, Actions, ActionUpdates, Escalations, Priorities, Decisions, Recognition, Feedback), then `checks/`, then `output/`.
4. Turn off **Enable load** for the functions, `Settings`, `chk_Agenda` and `chk_Priorities`.
5. **Close & Apply.** Then create these relationships in Model view:

| From (many) | To (one) | Active |
|---|---|---|
| Priorities[MeetingID] | Meetings[MeetingID] | Yes |
| Decisions[MeetingID] | Meetings[MeetingID] | Yes |
| Recognition[MeetingID] | Meetings[MeetingID] | Yes |
| Feedback[MeetingID] | Meetings[MeetingID] | Yes |
| Decisions[SectionNo] | Agenda[SectionNo] | Yes |
| Actions[OwnerID] | Employees[EmployeeID] | Yes |
| Actions[DepartmentID] | Departments[DepartmentID] | Yes |
| ActionUpdates[ActionID] | Actions[ActionID] | Yes |
| Escalations[RelatedActionID] | Actions[ActionID] | No (inactive) |
| Actions[MeetingID] | Meetings[MeetingID] | **No (inactive)**. The meeting slicer sets the as-of date for actions and does not filter them. |
| Escalations[MeetingID] | Meetings[MeetingID] | **No (inactive)**, for the same reason |
| Employees[DepartmentID] | Departments[DepartmentID] | **No (inactive)**. This avoids two filter paths to Actions. |

6. Create a measure table and paste the measures from `powerbi/measures.dax`, one measure at a time.
7. A Date table is added in stage 8, together with the trend visuals.

To move the files to SharePoint or OneDrive later, change only `fnGetWorkbook`.

## 4. How validation works

- `fnReadTable` loads the raw rows. It adds `SourceFile`, `SourceTable`, `SourceRow` (the Excel row number) and `ImportTimestamp`. It removes only rows that are completely empty.
- `fnValidate` types each column and checks these rules: mandatory fields, invalid types or dates, allowed values and references, duplicate keys, and date order. **Rows are never removed.** Each row gets `Issues` (the reasons) and `IsValid`.
- `fnAddIssue` adds rules for one table only. For example, a closed action must have a CompletionDate, and an action from SHE, Purchasing or Engineering must have a SourceRecordID.
- `chk_Agenda` checks there are 8 sections numbered 1–8 and that the durations add up to MeetingLengthMin. `chk_Priorities` checks that each meeting with status Held has exactly three priorities ranked 1, 2 and 3.
- `ValidationIssues` collects every problem with its file, table and row. `DataImportLog` gives processed, accepted and flagged counts for each table on each refresh. A missing table or column stops the refresh with a clear message instead of loading partial data.

**Duplicate prevention:** every register table has a unique key, and duplicates are flagged. A refresh re-reads the same rows with the same IDs, so it never creates copies.

## 5. Weekly operation (draft, finalised in stage 9)

1. Before the meeting, owners update their actions in the register. Each status or due-date change also gets a row in ActionUpdates.
2. Refresh Power BI. Check the Data Quality badge and fix any issues in the register.
3. During the meeting, add the meeting row, decisions, the three priorities, recognition, feedback, new actions and escalation events.
4. After the meeting, set the meeting to Held and refresh. `chk_Priorities` confirms the three priorities.

## 6. Known limitations and open points

- **Not yet run in Power BI.** I wrote the M and DAX code without a Power BI environment. Only the structure has been checked: query and template names match (`tools/check_consistency.py`) and brackets balance. Please load it once in Power BI Desktop and send me any error messages. I'll fix them before stage 4c.
- An action that is open "as of" a past meeting uses the **current** due date. ActionUpdates keeps the change history if exact past due dates are needed later.
- Reference checks (owner, department, meeting) flag every row until Departments and Employees are filled.
- History of the import log between refreshes needs the weekly snapshot (blueprint Q10).
- `chk_Priorities` uses the meeting status value "Held". The Escalations Awaiting Decision measure uses "Awaiting Decision". If you rename those list values, update these two places.

## 7. Developer tools (optional, not part of the weekly process)

```
pip install xlsxwriter openpyxl
python tools/build_register_template.py   # regenerate templates/WOR_Register.xlsx
python tools/check_consistency.py         # queries and template agree
```
