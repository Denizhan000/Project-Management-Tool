// fnImportLog: one DataImportLog row for a validated table.
// "RecordsRejected" counts flagged rows. Flagged rows are still loaded and shown with
// their issues; they are never silently discarded.
(validated as table, sourceFile as text, sourceTable as text) as table =>
let
    Now = DateTime.LocalNow(),
    Processed = Table.RowCount(validated),
    Flagged = Table.RowCount(Table.SelectRows(validated, each not [IsValid])),
    Distinct = List.Distinct(List.Select(validated[Issues], each _ <> "")),
    Summary = Text.Combine(List.FirstN(Distinct, 5), " | ") & (if List.Count(Distinct) > 5 then " | ..." else ""),
    Row = #table(
        type table [
            ImportID = text, SourceFile = text, SourceTable = text, ImportTimestamp = datetime,
            RecordsProcessed = Int64.Type, RecordsAccepted = Int64.Type, RecordsRejected = Int64.Type,
            ErrorSummary = text, ImportStatus = text
        ],
        {{
            sourceTable & "-" & DateTime.ToText(Now, "yyyyMMddHHmmss"), sourceFile, sourceTable, Now,
            Processed, Processed - Flagged, Flagged,
            Summary, if Flagged = 0 then "OK" else "Loaded with issues"
        }}
    )
in
    Row
