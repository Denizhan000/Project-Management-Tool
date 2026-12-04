// MeetingFeedback. To convert feedback into an action: create the action in tblActions
// (SourceModule = Feedback, SourceRecordID = FeedbackID) and put its ActionID in FollowUpActionID.
let
    Source = fnReadTable(RegisterPath, "tblFeedback"),
    Validated = fnValidate(Source, [
        Types = {{"FeedbackID", "text"}, {"FeedbackType", "text"}, {"Description", "text"}, {"DepartmentID", "text"},
                 {"OwnerID", "text"}, {"MeetingID", "text"}, {"FollowUpActionID", "text"}},
        Required = {"FeedbackID", "FeedbackType", "Description", "MeetingID"},
        Allowed = {{"FeedbackType", fnListValues("FeedbackType")}, {"MeetingID", Meetings[MeetingID]},
                   {"DepartmentID", Departments[DepartmentID]}, {"OwnerID", Employees[EmployeeID]},
                   {"FollowUpActionID", Actions[ActionID]}},
        Key = {"FeedbackID"}
    ])
in
    Validated
