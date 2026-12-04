// chk_EVM: week-to-week checks on the cumulative EVM values of each project (Warning).
// - PV, EV or AC lower than the project's previous week (cumulative values should not go down)
// - BAC changed from the previous week (a rebaseline: confirm it was approved)
// Only valid rows are compared. Nothing is rejected: a correction or a rebaseline can be legitimate.
let
    Valid = Table.Buffer(Table.Sort(Table.SelectRows(EVM, each [IsValid]), {{"ProjectCode", Order.Ascending}, {"WeekStart", Order.Ascending}})),
    Projects = List.Distinct(Valid[ProjectCode]),
    D = (d) => Date.ToText(d, "yyyy-MM-dd"),
    PerProject = List.Combine(List.Transform(Projects, (p) =>
        let
            Rows = Table.ToRecords(Table.SelectRows(Valid, each [ProjectCode] = p)),
            Pairs = List.Zip({List.RemoveLastN(Rows, 1), List.Skip(Rows, 1)})
        in
            List.Combine(List.Transform(Pairs, (pr) =>
                let a = pr{0}, b = pr{1},
                    down = List.Select({"PV", "EV", "AC"}, (f) => Record.Field(b, f) < Record.Field(a, f)),
                    msgDown = if List.IsEmpty(down) then {} else
                        {{b[SourceFile], "tblEVM", b[SourceRow], "Project " & p & ": " & Text.Combine(down, ", ")
                          & " lower in week " & D(b[WeekStart]) & " than in week " & D(a[WeekStart]) & " (values are cumulative)"}},
                    msgBac = if a[BAC] <> null and b[BAC] <> null and a[BAC] <> b[BAC] then
                        {{b[SourceFile], "tblEVM", b[SourceRow], "Project " & p & ": BAC changed from " & Text.From(a[BAC])
                          & " to " & Text.From(b[BAC]) & " in week " & D(b[WeekStart]) & " (rebaseline: confirm it was approved)"}}
                        else {}
                in msgDown & msgBac)))),
    Result = #table(
        type table [SourceFile = text, SourceTable = text, SourceRow = nullable Int64.Type, Issues = text, Severity = text],
        List.Transform(PerProject, each _ & {"Warning"}))
in
    Result
