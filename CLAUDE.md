# Factory Weekly Operating Review (WOR) System
## Product Requirements & Technical Development Specification

**Document status:** Development baseline  
**Development priority:** Phase 1 – WOR Foundation  
**Reporting platform:** Microsoft Power BI  
**Initial data sources:** Excel workbooks  
**Development approach:** Incremental implementation, validating actual source files before defining integrations

---

# 1. Project Overview

Build a digital Weekly Operating Review (WOR) management system for a factory.

The purpose is to digitize and improve the existing weekly WOR meeting process. The system should consolidate departmental information, monitor KPIs, track actions, highlight escalations, record weekly priorities, and preserve meeting history.

The initial implementation must focus on three areas:

1. SHE (Safety, Health & Environment)
2. Purchasing
3. Engineering Weekly KPIs

These areas will form the foundation of the WOR system.

The system must support the existing meeting structure rather than introducing an unrelated management process.

## 1.1 Main objectives

- Consolidate information from different departments.
- Reduce manual preparation for weekly meetings.
- Improve visibility of outstanding issues and actions.
- Monitor weekly engineering performance.
- Identify problems requiring management attention.
- Track decisions and priorities over time.
- Establish a reliable data structure that can be expanded later.

## 1.2 Important scope decision

**Do not implement investment project management in Phase 1.**

Investment management was part of the original concept but has explicitly been postponed to Phase 2.

Earlier specifications that describe investment management as an MVP feature are superseded by this document.

---

# 2. Development Roadmap

## Phase 1 – WOR Foundation (MVP)

This is the only phase to be implemented initially.

| Module | Scope |
|---|---|
| SHE | Import and monitor existing SHE Excel data |
| Purchasing | Import and monitor existing Purchasing Excel data |
| Engineering KPIs | Define, calculate and track weekly engineering KPIs |
| Action Management | Shared action tracking across departments |
| Escalation | Track escalated and de-escalated issues |
| Weekly Priorities | Record the three most important priorities |
| WOR Dashboard | Support the existing eight-section meeting agenda |
| Meeting History | Preserve weekly results, decisions and priorities |

## Phase 2 – Investment Management

Deferred until Phase 1 is working reliably.

Potential features:

- Investment project register
- Investment project selection for WOR meetings
- Project budget tracking
- Schedule and milestone monitoring
- Investment portfolio dashboard
- Project performance indicators

The Phase 1 architecture should allow this future extension, but no investment module should be developed now.

## Phase 3 – Advanced Capabilities

Also deferred:

- Power Apps-based data entry
- Advanced notifications
- Forecasting and advanced analytics
- SAP integration
- Multi-factory support

Do not spend time implementing these capabilities during Phase 1.

---

# 3. Existing WOR Meeting Structure

The system must follow the existing eight-section WOR agenda.

| # | Agenda section | Stated duration | Purpose |
|---|---|---:|---|
| 1 | SHE Konuları | 15 min | Weekly SHE topics review |
| 2 | GÖSTERGELER | 13 min | Engineering Weekly KPIs review |
| 3 | Satınalma Konuları | 10 min | Contracts and purchasing review |
| 4 | Aksiyon Planı | 10 min | Review actions due |
| 5 | Yükseltilecek konular | 3 min | Review escalated and de-escalated topics |
| 6 | Önceliklendirme | 3 min | Set this week's three most important topics |
| 7 | Takdir ve İleribildirim | 3 min | Recognize project members and site team |
| 8 | Geribildirim & Toplantı Etkinliği | 3 min | Support requests and information transfer |

**Total stated duration: 60 minutes.**

### Existing time-slot discrepancy

The original meeting schedule contains inconsistent time slots:

- SHE: 11:00–11:10
- Engineering KPIs: 11:10–11:28
- Purchasing: 11:28–11:32
- Actions: 11:32–11:45
- Escalation: 11:45–11:49
- Prioritization: 11:49–11:53
- Recognition: 11:53–11:57
- Feedback: 11:57–12:00

These time slots do not match the stated durations.

A possible 60-minute allocation is:

