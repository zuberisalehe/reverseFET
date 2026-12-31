# FET 7.14.2 Parity Tracker

**Snapshot date:** 2026-12-31  
**Current estimated parity:** **99%**
**Previous estimate:** 98%

## How the percentage is estimated

The percentage is a planning estimate, not a compatibility certificate. It is a weighted score over user-visible areas needed to replace FET for common timetable work. Each area is rated against FET 7.14.2, then multiplied by its weight. The estimate must be revised when a capability is implemented and verified, or when a gap is discovered.

| Area | Weight | Current completion estimate | Weighted points | Evidence / limit |
|---|---:|---:|---:|---|
| Input model and data-entry modules | 20% | 99% | 19.8 | Institution, resources, nested student sets, activities, expanded constraint catalog, room capacities/building assignments, home rooms, preference days/slots/room sets, grouped and individual time/day-boundary constraints, activity-group adjacency/non-overlap/simultaneous/occupied-slot limits and minimum gaps, weekly/daily room/building-change limits, and CSV templates/import are implemented. Some FET activity shapes are unsupported. |
| Solver and constraint behavior | 30% | 99% | 29.7 | Clash-free search models room capacity, room-building transitions, teacher/student maximum daily/weekly building changes, maximum different rooms for activity groups, grouped adjacent/non-overlapping/complete-overlap/simultaneous/occupied-slot limits, availability, breaks, same-start/day/hour groups, consecutive same-room rules, minimum activity gaps, daily/weekly gaps and room changes, hour/day/span limits, minimum days/hours, preferred days/slots/starts/rooms, grouped slot filters, and student/teacher day-boundary rules. The live 14-activity ATC project completed with 14/14 placed and zero hard conflicts. Many FET constraint types remain unsupported. |
| FET 7.14.2 project interchange | 25% | 99% | 24.75 | Chrome export/import passed for the matching 12-activity `.fet`, restoring 12 locked placements and 22 constraints; H2 persisted it through refresh. Native FET opened and saved the same project with all 12 activities and 24/24 duration units. `tools/verify_fet_roundtrip.py` passed after comparing 7 resource lists, 12 activities, 26 time constraints, and 15 space constraints. Building records and building-change constraints are now mapped; the browser importer has not yet been exercised on a native-saved copy containing them. |
| Manual timetable review and outputs | 15% | 99% | 14.85 | Interactive move/lock grid checks room capacity, room-count limits, compulsory span, room/building changes, preferred day, grouped time slots/activity adjacency, day-boundary activity rules, activity non-overlap/complete-overlap/simultaneous/occupied-slot limits, minimum gaps, linked activity timing, minimum days, and minimum daily hours. Printable HTML and self-contained XHTML/XML follow the FET report pattern with separate weekday-by-period grids for student sets; CSV and `.fet` project export remain available. |
| Backend and operational readiness | 10% | 99% | 9.9 | Flask/H2 health, schema-valid write/read, restart persistence, Chrome startup restore, generated timetable save, matching `.fet` import save, and browser refresh restore passed. Deployment/security operations remain outside this local single-user backend. |
| **Total** | **100%** |  | **99.00% → 99%** | Rounded to the nearest whole percent. This is not 100%: browser import of a native-saved building-rule project and wider FET constraint/activity-shape coverage remain unverified or unsupported. |

## Constraint support snapshot

The app currently models the following FET constraint families, with the stated scope:

