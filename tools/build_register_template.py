"""Developer tool: generate templates/WOR_Register.xlsx.

Not part of the production process (production is Excel + Power Query + DAX).
Run only when the register structure changes:

    python tools/build_register_template.py

Requires: pip install xlsxwriter
The column definitions here must match powerquery/ (see docs/register-and-powerquery.md).
"""
from __future__ import annotations

import datetime as dt
from pathlib import Path

import xlsxwriter

OUT = Path(__file__).resolve().parent.parent / "templates" / "WOR_Register.xlsx"
ROWS = 2000  # rows covered by drop-downs / validation

# --- Reference lists -------------------------------------------------------
# (list name, values, values that count as closed). Spec-given values are
# marked in docs; others are proposals the WOR coordinator can edit.
LISTS = [
    ("ActionStatus", ["Open", "In Progress", "On Hold", "Completed", "Cancelled"], {"Completed", "Cancelled"}),
    ("ActionPriority", ["High", "Medium", "Low"], set()),
    ("SourceModule", ["SHE", "Engineering", "Purchasing", "WOR", "Escalation", "Decision", "Feedback"], set()),
    ("MeetingStatus", ["Planned", "Held", "Cancelled"], set()),
    ("EscalationStatus", ["Escalated", "Awaiting Decision", "De-escalated", "Closed"], {"De-escalated", "Closed"}),
    ("PriorityStatus", ["Open", "In Progress", "Completed", "Cancelled"], {"Completed", "Cancelled"}),
    ("FeedbackType", ["Support request", "Information transfer", "Meeting effectiveness"], set()),
    ("ActionUpdateField", ["Status", "CurrentDueDate", "OwnerID", "Other"], set()),
    ("KPICategory", ["Schedule", "Cost/EVM", "Execution", "Quality"], set()),
    ("KPIDirection", ["Higher is better", "Lower is better", "Information only"], set()),
    ("KPIStatus", ["Proposed", "Active", "Retired"], {"Retired"}),
]

# --- Agenda (spec section 3: names, purposes and stated durations) ---------
AGENDA = [
    (1, "SHE Konuları", "SHE topics", 15, "Weekly SHE topics review", "3 - SHE"),
    (2, "GÖSTERGELER", "Engineering KPIs", 13, "Engineering Weekly KPIs review", "2 - Engineering KPIs"),
    (3, "Satınalma Konuları", "Purchasing topics", 10, "Contracts and purchasing review", "4 - Purchasing"),
    (4, "Aksiyon Planı", "Action plan", 10, "Review actions due", "5 - Actions & Escalations"),
    (5, "Yükseltilecek konular", "Escalations", 3, "Review escalated and de-escalated topics", "5 - Actions & Escalations"),
    (6, "Önceliklendirme", "Prioritization", 3, "Set this week's three most important topics", "1 - WOR Overview"),
    (7, "Takdir ve İleribildirim", "Recognition", 3, "Recognize project members and site team", "1 - WOR Overview"),
    (8, "Geribildirim & Toplantı Etkinliği", "Feedback & meeting effectiveness", 3, "Support requests and information transfer", "1 - WOR Overview"),
]

SETTINGS = [
    ("MeetingStartTime", dt.time(11, 0), "Start time of the WOR meeting. Agenda slots are calculated from it. Confirm (blueprint Q11)."),
    ("MeetingLengthMin", 60, "Total meeting length. Agenda durations must add up to this."),
    ("MeetingWeekday", None, "Day of the week the WOR is held (e.g. Monday). Confirm (blueprint Q11)."),
    ("EngineeringDepartmentID", None, "DepartmentID of Engineering. ENG-X3 (overdue engineering actions) counts the open actions of this department (the action's DepartmentID, or the owner's department when it is empty)."),
    ("KPIReportingWeekOffset", 1, "Which KPI week a meeting reviews. 1 = the week before the meeting week (confirmed 2026-12-04), 0 = the meeting week itself."),
]

