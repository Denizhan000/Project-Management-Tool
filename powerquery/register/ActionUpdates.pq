// ActionUpdates: append-only log of status and due-date changes.
// UpdateDate = when the change happened; RecordedOn = when it was typed in (used by chk_Frozen).
let
    Source = fnReadTable(RegisterPath, "tblActionUpdates"),
    Validated = fnValidate(Source, [
        Types = {{"UpdateDate", "date"}, {"ActionID", "text"}, {"FieldChanged", "text"}, {"OldValue", "text"},
                 {"NewValue", "text"}, {"MeetingID", "text"}, {"Comment", "text"},
                 {"RecordedOn", "date"}},
        Required = {"UpdateDate", "ActionID", "FieldChanged", "NewValue"},
        Allowed = {{"ActionID", Actions[ActionID]}, {"FieldChanged", fnListValues("ActionUpdateField")},
                   {"MeetingID", Meetings[MeetingID]}},
        DateOrder = {{"UpdateDate", "RecordedOn"}}
    ])
in
    Validated
