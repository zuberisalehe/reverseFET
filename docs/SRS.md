# Software Requirements Specification (SRS)

**Product:** ATC Timetable Manager — FET 7.14.2 Simple UI  
**Document version:** 0.80
**Status:** Current implementation baseline  
**Last updated:** 2027-01-03

## Sign-in and role-based access control (0.80)

The system shall present an ATC-branded sign-in page without database-provider status or connection messages. Administrators and teachers shall open the full timetable workspace. Administrators shall create and remove teacher and student accounts. Student accounts shall be assigned to an existing student set and shall receive only that set's published timetable and CSV/XML/print downloads. Student sessions shall be denied access to the full project, project writes, and account-management endpoints. Passwords for created accounts shall be stored as one-way hashes.

## FET 7.14 patch-version imports and fixture checks (0.78)

The importer shall accept FET 7.14.x project files while continuing to generate FET 7.14.2 output. The source version shall be recorded in the import history. A fixture validation tool shall report project structure, activity/resource references, active constraint-type coverage, and multi-resource activity counts without claiming browser solver execution.

## Multi-resource activity support and verification boundary (0.77)

FET activities may contain multiple teacher references and/or multiple student-set references. The application now stores and edits multiple references, accepts pipe-separated CSV values, reads repeated FET resource nodes, writes repeated FET resource nodes, and applies set-aware overlap checks in shared clash paths. The university fixture is FET 7.14.0; static fixture validation found 28 activities, six multi-resource activities, and 38 active constraints across 24 constraint types that appear in the app support list. Browser import/solve/export and a native FET 7.14.2 round-trip for this fixture remain acceptance requirements. The planning estimate is 92% until those checks and broader FET constraint coverage are complete.

## FET teacher daily-span exception addendum (0.75)

The application shall import, solve, validate, back up, and export the FET teacher maximum-span-per-day `Allow_One_Day_Exception_Plus_One` option. It shall allow one teacher day to exceed the configured span by one period and reject additional overages. Users shall edit the flag in the Constraints module or through its CSV template. Existing teacher span rules default to false, and the option is not accepted for student-set span rules.

## Legacy student-set backup compatibility addendum (0.74)

When restoring a project backup, the activity adapter shall accept supported singular and plural student-set field aliases and unwrap a named student-set reference from common object wrappers or a one-item list. Reference matching shall normalize Unicode compatibility forms, hidden formatting characters, and whitespace before case-insensitive comparison. Cloud restore shall reconcile only student sets explicitly referenced by cloud activities or student constraints when they are absent from the cloud roster but present in the saved browser copy; it shall also include missing hierarchy parents and queue the repaired snapshot for persistence. It shall resolve a normalized exact match only when unique, reject still-unmatched references with the activity ID and received value, and preserve the browser copy if restore fails. This fix raises the planning estimate to 76% after deployed cloud restore/save confirmation.

Deployed acceptance evidence: the reported cloud project restored, the provider indicator reported Neon connected, and the UI confirmed the repaired project was saved.

## Database connection and first-save addendum (0.57)

The UI reports database states for checking, local-only use, unavailable service, sign-in required, misconfigured admin access, loading, empty database, saving, saved, and loaded. A healthy database does not imply that the current browser session is authenticated. After sign-in, if the project endpoint returns 404 because Neon has no snapshot yet, the app automatically saves the current browser project as the first shared snapshot. A failed request reports the provider and keeps browser storage available.

## Save diagnostics and transient retry addendum (0.58)

The persistent provider indicator shows a concise state in English or Kiswahili. Save requests include the current same-origin session cookie, retry once after network or gateway errors (502–504), and report the returned HTTP status and safe API error text when a save still fails. Browser backup remains available after failure.

## Browser storage fallback addendum (0.59)

Every project change is written to browser local storage before a Neon request is queued. If the remote save fails, the app keeps using that local project copy and marks the provider status as local fallback. If browser storage also fails, it reports that condition and directs the user to download a project backup. The first-project bootstrap also stores a local copy before attempting its initial cloud save.

## Project-load fallback addendum (0.60)

Project reads include the same-origin session and retry once after network or gateway errors. If the shared project cannot be loaded or validated, the app preserves the current browser project, reports the HTTP status and safe API error when available, and switches to browser storage. A load failure never clears the local project.

## Unavailability range compatibility addendum (0.61)

When loading a project backup, teacher, student-set, and room unavailability rules may omit the start or end hour to represent the beginning or end of the day. The importer normalizes omitted boundaries to the first or final period before validation and use, while still rejecting invalid day indices, reversed ranges, and out-of-calendar boundaries.

## Solver dead-end reuse addendum (0.62)

The CSP fallback stores a bounded set of failed partial placement states during one solve. If the search reaches the same assignment state again, it skips re-exploring that dead end. The cache resets for each generation run and does not change candidate rules, placement legality, or solver limits.

## Solver progress persistence addendum (0.63)

