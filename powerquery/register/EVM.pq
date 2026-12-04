// EVM: earned value data per engineering project per week (append-only), for KPIs ENG-C1 to ENG-C5.
// PV, EV and AC are cumulative to date, from a cost-loaded baseline (spec 4.3). Nothing is estimated here:
// a week with PV, EV or AC missing is flagged and gives no index. This query is the ONLY place the EVM
// formulas live: SPI = EV/PV, CPI = EV/AC, SV = EV-PV, CV = EV-AC, EAC = BAC/CPI (typical-variance method).
// KPIActuals uses the per-week totals of valid rows for the all-projects values.
let
    Source = fnReadTable(RegisterPath, "tblEVM"),
    Validated = fnValidate(Source, [
        Types = {{"ProjectCode", "text"}, {"ProjectName", "text"}, {"WeekStart", "date"}, {"PV", "number"},
                 {"EV", "number"}, {"AC", "number"}, {"BAC", "number"}, {"EnteredBy", "text"},
                 {"EnteredOn", "date"}, {"Comment", "text"}},
        Required = {"ProjectCode", "WeekStart", "PV", "EV", "AC"},
        Allowed = {{"EnteredBy", Employees[EmployeeID]}},
        Key = {"ProjectCode", "WeekStart"}
    ]),
    RuleMonday = fnAddIssue(Validated, each [WeekStart] <> null and Date.DayOfWeek([WeekStart], Day.Monday) <> 0,
        "WeekStart must be a Monday"),
    RuleNegative = fnAddIssue(RuleMonday, each List.AnyTrue(List.Transform({[PV], [EV], [AC], [BAC]}, (v) => v <> null and v < 0)),
        "PV, EV, AC and BAC cannot be negative"),
    Div = (a, b) => if a = null or b = null or b = 0 then null else a / b,
    WithSPI = Table.AddColumn(RuleNegative, "SPI", each if [IsValid] then Div([EV], [PV]) else null, type nullable number),
    WithCPI = Table.AddColumn(WithSPI, "CPI", each if [IsValid] then Div([EV], [AC]) else null, type nullable number),
    WithSV = Table.AddColumn(WithCPI, "SV", each if [IsValid] then [EV] - [PV] else null, type nullable number),
    WithCV = Table.AddColumn(WithSV, "CV", each if [IsValid] then [EV] - [AC] else null, type nullable number),
    WithEAC = Table.AddColumn(WithCV, "EAC", each if [IsValid] then Div([BAC], [CPI]) else null, type nullable number)
in
    WithEAC
