# Stage 9 – Acceptance test plan (Phase 1)

**Status:** Draft. Automatic checks last run 2026-12-04 in Power BI Desktop: 62 of 62 PASS (after the changes from the external review: meeting freeze, source freshness, Engineering department rule, new data checks); earlier, 43 of 43 also passed after a second refresh. Tests marked *Automated* run in Power BI Desktop with the made-up test register. Real-data tests wait for your files.
**Test data:** `WOR_Register_TEST.xlsx`, built by `tools/build_test_register.py`. Every row in it is made up, and every expected value below was worked out by hand from those rows.

## 1. How to run the automatic checks

1. Set **RegisterPath** to the test register and **Refresh**.
2. Open **DAX query view**, tab **Test expected values**, and click **Run**.
3. Every row must say `PASS`. Rows are sorted so any `FAIL` is at the top.

The query is `powerbi/tests/Test expected values.dax`. `tools/build_pbip.py` copies it into the Power BI project. Add a check there whenever a measure is added or changed.

## 2. The 15 acceptance criteria (spec section 11)

Status: **Met (test data)** = passes with the test register, still to be repeated with real data. **Open** = work remains that does not need your input. **Blocked** = waits for a file or decision from you.

| # | Criterion | How it is tested | Status |
|---|---|---|---|
| 1 | SHE data imported and refreshed reliably | Refresh twice against the real SHE workbook; row counts on the Data Quality page match the workbook | **Blocked**: SHE workbook (Q2) |
| 2 | Purchasing data imported and refreshed reliably | Same, with the Purchasing workbook | **Blocked**: Purchasing workbook (Q3) |
| 3 | Engineering KPIs defined and calculated with validated data | Automated: ENG-S2 actual 84, previous 82, change +2, Improving, Warning; ENG-S4 No data; W48 ENG-S4 Critical; ENG-X3 from the action tracker = 1; EVM for two test projects: SPI 1.00, CPI 0.9375 (Warning), CV −20, EAC 1,600 for all projects, project 1 SPI 0.90, a project week without AC gives no index | **Met (test data)**. Real KPI list, owners and data **Blocked** (Q4, Q5) |
| 4 | KPI targets and thresholds can be maintained | Automated: ENG-S2 target is 90 for W48 and 95 for W49, from two effective-dated threshold rows | **Met (test data)** |
| 5 | Historical weekly KPI values preserved | Automated: a second value for ENG-S2 in week 9 Nov is planted; both rows are flagged and neither value is used, so no value is silently replaced. Past weeks keep the thresholds in force then (criterion 4) | **Met (test data)** |
| 6 | Shared action tracker across sections | One Actions table with SourceModule SHE, Purchasing, Engineering, WOR. Automated: open/overdue counts overall, by department (TEST-ENG 3 open, 1 overdue) and by owner (E01 2 open) | **Met (test data)**. Links to SHE/Purchasing record IDs checked only for presence until those workbooks are mapped |
| 7 | Overdue actions identified | Automated: W49 overdue 1, overdue from previous weeks 1, due this week 1; W48 overdue 1 | **Met (test data)** |
| 8 | Escalations and de-escalations recorded historically | Automated: W49 still escalated 2, awaiting decision 1, new 0, de-escalated 1. The event log keeps every level change | **Met (test data)** |
| 9 | Exactly three priorities per meeting | Automated: W48 has 3, W49 has 2 and shows "Needs exactly 3"; the check also appears as a validation issue | **Met (test data)** |
| 10 | Decisions, recognition and feedback preserved | Each row carries a MeetingID; the History page lists all decisions and priorities by meeting | **Met (test data)** |
| 11 | Report supports the eight-section agenda | Page per section group (overview 6–8, KPIs 2, SHE 1, Purchasing 3, actions and escalations 4–5); the agenda with time slots is on the Data Quality page | **Met** for 2 and 4–8. Sections 1 and 3 **Blocked** on the workbooks |
| 12 | Historical meetings can be reviewed | Pick W48 in the meeting slicer: every page shows figures as of that date. Automated W48 checks above | **Met (test data)** |
| 13 | Import errors and validation issues visible | Automated: 13 validation issues, exactly the ones planted in the test data (unknown owner and closed action without completion date on one action row, 2 priorities, unknown KPI code, missing KPI value, duplicate decision ×2, duplicate KPI week ×2, invalid date, EVM week without AC, thresholds in the wrong order, and two rows typed after meeting W49 was frozen). Page 1 shows when the data was refreshed and the register saved; page 7 lists the source files. Flagged rows stay in the model. The import log shows processed and flagged rows per table | **Met (test data)** |
| 14 | Refresh does not create duplicates | Refreshed twice on 2026-12-04; all checks unchanged (62 at the latest run). A duplicate ID typed in the register is flagged (automated: DEC-001 twice), never merged or dropped | **Met (test data)** for the register. SHE and Purchasing **Blocked** |
| 15 | Maintainable and documented | `docs/operating-guide.md`, stage documents, everything generated from the repository | **Open**: guide drafted, to be reviewed by you |

## 3. Manual checks after each change to the report

These are visual and cannot be checked by the query:

- Open the report fresh: every page opens on the newest meeting, and changing the meeting on one page changes it on all pages.
- Page 2: status colours are red for Critical, amber for Warning, green for On track.
- Page 5: the department and owner charts change when another meeting is picked.
- Page 6: the actions per week chart shows created and completed bars.
- Page 7: the agenda time slots add up to the meeting length.

## 4. Refresh time

With the test register a refresh takes under a minute, but the first refresh after the register file was replaced took about 4.5 minutes on the test PC. Measure this again with the real files.

## 5. Still to test with real data

- Refresh time with the real file sizes, and refresh from SharePoint or OneDrive if that is where the files will be (Q8).
- Whether the people who will use the report can open it with your Power BI licences (Q9).
- A dry run of one real WOR meeting with the report (Q13).
