"""Report pages and visuals for the WOR report (PBIR format), used by tools/build_pbip.py.

Page canvas: 1280 x 720. Every page has the same meeting slicer (synced), so choosing a
meeting on one page applies to all pages. Pages whose source workbooks have not been
received yet (SHE, Purchasing) show a placeholder text only; no data is invented.
"""
from __future__ import annotations

VC_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.4.0/schema.json"
M = "_Measures"


# ---------------------------------------------------------------- field helpers
def measure(name: str, label: str | None = None) -> dict:
    p = {"field": {"Measure": {"Expression": {"SourceRef": {"Entity": M}}, "Property": name}},
         "queryRef": f"{M}.{name}", "nativeQueryRef": name}
    if label:
        p["displayName"] = label
    return p


def column(table: str, col: str, label: str | None = None) -> dict:
    p = {"field": {"Column": {"Expression": {"SourceRef": {"Entity": table}}, "Property": col}},
         "queryRef": f"{table}.{col}", "nativeQueryRef": col}
    if label:
        p["displayName"] = label
    return p


def lit(v) -> dict:
    if isinstance(v, bool):
        return {"expr": {"Literal": {"Value": "true" if v else "false"}}}
    if isinstance(v, (int, float)):
        return {"expr": {"Literal": {"Value": f"{v}D"}}}
    return {"expr": {"Literal": {"Value": "'" + str(v).replace("'", "''") + "'"}}}


def container(name, x, y, w, h, z, visual, filters=None) -> dict:
    v = {"$schema": VC_SCHEMA, "name": name,
         "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": z}, "visual": visual}
    if filters:
        v["filterConfig"] = {"filters": filters}
    return v


def title(text: str) -> dict:
    return {"title": [{"properties": {"show": lit(True), "text": lit(text)}}]}


def in_filter(name: str, table: str, col: str, values: list[str]) -> dict:
    return {"name": name, "field": {"Column": {"Expression": {"SourceRef": {"Entity": table}}, "Property": col}},
            "type": "Categorical",
            "filter": {"Version": 2, "From": [{"Name": "t", "Entity": table, "Type": 0}],
                       "Where": [{"Condition": {"In": {
                           "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": col}}],
                           "Values": [[{"Literal": {"Value": f"'{v}'"}}] for v in values]}}}]}}


# ---------------------------------------------------------------- visuals
def meeting_slicer(page: str) -> dict:
    # Single select, newest meeting first, so a new report opens on the latest meeting.
    # The Status filter also hides the empty "(Blank)" member.
    return container(f"{page}_meeting", 1010, 5, 260, 70, 1000, {
        "visualType": "slicer",
        "query": {"queryState": {"Values": {"projections": [column("Meetings", "MeetingID", "Meeting")]}},
                  "sortDefinition": {"sort": [{"field": column("Meetings", "MeetingID")["field"],
                                               "direction": "Descending"}], "isDefaultSort": False}},
        "objects": {"data": [{"properties": {"mode": lit("Dropdown")}}],
                    "selection": [{"properties": {"strictSingleSelect": lit(True)}}]},
        "syncGroup": {"groupName": "MeetingID", "fieldChanges": True, "filterChanges": True},
    }, filters=[in_filter(f"{page}_meetingStatus", "Meetings", "Status", ["Held", "Planned"])])


def text(page: str, name: str, x, y, w, h, z, lines: list[tuple[str, int, bool]]) -> dict:
    paragraphs = [{"textRuns": [{"value": t, "textStyle": {"fontSize": f"{size}pt",
                                                             **({"fontWeight": "bold"} if bold else {})}}]}
                  for t, size, bold in lines]
    return container(f"{page}_{name}", x, y, w, h, z, {
        "visualType": "textbox", "objects": {"general": [{"properties": {"paragraphs": paragraphs}}]}})


def header(page: str, heading: str, sub: str) -> dict:
    return text(page, "header", 10, 10, 980, 60, 0, [(heading, 20, True), (sub, 10, False)])


