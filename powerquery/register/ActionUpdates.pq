// ActionUpdates: append-only log of status and due-date changes.
let
    Source = fnReadTable(RegisterPath, "tblActionUpdates"),
    Validated = fnValidate(Source, [
        Types = {{"UpdateDate", "date"}, {"ActionID", "text"}, {"FieldChanged", "text"}, {"OldValue", "text"},
                 {"NewValue", "text"}, {"MeetingID", "text"}, {"Comment", "text"}},
        Required = {"UpdateDate", "ActionID", "FieldChanged", "NewValue"},
        Allowed = {{"ActionID", Actions[ActionID]}, {"FieldChanged", fnListValues("ActionUpdateField")},
                   {"MeetingID", Meetings[MeetingID]}}
    ])
in
    Validated
