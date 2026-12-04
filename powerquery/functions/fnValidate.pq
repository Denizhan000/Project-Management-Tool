// fnValidate: type the columns and apply data quality rules WITHOUT dropping rows.
// Adds two columns: Issues (text, "" when clean) and IsValid (logical).
//
// rules is a record with any of these fields:
//   Types    = {{"Column", "text" | "date" | "number" | "int" | "time"}, ...}
//   Required = {"Column", ...}                         mandatory fields
//   Allowed  = {{"Column", listOfAllowedValues}, ...}  case-insensitive; blanks are not checked
//   Key      = {"Column", ...}                         duplicate detection on this key
//   DateOrder= {{"EarlierDate", "LaterDate"}, ...}     later must not be before earlier
//
// A value that cannot be converted to its type becomes null and the original text is reported.
(tbl as table, rules as record) as table =>
let
    Types = Record.FieldOrDefault(rules, "Types", {}),
    Required = Record.FieldOrDefault(rules, "Required", {}),
    Allowed = Record.FieldOrDefault(rules, "Allowed", {}),
    Key = Record.FieldOrDefault(rules, "Key", {}),
    DateOrder = Record.FieldOrDefault(rules, "DateOrder", {}),

    IsBlank = (v) => v = null or (v is text and Text.Trim(v) = ""),
    Convert = (v, t as text) =>
        if IsBlank(v) then null
        else if t = "date" then
            (if v is date then v
             else if v is datetime then DateTime.Date(v)
             else if v is number then Date.From(v)
             else Date.FromText(Text.Trim(Text.From(v))))
        else if t = "number" then Number.From(v)
        else if t = "int" then
            (let n = Number.From(v) in if n = Number.Round(n, 0) then Int64.From(n) else error "not a whole number")
        else if t = "time" then Time.From(v)
        else Text.Trim(Text.From(v)),
    TypeOf = (t as text) as type =>
        if t = "date" then type nullable date
        else if t = "number" then type nullable number
        else if t = "int" then Int64.Type
        else if t = "time" then type nullable time
        else type nullable text,
    Show = (v) => try Text.From(v) otherwise "?",

    RuleColumns = List.Distinct(
        List.Transform(Types, each _{0}) & Required & List.Transform(Allowed, each _{0}) & Key & List.Combine(DateOrder)
    ),
    Missing = List.Difference(RuleColumns, Table.ColumnNames(tbl)),
    Checked =
        if List.IsEmpty(Missing) then tbl
        else error Error.Record("WOR.MissingColumns", "Missing columns: " & Text.Combine(Missing, ", ")),

    // 1. Type errors, captured on the raw values
    WithTypeIssues = Table.AddColumn(Checked, "__TypeIssues", (r) =>
        List.RemoveNulls(List.Transform(Types, (t) =>
            let v = Record.Field(r, t{0}), res = try Convert(v, t{1})
            in if res[HasError] then t{0} & " is not a valid " & t{1} & " ('" & Show(v) & "')" else null))),

    // 2. Convert to typed columns
    Converted = Table.TransformColumns(
        WithTypeIssues,
        List.Transform(Types, (t) => {t{0}, (v) => try Convert(v, t{1}) otherwise null, TypeOf(t{1})})
    ),

    // 3. Duplicate keys
    KeyText = (r) =>
        if List.IsEmpty(Key) then null
        else Text.Combine(List.Transform(Key, (k) => let v = Record.Field(r, k) in if v = null then "" else Show(v)), "|"),
    WithKey = Table.AddColumn(Converted, "__Key", each KeyText(_), type nullable text),
    DuplicateKeys =
        if List.IsEmpty(Key) then {}
        else List.Buffer(
            Table.SelectRows(
                Table.Group(WithKey, {"__Key"}, {{"__n", Table.RowCount, Int64.Type}}),
                each [__n] > 1 and [__Key] <> null and Text.Remove([__Key], "|") <> ""
            )[__Key]
        ),

    // 4. Row rules
    WithIssues = Table.AddColumn(WithKey, "Issues", (r) =>
        let
            req = List.Transform(List.Select(Required, (c) => IsBlank(Record.Field(r, c))), (c) => c & " is required"),
            notAllowed = List.RemoveNulls(List.Transform(Allowed, (a) =>
                let v = Record.Field(r, a{0}) in
                if IsBlank(v) or List.Contains(List.Transform(a{1}, Show), Show(v), Comparer.OrdinalIgnoreCase) then null
                else a{0} & " value '" & Show(v) & "' is not in the allowed list")),
            dup = if r[__Key] <> null and List.Contains(DuplicateKeys, r[__Key])
                  then {"Duplicate " & Text.Combine(Key, "+") & " '" & r[__Key] & "'"} else {},
            order = List.RemoveNulls(List.Transform(DateOrder, (d) =>
                let a = Record.Field(r, d{0}), b = Record.Field(r, d{1}) in
                if a <> null and b <> null and b < a then d{1} & " is before " & d{0} else null)),
            all = r[__TypeIssues] & req & notAllowed & dup & order
        in
            Text.Combine(all, "; "), type text),
    WithValid = Table.AddColumn(WithIssues, "IsValid", each [Issues] = "", type logical),
    Result = Table.RemoveColumns(WithValid, {"__TypeIssues", "__Key"})
in
    Result
