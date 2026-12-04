// WORMeetings: one row per weekly meeting. Adds WeekStart (Monday) and PreviousMeetingID.
let
    Source = fnReadTable(RegisterPath, "tblMeetings"),
    Validated = fnValidate(Source, [
        Types = {{"MeetingID", "text"}, {"MeetingDate", "date"}, {"Chair", "text"}, {"Status", "text"}, {"Notes", "text"}},
        Required = {"MeetingID", "MeetingDate", "Status"},
        Allowed = {{"Status", fnListValues("MeetingStatus")}, {"Chair", Employees[EmployeeID]}},
        Key = {"MeetingID"}
    ]),
    WithWeek = Table.AddColumn(Validated, "WeekStart", each
        if [MeetingDate] = null then null else Date.StartOfWeek([MeetingDate], Day.Monday), type nullable date),
    // Previous meeting = the latest earlier meeting by date (any status except Cancelled)
    Held = List.Buffer(Table.ToRecords(Table.SelectColumns(
        Table.SelectRows(WithWeek, each [MeetingDate] <> null and [Status] <> "Cancelled"),
        {"MeetingID", "MeetingDate"}))),
    WithPrevious = Table.AddColumn(WithWeek, "PreviousMeetingID", (r) =>
        let
            Earlier = List.Select(Held, each r[MeetingDate] <> null and _[MeetingDate] < r[MeetingDate]),
            Latest = if List.IsEmpty(Earlier) then null else List.Last(List.Sort(Earlier, each _[MeetingDate]))
        in
            if Latest = null then null else Latest[MeetingID], type nullable text)
in
    WithPrevious
