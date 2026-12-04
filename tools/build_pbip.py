"""Developer tool: build the Power BI project (PBIP) from the repository sources.

    python tools/build_pbip.py [--register "C:\\path\\WOR_Register.xlsx"] [--out powerbi/WOR]

Inputs (the single source of truth):
  powerquery/**/*.pq      Power Query code (functions, register queries, checks, outputs)
  powerbi/measures.dax    DAX measures
  powerbi/report_pages.py report pages and visuals
  this file               table column types, relationships, which queries are loaded

Output: a PBIP folder (WOR.pbip, WOR.SemanticModel, WOR.Report) that opens in Power BI Desktop.
Open WOR.pbip, then Home > Refresh. Never edit the generated folder by hand; change the
sources and run this again. (Changes made in Desktop are saved to the folder, so copy
anything you want to keep back into the sources.)
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PQ = ROOT / "powerquery"
sys.path.insert(0, str(ROOT / "powerbi"))
NS = uuid.UUID("5b0f4c0e-9f7c-4a8e-9a43-2d1f1c9e7a10")
DEFAULT_REGISTER = r"C:\Users\User\Documents\WOR\WOR_Register_TEST.xlsx"


def tag(*parts: str) -> str:
    return str(uuid.uuid5(NS, "|".join(parts)))


# ---------------------------------------------------------------------------
# Queries: loaded tables (in this order) vs. helper queries (not loaded)
# ---------------------------------------------------------------------------
LOADED = ["Lists", "Departments", "Employees", "Meetings", "Agenda", "Actions", "ActionUpdates",
          "Escalations", "Priorities", "Decisions", "Recognition", "Feedback",
          "KPIs", "KPIThresholds", "KPIActuals", "ValidationIssues", "DataImportLog"]
HELPERS = ["fnGetWorkbook", "fnReadTable", "fnValidate", "fnAddIssue", "fnListValues", "fnClosedValues",
           "fnSetting", "fnIssues", "fnImportLog", "Settings", "chk_Agenda", "chk_Priorities", "chk_KPIs"]

STAGING = [("SourceRow", "int"), ("SourceFile", "text"), ("SourceTable", "text"),
           ("ImportTimestamp", "datetime"), ("Issues", "text"), ("IsValid", "bool")]
EXTRA = {
    "Meetings": [("WeekStart", "date"), ("KPIWeekStart", "date"), ("PreviousMeetingID", "text")],
    "Agenda": [("StartOffsetMin", "number"), ("StartTime", "time"), ("EndTime", "time"), ("Slot", "text")],
    "Actions": [("IsClosed", "bool"), ("DueDateChanged", "bool")],
    "Escalations": [("IsClosed", "bool")],
    "Priorities": [("IsClosed", "bool")],
    "KPIs": [("IsEnteredWeekly", "bool")],
    "KPIThresholds": [("Direction", "text")],
    "KPIActuals": [("Direction", "text"), ("Target", "number"), ("WarningThreshold", "number"),
                   ("CriticalThreshold", "number"), ("ThresholdEffectiveFrom", "date"),
                   ("PreviousWeekValue", "number"), ("ChangeVsPreviousWeek", "number"), ("Trend", "text"),
                   ("PerformanceStatus", "text"), ("TargetMet", "bool")],
}
FIXED = {
    "ValidationIssues": [("SourceFile", "text"), ("SourceTable", "text"), ("SourceRow", "int"),
                         ("Issues", "text"), ("Severity", "text")],
    "DataImportLog": [("ImportID", "text"), ("SourceFile", "text"), ("SourceTable", "text"),
                      ("ImportTimestamp", "datetime"), ("RecordsProcessed", "int"), ("RecordsAccepted", "int"),
                      ("RecordsRejected", "int"), ("ErrorSummary", "text"), ("ImportStatus", "text")],
}
HIDDEN = {"SourceFile", "SourceTable", "ImportTimestamp"}

# Calculated (DAX) tables: name -> (description, columns, DAX expression)
CALENDAR_DAX = """VAR mn = MINX ( { MIN ( Meetings[MeetingDate] ), MIN ( Actions[CreatedDate] ), MIN ( KPIActuals[WeekStart] ), MIN ( Escalations[EventDate] ) }, [Value] )
VAR mx = MAXX ( { MAX ( Meetings[MeetingDate] ), MAX ( Actions[CurrentDueDate] ), MAX ( KPIActuals[WeekStart] ), TODAY () }, [Value] )
VAR y0 = YEAR ( COALESCE ( mn, TODAY () ) )
VAR y1 = YEAR ( COALESCE ( mx, TODAY () ) )
RETURN
    ADDCOLUMNS (
        CALENDAR ( DATE ( y0, 1, 1 ), DATE ( y1, 12, 31 ) ),
        "Year", YEAR ( [Date] ),
        "MonthNo", MONTH ( [Date] ),
        "Month", FORMAT ( [Date], "yyyy-mm" ),
        "WeekStart", [Date] - WEEKDAY ( [Date], 2 ) + 1,
        "ISOWeek", WEEKNUM ( [Date], 21 ),
        "WeekLabel", FORMAT ( YEAR ( [Date] - WEEKDAY ( [Date], 2 ) + 4 ), "0" ) & "-W" & FORMAT ( WEEKNUM ( [Date], 21 ), "00" )
    )"""
CALCULATED = {
    "Calendar": ("Date dimension (spec 6.2): whole years covering meetings, actions, KPI weeks and today. Weeks start on Monday.",
                 [("Date", "date"), ("Year", "int"), ("MonthNo", "int"), ("Month", "text"), ("WeekStart", "date"),
                  ("ISOWeek", "int"), ("WeekLabel", "text")],
                 CALENDAR_DAX),
}

# (from table.column, to table.column, active)
RELATIONSHIPS = [
    ("Priorities.MeetingID", "Meetings.MeetingID", True),
    ("Decisions.MeetingID", "Meetings.MeetingID", True),
    ("Recognition.MeetingID", "Meetings.MeetingID", True),
    ("Feedback.MeetingID", "Meetings.MeetingID", True),
    ("Decisions.SectionNo", "Agenda.SectionNo", True),
    ("Actions.OwnerID", "Employees.EmployeeID", True),
    ("Actions.DepartmentID", "Departments.DepartmentID", True),
    ("ActionUpdates.ActionID", "Actions.ActionID", True),
    ("Escalations.RelatedActionID", "Actions.ActionID", False),
    ("Actions.MeetingID", "Meetings.MeetingID", False),      # meeting slicer = as-of date, not a filter
    ("Escalations.MeetingID", "Meetings.MeetingID", False),  # same
    ("Employees.DepartmentID", "Departments.DepartmentID", False),  # avoids two paths to Actions
    ("KPIActuals.KPICode", "KPIs.KPICode", True),
    ("KPIThresholds.KPICode", "KPIs.KPICode", True),
    ("KPIs.OwnerID", "Employees.EmployeeID", False),
    ("KPIs.DepartmentID", "Departments.DepartmentID", False),
    ("KPIActuals.WeekStart", "Calendar.Date", True),
    ("Actions.CompletionDate", "Calendar.Date", False),   # used with USERELATIONSHIP for completion trends
    ("Actions.CreatedDate", "Calendar.Date", False),
]

TMDL_TYPE = {"text": "string", "int": "int64", "number": "double", "date": "dateTime",
             "datetime": "dateTime", "time": "dateTime", "bool": "boolean"}
PQ_TYPE = {"text": "text", "date": "date", "number": "number", "int": "int", "time": "time"}


def pq_files() -> dict[str, str]:
    return {p.stem: p.read_text(encoding="utf-8") for p in PQ.rglob("*.pq")}


def strip_header_comments(code: str) -> tuple[str, str]:
    """Split leading // comment lines (used as description) from the M code."""
    lines = code.strip("\n").splitlines()
    desc = []
    while lines and lines[0].lstrip().startswith("//"):
        desc.append(lines.pop(0).lstrip()[2:].strip())
    return " ".join(desc), "\n".join(lines)


