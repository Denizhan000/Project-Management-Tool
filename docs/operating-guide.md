# WOR system – operating and maintenance guide (draft)

**For:** the WOR coordinator (weekly use) and whoever maintains the report.
**Status:** Draft for review. Sections marked *[Needs input]* depend on decisions still open in the blueprint.

## 1. What the system is

| Part | File | Who changes it |
|---|---|---|
| WOR register | `WOR_Register.xlsx` | WOR coordinator, action owners |
| SHE workbook | existing file, unchanged | SHE owner *[Needs input: not yet connected]* |
| Purchasing workbook | existing file, unchanged | Purchasing owner *[Needs input: not yet connected]* |
| Power BI report | `WOR.pbip` (or a saved `.pbix`) | Report maintainer |

The report only reads the Excel files. It never changes them. Everything shown comes from the files at the last refresh.

## 2. Weekly routine

**Before the meeting (by the day before)**

1. Action owners update their actions in the register: Status, CurrentDueDate, LatestComment, and CompletionDate when finished. A changed due date or status also gets one new row in **ActionUpdates**. Fill **RecordedOn** with the day you type the row (Ctrl+; enters today); the other dates say when things really happened. A cancelled action needs its reason in LatestComment.
2. KPI owners add one row per KPI for last week in **KPIActuals**. Never change a past week's row; if a value was wrong, tell the coordinator, who corrects it and notes it in Comment.
3. The coordinator adds the meeting to **Meetings** with Status `Planned`.
4. Open the report and click **Refresh**.
5. Open page **7 Data Quality**. Fix every issue in the register and refresh again. "Data OK" on page 1 means there is nothing left.

**During the meeting**

Pick the meeting at the top right of any page, then follow the agenda:

| Section | Page |
|---|---|
| 1 SHE | 3 SHE |
| 2 KPIs | 2 Engineering KPIs |
| 3 Purchasing | 4 Purchasing |
| 4 Actions, 5 Escalations | 5 Actions & Escalations |
| 6 Priorities, 7 Recognition, 8 Feedback | 1 WOR Overview |

Record in the register as you go: new actions, escalation events (a new row for every level change or de-escalation, never an edit), decisions, recognition, feedback, and the three priorities ranked 1, 2 and 3.

**After the meeting**

1. Set the meeting's Status to `Held`.
2. Refresh. Page 1 must say "3 priorities recorded" and page 7 must have no issues.
3. Freeze the meeting: type today's date in the meeting's **FrozenOn**. From then on, anything typed later that would change that meeting's figures (a KPI value for its KPI week, an action or action update dated on or before the meeting) appears as a warning on page 7, so a changed history is never silent. Page 1 shows "Frozen on …" for the selected meeting.
4. *[Needs input, blueprint Q10]* Save the weekly copy of the SHE and Purchasing files, once the snapshot method is chosen.

## 3. Rules that keep the history correct

- Add rows; do not delete them. Closed actions stay with Status `Completed` or `Cancelled` and a CompletionDate.
- IDs are never reused or renumbered (ActionID, EscalationID, MeetingID, KPICode).
- A new KPI target is a new row in **KPIThresholds** with a new EffectiveFrom date. Past weeks keep their old targets.
- Departments and people come from the **Departments** and **Employees** sheets only. Add a person there before assigning them an action.

## 4. Common problems

| What you see | Cause | Fix |
|---|---|---|
| Refresh fails with "table … not found" or "column … missing" | A sheet, table or column in the register was renamed or deleted | Restore the name from the template. Power BI stops on purpose instead of loading partial data |
| Refresh fails with a file error | The register moved | **Transform data > Edit parameters > RegisterPath**, enter the new path |
| "Needs exactly 3 priorities" | The held meeting has fewer or more than three priorities | Fix the Priorities rows for that meeting |
| A KPI shows "No data" | No value for that KPI in the KPI week | Add the row in KPIActuals |
| A KPI shows "No threshold" | No threshold row in force for that week | Add a KPIThresholds row |
| "… after meeting … was frozen" warning | A row was typed after the meeting was frozen but is dated on or before it | Check it is right. If it is, leave it: the warning records that the meeting's figures changed |
| Page 1 freshness line says "file not found" or "not changed for over 7 days" | The register path is wrong, or nobody updated the register | Check RegisterPath, or ask for the weekly update |
| ENG-X3 shows "No data" | Settings has no EngineeringDepartmentID | Enter the Engineering DepartmentID in Settings |
| Owner or department flagged as unknown | The ID is not in Employees or Departments | Add it there, or correct the ID |

## 5. Maintenance (report maintainer)

**Where things live.** All logic is in the repository, one place per rule:

| What | Where |
|---|---|
| Reading and checking the register | `powerquery/` (one file per query) |
| KPI status, previous week, trend | `powerquery/register/KPIActuals.pq` |
| Counts and as-of logic | `powerbi/measures.dax` |
| Report pages | `powerbi/report_pages.py` |
| Tables, relationships, Date table | `tools/build_pbip.py` |
| Automatic checks | `powerbi/tests/Test expected values.dax` |

**Making a change.**

1. Change the source file in the repository, not in Power BI Desktop. Changes made only in Desktop are lost at the next build.
2. Run `python tools/check_consistency.py`, then `python tools/build_pbip.py --register "<full path to the register>"`.
3. Open `WOR.pbip`, accept the external changes, refresh against the **test** register, and run the automatic checks (`docs/test-plan.md`). All must pass.
4. Switch RegisterPath back to the live register and refresh.

Python is used only for these build tools on the maintainer's PC. It is not needed for the weekly routine.

**Adding a list value** (for example a new escalation status): add it in the register's **Lists** sheet. Two values are used by name in the logic: meeting status `Held` (priority check) and escalation status `Awaiting Decision` (measure). If you rename these, change those two places too.

## 6. Access and storage *[Needs input, blueprint Q8 and Q9]*

To be completed once you confirm where the files will be stored and which Power BI licences are available:

- who can edit the register, and who can only view the report;
- whether the report is shared through the Power BI service or as a file;
- whether refresh is scheduled or manual.

Until then: keep the register in one agreed folder, limit edit rights to the coordinator and action owners, and keep personal data to names and roles only.
