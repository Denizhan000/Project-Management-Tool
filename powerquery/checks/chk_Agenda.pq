// chk_Agenda: agenda-level rules (exactly 8 sections numbered 1..8, durations add up to the meeting length).
let
    Length = try Number.From(fnSetting("MeetingLengthMin")) otherwise null,
    Count = Table.RowCount(Agenda),
    Numbers = List.Sort(List.RemoveNulls(Agenda[SectionNo])),
    Total = List.Sum(List.RemoveNulls(Agenda[DurationMin])) ?? 0,
    Problems = List.RemoveNulls({
        if Count <> 8 then "Agenda has " & Text.From(Count) & " sections; 8 are required" else null,
        if Numbers <> {1..8} then "Section numbers must be 1 to 8" else null,
        if Length = null then "Settings: MeetingLengthMin is not set"
        else if Total <> Length then "Section durations add up to " & Text.From(Total) & " min but MeetingLengthMin is " & Text.From(Length) & " min"
        else null
    }),
    Result = #table(
        type table [SourceFile = text, SourceTable = text, SourceRow = nullable Int64.Type, Issues = text, Severity = text],
        List.Transform(Problems, each {RegisterPath, "tblAgenda", null, _, "Error"})
    )
in
    Result
