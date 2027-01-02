# FET 7.14.2 Parity Tracker

**Snapshot date:** 2027-01-03
**Chrome fixture E2E (2027-01-03):** The full university project imports in Chrome, including weighted maximum-gap rules and current FET preferred-slot field names. Under all imported constraints, the app placed 19/28 and did not produce timetable exports. With a diagnostic subset of room-preference/building rules and same-start disabled, it produced 28/28, zero clashes, and valid FET project XML, timetable XML, CSV, and printable HTML. This diagnostic does not establish equivalent solving under the full rule set.
**Current estimated parity:** **92%**
**Previous estimate:** 76% (99% was an earlier overestimate of full FET compatibility)

**Solver improvement note:** Complete schedules now receive a bounded local-polish pass over unlocked activities. It preserves the app's modeled hard rules and keeps only moves that lower ATC's modeled soft-penalty estimate. This does not change the 71% planning estimate: it neither expands FET constraint coverage nor demonstrates equivalent optimization quality.

**Interchange improvement note:** FET global teacher/student max room-change and building-change constraints for day/week scopes are now recognized and expanded against the imported resource roster. The parity estimate remains 71% until a native FET fixture is imported, exported, opened/saved by FET 7.14.2, and compared semantically.

**Patch-version and fixture validation update (2027-01-03):** The university fixture declares FET 7.14.0, while the app previously rejected every version except 7.14.2 at the root check. Import now accepts 7.14.x and continues to export 7.14.2. A repeatable static validator passed: 28 activities, 4 multi-teacher activities, 2 multi-student-set activities, 38 active constraints, and 24 active constraint types all named both in the support allowlist and importer source. Chrome E2E now imports all 28 activities and 38 constraints. A strict solve stopped at 19/28; disabling selected room-preference/building rules plus same-start allowed 28/28, so this is evidence of an unresolved solver/constraint interaction, not a passing full-fixture solve. FET native round-trip remains open; parity stays at 92%.

**Multi-resource implementation update (2027-01-03):** Activity teacher and student-set values now retain multiple references; the Activities editor has multi-select controls; CSV import accepts ` | ` separated references; the FET adapter reads and writes repeated `<Teacher>` and `<Students>` nodes. Shared overlap checks now include multi-resource teacher/student clashes, teacher availability, capacity union, and modeled teacher constraint paths. JavaScript syntax passed, eight focused helper/import/export checks passed, and Chrome showed both multi-select controls. The 28-activity fixture passed static XML/reference/type-name checks, but was not imported and solved in the browser; native FET save/reimport remains unverified. The weighted planning estimate is 92%, not a compatibility certificate.

**Global time-rule note:** Supported global FET teacher/student max gaps, hours, span, min/max days, and minimum daily hours now use the same roster expansion path. Teacher rules expand to all teachers and student rules to leaf sets. The weighted estimate stays at 71% until these families pass the native 7.14.2 round-trip fixture.

**Weight precision note:** Supported `.fet` weights now accept decimal percentages and pass them through CSV and project backups. This closes a known import incompatibility; the parity estimate remains 71% until a native FET fixture verifies the combined import/export path.

**Selected min-days note:** FET minimum-days rules now retain explicit activity-ID scope and `Consecutive_If_Same_Day` behavior through import, solving, manual moves, backup, CSV, and export. The estimate increased only modestly because the broader native 7.14.2 round-trip and solver-quality evidence remain outstanding.

**Consecutive-pair note:** `ConstraintTwoActivitiesConsecutive` now keeps its exact FET XML tag through `.fet` import/export and the constraints CSV `xml_type` field. Its activities use the existing grouped-block solver and move checks. This is a narrow interoperability addition; it does not justify another percentage increase without native FET round-trip evidence.

**Building-interval note:** Teacher/student-set maximum building changes can target a daily hour interval or the same interval across paired real days. FET global scopes expand to the resource roster; interval boundaries and XML types are preserved by CSV, backup, solver, manual-move checks, and XML adapters.

