// DataImportLog: one row per source table for the current refresh.
// Power Query cannot append to a log between refreshes; persistent import history comes
// from the weekly snapshot (blueprint section 1.4, question Q10).
// KPIActuals is logged without the rows it calculates from tblEVM, so the counts match the sheet.
let
    Sources = {
        {Lists, "tblLists"}, {Departments, "tblDepartments"}, {Employees, "tblEmployees"},
        {Meetings, "tblMeetings"}, {Agenda, "tblAgenda"}, {Actions, "tblActions"},
        {ActionUpdates, "tblActionUpdates"}, {Escalations, "tblEscalations"}, {Priorities, "tblPriorities"},
        {Decisions, "tblDecisions"}, {Recognition, "tblRecognition"}, {Feedback, "tblFeedback"},
        {KPIs, "tblKPIs"}, {KPIThresholds, "tblKPIThresholds"}, {EVM, "tblEVM"}, {Table.SelectRows(KPIActuals, each [SourceTable] = "tblKPIActuals"), "tblKPIActuals"}
    },
    Logs = List.Transform(Sources, each fnImportLog(_{0}, RegisterPath, _{1})),
    Combined = Table.Combine(Logs)
in
    Combined
