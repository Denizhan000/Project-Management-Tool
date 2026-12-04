// ValidationIssues: every flagged row and every rule-level problem, for the Data Quality page.
// When SHE and Purchasing queries are added (stage 4c), append them to the list below.
let
    RowIssues = List.Transform(
        {Lists, Departments, Employees, Meetings, Agenda, Actions, ActionUpdates, Escalations,
         Priorities, Decisions, Recognition, Feedback, KPIs, KPIThresholds, EVM, KPIActuals},
        fnIssues
    ),
    Combined = Table.Combine(RowIssues & {chk_Agenda, chk_Priorities, chk_KPIs, chk_EVM, chk_Frozen}),
    Typed = Table.TransformColumnTypes(Combined, {
        {"SourceFile", type text}, {"SourceTable", type text}, {"SourceRow", Int64.Type},
        {"Issues", type text}, {"Severity", type text}})
in
    Typed