# Measures that return text get a smaller font so they fit
TEXT_MEASURES = {"Meeting Label", "KPI Week Label", "Data Quality Status", "Priorities Check",
                 "Data Freshness Label", "Meeting Frozen Label"}


def card(page: str, name: str, x, y, w, h, z, m: str, label: str) -> dict:
    size = 12 if m in TEXT_MEASURES else 20
    return container(f"{page}_{name}", x, y, w, h, z, {
        "visualType": "card",
        "query": {"queryState": {"Values": {"projections": [measure(m)]}}},
        "objects": {"categoryLabels": [{"properties": {"show": lit(False)}}],
                    "labels": [{"properties": {"fontSize": lit(size)}}]},
        "visualContainerObjects": {"title": [{"properties": {
            "show": lit(True), "text": lit(label), "fontSize": lit(10)}}]}})


def cards(page: str, y: int, items: list[tuple[str, str]], prefix="card", x0=10, w_total=1260, h=85,
          z0=10) -> list[dict]:
    """A row of cards; text cards get double width."""
    weights = [1.6 if m in TEXT_MEASURES else 1 for m, _ in items]
    unit = (w_total - 10 * (len(items) - 1)) / sum(weights)
    out, x = [], x0
    for i, ((m, lbl), wt) in enumerate(zip(items, weights)):
        out.append(card(page, f"{prefix}{i}", x, y, unit * wt, h, z0 + i, m, lbl))
        x += unit * wt + 10
    return out


def table(page: str, name: str, x, y, w, h, z, projections: list[dict], label: str,
          filters=None, objects=None) -> dict:
    vis = {"visualType": "tableEx",
           "query": {"queryState": {"Values": {"projections": projections}}},
           "objects": {"total": [{"properties": {"totals": lit(False)}}], **(objects or {})},
           "visualContainerObjects": title(label)}
    return container(f"{page}_{name}", x, y, w, h, z, vis, filters)


def bar(page: str, name: str, x, y, w, h, z, category: dict, values: list[dict], label: str) -> dict:
    return container(f"{page}_{name}", x, y, w, h, z, {
        "visualType": "clusteredColumnChart",
        "query": {"queryState": {"Category": {"projections": [category]}, "Y": {"projections": values}}},
        "visualContainerObjects": title(label)})


