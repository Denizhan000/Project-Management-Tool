// Settings (tblSettings): key/value configuration. Not validated row-by-row; used by fnSetting.
let
    Source = fnReadTable(RegisterPath, "tblSettings"),
    Typed = Table.TransformColumnTypes(Source, {{"Key", type text}, {"Note", type text}})
in
    Typed
