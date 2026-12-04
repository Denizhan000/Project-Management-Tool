"""Developer tool: build a TEST copy of the register filled with made-up rows.

Used to test the Power Query and DAX in Power BI Desktop. Every name and value is
fictitious (TEST- prefixes). It includes some deliberately broken rows, so the Data
Quality page has something to show.

    python tools/build_test_register.py [output.xlsx]

Requires: pip install openpyxl (and run build_register_template.py first)
"""
from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_register_template import KPI_CATALOGUE  # noqa: E402
TEMPLATE = ROOT / "templates" / "WOR_Register.xlsx"
D = dt.date
TEST_ACTIVE = {"ENG-S2", "ENG-S4", "ENG-C1", "ENG-C2", "ENG-C5"}

ROWS = {
    "tblDepartments": [
        ["TEST-ENG", "Test Engineering", "Yes"],
        ["TEST-SHE", "Test SHE", "Yes"],
        ["TEST-PUR", "Test Purchasing", "Yes"],
    ],
    "tblEmployees": [
        ["E01", "Test Person A", "TEST-ENG", "Yes"],
        ["E02", "Test Person B", "TEST-SHE", "Yes"],
        ["E03", "Test Person C", "TEST-PUR", "Yes"],
    ],
    "tblMeetings": [
        ["WOR-2026-W48", D(2026, 11, 23), "E01", "Held", None, D(2026, 11, 24)],
        ["WOR-2026-W49", D(2026, 11, 30), "E01", "Held", None, D(2026, 12, 1)],
        ["WOR-2026-W50", D(2026, 12, 7), "E01", "Planned", None, None],
    ],
    "tblActions": [
        # ActionID, Title, Description, SourceModule, SourceRecordID, DepartmentID, OwnerID, Created, OrigDue, CurDue, Completion, Status, Priority, Comment, MeetingID, RecordedOn
        ["A-0001", "Test action overdue", None, "Engineering", "ENG-TEST-1", "TEST-ENG", "E01", D(2026, 11, 2), D(2026, 11, 20), D(2026, 11, 20), None, "Open", "High", None, "WOR-2026-W48", D(2026, 11, 2)],
        ["A-0002", "Test action due this week", None, "SHE", "SHE-TEST-1", "TEST-SHE", "E02", D(2026, 11, 23), D(2026, 12, 1), D(2026, 12, 3), None, "In Progress", "Medium", "Due date moved", "WOR-2026-W48", D(2026, 11, 23)],
        ["A-0003", "Test action completed", None, "Purchasing", "PO-TEST-1", "TEST-PUR", "E03", D(2026, 11, 10), D(2026, 11, 25), D(2026, 11, 25), D(2026, 11, 24), "Completed", "Low", None, "WOR-2026-W48", D(2026, 11, 24)],
        ["A-0004", "Test action future", None, "WOR", None, "TEST-ENG", "E01", D(2026, 11, 30), D(2026, 12, 20), D(2026, 12, 20), None, "Open", "Medium", None, "WOR-2026-W49", D(2026, 11, 30)],
        # broken on purpose: closed without completion date, unknown owner; also recorded on 2 Dec although
        # dated 30 Nov, after meeting W49 was frozen on 1 Dec (chk_Frozen warning)
        ["A-0005", "TEST broken row", None, "WOR", None, "TEST-ENG", "E99", D(2026, 11, 30), D(2026, 12, 10), D(2026, 12, 10), None, "Completed", "Low", None, "WOR-2026-W49", D(2026, 12, 2)],
    ],
    "tblActionUpdates": [
        [D(2026, 11, 30), "A-0002", "CurrentDueDate", "2026-12-01", "2026-12-03", "WOR-2026-W49", "Test change", D(2026, 11, 30)],
    ],
    "tblEscalations": [
        # ID, EventDate, RelatedAction, Module, SourceRecord, Dept, Prev, Cur, Reason, EscDate, DecisionOwner, RequiredDecision, Status, DeEscDate, MeetingID
        ["ESC-001", D(2026, 11, 23), "A-0001", "WOR", None, "TEST-ENG", 0, 1, "Test escalation", D(2026, 11, 23), "E01", "Test decision needed", "Escalated", None, "WOR-2026-W48"],
        ["ESC-001", D(2026, 11, 30), "A-0001", "WOR", None, "TEST-ENG", 1, 2, "Test escalation raised", D(2026, 11, 23), "E01", "Test decision needed", "Awaiting Decision", None, "WOR-2026-W49"],
        ["ESC-002", D(2026, 11, 23), None, "SHE", "SHE-TEST-1", "TEST-SHE", 0, 1, "Test SHE escalation", D(2026, 11, 23), "E02", "Test", "Escalated", None, "WOR-2026-W48"],
        ["ESC-002", D(2026, 12, 1), None, "SHE", "SHE-TEST-1", "TEST-SHE", 1, 0, "Test resolved", D(2026, 11, 23), "E02", "Test", "De-escalated", D(2026, 12, 1), "WOR-2026-W49"],
    ],
    "tblPriorities": [
        ["P-48-1", "WOR-2026-W48", 1, "Test priority 1", "TEST-ENG", "E01", D(2026, 11, 30), "Completed", "A-0001"],
        ["P-48-2", "WOR-2026-W48", 2, "Test priority 2", "TEST-SHE", "E02", D(2026, 11, 30), "Open", None],
        ["P-48-3", "WOR-2026-W48", 3, "Test priority 3", "TEST-PUR", "E03", D(2026, 11, 30), "Open", None],
        # W49 has only two: should be flagged by chk_Priorities
        ["P-49-1", "WOR-2026-W49", 1, "Test priority 1", "TEST-ENG", "E01", D(2026, 12, 7), "Open", None],
        ["P-49-2", "WOR-2026-W49", 2, "Test priority 2", "TEST-SHE", "E02", D(2026, 12, 7), "Open", None],
    ],
    "tblDecisions": [
        ["DEC-001", "WOR-2026-W49", 4, "Test decision", "E01", D(2026, 11, 30), "A-0001"],
        # broken on purpose: same DecisionID entered twice (both rows are flagged, neither is dropped)
        ["DEC-001", "WOR-2026-W49", 4, "TEST duplicate decision", "E01", D(2026, 11, 30), "A-0001"],
    ],
    "tblRecognition": [
        ["REC-001", D(2026, 11, 30), "Test team", "TEST-ENG", "Test recognition", "WOR-2026-W49"],
        # broken on purpose: a date typed as text that is not a real date
        ["REC-002", "2026-13-45", "Test person", "TEST-SHE", "TEST invalid date", "WOR-2026-W49"],
    ],
    # KPI catalogue: the test switches exactly these KPIs to Active with a test owner (independent of the
    # template's own selection, so expected values stay stable); all values are made up.
    "tblKPIs": [
        list(k[:7]) + (["TEST-ENG", "E01"] if k[0] in TEST_ACTIVE else [None, None]) + list(k[9:11])
        + (["Active"] if k[0] in TEST_ACTIVE else ["Proposed"])
        for k in KPI_CATALOGUE
    ],
    "tblKPIThresholds": [
        ["ENG-S2", D(2026, 11, 1), 90, 80, 70, "E01", "Test threshold"],
        ["ENG-S2", D(2026, 11, 23), 95, 85, 75, "E01", "Test threshold raised (checks effective dating)"],
        ["ENG-S4", D(2026, 11, 1), 0, 3, 5, "E01", "Test threshold"],
        ["ENG-C1", D(2026, 11, 1), 1.0, 0.95, 0.9, "E01", "Test threshold"],
        ["ENG-C2", D(2026, 11, 1), 1.0, 0.95, 0.9, "E01", "Test threshold"],
        # broken on purpose: warning and critical in the wrong order for a "Higher is better" KPI
        ["ENG-C2", D(2026, 12, 7), 1.0, 0.8, 0.9, "E01", "TEST wrong threshold order"],
    ],
    "tblKPIActuals": [
        ["ENG-S2", D(2026, 11, 9), 88, None, "E01", D(2026, 11, 13)],
        # broken on purpose: a second value for the same KPI and week; both rows are flagged so
        # history is never overwritten silently (week 9 Nov is not a held meeting's KPI week)
        ["ENG-S2", D(2026, 11, 9), 87, "TEST duplicate week", "E01", D(2026, 11, 14)],
        ["ENG-S2", D(2026, 11, 16), 82, None, "E01", D(2026, 11, 20)],
        # entered on 2 Dec, after meeting W49 (KPI week 23 Nov) was frozen on 1 Dec: chk_Frozen warning
        ["ENG-S2", D(2026, 11, 23), 84, None, "E01", D(2026, 12, 2)],
        # exactly the critical threshold (5) of a "Lower is better" KPI: Warning, not Critical (boundary test)
        ["ENG-S4", D(2026, 11, 9), 5, None, "E01", D(2026, 11, 13)],
        ["ENG-S4", D(2026, 11, 16), 6, None, "E01", D(2026, 11, 20)],
        # ENG-S4 for week 2026-11-23 is missing on purpose (completeness warning)
        # broken on purpose: unknown KPI code
        ["ENG-ZZ", D(2026, 11, 23), 1, "TEST broken row", "E01", D(2026, 11, 27)],
    ],
    # EVM: two made-up projects; PV, EV, AC cumulative. Week 16 Nov of project 2 has no AC on purpose.
    "tblEVM": [
        ["TEST-PRJ-1", "Test project 1", D(2026, 11, 16), 80, 70, 90, 500, "E01", D(2026, 11, 20), None],
        ["TEST-PRJ-2", "Test project 2", D(2026, 11, 16), 150, 150, None, 1000, "E01", D(2026, 11, 20), "TEST broken row: AC missing"],
        ["TEST-PRJ-1", "Test project 1", D(2026, 11, 23), 100, 90, 120, 500, "E01", D(2026, 11, 27), None],
        ["TEST-PRJ-2", "Test project 2", D(2026, 11, 23), 200, 210, 200, 1000, "E01", D(2026, 11, 27), None],
    ],
    "tblFeedback": [
        ["FB-001", "Support request", "Test feedback", "TEST-PUR", "E03", "WOR-2026-W49", "A-0004"],
    ],
}


def main(out: Path):
    wb = openpyxl.load_workbook(TEMPLATE)
    for ws in wb.worksheets:
        for name in list(ws.tables):
            if name not in ROWS:
                continue
            tbl = ws.tables[name]
            rows = ROWS[name]
            start, end = tbl.ref.split(":")
            first_col = ws[start].column
            last_col = ws[end].column
            for i, row in enumerate(rows):
                assert len(row) == last_col - first_col + 1, (name, row)
                for j, v in enumerate(row):
                    c = ws.cell(2 + i, first_col + j, v)
                    if isinstance(v, dt.date):
                        c.number_format = "yyyy-mm-dd"
            end_col_letter = openpyxl.utils.get_column_letter(last_col)
            tbl.ref = f"{start}:{end_col_letter}{1 + max(len(rows), 1)}"
            if tbl.autoFilter is not None:
                tbl.autoFilter.ref = tbl.ref
    # Settings: the Engineering department for ENG-X3
    ws = wb["Settings"]
    for row in ws.iter_rows(min_row=2):
        if row[0].value == "EngineeringDepartmentID":
            row[1].value = "TEST-ENG"
    wb.save(out)
    print(f"wrote {out}")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "WOR_Register_TEST.xlsx")
