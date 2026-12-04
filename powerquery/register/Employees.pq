// Employees: owner reference data. Keep to names/roles; no unnecessary personal data.
let
    Source = fnReadTable(RegisterPath, "tblEmployees"),
    Validated = fnValidate(Source, [
        Types = {{"EmployeeID", "text"}, {"DisplayName", "text"}, {"DepartmentID", "text"}, {"Active", "text"}},
        Required = {"EmployeeID", "DisplayName"},
        Allowed = {{"DepartmentID", Departments[DepartmentID]}, {"Active", fnListValues("YesNo")}},
        Key = {"EmployeeID"}
    ])
in
    Validated