def columns_for(name: str, code: str) -> list[tuple[str, str]]:
    if name in FIXED:
        return FIXED[name]
    rules = code.split("fnValidate(", 1)[1]
    typed = re.findall(r'\{\s*"([A-Za-z]+)"\s*,\s*"(text|date|number|int|time)"\s*\}', rules)
    return [(c, PQ_TYPE[t]) for c, t in typed] + STAGING + EXTRA.get(name, [])


def indent(code: str, tabs: int) -> str:
    pad = "\t" * tabs
    return "\n".join(pad + line if line.strip() else "" for line in code.splitlines())


def column_tmdl(table: str, col: str, kind: str) -> str:
    out = [f"\tcolumn {col}", f"\t\tdataType: {TMDL_TYPE[kind]}"]
    if kind == "date":
        out.append("\t\tformatString: yyyy-mm-dd")
    elif kind == "datetime":
        out.append("\t\tformatString: General Date")
    elif kind == "time":
        out.append("\t\tformatString: hh:nn")
    elif kind == "int":
        out.append("\t\tformatString: 0")
    elif kind == "bool":
        out.append('\t\tformatString: """TRUE"";""TRUE"";""FALSE"""')
    if col in HIDDEN:
        out.append("\t\tisHidden")
    out += [f"\t\tlineageTag: {tag(table, col)}", "\t\tsummarizeBy: none", f"\t\tsourceColumn: {col}", "",
            "\t\tannotation SummarizationSetBy = Automatic"]
    if kind in ("date", "time"):
        out += ["", f"\t\tannotation UnderlyingDateTimeDataType = {'Date' if kind == 'date' else 'Time'}"]
    return "\n".join(out) + "\n"