| Agenda section | Suggested time |
|---|---|
| SHE | 11:00–11:15 |
| Engineering KPIs | 11:15–11:28 |
| Purchasing | 11:28–11:38 |
| Actions | 11:38–11:48 |
| Escalation | 11:48–11:51 |
| Prioritization | 11:51–11:54 |
| Recognition | 11:54–11:57 |
| Feedback | 11:57–12:00 |

Treat this as a proposal, not a confirmed meeting schedule. Make agenda durations configurable.

---

# 4. Functional Requirements

## 4.1 SHE Module

The company already maintains SHE information in Excel.

The system must:

- Import the existing SHE workbook.
- Preserve the original source data.
- Display current SHE topics and outstanding issues.
- Track responsible persons and departments where available.
- Display due dates and overdue actions where available.
- Show open and closed records.
- Highlight critical issues.
- Display weekly changes and trends.
- Allow SHE topics to be discussed during the WOR meeting.
- Link relevant SHE topics to the shared Action Management module.

Potential dashboard indicators:

- Total open SHE records
- New records this week
- Closed records this week
- Overdue SHE actions
- Critical open issues
- Closure trend

**Important:** These are proposed indicators. Final definitions must depend on the actual Excel workbook and the available data.

Do not invent SHE fields, classifications, targets or calculations.

## 4.2 Purchasing Module

The company already maintains Purchasing information in Excel.

The system must:

- Import the existing Purchasing workbook.
- Display purchasing and contract-related topics.
- Monitor procurement status where available.
- Highlight pending approvals and outstanding issues.
- Display planned and actual dates where available.
- Identify overdue procurement activities.
- Highlight long-lead items where the source data supports this.
- Link purchasing issues to the shared Action Management module.
- Provide a weekly summary for the WOR meeting.

Potential dashboard indicators:

- Open purchasing topics
- Contracts awaiting approval
- Outstanding procurement activities
- Overdue procurement actions
- Items with delayed delivery
- Purchasing topics requiring escalation

These indicators must be validated against the real source data.

Do not invent existing supplier, contract, approval or delivery fields.

## 4.3 Engineering Weekly KPIs

Engineering performance indicators are a central part of the WOR meeting.

Use PMI-aligned project performance management principles when developing the KPI catalogue.

However, do not assume PMI publishes a single mandatory KPI catalogue. KPI selection must reflect the company's actual engineering processes and available data.

Potential KPI categories:

### Schedule performance

- Milestone Achievement Rate
- Engineering Deliverable Completion
- Planned vs Actual Progress
- Overdue Engineering Deliverables

### Cost and project performance

Where suitable Earned Value Management data exists:

- SPI – Schedule Performance Index
- CPI – Cost Performance Index
- SV – Schedule Variance
- CV – Cost Variance
- EAC – Estimate at Completion

Definitions:

- PV = Planned Value
- EV = Earned Value
- AC = Actual Cost
- SPI = EV / PV
- CPI = EV / AC
- SV = EV - PV
- CV = EV - AC

Do not calculate these indicators unless the required baseline and actual performance data exist.

For example, do not calculate SPI or CPI using arbitrary percentage-complete figures without a valid earned-value methodology.

### Execution and control

Potential additional indicators:

- Scope Change Rate
- Open Critical Risks
- Overdue Engineering Actions
- Engineering Deliverable Quality
- Number of Outstanding Technical Issues

### KPI management requirements

Each KPI should support:

- KPI name
- Description
- Calculation formula
- Unit
- Responsible department
- KPI owner
- Target
- Warning threshold
- Critical threshold
- Actual weekly value
- Previous week value
- Historical trend
- Status

Targets and thresholds must be configurable.

Preserve weekly historical measurements. Do not overwrite historical KPI values when new data is imported.

**Before finalizing the KPI catalogue, review the actual engineering reporting process and confirm the selected indicators with the user.**

## 4.4 Shared Action Management

Create one centralized action tracker used by all WOR sections.

Actions may originate from:

- SHE
- Engineering KPIs
- Purchasing
- Other WOR discussions
- Escalated topics
- Management decisions

Recommended fields:

- Action ID
- Action title
- Description
- Source module
- Related source record ID
- Department
- Responsible person
- Creation date
- Original due date
- Current due date
- Completion date
- Status
- Priority
- Latest comment
- Meeting ID

