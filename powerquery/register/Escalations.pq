// Escalations: append-only event log. Every level change (up or down) is a new row
// with the same EscalationID and a new EventDate. History is never edited.
let
    Source = fnReadTable(RegisterPath, "tblEscalations"),
    Validated = fnValidate(Source, [
        Types = {
            {"EscalationID", "text"}, {"EventDate", "date"}, {"RelatedActionID", "text"}, {"SourceModule", "text"},
            {"SourceRecordID", "text"}, {"SourceDepartmentID", "text"}, {"PreviousLevel", "int"}, {"CurrentLevel", "int"},
            {"Reason", "text"}, {"EscalationDate", "date"}, {"DecisionOwnerID", "text"}, {"RequiredDecision", "text"},
            {"Status", "text"}, {"DeEscalationDate", "date"}, {"MeetingID", "text"}
        },
        Required = {"EscalationID", "EventDate", "SourceModule", "CurrentLevel", "Reason", "EscalationDate", "Status"},
        Allowed = {
            {"Status", fnListValues("EscalationStatus")}, {"SourceModule", fnListValues("SourceModule")},
            {"RelatedActionID", Actions[ActionID]}, {"SourceDepartmentID", Departments[DepartmentID]},
            {"DecisionOwnerID", Employees[EmployeeID]}, {"MeetingID", Meetings[MeetingID]}
        },
        Key = {"EscalationID", "EventDate"},
        DateOrder = {{"EscalationDate", "EventDate"}, {"EscalationDate", "DeEscalationDate"}}
    ]),
    Closed = fnClosedValues("EscalationStatus"),
    WithClosed = Table.AddColumn(Validated, "IsClosed", each
        [Status] <> null and List.Contains(Closed, [Status], Comparer.OrdinalIgnoreCase), type logical),
    RuleDeEsc = fnAddIssue(WithClosed, each [IsClosed] and [DeEscalationDate] = null,
        "DeEscalationDate is required when the escalation is de-escalated or closed")
in
    RuleDeEsc