def table_tmdl(name: str, code: str) -> str:
    desc, body = strip_header_comments(code)
    parts = []
    if desc:
        parts.append(f"/// {desc}")
    parts.append(f"table {name}\n\tlineageTag: {tag(name)}\n")
    for col, kind in columns_for(name, code):
        parts.append(column_tmdl(name, col, kind))
    parts.append(f"\tpartition {name} = m\n\t\tmode: import\n\t\tsource =\n{indent(body, 4)}\n")
    parts.append("\tannotation PBI_ResultType = Table\n")
    return "\n".join(parts)


def calculated_tmdl(name: str) -> str:
    desc, cols, dax = CALCULATED[name]
    parts = [f"/// {desc}", f"table {name}\n\tlineageTag: {tag(name)}\n\tdataCategory: Time\n"]
    for col, kind in cols:
        c = column_tmdl(name, col, kind).replace(f"\t\tsourceColumn: {col}", f"\t\tisNameInferred\n\t\tsourceColumn: [{col}]")
        if col == "Date":
            c = c.replace("\t\tdataType: dateTime", "\t\tdataType: dateTime\n\t\tisKey")
        parts.append(c)
    parts.append(f"\tpartition {name} = calculated\n\t\tmode: import\n\t\tsource =\n{indent(dax, 4)}\n")
    return "\n".join(parts)


def parse_measures(text: str) -> list[tuple[str, str]]:
    measures, name, body = [], None, []
    for line in text.splitlines():
        if line.strip().startswith("//"):
            continue
        m = re.match(r"^([A-Z][A-Za-z0-9 \-]*?) =\s*(.*)$", line)
        if m and not re.match(r"^(VAR|RETURN)\b", line):
            if name:
                measures.append((name, "\n".join(body).strip()))
            name, body = m.group(1), ([m.group(2)] if m.group(2) else [])
        elif name is not None:
            body.append(line)
    if name:
        measures.append((name, "\n".join(body).strip()))
    return measures


