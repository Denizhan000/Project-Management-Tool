// Actions: the single shared action tracker for every WOR section.
// IsClosed comes from Lists (IsClosed = Yes), the only place that defines a closed status.
let
    Source = fnReadTable(RegisterPath, "tblActions"),
    Validated = fnValidate(Source, [
        Types = {
            {"ActionID", "text"}, {"Title", "text"}, {"Description", "text"}, {"SourceModule", "text"},
            {"SourceRecordID", "text"}, {"DepartmentID", "text"}, {"OwnerID", "text"},
            {"CreatedDate", "date"}, {"OriginalDueDate", "date"}, {"CurrentDueDate", "date"}, {"CompletionDate", "date"},
            {"Status", "text"}, {"Priority", "text"}, {"LatestComment", "text"}, {"MeetingID", "text"},
            {"RecordedOn", "date"}
        },
        Required = {"ActionID", "Title", "SourceModule", "OwnerID", "CreatedDate", "OriginalDueDate", "CurrentDueDate", "Status"},
        Allowed = {
            {"Status", fnListValues("ActionStatus")}, {"Priority", fnListValues("ActionPriority")},
            {"SourceModule", fnListValues("SourceModule")}, {"OwnerID", Employees[EmployeeID]},
            {"DepartmentID", Departments[DepartmentID]}, {"MeetingID", Meetings[MeetingID]}
        },
        Key = {"ActionID"},
        DateOrder = {{"CreatedDate", "OriginalDueDate"}, {"CreatedDate", "CurrentDueDate"}, {"CreatedDate", "CompletionDate"},
                     {"CreatedDate", "RecordedOn"}}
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
    RuleFuture = fnAddIssue(RuleSourceRef, each [CompletionDate] <> null and [CompletionDate] > Date.From(DateTime.LocalNow()),
        "CompletionDate is in the future"),
    RuleCancelled = fnAddIssue(RuleFuture, each [Status] = "Cancelled" and ([LatestComment] = null or Text.Trim([LatestComment]) = ""),
        "A cancelled action needs the reason in LatestComment"),
    WithDueChanged = Table.AddColumn(RuleCancelled, "DueDateChanged", each
        [OriginalDueDate] <> null and [CurrentDueDate] <> null and [CurrentDueDate] <> [OriginalDueDate], type logical),
    // Days the due date has been pushed out (CurrentDueDate - OriginalDueDate); repeated extensions become visible
    WithExtension = Table.AddColumn(WithDueChanged, "DueDateExtensionDays", each
        if [OriginalDueDate] = null or [CurrentDueDate] = null then null
        else Duration.Days([CurrentDueDate] - [OriginalDueDate]), Int64.Type),
    // Accountable department: the action's own DepartmentID, kept on the row so a later transfer of the
    // owner does not rewrite history; the owner's department only when DepartmentID is empty.
    OwnerDept = Table.Buffer(Table.SelectColumns(Employees, {"EmployeeID", "DepartmentID"})),
    WithResponsible = Table.AddColumn(WithExtension, "ResponsibleDepartmentID", (r) =>
        if r[DepartmentID] <> null then r[DepartmentID]
        else let m = Table.SelectRows(OwnerDept, each [EmployeeID] = r[OwnerID]) in
             if Table.IsEmpty(m) then null else m{0}[DepartmentID], type nullable text),
    EngDept = fnSetting("EngineeringDepartmentID"),
    WithEngineering = Table.AddColumn(WithResponsible, "IsEngineering", each
        EngDept <> null and [ResponsibleDepartmentID] <> null
        and Text.Upper(Text.Trim(Text.From(EngDept))) = Text.Upper([ResponsibleDepartmentID]), type logical)
in
    WithEngineering