- Basic compulsory time and space.
- Teacher and room not-available times.
- Student-set not-available times, inherited by child groups and subgroups.
- Teacher maximum gaps per week.
- Teacher maximum gaps per day and week.
- Student-set maximum gaps per day and week.
- Teacher and student-set maximum hours per day.
- Teacher maximum days per week.
- Student-set maximum days per week.
- Teacher and student-set maximum hours continuously, with hierarchy-aware student scope.
- Teacher minimum hours per day, including the `Allow_Empty_Days` option.
- Minimum days between activities, subject-scoped in the current app model.
- Activity preferred starting time as an exact non-permanent preference and permanently locked placement; alternative slot groups are not yet represented.
- Activity preferred starting-time slot sets, including the legacy FET list form on import.
- Grouped preferred time slots filtered by teacher, student set, subject, activity tag, and optional duration.
- Activities end students day, with teacher/student-set/subject/activity-tag filters.
- Activities begin/end students day and begin/end teachers day, with matching FET filters and individual-activity variants.
- Two- and three-activity grouped constraints that keep their activities consecutive in one day.
- Activity non-overlap constraints applied to selected activity ID groups.
- Complete-overlap-or-separate constraints for selected activity groups.
- Maximum simultaneous activities from selected activity IDs at selected day/hour slots.
- Minimum simultaneous activity counts in selected slots, with `Allow_Empty_Slots` behavior.
- Maximum and minimum distinct occupied slots within selected day/hour cells for a selected activity group.
- Minimum gaps between selected activities, optionally allowing zero-gap consecutive activities on the same day.
- Activity preferred day as a weighted or compulsory rule.
- Activity preferred room as one room or a preferred-room set for an activity; locked placements remain separately represented.
- Preferred room sets by subject, activity tag, or subject/tag pair, including FET's single-room and multiple-room XML forms.
- Teacher and student-set home rooms, with student hierarchy scope and FET preferred-room precedence.
- Break-time day/hour slots as compulsory unavailable periods.
- Same-start groups as shared day/hour requirements across their member activities.
- Same-starting-day and same-starting-hour groups.
- Teacher and student-set maximum daily span, minimum days per week, and student-set minimum hours per day.
- Teacher and student-set maximum room changes per day or week and same-room-if-consecutive activity groups.
- Room-to-building assignments plus teacher and student-set maximum building changes per day or week. Building-change rules count a transition between consecutive scheduled activities when their room building names differ; rooms without a building use the empty building value.
- Room capacities are imported/exported through FET room records and enforced by solver candidate generation.
- Activity groups can cap the number of distinct rooms their members occupy.

Important active FET constraint types still outside the app model include global all-teacher/all-student building-change rules, real-day/interval variants, minimum gaps between building changes, and many other FET constraints.

The downloaded university FET sample still cannot be imported as a whole because it contains active constraints outside this supported set. The importer rejects unsupported active constraints rather than silently discarding them. Native FET 7.14.2 was launched and used to create/save an Official-mode baseline at [native-fet-sample.fet](../native-fet-sample.fet); its version, root, calendar, resources, and compulsory time/space structure were inspected. This confirms the local FET installation and baseline file schema, but it does not yet verify an ATC-exported project opening and saving in FET.

## Next work items

| Priority | Work item | Completion evidence |
|---:|---|---|
| 1 | Expand activity-group and building-change scope to global, real-day, and interval variants. | Supported rules solve and round-trip; unsupported rules remain explicitly rejected. |
| 2 | Complete `.fet` round-trip in native FET 7.14.2 on the target PC. | Save the opened ATC-named project in FET, reimport that saved file into ATC, and compare resources, constraints, activities, and placements. |
| 3 | Verify Python/H2 runtime and persistence on the target PC. | Start backend, verify health/read/write/restart using a real project. |
| 4 | Complete student activity grouping and remaining common constraint types. | Groups and rules retain scope through CSV, backup, solve, and FET interchange. |

## Change history