# --- Provisional Engineering KPI catalogue (blueprint section 4) ------------
# Status = Active for the KPIs selected on 2026-12-04 (ENG-X3, ENG-S1, ENG-X7, ENG-C1..C5); the rest stay
# Proposed. None is claimed to be measured today. No owners, targets or thresholds are filled in; those come
# from the company.
KPI_CATALOGUE = [
    # KPICode, KPIName, Description, Category, Formula, Unit, Direction, DepartmentID, OwnerID, DataSource, CalculateOnlyIf, Status
    ("ENG-S1", "Milestone Achievement Rate", "Share of milestones due in the week that were achieved on or before their baseline date", "Schedule",
     "Milestones achieved on/before baseline date in period / milestones due in period", "%", "Higher is better", None, None,
     "Typed weekly by the KPI owner until the milestone source is confirmed", "A milestone baseline exists", "Active"),
    ("ENG-S2", "Engineering Deliverable Completion", "Deliverables completed compared with deliverables planned to date", "Schedule",
     "Deliverables completed / deliverables planned to date", "%", "Higher is better", None, None,
     "Deliverable register with planned and actual completion", "A deliverable list exists", "Proposed"),
    ("ENG-S3", "Planned vs Actual Progress", "Difference between actual and planned progress, measured the same way", "Schedule",
     "Actual % complete - planned % complete", "pp", "Higher is better", None, None,
     "Planned and actual progress per project", "A progress method is defined (not ad hoc estimates)", "Proposed"),
    ("ENG-S4", "Overdue Engineering Deliverables", "Deliverables past their due date and not complete", "Schedule",
     "Count of deliverables past due date and not complete", "count", "Lower is better", None, None,
     "Deliverable register", "A deliverable list exists", "Proposed"),
    ("ENG-C1", "SPI - Schedule Performance Index", "Earned value compared with planned value", "Cost/EVM",
     "EV / PV", "ratio", "Higher is better", None, None, "EVM sheet (PV, EV per project per week)", "A valid EVM baseline exists", "Active"),
    ("ENG-C2", "CPI - Cost Performance Index", "Earned value compared with actual cost", "Cost/EVM",
     "EV / AC", "ratio", "Higher is better", None, None, "EVM sheet (EV, AC per project per week)", "A valid EVM baseline and actual costs exist", "Active"),
    ("ENG-C3", "SV - Schedule Variance", "Earned value minus planned value", "Cost/EVM",
     "EV - PV", "currency", "Higher is better", None, None, "EVM sheet (PV, EV per project per week)", "A valid EVM baseline exists", "Active"),
    ("ENG-C4", "CV - Cost Variance", "Earned value minus actual cost", "Cost/EVM",
     "EV - AC", "currency", "Higher is better", None, None, "EVM sheet (EV, AC per project per week)", "A valid EVM baseline and actual costs exist", "Active"),
    ("ENG-C5", "EAC - Estimate at Completion (CPI-based)", "Forecast total cost at completion", "Cost/EVM",
     "BAC / CPI (typical-variance method)", "currency", "Information only", None, None, "EVM sheet (BAC per project)", "CPI is valid and BAC is known for every project", "Active"),
    ("ENG-X1", "Scope Change Rate", "Approved scope changes compared with baseline scope", "Execution",
     "Approved scope changes in period / baseline scope items (or count per period)", "% or count", "Lower is better", None, None,
     "Change request log", "A change log exists", "Proposed"),
    ("ENG-X2", "Open Critical Risks", "Open risks rated critical", "Execution",
     "Count of open risks rated critical", "count", "Lower is better", None, None, "Risk register with rating", "A risk register exists", "Proposed"),
    ("ENG-X3", "Overdue Engineering Actions", "Open engineering actions past their due date", "Execution",
     "Count of open actions with SourceModule = Engineering and CurrentDueDate before the meeting date", "count", "Lower is better", None, None,
     "Shared Actions table (shown on the KPI page from the action tracker; not entered here)", "Always available", "Active"),
    ("ENG-X7", "High or Critical Risks Without a Current Response", "Open high or critical risks whose response is missing or past its due date", "Execution",
     "Count of open high or critical risks with no response, or a response past its due date", "count", "Lower is better", None, None,
     "Typed weekly by the KPI owner until the risk register source is confirmed", "A risk register with owner and response date exists", "Active"),
    ("ENG-X4", "Engineering Deliverable Quality", "Deliverables accepted first time", "Quality",
     "Deliverables accepted first time / deliverables submitted", "%", "Higher is better", None, None,
     "Review or acceptance log", "Definition agreed with engineering", "Proposed"),
    ("ENG-X5", "Outstanding Technical Issues", "Open technical issues", "Execution",
     "Count of open technical issues", "count", "Lower is better", None, None, "Technical issue log", "A log exists", "Proposed"),
]
PREFILL = {"KPIs": KPI_CATALOGUE}

