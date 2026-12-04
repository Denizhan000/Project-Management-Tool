// Lists (tblLists): allowed values and which of them count as closed.
let
    Source = fnReadTable(RegisterPath, "tblLists"),
    Validated = fnValidate(Source, [
        Types = {{"ListName", "text"}, {"Value", "text"}, {"IsClosed", "text"}},
        Required = {"ListName", "Value"},
        Allowed = {{"IsClosed", {"Yes", "No"}}},
        Key = {"ListName", "Value"}
    ])
in
    Validated