def status_colour(metadata_ref: str) -> dict:
    """Background colour of one table column from the KPI Status Color measure."""
    return {"values": [{"properties": {"backColor": {"solid": {"color": {"expr": {"Measure": {
        "Expression": {"SourceRef": {"Entity": M}}, "Property": "KPI Status Color"}}}}}},
        "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}], "metadata": metadata_ref}}]}


# ---------------------------------------------------------------- pages
def page_overview():
    p = "p1"
    v = [header(p, "WOR Overview", "Weekly Operating Review · select the meeting at the top right"),
         meeting_slicer(p)]
    v += cards(p, 80, [("Meeting Label", "Meeting"), ("Open Actions", "Open actions"),
                       ("Overdue Actions", "Overdue actions"), ("Escalations Still Open", "Escalated topics"),
                       ("KPIs Critical", "KPIs critical"), ("KPIs Warning", "KPIs warning"),
                       ("Data Quality Status", "Data quality")])
    v.append(table(p, "priorities", 10, 175, 820, 190, 30, [
        column("Priorities", "Rank"), column("Priorities", "Description", "This week's priorities"),
        column("Priorities", "OwnerName", "Owner"), column("Priorities", "ExpectedCompletionDate", "Expected"),
        column("Priorities", "Status")], "Three weekly priorities (section 6)"))
    v.append(card(p, "priocheck", 840, 175, 430, 85, 31, "Priorities Check", "Priority check"))
    v.append(card(p, "prevopen", 840, 270, 210, 95, 32, "Previous Meeting Priorities Open", "Last week's priorities: open"))
    v.append(card(p, "prevdone", 1060, 270, 210, 95, 33, "Previous Meeting Priorities Completed", "Last week's priorities: done"))
    v.append(card(p, "fresh", 10, 375, 540, 85, 39, "Data Freshness Label", "Data freshness"))
    v.append(card(p, "frozen", 560, 375, 270, 85, 40, "Meeting Frozen Label", "Meeting record"))
    v.append(text(p, "she", 10, 470, 405, 50, 34, [("SHE summary (section 1)", 12, True),
                                                    ("Waiting for the SHE workbook. No SHE data is shown until it is mapped.", 10, False)]))
    v.append(text(p, "pur", 425, 470, 405, 50, 35, [("Purchasing summary (section 3)", 12, True),
                                                     ("Waiting for the Purchasing workbook. No purchasing data is shown until it is mapped.", 10, False)]))
    v.append(table(p, "feedback", 10, 530, 820, 180, 37, [
        column("Feedback", "FeedbackType", "Type"), column("Feedback", "Description"),
        column("Feedback", "OwnerID", "Owner"), column("Feedback", "FollowUpActionID", "Follow-up action")],
        "Feedback and meeting effectiveness (section 8)"))
    v.append(table(p, "recognition", 840, 375, 430, 160, 36, [
        column("Recognition", "PersonOrTeam", "Person or team"), column("Recognition", "Description")],
        "Recognition (section 7)"))
    v.append(table(p, "decisions", 840, 545, 430, 165, 38, [
        column("Decisions", "SectionNo", "Section"), column("Decisions", "Description", "Decision"),
        column("Decisions", "DecisionOwnerName", "Owner")],
        "Decisions this meeting"))
    return {"name": "wor_overview", "displayName": "1 WOR Overview", "visuals": v}


def page_kpis():
    p = "p2"
    v = [header(p, "Engineering KPIs (section 2 · GÖSTERGELER)",
                "Provisional catalogue · only KPIs with Status = Active are shown · targets come from the register"),
         meeting_slicer(p)]
    v += cards(p, 80, [("KPI Week Label", "KPI week"), ("KPIs On Track", "On track"), ("KPIs Warning", "Warning"),
                       ("KPIs Critical", "Critical"), ("KPIs Missing Data", "Missing values"),
                       ("Overdue Engineering Actions", "Overdue eng. actions")])
    v.append(table(p, "kpitable", 10, 180, 1260, 260, 30, [
        column("KPIs", "KPICode", "Code"), column("KPIs", "KPIName", "KPI"), column("KPIs", "Unit"),
        measure("KPI Actual", "Actual"), measure("KPI Previous Week", "Previous week"),
        measure("KPI Change", "Change"), measure("KPI Trend", "Trend"), measure("KPI Target", "Target"),
        measure("KPI Warning Threshold", "Warning"), measure("KPI Critical Threshold", "Critical"),
        measure("KPI Status", "Status"), column("KPIs", "OwnerID", "Owner")],
        "KPI results for the KPI week",
        filters=[in_filter("activeOnly", "KPIs", "Status", ["Active"])],
        objects=status_colour(f"{M}.KPI Status")))
    v.append(container(f"{p}_trend", 10, 450, 620, 260, 31, {
        "visualType": "lineChart",
        "query": {"queryState": {
            "Category": {"projections": [column("Calendar", "WeekStart", "Week")]},
            "Y": {"projections": [measure("KPI Value To Date", "Value")]},
            "Series": {"projections": [column("KPIs", "KPICode", "KPI")]}}},
        "visualContainerObjects": title("Weekly trend · click a KPI in the table to see it alone (currency KPIs not shown)")},
        filters=[in_filter("activeOnlyTrend", "KPIs", "Status", ["Active"]),
                 in_filter("noCurrencyTrend", "KPIs", "Unit", ["%", "count", "ratio", "pp", "% or count", "days", "score"])]))
    v.append(table(p, "evm", 640, 450, 630, 260, 32, [
        column("EVM", "ProjectCode", "Project"), column("EVM", "ProjectName", "Name"),
        measure("EVM PV", "PV"), measure("EVM EV", "EV"), measure("EVM AC", "AC"),
        measure("EVM SPI", "SPI"), measure("EVM CPI", "CPI"), measure("EVM SV", "SV"),
        measure("EVM CV", "CV"), measure("EVM EAC", "EAC")],
        "Earned value by project (KPI week; blank = no valid EVM row)"))
    return {"name": "engineering_kpis", "displayName": "2 Engineering KPIs", "visuals": v}


def page_placeholder(name, display, heading, waiting):
    p = name[:3]
    return {"name": name, "displayName": display, "visuals": [
        header(p, heading, "Not built yet"), meeting_slicer(p),
        text(p, "wait", 10, 90, 1260, 120, 1, [(waiting, 14, True),
            ("The page is built after the workbook's columns have been reviewed and mapped "
             "(Source Data Assessment). No fields or figures are assumed before that.", 11, False)])]}


def page_actions():
    p = "p5"
    v = [header(p, "Actions and Escalations (sections 4 and 5)", "As of the selected meeting date"),
         meeting_slicer(p)]
    # Four headline figures; the weekly detail sits in one compact multi-row card (review 2026-12-04)
    v += cards(p, 80, [("Open Actions", "Open actions"), ("Overdue Actions", "Overdue actions"),
                       ("Escalations Still Open", "Still escalated"),
                       ("Escalations Awaiting Decision", "Awaiting management decision")])
    v.append(container(f"{p}_week", 10, 172, 1260, 85, 20, {
        "visualType": "multiRowCard",
        "query": {"queryState": {"Values": {"projections": [
            measure("Actions Due This Week", "Due this week"),
            measure("Actions Overdue From Previous Weeks", "Overdue from previous weeks"),
            measure("Actions Completed This Week", "Completed this week"),
            measure("Actions With Changed Due Date", "Due date changed (all)"),
            measure("Escalations New This Week", "Newly escalated"),
            measure("Escalations De-escalated This Week", "De-escalated")]}}},
        "objects": {"dataLabels": [{"properties": {"fontSize": lit(13)}}],
                    "categoryLabels": [{"properties": {"fontSize": lit(9)}}]},
        "visualContainerObjects": {"title": [{"properties": {"show": lit(False)}}]}}))
    v.append(table(p, "actions", 10, 265, 760, 227, 30, [
        column("Actions", "ActionID", "ID"), column("Actions", "Title"), column("Actions", "SourceModule", "Source"),
        column("Employees", "DisplayName", "Owner"), column("Actions", "CurrentDueDate", "Due"),
        column("Actions", "Status"), column("Actions", "DueDateExtensionDays", "Days pushed"),
        measure("Action Is Overdue", "Overdue")],
        "Open actions (shared tracker)",
        filters=[{"name": "openOnly", "field": {"Column": {"Expression": {"SourceRef": {"Entity": "Actions"}},
                                                             "Property": "IsClosed"}},
                  "type": "Categorical",
                  "filter": {"Version": 2, "From": [{"Name": "a", "Entity": "Actions", "Type": 0}],
                             "Where": [{"Condition": {"In": {"Expressions": [{"Column": {
                                 "Expression": {"SourceRef": {"Source": "a"}}, "Property": "IsClosed"}}],
                                 "Values": [[{"Literal": {"Value": "false"}}]]}}}]}}]))
    v.append(table(p, "escalations", 780, 265, 490, 227, 31, [
        column("Escalations", "EscalationID", "ID"), column("Escalations", "EventDate", "Date"),
        column("Escalations", "CurrentLevel", "Level"), column("Escalations", "Status"),
        column("Escalations", "RequiredDecision", "Decision needed")],
        "Escalation history (all events)"))
    # Spec 5 page 5: actions by department and by owner (open as of the meeting date)
    for i, (tbl, col, lbl) in enumerate([("Departments", "DepartmentName", "department"),
                                         ("Employees", "DisplayName", "owner")]):
        v.append(bar(p, f"by{lbl[:4]}", 10 + i * 635, 500, 625, 210, 32 + i, column(tbl, col, lbl.title()),
                     [measure("Open Actions", "Open"), measure("Overdue Actions", "Overdue")],
                     f"Open and overdue actions by {lbl}"))
    return {"name": "actions_escalations", "displayName": "5 Actions & Escalations", "visuals": v}


def page_history():
    p = "p6"
    v = [header(p, "WOR History", "One row per meeting; each figure is as of that meeting's date"),
         table(p, "meetings", 10, 80, 1260, 200, 10, [
             column("Meetings", "MeetingID", "Meeting"), column("Meetings", "MeetingDate", "Date"),
             column("Meetings", "Status"), column("Meetings", "FrozenOn", "Frozen on"),
             measure("Open Actions", "Open actions"),
             measure("Overdue Actions", "Overdue"), measure("Actions Completed This Week", "Completed that week"),
             measure("Escalations Still Open", "Escalated"), measure("Priorities Recorded", "Priorities"),
             measure("KPIs Critical", "KPIs critical"), measure("KPIs Warning", "KPIs warning")],
             "Meeting history", filters=[in_filter("p6_meetingStatus", "Meetings", "Status",
                                                    ["Held", "Planned", "Cancelled"])]),
         container(f"{p}_completion", 10, 290, 1260, 200, 13, {
             "visualType": "clusteredColumnChart",
             "query": {"queryState": {
                 "Category": {"projections": [column("Calendar", "WeekStart", "Week")]},
                 "Y": {"projections": [measure("Actions Created", "Created"), measure("Actions Completed", "Completed")]}}},
             "visualContainerObjects": title("Actions created and completed per week")}),
         table(p, "priorities", 10, 500, 620, 210, 11, [
             column("Priorities", "MeetingID", "Meeting"), column("Priorities", "Rank"),
             column("Priorities", "Description", "Priority"), column("Priorities", "Status")],
             "Weekly priorities and whether they were completed"),
         table(p, "decisions", 640, 500, 630, 210, 12, [
             column("Decisions", "MeetingID", "Meeting"), column("Decisions", "SectionNo", "Section"),
             column("Decisions", "Description", "Decision"), column("Decisions", "DecisionOwnerName", "Owner")],
             "Decisions")]
    return {"name": "wor_history", "displayName": "6 WOR History", "visuals": v}


def page_quality():
    p = "p7"
    v = [header(p, "Data Quality and Agenda", "Rows with problems are never dropped; they are listed here"),
         card(p, "issues", 10, 80, 250, 150, 10, "Data Quality Status", "Data quality"),
         table(p, "sources", 270, 80, 500, 150, 14, [
             column("SourceFiles", "Source"), column("SourceFiles", "LastModified", "Last saved"),
             column("SourceFiles", "Status")], "Source files"),
         table(p, "issues_t", 10, 240, 760, 470, 11, [
             column("ValidationIssues", "Severity"), column("ValidationIssues", "SourceTable", "Table"),
             column("ValidationIssues", "SourceRow", "Excel row"), column("ValidationIssues", "Issues", "Problem")],
             "Validation issues"),
         table(p, "log", 780, 80, 490, 330, 12, [
             column("DataImportLog", "SourceTable", "Table"), column("DataImportLog", "RecordsProcessed", "Rows"),
             column("DataImportLog", "RecordsRejected", "With issues"), column("DataImportLog", "ImportStatus", "Status")],
             "Import log (this refresh)"),
         table(p, "agenda", 780, 420, 490, 290, 13, [
             column("Agenda", "SectionNo", "#"), column("Agenda", "SectionName", "Section"),
             column("Agenda", "DurationMin", "Min"), column("Agenda", "Slot")],
             "Agenda (slots calculated from Settings)")]
    return {"name": "data_quality", "displayName": "7 Data Quality", "visuals": v}


def pages() -> list[dict]:
    return [page_overview(), page_kpis(),
            page_placeholder("she_page", "3 SHE", "SHE (section 1)", "Waiting for the SHE workbook"),
            page_placeholder("purchasing_page", "4 Purchasing", "Purchasing (section 3)",
                             "Waiting for the Purchasing workbook"),
            page_actions(), page_history(), page_quality()]
