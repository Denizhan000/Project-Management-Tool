// EngineeringKPIs: KPI definitions. The catalogue is provisional until confirmed;
// only KPIs with Status = Active are expected to have weekly values.
let
    Source = fnReadTable(RegisterPath, "tblKPIs"),
    Validated = fnValidate(Source, [
        Types = {{"KPICode", "text"}, {"KPIName", "text"}, {"Description", "text"}, {"Category", "text"},
                 {"Formula", "text"}, {"Unit", "text"}, {"Direction", "text"}, {"DepartmentID", "text"},
                 {"OwnerID", "text"}, {"DataSource", "text"}, {"CalculateOnlyIf", "text"}, {"Status", "text"}},
        Required = {"KPICode", "KPIName", "Category", "Unit", "Direction", "Status"},
        Allowed = {{"Category", fnListValues("KPICategory")}, {"Direction", fnListValues("KPIDirection")},
                   {"Status", fnListValues("KPIStatus")}, {"DepartmentID", Departments[DepartmentID]},
                   {"OwnerID", Employees[EmployeeID]}},
        Key = {"KPICode"}
    ]),
    RuleOwner = fnAddIssue(Validated, each [Status] = "Active" and ([OwnerID] = null or [DepartmentID] = null),
        "An active KPI needs an OwnerID and a DepartmentID"),
    // KPIs whose value the report calculates itself (not typed into KPIActuals).
    // This list is the only place that says so; chk_KPIs and the DAX measures read IsEnteredWeekly.
    CalculatedInReport = {"ENG-X3", "ENG-C1", "ENG-C2", "ENG-C3", "ENG-C4", "ENG-C5"},  // ENG-C*: from the EVM sheet
    WithEntered = Table.AddColumn(RuleOwner, "IsEnteredWeekly", each not List.Contains(CalculatedInReport, [KPICode]), type logical)
in
    WithEntered
