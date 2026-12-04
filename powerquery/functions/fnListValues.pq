// fnListValues: allowed values of one list from the register's Lists table.
(listName as text) as list =>
    List.Buffer(Table.SelectRows(Lists, each [ListName] = listName)[Value])