**Minimum-building-gap note:** Teacher/student-set minimum gap rules now count the free periods between consecutive same-day activities when they change buildings. Global XML variants expand to each teacher or leaf student set, and solver, backup, move, CSV, and XML paths share the rule. The total estimate is now 74%; real-day building constraints and native FET round-trip validation remain open.

**Preferred-time list note:** Activity-specific FET alternative starting-time lists now preserve their legacy or newer XML tag through import/export and constraints CSV. Both tags use the same slot validation and solver logic; the total estimate is now 75%.

**Project restore note:** The reported cloud project restored after normalizing student-set references and reconciling referenced roster entries from the browser copy. The deployed UI confirmed Neon connected and the repaired project saved. The weighted estimate rises to 76%; solver coverage and native FET round-trip gaps remain unchanged.

**Teacher span exception note:** FET's teacher daily maximum-span exception is imported, enforced across solver, validation, backup and move paths, preserved in CSV, and exported as its FET XML boolean. The interchange component rises to 82%; the total estimate is 77% while native round-trip and other constraint gaps remain.

**Mornings-Afternoons real-day note:** Teacher/student-set maximum span, room changes, and building changes accept paired FET half-days as one real day. The solver, full-schedule and locked-placement checks, manual moves, backup validation, CSV, and FET XML adapters use that pairing; import rejects real-day rules unless the mode is Mornings-Afternoons with an even day count. The parity planning estimate rises to 81%; native FET save/reimport and broader solver-quality evidence remain outstanding.

**Real-day workload note:** Teacher/student-set maximum hours and maximum gaps now also support paired real days. The solver and final validation count each half-day's occupied hours/gaps under the shared real-day allowance, and teacher one-day-plus-one gap exceptions are preserved through the editor, CSV, backup, and XML. Native FET save/reimport for the added real-day tags is still outstanding.

**Real-day continuous-hours note:** FET's student-set maximum continuous-hours real-day constraint now imports and exports in Mornings-Afternoons mode and retains its XML type in CSV and project backups. The existing consecutive-run evaluator applies the same maximum independently to each half-day, as real-day grouping does not bridge the morning/afternoon break. The weighted planning estimate is 90%; native FET round-trip for the newly supported tags remains to be verified.

**Activity-tag workload note:** Teacher and student-set maximum daily and consecutive hours can now be scoped to an activity tag, including global FET teacher/student forms expanded to individual resources. The same rule scope reaches CSV, `.fet` import/export, solver placement, schedule/locked-placement validation, manual moves, and backup restore. The weighted planning estimate is 94.70%, rounded to 95%; native FET round-trip for these tag-specific forms remains outstanding.

## How the percentage is estimated

The percentage is a planning estimate, not a compatibility certificate. It is a weighted score over user-visible areas needed to replace FET for common timetable work. Each area is rated against FET 7.14.2, then multiplied by its weight. The estimate must be revised when a capability is implemented and verified, or when a gap is discovered.

| Area | Weight | Current completion estimate | Weighted points | Evidence / limit |
|---|---:|---:|---:|---|
| Input model and data-entry modules | 20% | 94% | 18.8 | Activities retain multiple teachers and student sets; CSV accepts pipe-separated references and the editor exposes multi-select controls. Static validation passed for all 28 sample activities. |
| Solver and constraint behavior | 30% | 92% | 27.6 | Shared clash/availability, capacity, and modeled teacher constraint paths handle reference sets. Full solver execution on the multi-resource FET sample and equivalent FET quality remain unverified. |
| FET 7.14.2 project interchange | 25% | 94% | 23.5 | Adapter accepts 7.14.x roots and reads/writes repeated teacher/student nodes; static validation found all 24 active sample constraint types in the allowlist. Browser import/export round-trip, native FET save/reimport, and broader rule-family semantics remain open. |
| Manual timetable review and outputs | 15% | 92% | 13.8 | Activities editor offers multi-select for both resource lists; grid moves and printable outputs use set-aware clash checks. Full multi-resource sample review remains unverified. |
| Backend and operational readiness | 10% | 85% | 8.5 | Neon health/login, repaired cloud restore, automatic save confirmation, Git connection, and local H2 persistence have browser evidence. Broader persistence and operational checks remain open. |
| **Total** | **100%** |  | **92.20% → 92%** | Planning estimate rounded to the nearest whole percent. It is not a compatibility certificate or a solver benchmark. |