def measures_tmdl(measures: list[tuple[str, str]]) -> str:
    out = [f"table _Measures\n\tlineageTag: {tag('_Measures')}\n"]
    for name, body in measures:
        lines = body.splitlines()
        if len(lines) == 1:
            out.append(f"\tmeasure '{name}' = {lines[0]}")
        else:
            out.append(f"\tmeasure '{name}' =\n" + indent(body, 3))
        out.append(f"\t\tlineageTag: {tag('_Measures', name)}\n")
    out.append(f"\tcolumn Placeholder\n\t\tisHidden\n\t\tlineageTag: {tag('_Measures', 'Placeholder')}\n"
               "\t\tsummarizeBy: none\n\t\tisNameInferred\n\t\tsourceColumn: [Placeholder]\n")
    out.append("\tpartition _Measures = calculated\n\t\tmode: import\n\t\tsource = ROW(\"Placeholder\", BLANK())\n")
    return "\n".join(out)


def write(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\r\n")


def platform(kind: str, name: str) -> str:
    return json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
        "metadata": {"type": kind, "displayName": name},
        "config": {"version": "2.0", "logicalId": tag("platform", kind, name)}}, indent=2)


def build_model(out: Path, name: str, register: str):
    sm = out / f"{name}.SemanticModel"
    d = sm / "definition"
    queries = pq_files()
    missing = [q for q in LOADED + HELPERS if q not in queries]
    if missing:
        raise SystemExit(f"missing .pq files: {missing}")

    write(sm / ".platform", platform("SemanticModel", name))
    write(sm / "definition.pbism", json.dumps({"version": "4.2", "settings": {}}, indent=2))
    write(d / "database.tmdl", "database\n\tcompatibilityLevel: 1606\n")
    write(d / "cultures" / "en-US.tmdl", "cultureInfo en-US\n")

    order = ["RegisterPath"] + HELPERS + LOADED
    model = ["model Model", "\tculture: en-US", "\tdefaultPowerBIDataSourceVersion: powerBI_V3",
             "\tsourceQueryCulture: en-US", "\tvalueFilterBehavior: independent", "\tdataAccessOptions",
             "\t\tlegacyRedirects", "\t\treturnErrorValuesAsNull", "",
             "annotation __PBI_TimeIntelligenceEnabled = 0", "",
             "annotation PBI_QueryOrder = " + json.dumps(order, separators=(",", ":")), ""]
    model += [f"ref table {t}" for t in LOADED + list(CALCULATED) + ["_Measures"]]
    model += ["", "ref cultureInfo en-US", ""]
    write(d / "model.tmdl", "\n".join(model))

    exprs = [f'expression RegisterPath = "{register}" meta [IsParameterQuery = true, Type = "Text", '
             f'IsParameterQueryRequired = true]\n\tlineageTag: {tag("RegisterPath")}\n\n'
             "\tannotation PBI_ResultType = Text\n"]
    for q in HELPERS:
        desc, body = strip_header_comments(queries[q])
        kind = "Function" if q.startswith("fn") else "Table"
        exprs.append((f"/// {desc}\n" if desc else "") + f"expression {q} =\n{indent(body, 2)}\n"
                     f"\tlineageTag: {tag(q)}\n\n\tannotation PBI_ResultType = {kind}\n")
    write(d / "expressions.tmdl", "\n".join(exprs))

    for t in LOADED:
        write(d / "tables" / f"{t}.tmdl", table_tmdl(t, queries[t]))
    for t in CALCULATED:
        write(d / "tables" / f"{t}.tmdl", calculated_tmdl(t))
    tests = ROOT / "powerbi" / "tests"
    if tests.exists():
        names = []
        for f in sorted(tests.glob("*.dax")):
            write(sm / "DAXQueries" / f.name, f.read_text(encoding="utf-8"))
            names.append(f.stem)
        write(sm / "DAXQueries" / ".pbi" / "daxQueries.json",
              json.dumps({"version": "1.0.0", "tabOrder": names, "defaultTab": names[0]}, indent=2))
    write(d / "tables" / "_Measures.tmdl",
          measures_tmdl(parse_measures((ROOT / "powerbi" / "measures.dax").read_text(encoding="utf-8"))))

    rels = []
    for f, t, active in RELATIONSHIPS:
        rels.append(f"relationship {tag('rel', f, t)}" + ("\n\tisActive: false" if not active else "")
                    + f"\n\tfromColumn: {f}\n\ttoColumn: {t}\n")
    write(d / "relationships.tmdl", "\n".join(rels))