Suggested statuses:

- Open
- In Progress
- On Hold
- Completed
- Cancelled

Requirements:

- Identify overdue actions automatically.
- Filter actions by department, owner, status and due date.
- Show actions due this week.
- Show actions overdue from previous weeks.
- Preserve changes to due dates and status where possible.
- Retain completed actions for historical reporting.
- Allow actions to be reviewed during the WOR meeting.

Do not create separate disconnected action trackers for each department.

## 4.5 Escalation Management

Create a dedicated escalation process.

Track:

- Escalation ID
- Related issue or action
- Source department
- Previous escalation level
- Current escalation level
- Reason for escalation
- Escalation date
- Responsible decision owner
- Required decision or action
- Current status
- De-escalation date
- Meeting ID

The system must show:

- Newly escalated topics
- Topics still escalated
- Topics de-escalated this week
- Topics awaiting management decisions

Preserve escalation history.

## 4.6 Weekly Prioritization

The WOR meeting must record exactly three key priorities for each week.

Each priority should contain:

- Priority ID
- Meeting ID
- Priority rank (1, 2 or 3)
- Description
- Department
- Responsible person
- Expected completion date
- Status
- Related action or issue

Requirements:

- Allow the meeting team to define the three priorities.
- Display the three priorities prominently.
- Preserve priorities from previous meetings.
- Show whether previous priorities were completed or remain open.

## 4.7 Recognition and Feedback

These are lightweight modules.

### Recognition

Record:

- Recognition date
- Person or team
- Department
- Recognition description
- Meeting ID

### Feedback

Record:

- Feedback type
- Description
- Department
- Responsible person, if applicable
- Meeting ID
- Follow-up action, if required

Feedback should be convertible into a shared action when necessary.

## 4.8 Meeting Decisions

Record important decisions made during the WOR meeting.

Recommended fields:

- Decision ID
- Meeting ID
- Agenda section
- Decision description
- Decision owner
- Date
- Related issue or action

This information must remain available in meeting history.

---

# 5. WOR Dashboard and Power BI Report Structure

The Power BI report should be designed around the actual meeting process.

Suggested report pages:

## Page 1 – WOR Overview

The main meeting dashboard.

Display:

- Meeting date
- Overall weekly status
- SHE summary
- Engineering KPI summary
- Purchasing summary
- Overdue actions
- Escalated topics
- Three weekly priorities

The page should provide a quick understanding of what requires management attention.

## Page 2 – Engineering KPIs

Display:

- KPI values
- Targets
- Warning and critical status
- Weekly trends
- Previous week comparisons
- Relevant project or department breakdowns where supported by data

## Page 3 – SHE

Display:

- Open issues
- Critical issues
- Overdue actions
- Weekly changes
- Closure trends
- Records requiring discussion

## Page 4 – Purchasing

Display:

- Purchasing status
- Contract topics
- Pending activities
- Delayed items
- Overdue actions
- Issues requiring escalation

## Page 5 – Actions and Escalations

Display:

- Open actions
- Overdue actions
- Actions due this week
- Actions by department
- Actions by owner
- Escalated topics
- De-escalated topics

## Page 6 – WOR History

Display:

- Previous meeting records
- Historical KPI values
- Historical SHE and Purchasing summaries
- Decisions
- Weekly priorities
- Escalation history
- Action completion trends

The layout should be clean, professional and suitable for presentation to factory management.

Avoid unnecessary visual complexity.

---

# 6. Data Architecture

## 6.1 Initial architecture

Use:

- Excel as the initial data source
- SharePoint or OneDrive for centralized file storage, if available and permitted by company IT
- Power Query for data ingestion and transformation
- Power BI semantic model for reporting
- DAX for calculations and measures

Power BI should be used primarily for analytics and reporting, not as a transactional database.

The source Excel files should remain the initial source of truth.

Do not force departments to change their current Excel workflows immediately.

## 6.2 Data model

Create a standardized internal data model.

Proposed entities:

