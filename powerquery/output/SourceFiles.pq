// SourceFiles: one row per source file, for the freshness line on page 1 and the list on page 7.
// Status: OK | Not changed for over 7 days | File not found | Not connected yet.
// SHE and Purchasing are listed as "Not connected yet" until their workbooks are mapped (stage 4c),
// so an empty SHE or Purchasing section never looks like "no issues".
let
    Now = DateTime.LocalNow(),
    RegisterModified = fnFileModified(RegisterPath),
    Status = (m) => if m = null then "File not found"
                    else if Duration.TotalDays(Now - m) > 7 then "Not changed for over 7 days" else "OK",
    Rows = {
        {"WOR Register", RegisterPath, RegisterModified, Now, Status(RegisterModified)},
        {"SHE workbook", null, null, Now, "Not connected yet"},
        {"Purchasing workbook", null, null, Now, "Not connected yet"}
    },
    Result = #table(type table [Source = text, Path = nullable text, LastModified = nullable datetime,
                                RefreshedAt = datetime, Status = text], Rows)
in
    Result
