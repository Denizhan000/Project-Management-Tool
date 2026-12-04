// fnIssues: the flagged rows of a validated table, in the ValidationIssues layout.
(validated as table) as table =>
let
    Flagged = Table.SelectRows(validated, each not [IsValid]),
    Selected = Table.SelectColumns(Flagged, {"SourceFile", "SourceTable", "SourceRow", "Issues"}),
    WithSeverity = Table.AddColumn(Selected, "Severity", each "Error", type text)
in
    WithSeverity