| Entity | Purpose |
|---|---|
| WORMeetings | Weekly meeting records |
| WORAgendaItems | Eight meeting agenda sections |
| Departments | Department reference data |
| Employees | Employee and owner reference data |
| EngineeringKPIs | KPI definitions |
| KPIActuals | Weekly KPI measurements |
| KPIThresholds | KPI targets and thresholds |
| SHERecords | Imported SHE records |
| ProcurementItems | Imported purchasing records |
| Actions | Shared action tracker |
| Escalations | Escalation history |
| WeeklyPriorities | Three weekly priorities |
| RecognitionLog | Recognition records |
| MeetingFeedback | Meeting feedback |
| MeetingDecisions | Decisions taken during meetings |
| DataImportLog | Import and validation history |

A Date dimension should also be created in the Power BI model.

### Data model principles

- Use stable unique IDs.
- Avoid duplicate records.
- Maintain relationships between actions and their source records.
- Use consistent department and employee references.
- Preserve historical weekly measurements.
- Separate raw imported data from transformed reporting tables.
- Avoid hardcoding business rules into multiple locations.

The investment project entities are deferred to Phase 2.

---

# 7. Excel Integration and Data Quality

The actual SHE and Purchasing Excel workbooks have not yet been provided.

Therefore, do not design final import mappings based on assumptions.

Follow this sequence:

1. Review the actual Excel workbooks.
2. Identify worksheets and tables.
3. Identify column names and data types.
4. Understand existing identifiers.
5. Identify duplicate and missing data.
6. Map source columns to the standardized internal data model.
7. Document transformation rules.
8. Implement the Power Query ingestion process.
9. Test the results against the original workbooks.

### Import requirements

The system should support:

- Repeated weekly refreshes
- Data type validation
- Missing mandatory field detection
- Duplicate detection
- Invalid date detection
- Import error reporting
- Import timestamps
- Source file identification
- Import history

### Important data handling rules

- Do not silently discard invalid records.
- Do not overwrite source Excel files.
- Do not overwrite historical KPI measurements.
- Do not create duplicate actions during repeated imports.
- Use stable source identifiers where available.
- If no stable identifier exists, propose a safe matching strategy and validate it before implementation.

Create a DataImportLog containing information such as:

- Import ID
- Source file
- Import date
- Number of records processed
- Number of records accepted
- Number of records rejected
- Error summary
- Import status

---

# 8. Data Entry and Updates

Phase 1 must support the reporting process and the management of WOR information.

However, Power BI itself should not be treated as a full transactional application.

For the initial implementation:

- Preserve existing Excel-based departmental workflows.
- Use controlled source files for data updates.
- Define how meeting-specific information such as priorities, decisions, feedback and actions will be entered and stored.
- Prefer a simple, maintainable approach rather than building a complex application immediately.

If Power Apps is required for a robust data-entry experience, document it as a Phase 3 enhancement.

Before implementing any data-entry mechanism, explain the options and their limitations.

---

# 9. Security and Maintainability

The system is intended for internal factory management.

Consider:

- Appropriate SharePoint/OneDrive permissions
- Access control to source files
- Controlled access to reporting
- Avoiding unnecessary personal information
- Clear ownership of source data
- Documented refresh and maintenance procedures

Do not assume that the company has approved a particular Microsoft licensing model or infrastructure configuration.

Identify technical dependencies and ask for confirmation where necessary.

---

# 10. Implementation Plan

Develop the system incrementally.

## Step 1 – Review existing files and process

Before coding or designing final data mappings:

- Request the SHE Excel workbook.
- Request the Purchasing Excel workbook.
- Request any existing Engineering KPI workbook or reporting template.
- Review the existing WOR meeting process.
- Identify the actual source columns and data structure.
- Identify data owners.

Deliverable: Source Data Assessment.

## Step 2 – Confirm KPI catalogue

Propose a practical Engineering KPI catalogue based on:

- Actual engineering responsibilities
- Available source data
- Existing reporting
- Management requirements
- PMI-aligned performance management principles

Deliverable: KPI Definition Document.

Do not invent targets or claim that a KPI is currently measured if it is not.

## Step 3 – Design the data model

Create the Phase 1 data model and relationships.

Deliverable:

