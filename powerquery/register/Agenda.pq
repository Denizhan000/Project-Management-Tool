// WORAgendaItems: the eight sections. Start/end times are calculated from
// Settings[MeetingStartTime] + cumulative DurationMin, so slots always match durations.
let
    Source = fnReadTable(RegisterPath, "tblAgenda"),
    Validated = fnValidate(Source, [
        Types = {{"SectionNo", "int"}, {"SectionName", "text"}, {"SectionNameEN", "text"},
                 {"DurationMin", "number"}, {"Purpose", "text"}, {"ReportPage", "text"}},
        Required = {"SectionNo", "SectionName", "DurationMin"},
        Key = {"SectionNo"}
    ]),
    Sorted = Table.Buffer(Table.Sort(Validated, {{"SectionNo", Order.Ascending}})),
    StartSetting = fnSetting("MeetingStartTime"),
    StartTime = try Time.From(StartSetting) otherwise null,
    WithOffset = Table.AddColumn(Sorted, "StartOffsetMin", (r) =>
        List.Sum(List.Select(Table.SelectRows(Sorted, each r[SectionNo] <> null and [SectionNo] <> null and [SectionNo] < r[SectionNo])[DurationMin], each _ <> null)) ?? 0,
        type number),
    WithStart = Table.AddColumn(WithOffset, "StartTime", each
        if StartTime = null then null else StartTime + #duration(0, 0, [StartOffsetMin], 0), type nullable time),
    WithEnd = Table.AddColumn(WithStart, "EndTime", each
        if [StartTime] = null or [DurationMin] = null then null else [StartTime] + #duration(0, 0, [DurationMin], 0),
        type nullable time),
    WithSlot = Table.AddColumn(WithEnd, "Slot", each
        if [StartTime] = null or [EndTime] = null then null
        else Time.ToText([StartTime], "HH:mm") & "–" & Time.ToText([EndTime], "HH:mm"), type nullable text)
in
    WithSlot