Solver progress redraws update the screen without repeatedly serializing project data or scheduling cloud writes. A normal project edit still saves immediately, and the complete or best partial timetable is persisted when the solver finishes.

## Selected-activity minimum-days addendum (0.64)

Minimum-days-between-activities constraints can target an explicit group of activity IDs as well as all active activities of one subject. The selected-activity form preserves FET's `Consecutive_If_Same_Day` option and is enforced by solver ranking, hard-rule placement checks, manual moves, backup validation, CSV, and FET XML import/export.

## Building-change interval addendum (0.66)

Teacher and student-set maximum building-change constraints can be scoped to a daily hour interval or to that interval across paired real days in Mornings-Afternoons mode. FET import expands global teacher/student forms to individual resources; interval bounds and the specific FET XML type survive CSV, backups, and XML export. The solver, locked timetable validation, and manual moves count room-building transitions among activities in the selected interval.

## Minimum gaps between building changes (0.67)

Teacher and student-set rules can require a minimum number of free periods between two consecutive same-day activities assigned to different buildings. Global FET forms expand to teachers or leaf student sets. The solver applies weighted penalties and compulsory blocking; backup, imported timetable, and manual grid-move checks use the same transition evaluator. CSV and `.fet` export preserve the minimum and target.

## Legacy activity starting-time lists (0.68)

Activity preferred-time slot lists retain whether FET supplied `ConstraintActivityPreferredStartingTimes` or `ConstraintActivityPreferredTimeSlots`. The selected type survives FET XML export, constraints CSV, and validated project backups; both forms use the same solver preference behavior.

## Legacy activity backup migration (0.69)

Project restore normalizes older activity field aliases, numeric-string durations/IDs, boolean or text active flags, and whitespace or unambiguous case differences in resource references before validation. A missing activity tag defaults to `General`, which is added to the activity-tag roster if needed. Unmatched teacher, subject, student-set, tag, or invalid duration fields still produce a specific validation error. A successful cloud migration is queued back to the database.

## Cloud persistence addendum (0.51)

The Vercel Flask API stores the project snapshot in Neon PostgreSQL when `DATABASE_URL` is configured. Project reads and writes require an admin session. Local development without `DATABASE_URL` continues to use H2. The Neon Free plan has storage and compute limits and may scale to zero between requests.

Production verification: the public Vercel app returned HTTP 200, `/api/health` reported Neon PostgreSQL available, and the admin login returned HTTP 200. An authenticated project read returned 404, confirming the database was reachable and did not yet contain a saved project.

## Storage feedback addendum (0.52)

Save/load feedback now names the active provider reported by `/api/health` (for example, Neon or H2) instead of incorrectly labeling all failures as H2. If a cloud project load fails after identifying the provider, the app displays a warning before falling back to browser storage.

## Solver review addendum (0.53)

After solving, the UI reports an ATC modeled soft-rule penalty for the completed or best partial timetable. For complete schedules, a bounded local-polish pass tries legal single-activity moves and keeps moves that reduce the score. Lower values indicate fewer penalties under the modeled rules. The score is an estimate, not FET's native cost function and not a guarantee of equivalent timetable quality; the pass does not globally optimize the schedule.

## Global resource-change constraints addendum (0.54)

The FET importer accepts global teacher and student maximum room-change and building-change constraints for day and week scopes. It expands each rule for every imported teacher and leaf student set, so existing solver, move validation, backup, CSV, and export paths apply the limit. Adding resources later does not automatically extend an imported global rule.

## Global time-constraint import addendum (0.55)

The FET importer also expands global teacher/student maximum gaps, maximum daily hours, maximum consecutive hours, maximum daily span, minimum and maximum days per week, and minimum daily hours to every imported teacher and leaf student set. Existing solver checks and adapters then handle the individual rules. Rules with unsupported FET options still fail import rather than being silently weakened.

## FET weight precision addendum (0.56)

FET constraint weights may be any finite numeric percentage from 0 through 100, including decimal values. `.fet`, CSV, and project backup import preserve those values; the constraint weight control can edit weights in 0.1% increments.

## 1. Purpose

This specification records the requirements and current behavior of the ATC Timetable Manager. It is the product-facing reference for future changes. The application is intended to help an institution maintain timetable input data, generate and adjust a timetable in a browser, and exchange data with CSV and FET 7.14.2 XML files.

## 2. Scope

The browser UI remains one self-contained HTML file. It can run directly in a browser with local storage, or be served by a Python/Flask backend that persists the project in local H2 or cloud Neon PostgreSQL. Cloud project access requires an admin session. The app does not provide multi-user editing or a complete implementation of every FET constraint type.

Printable HTML and timetable XML exports use a FET-style report layout: one timetable grid per student set, weekdays as rows, teaching periods as columns, and each scheduled cell listing the subject, teacher, room, and duration. The XML is self-contained XHTML serialized as XML, so Chrome renders its grid without a companion stylesheet. It also carries namespaced structured activity data. CSV remains a flat activity list.

