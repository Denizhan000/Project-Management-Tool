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

    // Lookups use valid rows only, so a broken row never changes another row's result
    Defs = Table.Buffer(Table.SelectColumns(KPIs, {"KPICode", "Direction"})),
    Thr = Table.Buffer(Table.SelectRows(KPIThresholds, each [IsValid])),
    Prev = Table.Buffer(Table.SelectColumns(Table.SelectRows(RuleRetired, each [IsValid]), {"KPICode", "WeekStart", "ActualValue"})),

    WithDirection = Table.AddColumn(RuleRetired, "Direction", (r) =>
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
