let
    Source = fnReadTable(RegisterPath, "tblDepartments"),
    Validated = fnValidate(Source, [
        Types = {{"DepartmentID", "text"}, {"DepartmentName", "text"}, {"Active", "text"}},
        Required = {"DepartmentID", "DepartmentName"},
        Allowed = {{"Active", fnListValues("YesNo")}},
        Key = {"DepartmentID"}
    ])
in
    Validated