# --- Data tables: sheet -> list of (column, kind, list/lookup) ------------
# kind: id | text | date | int | num | list:<ListName> | ref:<table>[<column>]
TABLES: dict[str, list[tuple[str, str]]] = {
    "Departments": [("DepartmentID", "id"), ("DepartmentName", "text"), ("Active", "list:YesNo")],
    "Employees": [("EmployeeID", "id"), ("DisplayName", "text"), ("DepartmentID", "ref:tblDepartments[DepartmentID]"),
                  ("Active", "list:YesNo")],
    "Meetings": [("MeetingID", "id"), ("MeetingDate", "date"), ("Chair", "ref:tblEmployees[EmployeeID]"),
                 ("Status", "list:MeetingStatus"), ("Notes", "text"), ("FrozenOn", "date")],
    "Actions": [("ActionID", "id"), ("Title", "text"), ("Description", "text"), ("SourceModule", "list:SourceModule"),
                ("SourceRecordID", "text"), ("DepartmentID", "ref:tblDepartments[DepartmentID]"),
                ("OwnerID", "ref:tblEmployees[EmployeeID]"), ("CreatedDate", "date"), ("OriginalDueDate", "date"),
                ("CurrentDueDate", "date"), ("CompletionDate", "date"), ("Status", "list:ActionStatus"),
                ("Priority", "list:ActionPriority"), ("LatestComment", "text"), ("MeetingID", "ref:tblMeetings[MeetingID]"),
                ("RecordedOn", "date")],
    "ActionUpdates": [("UpdateDate", "date"), ("ActionID", "ref:tblActions[ActionID]"), ("FieldChanged", "list:ActionUpdateField"),
                      ("OldValue", "text"), ("NewValue", "text"), ("MeetingID", "ref:tblMeetings[MeetingID]"), ("Comment", "text"),
                      ("RecordedOn", "date")],
    "Escalations": [("EscalationID", "text"), ("EventDate", "date"), ("RelatedActionID", "ref:tblActions[ActionID]"),
                    ("SourceModule", "list:SourceModule"), ("SourceRecordID", "text"),
                    ("SourceDepartmentID", "ref:tblDepartments[DepartmentID]"), ("PreviousLevel", "int"),
                    ("CurrentLevel", "int"), ("Reason", "text"), ("EscalationDate", "date"),
                    ("DecisionOwnerID", "ref:tblEmployees[EmployeeID]"), ("RequiredDecision", "text"),
                    ("Status", "list:EscalationStatus"), ("DeEscalationDate", "date"), ("MeetingID", "ref:tblMeetings[MeetingID]")],
    "Priorities": [("PriorityID", "id"), ("MeetingID", "ref:tblMeetings[MeetingID]"), ("Rank", "int"), ("Description", "text"),
                   ("DepartmentID", "ref:tblDepartments[DepartmentID]"), ("OwnerID", "ref:tblEmployees[EmployeeID]"),
                   ("ExpectedCompletionDate", "date"), ("Status", "list:PriorityStatus"), ("RelatedActionID", "text")],
    "Decisions": [("DecisionID", "id"), ("MeetingID", "ref:tblMeetings[MeetingID]"), ("SectionNo", "int"),
                  ("Description", "text"), ("DecisionOwnerID", "ref:tblEmployees[EmployeeID]"), ("DecisionDate", "date"),
                  ("RelatedActionID", "text")],
    "Recognition": [("RecognitionID", "id"), ("RecognitionDate", "date"), ("PersonOrTeam", "text"),
                    ("DepartmentID", "ref:tblDepartments[DepartmentID]"), ("Description", "text"),
                    ("MeetingID", "ref:tblMeetings[MeetingID]")],
    "KPIs": [("KPICode", "id"), ("KPIName", "text"), ("Description", "text"), ("Category", "list:KPICategory"),
             ("Formula", "text"), ("Unit", "text"), ("Direction", "list:KPIDirection"),
             ("DepartmentID", "ref:tblDepartments[DepartmentID]"), ("OwnerID", "ref:tblEmployees[EmployeeID]"),
             ("DataSource", "text"), ("CalculateOnlyIf", "text"), ("Status", "list:KPIStatus")],
    "KPIThresholds": [("KPICode", "ref:tblKPIs[KPICode]"), ("EffectiveFrom", "date"), ("Target", "num"),
                      ("WarningThreshold", "num"), ("CriticalThreshold", "num"),
                      ("ApprovedBy", "ref:tblEmployees[EmployeeID]"), ("Comment", "text")],
    "KPIActuals": [("KPICode", "ref:tblKPIs[KPICode]"), ("WeekStart", "date"), ("ActualValue", "num"),
                   ("Comment", "text"), ("EnteredBy", "ref:tblEmployees[EmployeeID]"), ("EnteredOn", "date")],
    "EVM": [("ProjectCode", "text"), ("ProjectName", "text"), ("WeekStart", "date"), ("PV", "num"), ("EV", "num"),
            ("AC", "num"), ("BAC", "num"), ("EnteredBy", "ref:tblEmployees[EmployeeID]"), ("EnteredOn", "date"),
            ("Comment", "text")],
    "Feedback": [("FeedbackID", "id"), ("FeedbackType", "list:FeedbackType"), ("Description", "text"),
                 ("DepartmentID", "ref:tblDepartments[DepartmentID]"), ("OwnerID", "ref:tblEmployees[EmployeeID]"),
                 ("MeetingID", "ref:tblMeetings[MeetingID]"), ("FollowUpActionID", "ref:tblActions[ActionID]")],
}

