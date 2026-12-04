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
        [Status] <> null and List.Contains(Closed, [Status], Comparer.OrdinalIgnoreCase), type logical)
in
    WithClosed
