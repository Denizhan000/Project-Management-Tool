// Actions: the single shared action tracker for every WOR section.
// IsClosed comes from Lists (IsClosed = Yes), the only place that defines a closed status.
let
    Source = fnReadTable(RegisterPath, "tblActions"),
    Validated = fnValidate(Source, [
        Types = {
            {"ActionID", "text"}, {"Title", "text"}, {"Description", "text"}, {"SourceModule", "text"},
            {"SourceRecordID", "text"}, {"DepartmentID", "text"}, {"OwnerID", "text"},
            {"CreatedDate", "date"}, {"OriginalDueDate", "date"}, {"CurrentDueDate", "date"}, {"CompletionDate", "date"},
            {"Status", "text"}, {"Priority", "text"}, {"LatestComment", "text"}, {"MeetingID", "text"}
        },
        Required = {"ActionID", "Title", "SourceModule", "OwnerID", "CreatedDate", "OriginalDueDate", "CurrentDueDate", "Status"},
        Allowed = {
            {"Status", fnListValues("ActionStatus")}, {"Priority", fnListValues("ActionPriority")},
            {"SourceModule", fnListValues("SourceModule")}, {"OwnerID", Employees[EmployeeID]},
            {"DepartmentID", Departments[DepartmentID]}, {"MeetingID", Meetings[MeetingID]}
        },
        Key = {"ActionID"},
        DateOrder = {{"CreatedDate", "OriginalDueDate"}, {"CreatedDate", "CurrentDueDate"}, {"CreatedDate", "CompletionDate"}}
    ]),
    Closed = fnClosedValues("ActionStatus"),
    WithClosed = Table.AddColumn(Validated, "IsClosed", each
        [Status] <> null and List.Contains(Closed, [Status], Comparer.OrdinalIgnoreCase), type logical),
    // Closing date is needed for "open as of meeting date" history
    RuleCompletion = fnAddIssue(WithClosed, each [IsClosed] and [CompletionDate] = null,
        "CompletionDate is required when the status is closed"),
    RuleOpenCompleted = fnAddIssue(RuleCompletion, each not [IsClosed] and [CompletionDate] <> null,
        "CompletionDate is set but the status is still open"),
    RuleSourceRef = fnAddIssue(RuleOpenCompleted,
        each List.Contains({"SHE", "Purchasing", "Engineering"}, [SourceModule]) and [SourceRecordID] = null,
        "SourceRecordID is required for actions from SHE, Purchasing or Engineering"),
    WithDueChanged = Table.AddColumn(RuleSourceRef, "DueDateChanged", each
        [OriginalDueDate] <> null and [CurrentDueDate] <> null and [CurrentDueDate] <> [OriginalDueDate], type logical)
in
    WithDueChanged