## Constraint support snapshot

The app currently models the following FET constraint families, with the stated scope:

- Basic compulsory time and space.
- Teacher and room not-available times.
- Student-set not-available times, inherited by child groups and subgroups.
- Teacher maximum gaps per week.
- Teacher maximum gaps per day and week.
- Student-set maximum gaps per day and week.
- Teacher and student-set maximum gaps per paired real day in Mornings-Afternoons mode, with the teacher one-day-plus-one exception.
- Teacher and student-set maximum hours per day.
- Teacher and student-set maximum hours per paired real day in Mornings-Afternoons mode.
- Teacher and student-set maximum hours per day for activities carrying a selected activity tag, including global teacher/student XML variants expanded to per-resource rules.
- Teacher and student-set maximum consecutive hours for activities carrying a selected activity tag, including global teacher/student XML variants expanded to per-resource rules.
- Student-set maximum consecutive hours, including FET's paired real-day `ConstraintStudentsSetMaxHoursContinuouslyRealDays` form in Mornings-Afternoons mode. Each half-day's consecutive run is evaluated separately; the midday break is not treated as continuous teaching time.
- Teacher maximum days per week.
- Student-set maximum days per week.
- Teacher and student-set maximum hours continuously, with hierarchy-aware student scope.
- Teacher minimum hours per day, including the `Allow_Empty_Days` option.
- Minimum days between activities, subject-scoped or selected-activity-ID-scoped, including `Consecutive_If_Same_Day` for selected groups.
- Activity preferred starting time as an exact non-permanent preference and permanently locked placement.
- Activity preferred starting-time slot sets, preserving legacy and current FET XML list forms.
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
- Teacher maximum daily span with FET's optional single-day `+1` exception; student-set maximum span remains without this teacher-only option.
- Teacher and student-set maximum room changes per day, paired real day, or week and same-room-if-consecutive activity groups. Global FET teacher/student room-change constraints are expanded to the imported resource roster.
- Room-to-building assignments plus teacher and student-set maximum building changes per day, paired real day, or week. Building-change rules count a transition between consecutive scheduled activities when their room building names differ; rooms without a building use the empty building value. Global FET teacher/student building-change constraints are expanded to the imported resource roster.
- Teacher and student-set maximum building changes within a daily hour interval or that interval across paired real days, including global FET forms expanded to per-resource rules. The interval selects the same hour range in each half-day; transitions are counted chronologically across both halves.
- Teacher and student-set maximum span per day or paired real day, with the FET teacher one-day-plus-one exception preserved.
- Teacher and student-set minimum gaps between building changes, including global FET forms expanded to per-resource rules. Gaps count empty periods between successive same-day classes when the building changes.
- Room capacities are imported/exported through FET room records and enforced by solver candidate generation.
- Activity groups can cap the number of distinct rooms their members occupy.

Important active FET constraint types still outside the app model include many activity shapes and time/space constraint families.

The downloaded university FET sample declares version 7.14.0. Its XML and activity references pass the fixture validator, and all 24 active constraint type names appear in the app's allowlist. The app now accepts 7.14.x roots and exports 7.14.2. Browser import, solve, and output checks are still needed to establish whether each active rule's field representation maps correctly. The importer continues to reject any other active unsupported rule rather than silently discarding it. Native FET 7.14.2 was used previously to create/save an Official-mode baseline at [native-fet-sample.fet](../native-fet-sample.fet); this confirms only the baseline file schema and is not a round-trip of the university sample.

## Next work items

