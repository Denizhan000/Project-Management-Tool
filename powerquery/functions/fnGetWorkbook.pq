// fnGetWorkbook: open an Excel workbook read-only and return its navigation table.
// This is the ONLY place that knows where files are stored. To move the files to
// SharePoint/OneDrive later, change this function only (e.g. SharePoint.Files + filter
// on [Name]); every other query stays the same.
(path as text) as table =>
let
    Source = Excel.Workbook(File.Contents(path), null, true)
in
    Source
