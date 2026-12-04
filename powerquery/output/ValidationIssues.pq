// ValidationIssues: every flagged row and every rule-level problem, for the Data Quality page.
// When SHE, Purchasing and Engineering queries are added (stages 4c and 5), append their fnIssues(...) here.
let
    RowIssues = List.Transform(
        {Lists, Departments, Employees, Meetings, Agenda, Actions, ActionUpdates, Escalations,
         Priorities, Decisions, Recognition, Feedback},
        fnIssues
    ),
    Combined = Table.Combine(RowIssues & {chk_Agenda, chk_Priorities}),
    Typed = Table.TransformColumnTypes(Combined, {
        {"SourceFile", type text}, {"SourceTable", type text}, {"SourceRow", Int64.Type},
        {"Issues", type text}, {"Severity", type text}})
in
    Typed
