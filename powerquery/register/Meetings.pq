// WORMeetings: one row per weekly meeting. FrozenOn (optional) = the date the meeting record was frozen. Adds WeekStart (Monday), KPIWeekStart and PreviousMeetingID.
// KPIWeekStart = the KPI week this meeting reviews: WeekStart minus Settings[KPIReportingWeekOffset] weeks.
let
    Source = fnReadTable(RegisterPath, "tblMeetings"),
    Validated = fnValidate(Source, [
        Types = {{"MeetingID", "text"}, {"MeetingDate", "date"}, {"Chair", "text"}, {"Status", "text"}, {"Notes", "text"}, {"FrozenOn", "date"}},
        Required = {"MeetingID", "MeetingDate", "Status"},
        Allowed = {{"Status", fnListValues("MeetingStatus")}, {"Chair", Employees[EmployeeID]}},
        Key = {"MeetingID"},
        DateOrder = {{"MeetingDate", "FrozenOn"}}
    ]),
    // FrozenOn: the date the meeting's figures were frozen (see chk_Frozen). Only a held meeting can be frozen.
    RuleFrozen = fnAddIssue(Validated, each [FrozenOn] <> null and [Status] <> "Held",
        "FrozenOn is set but the meeting status is not Held"),
    WithWeek = Table.AddColumn(RuleFrozen, "WeekStart", each
        if [MeetingDate] = null then null else Date.StartOfWeek([MeetingDate], Day.Monday), type nullable date),
    Offset = try Number.From(fnSetting("KPIReportingWeekOffset") ?? 1) otherwise 1,
    WithKPIWeek = Table.AddColumn(WithWeek, "KPIWeekStart", each
        if [WeekStart] = null then null else Date.AddDays([WeekStart], -7 * Offset), type nullable date),
    // Previous meeting = the latest earlier meeting by date (any status except Cancelled)
    Held = List.Buffer(Table.ToRecords(Table.SelectColumns(
        Table.SelectRows(WithWeek, each [MeetingDate] <> null and [Status] <> "Cancelled"),
        {"MeetingID", "MeetingDate"}))),
    WithPrevious = Table.AddColumn(WithKPIWeek, "PreviousMeetingID", (r) =>
        let
            Earlier = List.Select(Held, each r[MeetingDate] <> null and _[MeetingDate] < r[MeetingDate]),
            Latest = if List.IsEmpty(Earlier) then null else List.Last(List.Sort(Earlier, each _[MeetingDate]))
        in
            if Latest = null then null else Latest[MeetingID], type nullable text)
in
    WithPrevious
