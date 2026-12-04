// Date dimension (spec 6.2). Whole years covering meetings, actions, escalations, KPI weeks and today. Weeks start on Monday; ISOWeek and WeekLabel follow ISO 8601.
// Built in Power Query, not DAX: a DAX calendar that reads the tables related to it causes a circular dependency on refresh.
let
    Dates = List.RemoveNulls(
        Meetings[MeetingDate] & Actions[CreatedDate] & Actions[CurrentDueDate] & Actions[CompletionDate]
        & Escalations[EventDate] & KPIActuals[WeekStart] & EVM[WeekStart] & {Date.From(DateTime.LocalNow())}),
    FirstDay = #date(Date.Year(List.Min(Dates)), 1, 1),
    LastDay = #date(Date.Year(List.Max(Dates)), 12, 31),
    Days = List.Dates(FirstDay, Duration.Days(LastDay - FirstDay) + 1, #duration(1, 0, 0, 0)),
    Base = Table.FromColumns({Days}, type table [Date = date]),
    Added = Table.AddColumn(Base, "Parts", each
        let
            d = [Date],
            ws = Date.StartOfWeek(d, Day.Monday),
            thu = Date.AddDays(ws, 3),
            isoWeek = Number.IntegerDivide(Date.DayOfYear(thu) - 1, 7) + 1
        in
            [Year = Date.Year(d), MonthNo = Date.Month(d), Month = Date.ToText(d, "yyyy-MM"), WeekStart = ws,
             ISOWeek = isoWeek, WeekLabel = Text.From(Date.Year(thu)) & "-W" & Text.PadStart(Text.From(isoWeek), 2, "0")]),
    Expanded = Table.ExpandRecordColumn(Added, "Parts", {"Year", "MonthNo", "Month", "WeekStart", "ISOWeek", "WeekLabel"}),
    Typed = Table.TransformColumnTypes(Expanded, {{"Year", Int64.Type}, {"MonthNo", Int64.Type}, {"Month", type text},
        {"WeekStart", type date}, {"ISOWeek", Int64.Type}, {"WeekLabel", type text}})
in
    Typed
