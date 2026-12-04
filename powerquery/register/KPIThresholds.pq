// KPIThresholds: targets and thresholds, effective-dated. A change is a new row with a new
// EffectiveFrom, so past weeks keep the thresholds that applied at the time.
// Order rule: for "Higher is better", Target >= Warning >= Critical; for "Lower is better" the reverse.
let
    Source = fnReadTable(RegisterPath, "tblKPIThresholds"),
    Validated = fnValidate(Source, [
        Types = {{"KPICode", "text"}, {"EffectiveFrom", "date"}, {"Target", "number"}, {"WarningThreshold", "number"},
                 {"CriticalThreshold", "number"}, {"ApprovedBy", "text"}, {"Comment", "text"}},
        Required = {"KPICode", "EffectiveFrom", "Target"},
        Allowed = {{"KPICode", KPIs[KPICode]}, {"ApprovedBy", Employees[EmployeeID]}},
        Key = {"KPICode", "EffectiveFrom"}
    ]),
    Directions = Table.Buffer(Table.SelectColumns(KPIs, {"KPICode", "Direction"})),
    WithDirection = Table.AddColumn(Validated, "Direction", (r) =>
        let m = Table.SelectRows(Directions, each [KPICode] = r[KPICode]) in
        if Table.IsEmpty(m) then null else m{0}[Direction], type nullable text),
    RulePair = fnAddIssue(WithDirection, each ([WarningThreshold] = null) <> ([CriticalThreshold] = null),
        "WarningThreshold and CriticalThreshold must both be set or both be empty"),
    RuleInfo = fnAddIssue(RulePair, each [Direction] = "Information only" and [WarningThreshold] <> null,
        "Information-only KPIs have no warning or critical thresholds"),
    RuleHigher = fnAddIssue(RuleInfo, each [Direction] = "Higher is better" and [WarningThreshold] <> null
        and not ([Target] >= [WarningThreshold] and [WarningThreshold] >= [CriticalThreshold]),
        "For 'Higher is better' the order must be Target >= WarningThreshold >= CriticalThreshold"),
    RuleLower = fnAddIssue(RuleHigher, each [Direction] = "Lower is better" and [WarningThreshold] <> null
        and not ([Target] <= [WarningThreshold] and [WarningThreshold] <= [CriticalThreshold]),
        "For 'Lower is better' the order must be Target <= WarningThreshold <= CriticalThreshold")
in
    RuleLower
