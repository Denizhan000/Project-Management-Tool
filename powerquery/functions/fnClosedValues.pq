// fnClosedValues: values of a list that count as closed (IsClosed = "Yes" in the Lists table).
// This is the single place that defines "closed" for actions, escalations and priorities.
(listName as text) as list =>
    List.Buffer(
        Table.SelectRows(Lists, each [ListName] = listName and Text.Upper(Text.From([IsClosed] ?? "")) = "YES")[Value]
    )