## 3. Users and operating environment

| User | Main goals |
|---|---|
| Timetable administrator | Maintain institution, calendar, resources, activities, and constraints; generate and review schedules; import and export files. |
| Department or data-entry staff | Prepare module CSV files from downloadable templates and import the completed files. |
| Teacher or student timetable reader | View, print, or download an exported timetable. |

The app requires a modern browser with JavaScript enabled. Local storage is optional. File import and download use browser file APIs. No network connection is required for core application behavior.

## 4. User-visible workflow

```mermaid
flowchart LR
  A[Set institution and calendar] --> B[Import or maintain resources]
  B --> C[Create activities and constraints]
  C --> D[Run client-side solver]
  D --> E{Review result}
  E -->|Complete and clash-free| F[Move or lock lessons]
  E -->|Partial| G[Read diagnostics and revise inputs]
  G --> D
  F --> H[Export CSV, timetable XML, .fet, or print]
  B -. Project backup and restore .-> B
```

## 5. Functional requirements

Status values: **Implemented** means present in the current HTML; **Partial** means present with a documented limitation.

| ID | Requirement | Status |
|---|---|---|
| FR-01 | The app shall run from one HTML file without external frameworks or runtime dependencies. | Implemented |
| FR-02 | The app shall use Crisp Sky Light by default and provide a single toggle between Sky Light and Dark mode. | Implemented |
| FR-03 | The app shall provide English and Kiswahili UI language selection. | Implemented |
| FR-04 | The app shall maintain institution settings, days, hours, subjects, teachers, student sets, rooms, activity tags, activities, constraints, and timetable placements. | Implemented |
| FR-05 | A user shall be able to download CSV templates and import completed CSV files for supported modules. Imports shall validate input and report invalid rows. | Implemented |
| FR-06 | The student CSV template shall support `name,type,parent,count` and represent Year, Group, and Subgroup relationships. | Implemented |
| FR-07 | The app shall import supported FET 7.14.2 projects, including nested Year/Group/Subgroup sets, supported constraints, and eligible locked placements. It shall reject active unsupported constraints instead of silently discarding them. | Chrome export/import passed on the matching 12-activity project; 12 activities, 12 locked placements, and 22 constraints restored with zero clashes. Native FET opened and saved the export with 12/12 activities and 24/24 duration units. The semantic XML checker passed for 7 resource lists, 12 activities, 26 time constraints, and 15 space constraints after normalizing known FET field aliases. Browser import of the native-saved copy and live drop-path testing remain open. Broader FET scope remains open. |
| FR-08 | The solver shall search on the client for placements satisfying modeled compulsory resource, availability, minimum-days, and maximum-gap rules. | Partial: modeled subset only; does not claim complete FET parity. |
| FR-09 | The solver shall present progress, clash count, and actionable diagnostics for unplaced activities. | Implemented: no-domain explanations count time-room candidates excluded by breaks, teacher/student/room unavailability, and room capacity; other failures report schedule clashes or matching active compulsory rules with next-step suggestions. |
| FR-10 | Users shall be able to view timetables by student set, teacher, or room, select a lesson, move it to a free slot, and lock or unlock it. | Implemented |
| FR-11 | The app shall export timetable CSV, timetable XML, printable HTML, and FET 7.14.2 `.fet` XML. | Implemented; timetable XML is an app timetable export, while `.fet` is a FET project file. |
| FR-12 | A complete valid generated schedule shall be represented in the `.fet` project using permanent starting-time and room constraints. | Implemented for supported schedule data. |
| FR-13 | The app shall export and restore a JSON project backup including resources, activities, constraints, timetable, preferences, and student hierarchy. | Implemented |
| FR-14 | When a user deletes a student set, descendants and activities assigned to the deleted sets shall be removed to prevent dangling references. | Implemented |
| FR-15 | When served by the Python backend, the app shall load a saved project at startup and save project changes, including successful file imports, after a short debounce. Local mode uses H2; configured Vercel mode uses Neon PostgreSQL behind an admin session. | Local Chrome/H2 startup, save, and refresh restore were verified. Production Neon health and login were verified; the first authenticated project read returned 404 because no cloud project had been saved at that time. |
| FR-16 | The Python backend shall provide health and project read/write endpoints, validate project-backup JSON, and cap request size. | Implemented |
| FR-17 | The dashboard shall use a workspace layout with persistent sidebar, top bar, overview banner, and summary cards while preserving the existing ATC timetable content and actions. | Implemented |
| FR-18 | Users shall be able to collapse and expand the sidebar; the choice shall persist in the browser. | Implemented |
| FR-19 | The solver and FET XML adapter shall support teacher and student-set maximum hours per day, including student hierarchy scope. | Implemented; latest native FET round-trip still needs validation. |
| FR-20 | The solver and FET adapters shall support student-set unavailable times inherited through the student hierarchy and teacher maximum days per week. | Implemented; native FET round-trip still needs validation. |
| FR-21 | Users shall be able to set maximum consecutive teaching hours for a teacher or student set. The solver, manual timetable moves, CSV/project backup, and FET XML adapter shall preserve and enforce the rule. | Implemented for modeled rules; native FET round-trip still needs validation. |
| FR-22 | Users shall be able to set weighted or compulsory preferred days for activities. | Implemented in the solver, CSV, backup, and FET adapter. |
| FR-23 | Users shall be able to couple activities by same starting day or same starting hour. | Implemented in the solver, manual move checks, CSV, backup, and FET adapter. |
| FR-24 | Users shall be able to limit daily span and set minimum teaching days per week for teachers and student sets. | Implemented for the supported daily/weekly semantics. |
| FR-25 | Users shall be able to set minimum daily hours for student sets, with optional empty days. | Implemented in the solver, CSV, backup, and FET adapter. |
| FR-26 | Users shall be able to limit teacher/student-set room changes per day or week and require selected activities to use the same room when consecutive. | Implemented in solver, manual checks, CSV, backup, and FET XML paths. |
| FR-43 | Storage errors shall identify the active provider so users can distinguish Neon/PostgreSQL failures from local H2 failures; cloud-load fallback to browser storage shall be visible. | Implemented using the provider label returned by `/api/health` and a visible warning on load failure. |
| FR-44 | After solving, users shall see a modeled soft-rule penalty for the resulting timetable, with an explanation of its scope. | Implemented for the completed or best partial schedule; complete schedules also receive bounded legal local polish. The score is explicitly labeled as an ATC estimate and not native FET cost. |
| FR-27 | Room capacities shall be imported from and exported to FET room records, preserved in CSV/backup, and enforced when the solver selects a room. | Implemented; the ATC default is 40 when no room capacity rule exists. |
| FR-42 | Users shall assign rooms to named buildings and limit teacher/student-set building changes per day or week; these rules shall affect solving and manual moves and round-trip through CSV, backup, and FET XML. | Implemented; native/browser round-trip with building rules is still pending. |
| FR-45 | The application shall import FET global teacher/student room-change and building-change day/week constraints and preserve their effect across schedule generation and export. | Implemented by expanding the global rule to the imported resource roster; additional resources added later require explicit rules. |
| FR-46 | The application shall import supported global teacher/student gap, hours, span, and days-per-week constraints and preserve their effect across schedule generation and export. | Implemented by expanding supported global rules to the imported resource roster; unsupported options remain rejected. |
| FR-47 | The application shall preserve finite FET constraint weights from 0% through 100%, including decimal percentages, through supported imports and exports. | Implemented for `.fet`, CSV, and JSON backup; the UI weight control uses 0.1% increments. |
| FR-48 | In FET Mornings-Afternoons mode, users shall be able to limit teacher/student-set maximum span, room changes, and building changes per real day. The app shall preserve and enforce these constraints through solving, manual moves, CSV, project backups, and FET XML. | Implemented for paired pseudo-days; only even day counts are accepted. Native FET round-trip for these tags remains to be verified. |
| FR-49 | In FET Mornings-Afternoons mode, users shall be able to limit teacher/student-set maximum hours and maximum gaps per real day. The teacher maximum-gap one-day-plus-one exception shall remain editable and portable. | Implemented in solver, final/locked validation, manual moves, CSV, backups, and FET XML; native FET round-trip remains to be verified. |
| FR-50 | In FET Mornings-Afternoons mode, users shall be able to limit teacher/student-set building changes within a selected hour interval across each paired real day. The rule shall apply the same hour interval to both half-days, retain chronological transitions, and survive solving, manual moves, CSV, project backup, and FET XML interchange. | Implemented, including global FET scopes and interval-specific maximum validation; native FET save/reimport remains to be verified. |
| FR-51 | In FET Mornings-Afternoons mode, users shall be able to limit consecutive hours for a student set on each real day. The app shall retain the FET XML type through import/export, CSV, project backup, solver checks, and manual timetable moves. | Implemented for paired half-days; the lunch break separates consecutive runs. Native FET save/reimport remains to be verified. |
| FR-52 | Users shall be able to limit daily and consecutive hours for teachers or student sets for activities carrying a selected activity tag. Global teacher/student forms shall expand to individual resources; the selected tag and scope shall persist through FET XML, CSV, backup, solving, validation, and manual timetable moves. | Implemented for teacher and student-set daily and consecutive-hour forms. Native FET save/reimport remains to be verified. |
| FR-28 | Users shall be able to limit the number of distinct rooms used by a selected activity group. | Implemented in solver, manual checks, CSV, backup, and FET XML paths. |
| FR-21 | The solver and FET adapters shall support teacher minimum hours per day with FET's Allow_Empty_Days setting, including CSV import/export. | Implemented for supported activity durations; native FET round-trip still needs validation. |
| FR-22 | The solver and FET adapters shall support exact activity preferred starting times, including soft preferences and hard 100% preferences, in CSV and `.fet` XML. | Implemented; multiple alternative slots per activity are not yet represented. Native FET round-trip still needs validation. |
| FR-23 | The solver and FET adapters shall support one or more preferred rooms for individual activities with soft and hard weights. | Implemented with FET single-room and multi-room forms; native FET round-trip is pending. |
| FR-24 | The application shall import, edit, solve around, and export FET break-time slots as compulsory unavailable periods. | Implemented for day/hour breaks; native FET round-trip is pending. |
| FR-25 | The solver and FET adapters shall support groups of activities that share a starting day and hour, including soft and compulsory weights. | Implemented for activity-ID groups; native FET round-trip is pending. |
| FR-26 | The solver and FET adapters shall support preferred room sets by subject, activity tag, and subject/tag pair, including FET single-room and multi-room constraint forms. | Implemented; native FET round-trip is pending. |
| FR-27 | The solver and FET adapters shall support teacher and student-set home rooms, including FET 7.14 home-room lists and preference weights. | Implemented with student hierarchy inheritance and preferred-room override; native FET round-trip is pending. |
| FR-28 | The solver and FET adapters shall support activity preferred time-slot sets, teacher maximum gaps per day, and student-set maximum days per week. | Implemented for exact activity slot lists and modeled daily/weekly rules; native FET round-trip is pending. |
| FR-29 | Users shall be able to constrain groups of activities to preferred time slots by teacher, student set, subject, activity tag, and optional duration. | Implemented in CSV import/export, weighted solver behavior, backup validation, and FET XML adapters; native FET round-trip is pending. |
| FR-30 | Users shall be able to require activities matching teacher, student-set, subject, or activity-tag filters to end the students' day. | Implemented with weighted solver behavior, CSV import/export, manual move checks, backup validation, and FET XML adapters; native FET round-trip is pending. |
| FR-31 | Users shall be able to require filtered activities to begin students' day or end teachers' day. | Implemented with weighted solver behavior, CSV import/export, manual move checks, backup validation, and FET XML adapters; native FET round-trip is pending. |
| FR-32 | Users shall be able to require filtered activities to begin teachers' day. | Implemented with weighted solver behavior, CSV import/export, manual move checks, backup validation, and FET XML adapters; native FET round-trip is pending. |
| FR-33 | Users shall be able to mark an individual activity to begin or end a student or teacher's day. | Implemented with weighted solver behavior, CSV import/export, manual move checks, backup validation, and FET XML adapters; native FET round-trip is pending. |
| FR-34 | Users shall be able to group two or three activities so they run consecutively on one day. | Implemented with weighted solver scoring, compulsory validation, CSV import/export, manual checks, project backup, and FET XML adapters; native FET round-trip is pending. |
| FR-35 | Users shall be able to require a selected group of activities not to overlap in time. | Implemented with weighted solver scoring, compulsory validation, CSV import/export, manual checks, project backup, and FET XML adapters; native FET round-trip is pending. |
| FR-36 | Users shall be able to cap simultaneous activities from a selected ID group at selected day/hour slots. | Implemented with weighted solver scoring, compulsory validation, CSV import/export, manual checks, project backup, and FET XML adapters; native FET round-trip is pending. |
| FR-37 | Users shall be able to require a minimum number of selected activities simultaneously in selected slots, with optional empty slots. | Implemented with weighted solver scoring, compulsory validation, CSV import/export, manual checks, project backup, and FET XML adapters; native FET round-trip is pending. |
| FR-38 | Users shall be able to require a minimum gap between selected activities on the same day, with an option to allow consecutive placement. | Implemented with weighted solver scoring, compulsory validation, CSV import/export, manual checks, project backup, and FET XML adapters; native FET round-trip is pending. |
| FR-39 | Users shall be able to cap the number of occupied selected day/hour slots across a group of activities. | Implemented with weighted solver scoring, compulsory validation, CSV import/export, manual move checks, project backup, and FET XML adapters; native FET round-trip is pending. |
| FR-40 | Users shall be able to require a group of activities to occupy a minimum number of selected day/hour slots. | Implemented with weighted solver scoring, compulsory validation, CSV import/export, manual move checks, project backup, and FET XML adapters; native FET round-trip is pending. |
| FR-41 | Users shall be able to require selected activities either to overlap for the exact same full duration or to remain separate in time. | Implemented with weighted solver scoring, compulsory validation, CSV import/export, manual move checks, project backup, and FET XML adapters; native FET round-trip is pending. |

