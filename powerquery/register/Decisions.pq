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
    ])
in
    Validated
