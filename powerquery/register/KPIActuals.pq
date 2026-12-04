// KPIActuals: one measured value per KPI per week (append-only history).
// Adds, per row: the thresholds in force that week, the previous week's value, the change,
// and the performance status. This query is the ONLY place where KPI status is decided:
//   Information only           -> "Info"
//   no thresholds in force     -> "No threshold"
//   worse than CriticalThreshold -> "Critical"
//   worse than WarningThreshold  -> "Warning"
//   otherwise                  -> "On track"
// "Worse" means lower for "Higher is better" and higher for "Lower is better".
// TargetMet shows separately whether the Target itself was reached.
let
    Source = fnReadTable(RegisterPath, "tblKPIActuals"),
    Validated = fnValidate(Source, [
        Types = {{"KPICode", "text"}, {"WeekStart", "date"}, {"ActualValue", "number"}, {"Comment", "text"},
                 {"EnteredBy", "text"}, {"EnteredOn", "date"}},
        Required = {"KPICode", "WeekStart", "ActualValue"},
        Allowed = {{"KPICode", KPIs[KPICode]}, {"EnteredBy", Employees[EmployeeID]}},
        Key = {"KPICode", "WeekStart"}
    ]),
    RuleMonday = fnAddIssue(Validated, each [WeekStart] <> null and Date.DayOfWeek([WeekStart], Day.Monday) <> 0,
        "WeekStart must be a Monday"),
    RuleRetired = fnAddIssue(RuleMonday, each List.Contains(
            Table.SelectRows(KPIs, (k) => k[Status] = "Retired")[KPICode], [KPICode]),
        "KPI is Retired; no new values expected"),
    RuleCalculated = fnAddIssue(RuleRetired, each List.Contains(
            Table.SelectRows(KPIs, (k) => not k[IsEnteredWeekly])[KPICode], [KPICode]),
        "This KPI is calculated by the report; do not type its value"),

    // EVM KPIs for all projects together: totals of the valid EVM rows per week (same formulas as EVM.pq).
    // EAC only when every project that week has a BAC.
    EvmValid = Table.SelectRows(EVM, each [IsValid]),
    EvmWeeks = Table.Group(EvmValid, {"WeekStart"}, {
        {"PV", each List.Sum([PV]), type number}, {"EV", each List.Sum([EV]), type number},
        {"AC", each List.Sum([AC]), type number}, {"BAC", each List.Sum([BAC]), type nullable number},
        {"BACMissing", each List.Count(List.Select([BAC], (b) => b = null)), Int64.Type},
        {"Projects", each Table.RowCount(_), Int64.Type}}),
    Div = (a, b) => if a = null or b = null or b = 0 then null else a / b,
    EvmValues = (w) =>
        let cpi = Div(w[EV], w[AC]) in
        {{"ENG-C1", Div(w[EV], w[PV])}, {"ENG-C2", cpi}, {"ENG-C3", w[EV] - w[PV]}, {"ENG-C4", w[EV] - w[AC]},
         {"ENG-C5", if w[BACMissing] = 0 then Div(w[BAC], cpi) else null}},
    EvmNow = DateTime.LocalNow(),
    EvmRows = Table.FromRows(
        List.Combine(List.Transform(Table.ToRecords(EvmWeeks), (w) =>
            List.Transform(EvmValues(w), (kv) =>
                {kv{0}, w[WeekStart], kv{1}, "Calculated from the EVM sheet (" & Text.From(w[Projects]) & " projects)",
                 null, null, null, RegisterPath, "tblEVM", EvmNow, "", true}))),
        type table [KPICode = text, WeekStart = date, ActualValue = nullable number, Comment = nullable text,
                    EnteredBy = nullable text, EnteredOn = nullable date, SourceRow = nullable Int64.Type,
                    SourceFile = text, SourceTable = text, ImportTimestamp = datetime, Issues = text, IsValid = logical]),
    WithEvm = Table.Combine({RuleCalculated, Table.SelectColumns(EvmRows, Table.ColumnNames(RuleCalculated), MissingField.UseNull)}),

    // Lookups use valid rows only, so a broken row never changes another row's result
    Defs = Table.Buffer(Table.SelectColumns(KPIs, {"KPICode", "Direction"})),
    Thr = Table.Buffer(Table.SelectRows(KPIThresholds, each [IsValid])),
    Prev = Table.Buffer(Table.SelectColumns(Table.SelectRows(WithEvm, each [IsValid]), {"KPICode", "WeekStart", "ActualValue"})),

    WithDirection = Table.AddColumn(WithEvm, "Direction", (r) =>
        let m = Table.SelectRows(Defs, each [KPICode] = r[KPICode]) in
        if Table.IsEmpty(m) then null else m{0}[Direction], type nullable text),
    WithThreshold = Table.AddColumn(WithDirection, "__thr", (r) =>
        let
            m = Table.SelectRows(Thr, each [KPICode] = r[KPICode] and r[WeekStart] <> null and [EffectiveFrom] <= r[WeekStart]),
            latest = if Table.IsEmpty(m) then null else Table.Max(m, "EffectiveFrom")
        in
            latest),
    Expanded = Table.AddColumn(
        Table.AddColumn(
            Table.AddColumn(
                Table.AddColumn(WithThreshold, "Target", each if [__thr] = null then null else [__thr][Target], type nullable number),
                "WarningThreshold", each if [__thr] = null then null else [__thr][WarningThreshold], type nullable number),
            "CriticalThreshold", each if [__thr] = null then null else [__thr][CriticalThreshold], type nullable number),
        "ThresholdEffectiveFrom", each if [__thr] = null then null else [__thr][EffectiveFrom], type nullable date),
    NoThr = Table.RemoveColumns(Expanded, {"__thr"}),

    WithPrevious = Table.AddColumn(NoThr, "PreviousWeekValue", (r) =>
        let m = Table.SelectRows(Prev, each [KPICode] = r[KPICode] and r[WeekStart] <> null and [WeekStart] = Date.AddDays(r[WeekStart], -7))
        in if Table.IsEmpty(m) then null else m{0}[ActualValue], type nullable number),
    WithChange = Table.AddColumn(WithPrevious, "ChangeVsPreviousWeek", each
        if [ActualValue] = null or [PreviousWeekValue] = null then null else [ActualValue] - [PreviousWeekValue], type nullable number),
    WithTrend = Table.AddColumn(WithChange, "Trend", each
        if [ChangeVsPreviousWeek] = null then "No previous week"
        else if [ChangeVsPreviousWeek] = 0 then "No change"
        else if [Direction] = "Higher is better" then (if [ChangeVsPreviousWeek] > 0 then "Improving" else "Worsening")
        else if [Direction] = "Lower is better" then (if [ChangeVsPreviousWeek] < 0 then "Improving" else "Worsening")
        else "Changed", type text),

    Worse = (dir, a, b) => if dir = "Higher is better" then a < b else if dir = "Lower is better" then a > b else false,
    WithStatus = Table.AddColumn(WithTrend, "PerformanceStatus", each
        if [ActualValue] = null then "No data"
        else if [Direction] = "Information only" then "Info"
        else if [Target] = null then "No threshold"
        else if [CriticalThreshold] <> null and Worse([Direction], [ActualValue], [CriticalThreshold]) then "Critical"
        else if [WarningThreshold] <> null and Worse([Direction], [ActualValue], [WarningThreshold]) then "Warning"
        else "On track", type text),
    WithTargetMet = Table.AddColumn(WithStatus, "TargetMet", each
        if [ActualValue] = null or [Target] = null or [Direction] = "Information only" then null
        else not Worse([Direction], [ActualValue], [Target]), type nullable logical)
in
    WithTargetMet
