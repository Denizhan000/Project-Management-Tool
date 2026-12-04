// chk_Priorities: every held meeting must have exactly three priorities ranked 1, 2 and 3.
let
    HeldMeetings = Table.SelectRows(Meetings, each [Status] = "Held")[MeetingID],
    PerMeeting = List.Transform(HeldMeetings, (m) =>
        let
            Rows = Table.SelectRows(Priorities, each [MeetingID] = m),
            Ranks = List.Sort(List.RemoveNulls(Rows[Rank]))
        in
            if Table.RowCount(Rows) = 3 and Ranks = {1, 2, 3} then null
            else "Meeting " & m & " has " & Text.From(Table.RowCount(Rows)) & " priorities with ranks {"
                 & Text.Combine(List.Transform(Ranks, Text.From), ",") & "}; exactly 3 ranked 1, 2, 3 are required"),
    Problems = List.RemoveNulls(PerMeeting),
    Result = #table(
        type table [SourceFile = text, SourceTable = text, SourceRow = nullable Int64.Type, Issues = text, Severity = text],
        List.Transform(Problems, each {RegisterPath, "tblPriorities", null, _, "Error"})
    )
in
    Result