- Data model diagram
- Entity definitions
- Field definitions
- Source-to-target mapping
- Data quality rules

## Step 4 – Implement Excel ingestion

Develop Power Query processes for SHE and Purchasing.

Test refreshes and validation.

Deliverable: Working and repeatable data ingestion.

## Step 5 – Implement KPI model

Create KPI definitions, calculations, targets and historical weekly measurements.

Deliverable: Engineering KPI model.

## Step 6 – Implement Action Management

Create the shared action structure and connect it to the relevant modules.

Deliverable: Centralized action tracking.

## Step 7 – Implement WOR management

Implement:

- Meeting records
- Agenda sections
- Escalations
- Three weekly priorities
- Recognition
- Feedback
- Decisions
- Meeting history

Deliverable: WOR management foundation.

## Step 8 – Build Power BI dashboards

Build the six proposed report pages.

Deliverable: Management-ready Power BI report.

## Step 9 – Test and validate

Test:

- Data imports
- Duplicate prevention
- Data validation
- KPI calculations
- Historical reporting
- Action status changes
- Escalation history
- Weekly priority history
- Dashboard filters
- Refresh behavior

Deliverable: Validated Phase 1 MVP.

---

# 11. Acceptance Criteria

Phase 1 is considered complete when:

1. SHE Excel data can be imported and refreshed reliably.
2. Purchasing Excel data can be imported and refreshed reliably.
3. Engineering KPIs are defined and calculated using validated data.
4. KPI targets and thresholds can be maintained.
5. Historical weekly KPI measurements are preserved.
6. A shared action tracker works across the relevant WOR sections.
7. Overdue actions can be identified.
8. Escalations and de-escalations are recorded historically.
9. Exactly three weekly priorities can be recorded for each meeting.
10. Meeting decisions, recognition and feedback can be preserved.
11. The Power BI report supports the eight-section WOR agenda.
12. Historical meetings can be reviewed.
13. Data import errors and validation issues are visible.
14. The system can be refreshed without creating duplicate records.
15. The solution is maintainable and documented.

---

# 12. Development Instructions for Claude

You are acting as the technical architect and implementation developer for this project.

Follow these rules:

### Scope discipline

- Implement Phase 1 only.
- Do not implement investment project management.
- Do not implement SAP integration.
- Do not implement Power Apps.
- Do not implement multi-factory functionality.
- Do not introduce unnecessary infrastructure.

### Work with evidence

- Never invent Excel columns.
- Never invent actual KPI targets.
- Never assume SAP version or configuration.
- Never assume the company has a particular Microsoft license.
- Clearly distinguish confirmed requirements from proposals.
- Ask for missing source files when they are necessary.

### Technical discipline

- Keep the data model modular.
- Separate source ingestion, transformation, business logic and reporting.
- Avoid duplicated calculations.
- Document KPI formulas.
- Preserve historical information.
- Build reusable components.
- Implement data validation and error handling.
- Keep the solution understandable for future maintenance.

### Collaboration approach

Work in small, reviewable stages.

Before implementing a major module:

1. Explain the proposed design.
2. Identify assumptions.
3. Identify missing information.
4. Explain technical dependencies.
5. Present the implementation plan.

Do not build the entire system in one large, unreviewed step.

Provide clear documentation and explain how the user can operate and maintain the solution.

---

# 13. First Task – Start Here

Do not immediately start coding the entire system.

Your first task is to prepare a **Phase 1 Implementation Blueprint**.

It must contain:

1. A concise system architecture.
2. A proposed Phase 1 data model.
3. The eight-section WOR structure.
4. A proposed Engineering KPI catalogue, clearly marked as provisional.
5. An Excel source assessment checklist for SHE and Purchasing.
6. A proposed Power BI page structure.
7. A phased development backlog.
8. A list of information and files required from the user.

Pay particular attention to the fact that the SHE and Purchasing Excel workbooks have not yet been reviewed.

After preparing the blueprint, wait for the actual source workbooks before finalizing column mappings and implementing the import processes.

**The immediate goal is a practical, maintainable WOR system—not a large enterprise platform.**

Build the foundation correctly and leave room for future investment management, SAP integration and advanced capabilities.