README = [
    "WOR Register – controlled workbook for meeting-owned data (Phase 1).",
    "",
    "Rules:",
    "1. Do not rename sheets, tables (tbl...) or columns. Power Query reads them by name.",
    "2. One row per record. Add rows at the bottom of each table; the table grows automatically.",
    "3. History is never edited: ActionUpdates and Escalations are append-only logs. Add a new row for each change.",
    "4. When an action's due date or status changes, update Actions AND add a row to ActionUpdates.",
    "5. Each held meeting must have exactly three Priorities with Rank 1, 2 and 3.",
    "6. IDs must be unique and never reused. Suggested formats: WOR-2026-W49 (meeting), A-0001 (action), E-0001 (escalation).",
    "7. Fill Departments and Employees first; other sheets pick from them.",
    "8. Lists and Agenda can be edited by the WOR coordinator. IsClosed in Lists decides which statuses count as closed.",
    "9. KPIs: Active = selected for the WOR (2026-12-04: ENG-X3, ENG-S1, ENG-X7, ENG-C1 to ENG-C5). Each active KPI needs an owner and a department.",
    "10. KPIThresholds: one row per KPI per change, with EffectiveFrom. Never edit an old row; add a new one so past weeks keep their old targets.",
    "11. KPIActuals: one row per KPI per week (WeekStart = Monday of the measured week). Append only; never overwrite a past week.",
    "    Do not type ENG-X3 or ENG-C1 to ENG-C5: the report calculates them.",
    "12. EVM: one row per engineering project per week. PV, EV and AC are cumulative to date and must come from a cost-loaded baseline;",
    "    never estimate EV from a guessed percentage complete. BAC is the project's budget at completion. Append only.",
    "13. Freezing a meeting: after the meeting, type today's date in Meetings[FrozenOn]. From then on, any row that changes",
    "    that meeting's figures is reported on the Data Quality page (a KPI value entered later for its KPI week, an action",
    "    or action update recorded later but dated on or before the meeting). Nothing is blocked; the change is made visible.",
    "14. RecordedOn (Actions, ActionUpdates): the date you type the row in, not the date the change happened (Ctrl+; enters today).",
    "    UpdateDate / CreatedDate / CompletionDate are the dates the change really happened. KPIActuals and EVM use EnteredOn the same way.",
    "15. A cancelled action needs the reason in LatestComment.",
    "",
    "Invalid rows are not dropped. They appear on the report's Data Quality page with the reason.",
]


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    wb = xlsxwriter.Workbook(OUT)
    hdr = wb.add_format({"bold": True})
    date_fmt = wb.add_format({"num_format": "yyyy-mm-dd"})
    time_fmt = wb.add_format({"num_format": "hh:mm"})
    wrap = wb.add_format({"text_wrap": True, "valign": "top"})

    ws = wb.add_worksheet("ReadMe")
    ws.set_column(0, 0, 110)
    for i, line in enumerate(README):
        ws.write(i, 0, line, hdr if i == 0 else None)

    # Settings
    ws = wb.add_worksheet("Settings")
    ws.add_table(0, 0, len(SETTINGS), 2, {"name": "tblSettings", "columns": [{"header": h} for h in ("Key", "Value", "Note")]})
    for r, (k, v, note) in enumerate(SETTINGS, start=1):
        ws.write(r, 0, k)
        if isinstance(v, dt.time):
            ws.write_datetime(r, 1, dt.datetime.combine(dt.date(1899, 12, 31), v), time_fmt)
        elif v is not None:
            ws.write(r, 1, v)
        ws.write(r, 2, note)
    ws.set_column(0, 0, 20); ws.set_column(1, 1, 14); ws.set_column(2, 2, 90)

    # Agenda
    ws = wb.add_worksheet("Agenda")
    cols = ["SectionNo", "SectionName", "SectionNameEN", "DurationMin", "Purpose", "ReportPage"]
    ws.add_table(0, 0, len(AGENDA), len(cols) - 1, {"name": "tblAgenda", "columns": [{"header": c} for c in cols]})
    for r, row in enumerate(AGENDA, start=1):
        ws.write_row(r, 0, row)
    ws.data_validation(1, 3, len(AGENDA), 3, {"validate": "integer", "criteria": ">=", "value": 0})
    ws.set_column(0, 0, 10); ws.set_column(1, 2, 34); ws.set_column(3, 3, 12); ws.set_column(4, 5, 44)

    # Lists (+ YesNo for Active flags)
    rows = [(name, v, "Yes" if v in closed else "No") for name, vals, closed in LISTS for v in vals]
    rows += [("YesNo", "Yes", "No"), ("YesNo", "No", "No")]
    ws = wb.add_worksheet("Lists")
    ws.add_table(0, 0, len(rows), 2, {"name": "tblLists", "columns": [{"header": h} for h in ("ListName", "Value", "IsClosed")]})
    for r, row in enumerate(rows, start=1):
        ws.write_row(r, 0, row)
    ws.set_column(0, 1, 24)

    # Drop-down sources: one named range per list (hidden sheet)
    dv = wb.add_worksheet("_dropdowns")
    list_names = [n for n, _, _ in LISTS] + ["YesNo"]
    for c, name in enumerate(list_names):
        vals = [v for n, v, _ in rows if n == name]
        dv.write(0, c, name)
        dv.write_column(1, c, vals)
        col = xlsxwriter.utility.xl_col_to_name(c)
        wb.define_name(f"dd_{name}", f"=_dropdowns!${col}$2:${col}${len(vals) + 1}")
    dv.hide()

    # Data tables
    for sheet, columns in TABLES.items():
        ws = wb.add_worksheet(sheet)
        prefill = PREFILL.get(sheet, [])
        ws.add_table(0, 0, max(len(prefill), 1), len(columns) - 1,
                     {"name": f"tbl{sheet}", "columns": [{"header": c} for c, _ in columns]})
        for r, row in enumerate(prefill, start=1):
            ws.write_row(r, 0, [v if v is not None else "" for v in row])
        for i, (c, kind) in enumerate(columns):
            ws.set_column(i, i, 14 if kind in ("date", "int") else (40 if c in ("Description", "Reason", "RequiredDecision", "LatestComment", "Notes", "Comment", "Formula", "DataSource", "CalculateOnlyIf") else 20),
                          date_fmt if kind == "date" else (wrap if c == "Description" else None))
            if kind == "date":
                ws.data_validation(1, i, ROWS, i, {"validate": "date", "criteria": ">", "value": dt.date(2000, 1, 1),
                                                   "error_title": "Date", "error_message": "Enter a valid date (yyyy-mm-dd)."})
            elif kind == "int":
                crit = {"criteria": "between", "minimum": 1, "maximum": 3} if c == "Rank" else (
                    {"criteria": "between", "minimum": 1, "maximum": 8} if c == "SectionNo" else {"criteria": ">=", "value": 0})
                ws.data_validation(1, i, ROWS, i, {"validate": "integer", **crit})
            elif kind == "num":
                ws.data_validation(1, i, ROWS, i, {"validate": "decimal", "criteria": "between",
                                                   "minimum": -1e15, "maximum": 1e15,
                                                   "error_message": "Enter a number."})
            elif kind.startswith("list:"):
                ws.data_validation(1, i, ROWS, i, {"validate": "list", "source": f"=dd_{kind[5:]}"})
            elif kind.startswith("ref:"):
                ws.data_validation(1, i, ROWS, i, {"validate": "list", "source": f'=INDIRECT("{kind[4:]}")',
                                                   "error_type": "warning",
                                                   "error_message": "Value not found in the reference table."})
        ws.freeze_panes(1, 0)
    wb.close()
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
