// chk_KPIs: KPI-level rules.
// - every Active KPI has a threshold row, except "Information only" KPIs (Warning)
// - every Active KPI has a value for the KPI week of every held meeting (Warning)
// KPIs calculated in the report (KPIs[IsEnteredWeekly] = false) are excluded from the value check.
let
    Active = Table.SelectRows(KPIs, each [Status] = "Active" and [IsValid]),
    ValidThr = Table.SelectRows(KPIThresholds, each [IsValid])[KPICode],
    NoThreshold = List.Transform(
        List.Select(Table.SelectRows(Active, each [Direction] <> "Information only")[KPICode], each not List.Contains(ValidThr, _)),
        each "Active KPI " & _ & " has no valid threshold row"),
    HeldWeeks = List.Distinct(List.RemoveNulls(Table.SelectRows(Meetings, each [Status] = "Held")[KPIWeekStart])),
    ValidActuals = Table.Buffer(Table.SelectRows(KPIActuals, each [IsValid])),
    Missing = List.Combine(List.Transform(
        Table.SelectRows(Active, each [IsEnteredWeekly])[KPICode], (k) =>
        List.Transform(
            List.Select(HeldWeeks, (w) => Table.IsEmpty(Table.SelectRows(ValidActuals, each [KPICode] = k and [WeekStart] = w))),
            (w) => "KPI " & k & " has no value for the week starting " & Date.ToText(w, "yyyy-MM-dd")))),
    Result = #table(
        type table [SourceFile = text, SourceTable = text, SourceRow = nullable Int64.Type, Issues = text, Severity = text],
        List.Transform(NoThreshold, each {RegisterPath, "tblKPIThresholds", null, _, "Warning"})
        & List.Transform(Missing, each {RegisterPath, "tblKPIActuals", null, _, "Warning"})
    )
in
    Result
