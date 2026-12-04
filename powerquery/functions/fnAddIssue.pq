// fnAddIssue: add a table-specific rule on top of fnValidate.
// condition is a function (row) => logical that returns true when the row is wrong
// (a null result counts as "not wrong").
// Usage: fnAddIssue(tbl, each [IsClosed] and [CompletionDate] = null, "CompletionDate is required when closed")
(tbl as table, condition as function, message as text) as table =>
let
    WithNew = Table.AddColumn(tbl, "__Issues", each
        if (try condition(_) otherwise false) = true
        then (if [Issues] = "" then message else [Issues] & "; " & message)
        else [Issues], type text),
    Removed = Table.RemoveColumns(WithNew, {"Issues", "IsValid"}),
    Renamed = Table.RenameColumns(Removed, {{"__Issues", "Issues"}}),
    WithValid = Table.AddColumn(Renamed, "IsValid", each [Issues] = "", type logical)
in
    WithValid