## 6. Non-functional requirements

| ID | Requirement | Current interpretation |
|---|---|---|
| NFR-01 | Offline operation | The HTML can run directly without a server. The Python/H2 mode runs locally and needs Python packages plus Java/H2. |
| NFR-02 | Data integrity | Import routines validate data before applying it. FET import fails closed when it finds active unsupported constraints. |
| NFR-03 | Usability | Use a single-page, task-oriented interface with visible solver feedback and no modal pop-ups. |
| NFR-04 | Portability | The HTML file can be copied and opened in a modern browser. The backend is a separate Python project and needs its documented runtime dependencies. |
| NFR-05 | Maintainability | Keep the deliverable self-contained and update this SRS, the SDD, the architecture document, and the documentation change log when behavior or structure changes. |
| NFR-06 | Accessibility | Provide semantic controls and visible keyboard focus where implemented; full accessibility conformance has not been certified. |

## 7. Data and business rules

- An activity couples one teacher, subject, activity tag, student set, and duration.
- A timetable placement assigns an active activity to a day, start hour, and room.
- A resource clash exists when overlapping placements share a teacher, room, or overlapping student sets. A parent Year/Group overlaps its descendants.
- Student hierarchy levels are Year, Group, and Subgroup. A Year may contain Groups; a Group may contain Subgroups.
- Availability rules and teacher/student maximum-gap rules are treated as compulsory in the supported FET export path.
- Soft constraints are not equivalent to all FET soft constraints. Only the implemented categories and scopes are modeled.
- A partial timetable must be reviewed before operational use.