def build_report(out: Path, name: str):
    import report_pages  # powerbi/report_pages.py

    rp = out / f"{name}.Report"
    d = rp / "definition"
    write(rp / ".platform", platform("Report", name))
    write(rp / "definition.pbir", json.dumps(
        {"version": "4.0", "datasetReference": {"byPath": {"path": f"../{name}.SemanticModel"}}}, indent=2))
    theme = "Fluent2-CY26SU11"
    shutil.copy(ROOT / "powerbi" / "assets" / f"{theme}.json",
                (rp / "StaticResources" / "SharedResources" / "BaseThemes").mkdir(parents=True, exist_ok=True)
                or rp / "StaticResources" / "SharedResources" / "BaseThemes" / f"{theme}.json")
    write(d / "version.json", json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json",
        "version": "2.0.0"}, indent=2))
    write(d / "report.json", json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/3.4.0/schema.json",
        "themeCollection": {"baseTheme": {"name": theme, "reportVersionAtImport": {
            "visual": "2.15.0", "report": "3.4.0", "page": "2.3.1"}, "type": "SharedResources"}},
        "resourcePackages": [{"name": "SharedResources", "type": "SharedResources", "items": [
            {"name": theme, "path": f"BaseThemes/{theme}.json", "type": "BaseTheme"}]}],
        "settings": {"useStylableVisualContainerHeader": True, "exportDataMode": "AllowSummarized",
                     "defaultDrillFilterOtherVisuals": True, "allowChangeFilterTypes": True,
                     "useEnhancedTooltips": True, "useDefaultAggregateDisplayName": True}}, indent=2))
    pages = report_pages.pages()
    write(d / "pages" / "pages.json", json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.1.0/schema.json",
        "pageOrder": [p["name"] for p in pages], "activePageName": pages[0]["name"]}, indent=2))
    for p in pages:
        pd = d / "pages" / p["name"]
        write(pd / "page.json", json.dumps({
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json",
            "name": p["name"], "displayName": p["displayName"], "displayOption": "FitToPage",
            "height": 720, "width": 1280}, indent=2))
        for v in p["visuals"]:
            write(pd / "visuals" / v["name"] / "visual.json", json.dumps(v, indent=2, ensure_ascii=False))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--register", default=DEFAULT_REGISTER, help="full path of the register workbook")
    ap.add_argument("--out", default=str(ROOT / "powerbi" / "WOR"))
    ap.add_argument("--name", default="WOR")
    a = ap.parse_args()
    out = Path(a.out)
    for sub in (f"{a.name}.SemanticModel/definition", f"{a.name}.SemanticModel/DAXQueries", f"{a.name}.Report/definition"):
        if (out / sub).exists():
            shutil.rmtree(out / sub)
    build_model(out, a.name, a.register)
    build_report(out, a.name)
    write(out / f"{a.name}.pbip", json.dumps({"version": "1.0", "artifacts": [{"report": {"path": f"{a.name}.Report"}}],
                                             "settings": {"enableAutoRecovery": True}}, indent=2))
    write(out / ".gitignore", "**/.pbi/localSettings.json\n**/.pbi/cache.abf\n")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
