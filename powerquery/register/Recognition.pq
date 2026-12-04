// RecognitionLog
let
    Source = fnReadTable(RegisterPath, "tblRecognition"),
    Validated = fnValidate(Source, [
        Types = {{"RecognitionID", "text"}, {"RecognitionDate", "date"}, {"PersonOrTeam", "text"},
                 {"DepartmentID", "text"}, {"Description", "text"}, {"MeetingID", "text"}},
        Required = {"RecognitionID", "RecognitionDate", "PersonOrTeam", "Description", "MeetingID"},
        Allowed = {{"MeetingID", Meetings[MeetingID]}, {"DepartmentID", Departments[DepartmentID]}},
        Key = {"RecognitionID"}
    ])
in
    Validated
