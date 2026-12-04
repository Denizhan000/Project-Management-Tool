// fnFileModified: last-modified time of a source file, or null if the file or its folder is not found.
// Like fnGetWorkbook, this knows where files are stored; change both when moving to SharePoint/OneDrive.
(path as text) as nullable datetime =>
let
    Parts = Text.Split(path, "\"),
    Name = List.Last(Parts),
    FolderPath = Text.Combine(List.RemoveLastN(Parts, 1), "\") & "\",
    Lookup = try
        let
            Match = Table.SelectRows(Folder.Contents(FolderPath), each [Name] = Name)
        in
            if Table.IsEmpty(Match) then null else DateTime.From(Match{0}[Date modified]),
    Modified = if Lookup[HasError] then null else Lookup[Value]
in
    Modified
