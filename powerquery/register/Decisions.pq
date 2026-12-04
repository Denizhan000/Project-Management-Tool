// MeetingDecisions
let
    Source = fnReadTable(RegisterPath, "tblDecisions"),
    Validated = fnValidate(Source, [
        Types = {{"DecisionID", "text"}, {"MeetingID", "text"}, {"SectionNo", "int"}, {"Description", "text"},
                 {"DecisionOwnerID", "text"}, {"DecisionDate", "date"}, {"RelatedActionID", "text"}},
        Required = {"DecisionID", "MeetingID", "SectionNo", "Description", "DecisionDate"},
        Allowed = {{"MeetingID", Meetings[MeetingID]}, {"SectionNo", Agenda[SectionNo]},
                   {"DecisionOwnerID", Employees[EmployeeID]}},
        Key = {"DecisionID"}
    ]),
    Names = Table.Buffer(Table.SelectColumns(Employees, {"EmployeeID", "DisplayName"})),
    WithOwnerName = Table.AddColumn(Validated, "DecisionOwnerName", (r) =>
        let m = Table.SelectRows(Names, each [EmployeeID] = r[DecisionOwnerID]) in
        if Table.IsEmpty(m) then r[DecisionOwnerID] else m{0}[DisplayName], type nullable text)
in
    WithOwnerName