| Priority | Work item | Completion evidence |
|---:|---|---|
| 1 | Verify native FET 7.14.2 round-trip for real-day interval and activity-tag hour constraints. | Open and save a representative ATC export in FET, reimport it into ATC, and compare resources, constraint tags/values, activities, and placements. |
| 2 | Verify Python/H2 runtime and persistence on the target PC. | Start backend, verify health/read/write/restart using a real project. |
| 3 | Complete student activity grouping and remaining common constraint types. | Groups and rules retain scope through CSV, backup, solve, and FET interchange. |

## Change history

| 2026-12-31 | Recalibrated the weighted estimate because the prior 99% score conflicted with documented unsupported FET constraints and unverified native-saved-project import. | 71% |
| 2026-12-31 | Added selected-activity minimum-days scope with solver, manual move, backup, CSV, and `.fet` support; kept the native round-trip limitation. | 72% |
| 2026-12-31 | Preserved the `ConstraintTwoActivitiesConsecutive` XML type through `.fet` and constraints CSV, and fixed inactive grouped-rule validation. | 72% |
| 2026-12-31 | Added teacher/student-set maximum building changes per daily hour interval across solver and FET/CSV adapters. | 73% |
| 2027-01-02 | Added teacher/student-set minimum gaps between building changes with solver, backup, move, CSV, and FET XML support. | 74% |
| 2027-01-02 | Preserved the legacy activity preferred starting-times list type through FET XML and constraints CSV. | 75% |
| 2027-01-02 | Repaired Activity 201's student-set reference from the saved browser roster; the deployed UI confirmed Neon connected and the repaired project saved. | 76% |
| 2027-01-02 | Added FET teacher maximum-span one-day-plus-one exception through solver, backup, CSV, validation, and XML adapters. | 77% |
| 2027-01-03 | Added paired Mornings-Afternoons real-day maximum span, room changes, and building changes across solver, CSV, backup validation, manual moves, and FET XML. Raised the planning estimate to 81%; native round-trip for the new real-day forms remains outstanding. | 81% |
| 2027-01-03 | Added paired real-day maximum hours and maximum gaps for teachers/student sets, including the teacher one-day-plus-one exception. Updated weighted planning estimate to 85%; native round-trip for the new real-day forms remains outstanding. | 85% |
| 2027-01-03 | Added paired real-day interval-scoped maximum building changes through solver, CSV, backups, manual moves, and FET XML, including global-scope expansion and interval-specific limit validation. Updated weighted planning estimate to 88%; native FET round-trip for these tags remains outstanding. | 88% |
| 2027-01-03 | Added student-set maximum continuous hours per paired real day with FET XML type preservation, CSV, backup validation, and the existing solver/manual consecutive-run checks. Weighted planning estimate is 89.95%, rounded to 90%; native FET round-trip remains outstanding. | 90% |
| 2027-01-03 | Added teacher and student-set daily maximum hours scoped by activity tag, including FET global scopes and solver, manual, backup, CSV, and XML handling. | 92% |
| 2027-01-03 | Added teacher and student-set maximum consecutive hours scoped by activity tag through FET XML, CSV, backup, solver, and manual validation. Weighted estimate is 94.70%, rounded to 95%; native FET round-trip remains outstanding. | 95% |
| 2027-01-03 | Accepted FET 7.14.x imports with source-version logging and added a fixture validator. It passed structural/reference/type-name checks on the 7.14.0 university fixture (28 activities, 38 active constraints, 24 active types). Browser solve/export and full native FET 7.14.2 round-trip remain open; weighted estimate stays 92%. | 92% |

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
| 2027-01-03 | Inspected `full-university-ingestion.fet` read-only and found six multi-teacher/multi-student activities. Added list-aware activity representation, editor controls, CSV parsing, repeated FET XML nodes, and shared resource overlap checks. JavaScript syntax, eight focused helper/import/export checks, and Chrome editor rendering passed; full sample import/solve/export and native FET round-trip remain unverified. Weighted estimate: 92.20%, rounded to 92%. | 92% |
| 2026-12-31 | Chrome did not apply XSLT and the separately downloaded CSS sidecar was missing from the user’s downloaded XML. Replaced the export with a self-contained XHTML document serialized as XML; opened the sample in Chrome and confirmed it renders the timetable grid without a sidecar. |

