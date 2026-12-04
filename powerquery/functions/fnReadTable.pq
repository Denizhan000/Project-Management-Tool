// fnReadTable: load one Excel table (ListObject) and tag every row with its origin.
// - Keeps the raw values (no typing, no business logic): this is the staging layer.
// - Adds SourceFile, SourceTable, SourceRow (Excel row number; tables start at A1) and ImportTimestamp.
// - Drops only completely empty rows (e.g. the blank first row of a new table), never partial records.
// - Fails the refresh with a clear message if the table does not exist.
(path as text, tableName as text) as table =>
let
    Book = fnGetWorkbook(path),
    Matches = Table.SelectRows(Book, each [Kind] = "Table" and [Name] = tableName),
    Data =
        if Table.IsEmpty(Matches)
        then error Error.Record("WOR.MissingTable", "Table '" & tableName & "' was not found in " & path)
        else Matches{0}[Data],
    Indexed = Table.AddIndexColumn(Data, "SourceRow", 2, 1, Int64.Type),
    NonBlank = Table.SelectRows(
        Indexed,
        each not List.IsEmpty(
            List.Select(
                Record.FieldValues(Record.RemoveFields(_, "SourceRow")),
                (v) => v <> null and not (v is text and Text.Trim(v) = "")
            )
        )
    ),
    Now = DateTime.LocalNow(),
    WithFile = Table.AddColumn(NonBlank, "SourceFile", each path, type text),
    WithTable = Table.AddColumn(WithFile, "SourceTable", each tableName, type text),
    WithTimestamp = Table.AddColumn(WithTable, "ImportTimestamp", each Now, type datetime)
in
    WithTimestamp