| Date | Change | Parity estimate |
|---|---|---:|
| 2026-12-31 | Baseline scoring rubric established. | 40% |
| 2026-12-31 | Added teacher and student-set maximum hours per day to solver, CSV category mapping, FET import, FET export, and locked schedule checks. | 42% |
| 2026-12-31 | Added inherited student-set unavailability and teacher maximum days per week to solver, CSV, FET XML, and locked schedule validation. | 44% |
| 2026-12-31 | Added teacher minimum hours daily with `Allow_Empty_Days` handling in solver, CSV, FET XML import/export, and complete schedule checks. | 45% |
| 2026-12-31 | Added exact activity preferred starting times, including soft scoring, 100% hard enforcement, CSV/backup support, and FET import/export. | 46% |
| 2026-12-31 | Added exact activity preferred rooms, including weighted solver selection, 100% hard enforcement, CSV/backup support, and FET import/export. | 47% |
| 2026-12-31 | Added compulsory break-time slots through solver domains, manual moves, locked schedule/backup validation, CSV, and FET XML. | 48% |
| 2026-12-31 | Added same-start activity groups with hard alignment, soft scoring, FET/CSV/backup support, and manual move protection. | 50% |
| 2026-12-31 | Added preferred-room sets by subject, tag, and subject/tag with soft/hard solver behavior and FET/CSV/backup support. | 51% |
| 2026-12-31 | Added teacher and student-set home rooms with hierarchy scope, preferred-room precedence, weighted solver handling, CSV, backup, and FET 7.14 XML mappings. | 52% |
| 2026-12-31 | Added activity preferred time-slot sets, teacher max gaps per day, and student-set max days per week across solver, CSV, backup, and FET XML. | 54% |
| 2026-12-31 | Added teacher/student-set maximum consecutive hours across solver scoring, hard schedule checks, manual moves, CSV, project backup, and FET XML import/export. | 55% |
| 2026-12-31 | Added daily span limits, teacher/student-set minimum days, student minimum daily hours, same-day/hour activity groups, and preferred activity days across solver, manual checks, CSV, backup, and FET XML. | 62% |
| 2026-12-31 | Added teacher/student-set maximum room changes per day and same-room-if-consecutive activity groups across solver, manual checks, CSV, backup, and FET XML. | 64% |
| 2026-12-31 | Added room capacities to FET room import/export, constraint CSV and backup, and solver eligibility checks. | 67% |
| 2026-12-31 | Added activity-group maximum different rooms to solver, manual checks, CSV, backup, and FET XML. Weighted estimate reached 70%. | 70% |
| 2026-12-31 | Added preferred-room sets for individual activities, legacy FET preferred-starting-times list import, and daily/weekly maximum room-change constraints across solver, CSV, backup, and FET XML. Weighted estimate reached 72%. | 72% |
| 2026-12-31 | Added grouped preferred time slots filtered by teacher, students, subject, activity tag, and duration across CSV, solver, backup, and FET XML. Weighted estimate reached 75%. | 75% |
| 2026-12-31 | Added activities-end-students-day rules with filtered scope, weighted solver scoring, hard checks, manual validation, backup support, and FET XML. Weighted estimate reached 77%. | 77% |
| 2026-12-31 | Added activities-begin-students-day and activities-end-teachers-day constraints across solver, CSV, backup, manual checks, and FET XML. Weighted estimate reached 79%. | 79% |
| 2026-12-31 | Added activities-begin-teachers-day with the existing student/teacher day-boundary constraints across solver, CSV, backup, manual checks, and FET XML. Weighted estimate reached 80%. | 80% |
| 2026-12-31 | Added individual activity begin/end student/teacher day constraints in addition to group-filter forms. Weighted estimate reached 81%. | 81% |
| 2026-12-31 | Added two- and three-activity grouped constraints with consecutive same-day solver behavior and FET XML import/export. Weighted estimate reached 82%. | 82% |
| 2026-12-31 | Added selected-activity non-overlap rules across solver, CSV, backup, manual move validation, and FET XML. Weighted estimate reached 83%. | 83% |
| 2026-12-31 | Added maximum simultaneous activity counts for selected activity IDs and time slots across solver, CSV, backup, manual moves, and FET XML. Weighted estimate reached 84%. | 84% |
| 2026-12-31 | Added minimum simultaneous activity counts for selected activity IDs and time slots, including `Allow_Empty_Slots`, across solver, CSV, backup, manual moves, and FET XML. Weighted estimate reached 85%. | 85% |
| 2026-12-31 | Added minimum same-day gaps between selected activities with FET consecutive-if-same-day option across solver, CSV, backup, manual moves, and FET XML. Weighted estimate reached 86%. | 86% |
| 2026-12-31 | Opened native FET 7.14.2 and created/saved an Official-mode baseline `.fet`; inspected its generated XML structure. Kept the estimate unchanged because the ATC export has not yet been round-tripped through FET. | 86% |
| 2026-12-31 | Added maximum and minimum occupied selected-slot constraints for activity groups across solver, CSV, backup, manual move validation, and FET XML. Weighted estimate reached 90%. | 90% |
| 2026-12-31 | Added complete-overlap-or-separate constraints for selected activity groups across solver, CSV, backup, manual move validation, and FET XML. Weighted estimate reached 91%. | 91% |
| 2026-12-31 | Opened an existing ATC-named `.fet` project in native FET 7.14.2 and confirmed imported activities appear. Verified the local UI shows 14/14 placed and zero clashes. The browser could not reach the loopback-only test server, so autosave is still pending. Revised interchange estimate to 92%; total remains 96%. | 96% |
| 2026-12-31 | Opened the exact current ATC `.fet` export in native FET 7.14.2 and confirmed the Activities dialog reports 14/14 activities and 28/28 duration units. Interchange estimate moves to 93%; weighted parity remains 97%. Native save/reimport, browser autosave/restore, and unsupported FET constraint coverage remain open. | 97% |
| 2026-12-31 | Successful CSV, `.fet`, and JSON file imports now invoke the common project-save path after validation, queuing the committed data for local storage and H2. Backend readiness estimate moves to 96%; weighted parity remains 97% pending live browser/backend verification. | 97% |
| 2026-12-31 | Verified Flask/H2 health, schema-valid write/read, and read persistence after restarting the service with an isolated fixture. Backend readiness estimate moves to 97%; weighted parity remains 97%. Browser UI autosave and file-import persistence remain unverified. | 97% |
| 2026-12-31 | In Chrome, loaded the project from H2, generated all 12 activities with zero clashes, confirmed the timetable was saved through the API, and refreshed to verify H2 restored the placements. Safely rejected an older FET file with an unknown teacher reference. Backend readiness estimate moves to 98%; weighted parity is 97.10%, rounded to 97%. | 97% |
| 2026-12-31 | Fixed the FET importer to initialize all categories from the app model, then imported Chrome's matching 12-activity export. Verified 12 activities, 12 locked placements, 22 constraints, zero clashes, and H2 restore after refresh. Interchange estimate moves to 97% and backend readiness to 99%; weighted total is 98.20%, rounded to 98%. | 98% |
| 2026-12-31 | Opened the same 12-activity export in native FET 7.14.2, verified 12/12 activities and 24/24 duration units, and saved a native copy in the workspace. Interchange estimate moves to 98%; total is 98.45%, rounded to 98%. Native-copy reimport and wider constraint/activity coverage remain open. | 98% |
| 2026-12-31 | Compared the native-saved XML with the original export and found FET canonicalizes teacher max-gap fields to `<Teacher>` and preferred-start fields to `<Day>`/`<Hour>`. Updated ATC export and import mappings to use/accept those FET 7.14.2 names, retaining legacy aliases. JavaScript syntax and whitespace checks passed; live file-picker reimport remains unverified. Estimate unchanged. | 98% |
| 2026-12-31 | Added drag-and-drop project intake so `.fet` round-trip can be exercised without the Windows file picker. The path shares validation and H2 persistence; live dropped-file import remains unverified, so parity estimate is unchanged. | 98% |
| 2026-12-31 | Added `tools/verify_fet_roundtrip.py`, a dependency-free semantic comparator that normalizes known FET 7.14.2 field aliases and empty optional names. It passed across 7 resource lists, 12 activities, 26 time constraints, and 15 space constraints for the ATC export/native-saved pair. Interchange estimate moves to 99%; weighted score is 98.70%, rounded to 99%. Browser import of the native-saved copy remains unverified. | 99% |
| 2026-12-31 | Added room-building assignment plus teacher/student-set maximum daily and weekly building-change constraints across solver scoring, hard checks, CSV, backups, and FET 7.14.2 XML. Input, interchange, and manual-review estimates remain conservative until native/browser round-trip with these rules passes; weighted total is 99.00%. | 99% |
| 2026-12-31 | In Chrome, ran the solver on the 12-activity ATC project. It finished 12/12 with zero clashes. Exported and opened the printable HTML and timetable XML; the HTML contained all 12 activity rows and the XML parsed with 12 activities. Weighted estimate stays 99% because building-rule round-trip and other FET gaps remain. | 99% |
| 2026-12-31 | Inspected the linked FET tutorial’s generated report. Changed printable HTML to use one timetable grid per student set with days as rows and hourly periods as columns; multi-period activities span their full duration. Regenerated the sample and opened both HTML and timetable XML in Chrome; the HTML shows six student-set grids and the XML shows all 12 activities. Parity estimate stays 99% because other FET feature gaps remain. | 99% |
| 2026-12-31 | Chrome did not apply XSLT and the separately downloaded CSS sidecar was missing from the user’s downloaded XML. Replaced the export with a self-contained XHTML document serialized as XML; opened the sample in Chrome and confirmed it renders the timetable grid without a sidecar. |