## 8. External interfaces and file formats

| Interface | Purpose |
|---|---|
| Module CSV | Import/export structured module data using the module's downloadable column template. |
| FET `.fet` XML | Import a supported FET 7.14.2 project and export an FET project in the expected XML structure. |
| Timetable XML | Download a timetable-oriented XML representation; this is distinct from a `.fet` project. |
| Project backup JSON | Preserve the complete app project for later restore. |
| Browser print | Print the current timetable view or downloadable printable HTML. |

## 9. Backend requirements

The backend serves the UI and exposes `GET /api/health`, `GET /api/session`, `POST /api/login`, `POST /api/logout`, `GET /api/project`, and `PUT /api/project`. Local H2 stores one current project snapshot in a CLOB; Vercel Neon PostgreSQL stores the same JSON snapshot in one row. UI writes are debounced. Browser storage and downloadable JSON backups remain available when the backend is not active. This is persistence for one shared project snapshot, not normalized multi-user data management.

## 10. Known limitations and acceptance boundary

The app does not currently support every FET activity, time, space, or student constraint. FET files containing an active unsupported constraint are rejected during import. Multi-teacher/multi-subject/multi-student activities and broader FET features are also outside the current app data model. Passing the app's own solver checks does not prove equivalence with the native FET solver. Native FET validation is required for compatibility claims about a specific `.fet` export.

