// chk_Frozen: changes recorded after a meeting was frozen that alter that meeting's figures (Warning).
// A meeting is frozen when Meetings[FrozenOn] is filled in. The report still calculates every meeting
// from the register as it is now, so these rows explain why a frozen meeting's figures moved:
// - KPIActuals: a value for the meeting's KPI week entered (EnteredOn) after FrozenOn
// - Actions: an action created on or before the meeting date but recorded (RecordedOn) after FrozenOn
// - ActionUpdates: a change dated on or before the meeting date but recorded after FrozenOn
// Rows without EnteredOn / RecordedOn cannot be checked and are skipped.
let
    Frozen = List.Buffer(Table.ToRecords(Table.SelectRows(Meetings,
        each [IsValid] and [FrozenOn] <> null and [MeetingDate] <> null))),
    D = (d) => Date.ToText(d, "yyyy-MM-dd"),
    Kpi = List.Combine(List.Transform(Frozen, (m) =>
        List.Transform(
            Table.ToRecords(Table.SelectRows(KPIActuals, each [SourceTable] = "tblKPIActuals" and [WeekStart] = m[KPIWeekStart]
                and [EnteredOn] <> null and [EnteredOn] > m[FrozenOn])),
            (r) => {r[SourceFile], "tblKPIActuals", r[SourceRow],
                    "KPI " & r[KPICode] & " for week " & D(r[WeekStart]) & " was entered on " & D(r[EnteredOn])
                    & ", after meeting " & m[MeetingID] & " was frozen on " & D(m[FrozenOn]) & "; that meeting's KPI figures changed"}))),
    Act = List.Combine(List.Transform(Frozen, (m) =>
        List.Transform(
            Table.ToRecords(Table.SelectRows(Actions, each [CreatedDate] <> null and [CreatedDate] <= m[MeetingDate]
                and [RecordedOn] <> null and [RecordedOn] > m[FrozenOn])),
            (r) => {r[SourceFile], "tblActions", r[SourceRow],
                    "Action " & r[ActionID] & " is dated " & D(r[CreatedDate]) & " but was recorded on " & D(r[RecordedOn])
                    & ", after meeting " & m[MeetingID] & " was frozen on " & D(m[FrozenOn]) & "; that meeting's action figures changed"}))),
    Upd = List.Combine(List.Transform(Frozen, (m) =>
        List.Transform(
            Table.ToRecords(Table.SelectRows(ActionUpdates, each [UpdateDate] <> null and [UpdateDate] <= m[MeetingDate]
                and [RecordedOn] <> null and [RecordedOn] > m[FrozenOn])),
            (r) => {r[SourceFile], "tblActionUpdates", r[SourceRow],
                    "Change to " & (r[ActionID] ?? "?") & " dated " & D(r[UpdateDate]) & " was recorded on " & D(r[RecordedOn])
                    & ", after meeting " & m[MeetingID] & " was frozen on " & D(m[FrozenOn]) & "; that meeting's action figures changed"}))),
    Result = #table(
        type table [SourceFile = text, SourceTable = text, SourceRow = nullable Int64.Type, Issues = text, Severity = text],
        List.Transform(Kpi & Act & Upd, each _ & {"Warning"}))
in
    Result
