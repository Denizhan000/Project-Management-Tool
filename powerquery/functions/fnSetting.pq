// fnSetting: read one value from the register's Settings table (null if missing).
(key as text) as any =>
let
    Rows = Table.SelectRows(Settings, each [Key] = key)
in
    if Table.IsEmpty(Rows) then null else Rows{0}[Value]