## 10. Traceability and revision record

| Version | Date | Change |
|---|---|---|
| 0.2 | 2026-12-30 | Initial maintained baseline covering the current app, hierarchy-aware student clashes, import/export, solver boundary, and documentation update policy. |
| 0.3 | 2026-12-30 | Added Python/Flask backend requirements, H2 project persistence, API behavior, and local runtime boundary. |
| 0.4 | 2026-12-31 | Updated dashboard layout to the user-provided workspace reference and replaced Mint/Sky theme selection with Sky default plus Dark mode toggle. |
| 0.5 | 2026-12-31 | Added a persistent sidebar collapse control that gives more width to the workspace content. |
| 0.6 | 2026-12-31 | Added teacher/student-set max-hours-per-day constraints to solver, CSV and FET XML paths; added weighted parity tracking. |
| 0.7 | 2026-12-31 | Added student-set unavailable times and teacher maximum days per week to solver, CSV, FET XML, and schedule validation. |
| 0.8 | 2026-12-31 | Added teacher minimum-hours-per-day constraint support with Allow_Empty_Days across solver, CSV, FET XML, and complete schedule checks. |
| 0.9 | 2026-12-31 | Added activity preferred starting times with weight-aware solver handling and FET/CSV/backup mappings. |
| 0.10 | 2026-12-31 | Added activity preferred room constraints with weighted solver and FET/CSV/backup handling. |
| 0.11 | 2026-12-31 | Added compulsory FET break-time slots to solver, timetable moves, CSV, backups, and FET XML. |
| 0.12 | 2026-12-31 | Added same-start-time activity groups to solver, move validation, CSV, backup, and FET XML. |
| 0.13 | 2026-12-31 | Added subject, tag, and subject/tag preferred room rules in solver, CSV, backup, and FET XML. |
| 0.14 | 2026-12-31 | Added teacher and student-set home-room constraints in solver, CSV, backup, and FET XML. |
| 0.15 | 2026-12-31 | Added activity preferred slot sets, teacher max gaps per day, and student-set max days per week. |
| 0.16 | 2026-12-31 | Added teacher and student-set maximum consecutive-hour constraints to solver, timetable editing, CSV, project backup, and FET XML import/export. |
| 0.17 | 2026-12-31 | Added activity preferred days, same-starting-day/hour groups, daily span limits, minimum weekly days, and student-set minimum daily hours. |
| 0.18 | 2026-12-31 | Added daily teacher/student-set room-change limits and same-room-if-consecutive activity groups. |
| 0.19 | 2026-12-31 | Added room capacity preservation and solver checks in FET XML, CSV, and project backup. |
| 0.20 | 2026-12-31 | Added maximum distinct-room count for activity groups and updated the weighted parity estimate to 70%. |
| 0.21 | 2026-12-31 | Added activity preferred-room lists, legacy FET preferred-starting-times list import, and daily/weekly room-change limits; parity estimate is 72%. |
| 0.22 | 2026-12-31 | Added grouped activity preferred time-slot filters across CSV, solver, backup, and FET XML; parity estimate is 75%. |
| 0.23 | 2026-12-31 | Added activities-end-students-day constraints across solver, CSV, backup, manual checks, and FET XML; parity estimate is 77%. |
| 0.24 | 2026-12-31 | Added activities-begin-students-day and activities-end-teachers-day rules across solver, CSV, backup, manual checks, and FET XML; parity estimate is 79%. |
| 0.25 | 2026-12-31 | Added activities-begin-teachers-day support across solver, CSV, backup, manual checks, and FET XML; parity estimate is 80%. |
| 0.26 | 2026-12-31 | Added individual activity begin/end student/teacher day rules alongside grouped filters; parity estimate is 81%. |
| 0.27 | 2026-12-31 | Added two/three activity grouped constraints across solver, CSV, backup, manual checks, and FET XML; parity estimate is 82%. |
| 0.28 | 2026-12-31 | Added selected activity non-overlap constraints across solver, CSV, backup, manual checks, and FET XML; parity estimate is 83%. |
| 0.29 | 2026-12-31 | Added selected activity maximum-simultaneity constraints across solver, CSV, backup, manual checks, and FET XML; parity estimate is 84%. |
| 0.30 | 2026-12-31 | Added selected activity minimum-simultaneity constraints with Allow_Empty_Slots support; parity estimate is 85%. |
| 0.31 | 2026-12-31 | Added minimum activity gap constraints and FET consecutive-if-same-day behavior; parity estimate is 86%. |
| 0.32 | 2026-12-31 | Recorded native FET 7.14.2 baseline schema inspection. App-generated `.fet` round-trip remains unverified. |
| 0.33 | 2026-12-31 | Added maximum and minimum occupied selected-slot rules for activity groups to the solver and file adapters. Estimated parity reached 90%. |
| 0.34 | 2026-12-31 | Added complete-overlap-or-separate activity rules across solver and file adapters. Estimated parity reached 91%. |
| 0.35 | 2026-12-31 | Changed H2 access to a Java JDBC bridge launched by Python/Flask, removing the JPype/JayDeBeApi package requirement. |
| 0.36 | 2026-12-31 | Verified H2-backed project persistence through the Flask API and specified Java 17+ for backend operation. |
| 0.37 | 2026-12-31 | Recorded Flask/H2 bridge restart persistence and corrected interchange scope: unsupported FET constraint families and native round-trip remain open requirements. |
| 0.38 | 2026-12-31 | Recorded native FET opening of an ATC-named project and live UI solver status; native save/reimport, browser autosave, and uncovered FET features remain open. |
| 0.39 | 2026-12-31 | Re-ran the current 14-activity project through the browser solver: all activities placed with zero hard conflicts and the timetable grid rendered. Solver completion estimate rose to 98%; overall weighted parity is 97%. |
| 0.40 | 2026-12-31 | Confirmed the exact current ATC `.fet` export opens in native FET 7.14.2 with all 14 activities and 28 duration units. Native save/reimport, browser autosave/restore, and broad constraint parity remain outstanding; weighted parity remains 97%. |
| 0.41 | 2026-12-31 | Successful CSV, `.fet`, and JSON file imports now invoke the shared project persistence path so local storage and configured H2 receive the committed project; live browser-to-H2 verification remains open. |
| 0.42 | 2026-12-31 | Verified Flask/H2 health, project write/read, and read after restarting the service using an isolated schema-valid fixture. Browser-driven import persistence remains unverified. |
| 0.43 | 2026-12-31 | Verified Chrome startup from H2, a 12/12 zero-clash solve, H2 persistence, and timetable restore after browser refresh. A mismatched older `.fet` file was safely rejected for referencing an unknown teacher; successful UI `.fet` round-trip remains open. |
| 0.44 | 2026-12-31 | Fixed FET import initialization to use the app's complete constraint category catalog. Chrome successfully imported its own matching `.fet` export; 12/12 activities, 12/12 locked placements, and 22 constraints survived H2 save and browser refresh with zero clashes. |
| 0.45 | 2026-12-31 | Verified the matching export in native FET 7.14.2 (12/12 activities, 24/24 duration units) and saved the native copy to the workspace. Native-copy reimport and broad constraint coverage remain open; weighted parity is 98.45%, rounded to 98%. |
| 0.46 | 2026-12-31 | Matched the importer/exporter to FET's native-saved `<Teacher>`, `<Day>`, and `<Hour>` field names while retaining legacy aliases. Syntax and whitespace checks passed; native-file UI reimport remains open. |
| 0.47 | 2026-12-31 | Added drag-and-drop import for `.fet` projects and JSON backups using the existing validated import and persistence path. |
| 0.48 | 2026-12-31 | Added a semantic native FET XML round-trip checker and updated interoperability evidence; browser reimport of the native-saved copy remains open. |
| 0.49 | 2026-12-31 | Improved solver diagnostics with cause counts and practical next steps for activities that cannot be placed. |
| 0.50 | 2026-12-31 | Added room-building assignments and daily/weekly teacher and student-set building-change limits across the solver, CSV, backups, manual moves, and FET XML. |
| 0.52 | 2026-12-31 | Added provider-aware storage failure feedback and clarified Neon project save/restore as unverified until a cloud round-trip is exercised. |
| 0.53 | 2026-12-31 | Added a post-solve modeled soft-rule penalty estimate and documented that it is not native FET cost. |
| 0.54 | 2026-12-31 | Added FET global teacher/student room-change and building-change day/week import support through resource-roster expansion. |
| 0.55 | 2026-12-31 | Added FET global teacher/student gap, hours, span, and days-per-week time-constraint import through resource-roster expansion. |
| 0.56 | 2026-12-31 | Preserved decimal FET constraint weights across XML, CSV, backup validation, and the weight control. |
| 0.57 | 2026-12-31 | Added clear database and sign-in status feedback and automatic first-project save when the shared database is empty. |
| 0.58 | 2026-12-31 | Added bilingual visible save state, same-origin session inclusion, one retry for transient gateway/network failure, and safe HTTP/API error reporting. |
| 0.59 | 2026-12-31 | Made browser-local persistence the immediate fallback on cloud save failure and surfaced when both storage paths fail. |
| 0.60 | 2026-12-31 | Added local fallback and safe diagnostics when the shared Neon project cannot be loaded. |
| 0.61 | 2026-12-31 | Normalized omitted start/end boundaries in saved unavailability rules so valid partial-day rules load correctly. |
| 0.62 | 2026-12-31 | Added a bounded per-run cache of failed partial placement states to the CSP fallback. |
| 0.63 | 2026-12-31 | Separated transient solver progress redraws from project persistence and retained save-on-completion. |
| 0.64 | 2026-12-31 | Added selected-activity minimum-days rules with same-day consecutive behavior across solver, editor, backup, CSV, and FET XML. |
| 0.65 | 2026-12-31 | Preserved FET `ConstraintTwoActivitiesConsecutive` as a distinct XML type through CSV and FET import/export, and ignored inactive grouped rules during locked-placement validation. |
| 0.66 | 2026-12-31 | Added per-day hour-interval maximum building changes for teachers and student sets across FET XML, CSV, backup, solver, and timetable checks. |
| 0.67 | 2027-01-02 | Added minimum gaps between building changes for teachers and student sets through solver and FET/CSV adapters. |
| 0.68 | 2027-01-02 | Preserved the legacy FET activity preferred starting-times list type through CSV, backup, and XML export. |
| 0.69 | 2027-01-02 | Added compatible activity normalization for legacy cloud/project backups and queued successful cloud migrations for persistence. |
| 0.70 | 2027-01-03 | Added paired real-day maximum span, room-change, and building-change support for Mornings-Afternoons across solver and interchange paths; planning estimate is 81%. |
| 0.71 | 2027-01-03 | Added paired real-day maximum hours and gaps, including the teacher gap exception, across solver and file adapters; planning estimate is 85%. |
| 0.72 | 2027-01-03 | Added real-day interval-scoped teacher/student-set building-change rules across solver, validation, manual moves, CSV, backup, and FET XML; planning estimate is 88%. |
| 0.73 | 2027-01-03 | Added student-set real-day maximum consecutive hours through FET XML, CSV, backup, and solver/manual checks; planning estimate is 90%. |
| 0.74 | 2027-01-03 | Added teacher and student-set daily maximum hours by activity tag across FET XML, CSV, backup, solver, and manual validation; planning estimate is 92%. |
| 0.75 | 2027-01-03 | Added teacher and student-set consecutive-hour caps by activity tag across FET XML, CSV, backup, solver, and manual validation; weighted planning estimate rounds to 95%. |

Related documents: [Software Design Description](SDD.md), [System Architecture](SYSTEM_ARCHITECTURE.md), [FET Parity Tracker](FET_PARITY_TRACKER.md), [Documentation Change Log](DOCUMENTATION_CHANGELOG.md).

## Fixture verification status (0.79)
The application shall preserve imported FET constraint values, including non-100% maximum-gap weights, and recognize both preferred-day/hour element aliases used by FET 7.14.x. Browser verification on the 28-activity university fixture currently confirms import only; the solver must still place all activities under the full imported hard-rule set before this acceptance criterion is met.

