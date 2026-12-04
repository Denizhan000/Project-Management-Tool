// WeeklyPriorities: exactly three per held meeting (checked in chk_Priorities).
let
    Source = fnReadTable(RegisterPath, "tblPriorities"),
    Validated = fnValidate(Source, [
        Types = {{"PriorityID", "text"}, {"MeetingID", "text"}, {"Rank", "int"}, {"Description", "text"},
                 {"DepartmentID", "text"}, {"OwnerID", "text"}, {"ExpectedCompletionDate", "date"},
                 {"Status", "text"}, {"RelatedActionID", "text"}},
        Required = {"PriorityID", "MeetingID", "Rank", "Description", "OwnerID", "Status"},
        Allowed = {{"Rank", {1, 2, 3}}, {"Status", fnListValues("PriorityStatus")}, {"MeetingID", Meetings[MeetingID]},
                   {"OwnerID", Employees[EmployeeID]}, {"DepartmentID", Departments[DepartmentID]}},
        Key = {"PriorityID"}
    ]),
    Closed = fnClosedValues("PriorityStatus"),
    WithClosed = Table.AddColumn(Validated, "IsClosed", each
        [Status] <> null and List.Contains(Closed, [Status], Comparer.OrdinalIgnoreCase), type logical),
    Names = Table.Buffer(Table.SelectColumns(Employees, {"EmployeeID", "DisplayName"})),
    WithOwnerName = Table.AddColumn(WithClosed, "OwnerName", (r) =>
        let m = Table.SelectRows(Names, each [EmployeeID] = r[OwnerID]) in
        if Table.IsEmpty(m) then r[OwnerID] else m{0}[DisplayName], type nullable text)
in
    WithOwnerName
