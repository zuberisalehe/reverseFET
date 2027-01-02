# Documentation Change Log and Update Policy

## 2027-01-03 — Accept FET 7.14.x imports and validate fixture shape

- Accept FET 7.14.x project versions and retain the source version in import history; keep generated XML at FET 7.14.2.
- Add `tools/validate_fet_fixture.ps1`; it passed on the downloaded 7.14.0 university fixture with 28 activities, six multi-resource activities, 38 active constraints, and 24 active constraint types named in both the importer allowlist and adapter code.
- Browser import, solve, output round-trip, and native FET verification of this fixture remain open; keep parity at 92%.
- Update the SRS, SDD, architecture, and parity tracker.

## 2027-01-03 — Add multi-resource activity support

- Preserve multiple teacher/student-set references in activities, CSV, and repeated FET XML nodes; add multi-select activity editor controls.
- Use set-aware overlap and student-capacity checks in shared solver, availability, validation, and grid paths.
- Verify JavaScript syntax, eight focused helper/import/export checks, and the Chrome editor controls. Keep full sample import/solve/export and native FET round-trip open; update weighted planning estimate to 92%.
- Update SRS, SDD, architecture diagram, and parity tracker.

## 2027-01-03 — Record multi-resource activity gap

- Inspect the full university FET sample and identify six activities with multiple teacher and/or student-set nodes rejected by the importer.
- Update SRS, SDD, system architecture diagram, and parity tracker with the input, solver, UI, CSV, backup, and XML impact.
- Recalculate the evidence-based planning estimate from 95% to 90%; native FET/backend verification remains unavailable in this PC session.

## 2027-01-03 — Add real-day interval building-change constraints

- Extend teacher and student-set building-change limits to hour intervals across paired Mornings-Afternoons days.
- Carry the interval and FET XML type through CSV, project backup, solver checks, manual moves, and XML interchange.
- Update SRS, SDD, system architecture, and parity tracker; set the weighted planning estimate to 88% pending native FET round-trip verification.

## 2027-01-03 — Add student-set continuous-hours real-day rule

- Support FET's student-set maximum consecutive-hours-per-real-day rule in paired Mornings-Afternoons mode.
- Preserve the FET XML type and real-day scope through file import/export, constraints CSV, project backups, and solver/manual checks.
- Update requirements and architecture documents; weighted planning estimate rounds to 90%, with native FET round-trip still outstanding.

## 2027-01-03 — Add activity-tag daily hour limits

- Add teacher and student-set daily hour limits scoped to activities carrying a selected activity tag.
- Expand global FET teacher/student forms to resource-specific rules and preserve the tag through CSV, backups, solver, manual checks, and FET XML.
- Update requirements and architecture documents; weighted planning estimate moves to 92% pending native FET round-trip verification.

## 2027-01-03 — Add activity-tag consecutive-hour limits

- Add teacher and student-set maximum consecutive hours scoped to an activity tag.
- Preserve the rule through global and individual FET XML forms, CSV, backups, solver scoring, timetable validation, and manual moves.
- Update the SRS, SDD, architecture, and parity tracker; weighted planning estimate is 94.70%, rounded to 95%, pending native FET round-trip verification.

## 2027-01-03 — Align real-day interval documentation

- Remove stale statements that said real-day building-change intervals were unsupported.
- Move the next verification item to native FET round-trip checks for the new real-day and activity-tag constraint forms.

## 2027-01-03 — Extend real-day workload limits

- Add Mornings-Afternoons teacher/student-set maximum hours and maximum gaps per real day.
- Preserve the teacher one-real-day-plus-one gap exception through solver enforcement, editor, CSV, project backups, and FET XML; validate final schedules, imports, and manual moves.
- Update SRS, SDD, architecture, and parity tracker. Weighted planning estimate moves from 81% to 85%; native FET round-trip for these forms remains outstanding.

## 2027-01-03 — Add Mornings-Afternoons real-day limits

- Treat paired FET morning/afternoon pseudo-days as one real day for teacher and student-set maximum span, room-change, and building-change limits.
- Keep the scope through solver placement, complete and locked schedule validation, manual grid moves, CSV, project backup, and FET XML import/export; reject incompatible mode/day-count combinations.
- Update SRS, SDD, architecture, and parity tracker. Planning estimate moves from 77% to 81%; native FET round-trip for these real-day tags remains outstanding.

## 2027-01-02 — Support the teacher max-span one-day exception

- Import/export FET `Allow_One_Day_Exception_Plus_One` and preserve it in the constraints CSV and project backup.
- Apply the single extra-period allowance in solver scoring, full schedule and locked-placement validation, backup restore, and manual moves.
- Add a bilingual checkbox to the Constraints editor so users can change the option without editing CSV.
- Updated SRS, SDD, architecture, and parity tracker; estimated parity moves to 77% pending broader native FET round-trip evidence.

## 2027-01-02 — Repair and verify cloud student-set restore

- Normalize legacy student-set aliases and hidden Unicode/whitespace before matching references.
- Merge only referenced student sets missing from the cloud roster from the saved browser project, including missing hierarchy parents and metadata; retain strict validation and local fallback.
- Verified on the public deployment: Neon connected and confirmed the repaired project saved. Updated SRS, SDD, architecture, and parity tracker; estimate increased to 76%.

## 2027-01-02 — Normalize legacy activity data on project restore

- Migrate old activity field aliases, duration/ID strings, active booleans/text, whitespace, and unique case-insensitive resource matches before validation.
- Default a missing activity tag to `General`; keep unmatched resources rejected with field-specific feedback.
- Queue a backend save when cloud restore canonicalizes activity records; updated SRS, SDD, and system architecture. Kept parity at 75% pending confirmation against the affected cloud snapshot.

## 2027-01-02 — Preserve activity preferred-time list format

- Preserve `ConstraintActivityPreferredStartingTimes` separately from `ConstraintActivityPreferredTimeSlots` when importing and exporting `.fet` files.
- Carry the selected tag through constraints CSV and validated project backups while using the same solver slot rules.
- Updated the SRS, SDD, architecture, and parity estimate from 74% to 75%.

## 2027-01-02 — Add minimum gaps between building changes

- Add teacher and student-set rules with global FET import expansion and per-resource FET export.
- Apply the minimum free-period distance in solver scoring, compulsory checks, backup validation, and manual grid moves.
- Keep CSV and `.fet` project paths aligned and update SRS, SDD, architecture, and parity estimate from 73% to 74%.

## 2026-12-31 — Add interval-scoped building-change rules

- Import and export FET teacher and student-set maximum building changes per day in an hour interval, including expanded global scopes.
- Enforce the same hour bounds in solver scoring, complete timetable checks, backup validation, and manual moves; preserve the interval through CSV and backups.
- Keep real-day interval forms unsupported until the calendar represents morning/afternoon day pairs.
- Updated the SRS, SDD, system architecture, and parity estimate from 72% to 73%.

## 2026-12-31 — Preserve FET consecutive-pair constraints

- Import and export `ConstraintTwoActivitiesConsecutive` without converting it to a generic grouped rule.
- Preserve its XML type through the constraints CSV `xml_type` column and validated backups; retain grouped behavior in the solver and move checks.
- Correct locked-placement validation to ignore inactive grouped rules.
- Updated the SRS, SDD, architecture, and parity tracker; kept the overall estimate at 72% because native round-trip evidence is still outstanding.

## 2026-12-31 — Selected-activity minimum-days constraints

- Preserve FET minimum-days rules that apply to a selected activity group instead of only a full subject set.
- Model `Consecutive_If_Same_Day` in solver scoring, hard checks, manual moves, backup validation, CSV, and `.fet` interchange.
- Updated SRS, SDD, architecture, and the parity tracker; kept native FET round-trip as outstanding evidence.

## 2026-12-31 — Avoid storage writes during solver progress

- Let progress and elapsed-time redraws update the solver screen without serializing the full project on each tick.
- Keep project persistence for normal edits and save the completed or best partial timetable when generation finishes.
- Updated the SRS, SDD, and architecture notes; did not revise parity without measured comparisons.

## 2026-12-31 — Reuse failed solver states

- Add a bounded per-solve cache to skip CSP fallback states that have already been exhausted.
- Reset it for every generation run and cap memory by clearing at 60,000 entries.
- Keep parity estimates unchanged until representative timing and solve-quality comparisons are available; update the SRS, SDD, and architecture.

## 2026-12-31 — Unavailability-rule load compatibility

- Normalize omitted start/end periods in teacher, student, and room unavailable-time project rules to the calendar boundaries.
- Retain strict validation for invalid day indexes and explicit out-of-range or reversed time ranges.
- Documented the import normalization in the SRS, SDD, and system architecture.

## 2026-12-31 — Local fallback on Neon project-load failure

- Added same-origin credentials and one retry for transient shared-project read failures.
- Preserve the current project in browser storage if Neon cannot load or validate its snapshot, and show the HTTP/API reason when available.
- Updated the SRS, SDD, and system architecture with the read-fallback path.

## 2026-12-31 — Local-first persistence on Neon failure

- Save each project change to browser local storage before sending the Neon request.
- Keep the local copy active on cloud failure and show whether browser storage succeeded; direct the user to a downloadable backup if both paths fail.
- Save the initial shared-project candidate locally before the first Neon upload and document the flow in the SRS, SDD, and architecture.

## 2026-12-31 — Public Neon save diagnostics

- Kept the provider and compact save state visible in the top bar in English or Kiswahili.
- Included the same-origin admin session on save and retried one time for network or gateway failures.
- Displayed the HTTP status and safe API error without exposing server-side database details; updated the SRS, SDD, and architecture notes.

## 2026-12-31 — Database status and first-project bootstrap

- Added bilingual feedback that distinguishes database health, admin sign-in, empty project state, and save/load outcomes.
- When an authenticated project read finds an empty database, the UI now saves its current browser project as the first shared snapshot.
- Updated the SRS, SDD, and architecture document with the status model and the health → session → project → first-save flow.

## 2026-12-31 — FET constraint weight precision

- Changed `.fet`, constraint CSV, and backup validation to accept any finite 0–100 weight, including decimals.
- Updated the UI weight slider to 0.1% increments so imported decimal values are not rounded by an edit.
- Kept hard-constraint semantics anchored at exactly 100% and documented the precision behavior in the SRS, SDD, and architecture record.

## 2026-12-31 — Global FET time constraints

- Added import handling for global teacher/student maximum gaps, daily hours, consecutive hours, daily span, minimum/maximum workdays, and minimum daily hours.
- Expanded each supported global constraint to the imported teacher or student-set roster and carried weights and `Allow_Empty_Days` into existing rule logic.
- Kept unsupported FET option variants fail-closed and documented that future roster additions need their own rules.

## 2026-12-31 — Global FET room/building change constraints

- Added import handling for global teacher and student maximum room-change and building-change constraints with daily or weekly scope.
- Expanded each imported global rule to the current teacher/student-set roster so solver, CSV, backup, manual validation, and FET export share the existing per-resource behavior.
- Documented that resources added later do not inherit the original global constraint automatically and that FET export uses equivalent individual constraints.
- Kept the parity percentage unchanged until an all-constraints native FET fixture round-trip is exercised.

## 2026-12-31 — Post-solve quality review

- Added a bounded local-polish stage that tries legal single-activity moves and retains improvements to the modeled soft-rule score.
- Added the final modeled penalty and accepted polish-pass count to solver completion messages; partial schedules remain review-only.
- Labeled the score as an ATC estimate, clarified that lower is better, and documented that it is not FET's native cost or a globally optimized result.
- Updated the SRS, SDD, and architecture flow; retained the existing parity estimate because this improvement does not add constraint coverage or establish native FET solver equivalence.

## 2026-12-31 — Provider-aware persistence feedback

- Removed H2-only wording from shared save/load failure messages; they now display the active provider name reported by the backend.
- Added a visible warning when a known cloud provider cannot load the project and the UI falls back to browser storage.
- Updated the SRS, SDD, and system architecture to distinguish local H2 from Vercel Neon persistence and record the current cloud verification boundary.
- Revised the parity estimate to reflect the documented unsupported FET constraint families and incomplete native-saved-project browser import verification.

## 2026-12-31 — Neon free cloud database preparation

- Added a Vercel Flask/Python runtime entrypoint and a Neon PostgreSQL storage adapter, while retaining H2 for local development.
- Added an admin sign-in gate backed by an HttpOnly signed session; cloud reads and writes fail closed if server secrets are absent.
- Documented Neon Free storage/compute limits and server-side environment setup.

## 2026-12-31 — Neon production connection verified

- Provisioned the Vercel Neon Free resource and connected its environment variables to the production project.
- Verified the deployed Flask app, Neon health response, and admin login; the authenticated project read returned 404 because the database has no saved project yet.
- Kept the generated admin password in Vercel Production and out of Git.

## 2026-12-31 — FET-style printable timetable grid

- Updated printable HTML output to show one timetable per student set, with weekdays in rows and teaching periods in columns; each lesson cell includes its subject, teacher, room, and duration where applicable.
- Made the XML export a self-contained XHTML document serialized as XML, with the same student-set grids and namespaced source activity records. Chrome renders it without a stylesheet sidecar.
- Kept CSV as an activity-oriented export.
- Updated the SRS, SDD, and system architecture descriptions to match the output behavior.

This folder contains the maintained product documents for the ATC Timetable Manager.

| Document | Purpose |
|---|---|
| [SRS.md](SRS.md) | User-facing scope, requirements, status, interfaces, and limitations. |
| [SDD.md](SDD.md) | Detailed implementation and data design. |
| [SYSTEM_ARCHITECTURE.md](SYSTEM_ARCHITECTURE.md) | Component, deployment, and data-flow architecture diagrams. |
| [FET_PARITY_TRACKER.md](FET_PARITY_TRACKER.md) | Weighted parity estimate, supported constraint scope, remaining gaps, and next work items. |

## Update policy

For every software edit that changes user behavior, data shape, validation, file format, solver behavior, deployment boundary, or UI flow:

1. Update the SRS requirement and implementation status when product behavior or scope changes.
2. Update the SDD when state, algorithms, validation, persistence, or format behavior changes.
3. Update architecture diagrams or component descriptions when responsibilities or data flows change.
4. Add a dated entry below describing the code change and documents updated.
5. Record checks actually performed. Keep unsupported or unverified behavior marked as partial or limited.

Small visual-only edits still require updating this log and the relevant SRS/SDD description if interaction or user-visible behavior changes. Documentation changes should be made in the same work session as the related code edit.

## Change history

| Date | Software change | Documents updated | Checks / notes |
|---|---|---|---|
| 2026-12-30 | Established the documentation baseline. Current app includes nested Year/Group/Subgroup import/export, hierarchy-aware clashes, student CSV hierarchy columns, day/week student max-gap rules, and project backup persistence. | SRS 0.2, SDD 0.2, System Architecture 0.2 | JavaScript syntax checked with Node. FET sample hierarchy XML parsed (4 years, 6 groups, 8 subgroups). Native FET verification of the latest hierarchy export remains outstanding. |
| 2026-12-30 | Added Python/Flask local backend with H2 project persistence, same-origin API, browser startup restore, and debounced autosave. The user-provided dashboard reference could not resolve DNS in this environment; the existing dashboard layout was kept pending a screenshot or accessible reference. | SRS 0.3, SDD 0.3, System Architecture 0.3 | JavaScript and Python syntax checks performed. H2 JDBC smoke check could not be completed after switching to Python because JPype/JayDeBeApi are not installed and package index DNS is unavailable here. |
| 2026-12-31 | Restyled the dashboard to the screenshot's workspace shell, retained the current ATC workflow/content, set Sky Light as default, and replaced Mint with a Dark mode toggle. | SRS 0.4, SDD 0.4, System Architecture 0.4 | JavaScript syntax checked. Screenshot reference now available from the user. Browser rendering and H2 runtime smoke check remain unverified in this environment. |
| 2026-12-31 | Made the sidebar chevron collapse/expand the navigation and persist its state; moved the EN/SW switch to the top bar so it remains available while collapsed. | SRS 0.5, SDD 0.5, System Architecture 0.5 | JavaScript syntax checked. |
| 2026-12-31 | Added teacher/student-set maximum-hours-per-day solver constraints and FET 7.14.2 XML/CSV mapping. Established a weighted parity estimate and gap tracker. | SRS 0.6, SDD 0.6, System Architecture 0.6, FET Parity Tracker | JavaScript syntax checked. FET sample files still contain unsupported active constraint types; native FET validation for this addition remains outstanding. |
| 2026-12-31 | Added hierarchy-aware student-set unavailable times and teacher maximum-days-per-week rules across solver, CSV, FET import/export, and locked-schedule checks. Updated estimated parity from 42% to 44%. | SRS 0.7, SDD 0.7, System Architecture 0.7, FET Parity Tracker | JavaScript syntax checked. Native FET round-trip remains outstanding. |
| 2026-12-31 | Added teacher minimum hours daily and `Allow_Empty_Days` to solver scoring/final validation, CSV, and FET 7.14.2 import/export. Updated estimated parity to 45%. | SRS 0.8, SDD 0.8, System Architecture 0.8, FET Parity Tracker | JavaScript syntax checked with Node. Native FET round-trip remains outstanding. |
| 2026-12-31 | Added exact activity preferred starting-time rules to solver scoring/hard checks, CSV and project backup, and FET 7.14.2 import/export. Updated estimated parity to 46%. | SRS 0.9, SDD 0.9, System Architecture 0.9, FET Parity Tracker | JavaScript syntax checked with Node. Native FET round-trip remains outstanding; alternative slot groups are not supported. |
| 2026-12-31 | Added exact activity preferred-room constraints to solver scoring/hard checks, CSV, project backup, and FET 7.14.2 import/export. Updated estimated parity to 47%. | SRS 0.10, SDD 0.10, System Architecture 0.10, FET Parity Tracker | JavaScript syntax checked with Node. Native FET round-trip remains outstanding; subject/tag room preferences remain unsupported. |
| 2026-12-31 | Added compulsory break-time slots to solver, manual moves, FET import/export, CSV, and project backup. Updated estimated parity to 48%. | SRS 0.11, SDD 0.11, System Architecture 0.11, FET Parity Tracker | JavaScript syntax checked with Node. Native FET round-trip remains outstanding. FET break-time XML fields were checked against a FET example file. |
| 2026-12-31 | Added same-start activity groups to solver scoring/hard checks, manual move validation, CSV, project backup, and FET 7.14.2 import/export. Updated estimated parity to 50%. | SRS 0.12, SDD 0.12, System Architecture 0.12, FET Parity Tracker | JavaScript syntax checked with Node. FET schema confirmed from an example; native FET round-trip remains outstanding. |
| 2026-12-31 | Added subject/tag/subject-tag preferred room sets with weighted solver handling, CSV, backup, and FET single/multiple-room XML forms. Updated estimated parity to 51%. | SRS 0.13, SDD 0.13, System Architecture 0.13, FET Parity Tracker | JavaScript syntax checked with Node and `git diff --check` passed. FET field shapes were checked against example files; native FET round-trip remains outstanding. |
| 2026-12-31 | Added teacher and student-set home rooms with hierarchy-aware scope, preferred-room precedence, weighted solver handling, CSV, backup, and FET 7.14 home-room XML fields. Updated estimated parity to 52%. | SRS 0.14, SDD 0.14, System Architecture 0.14, FET Parity Tracker | JavaScript syntax checked with Node and `git diff --check` passed. FET 7.14 field names were verified from release notes and example files; native FET round-trip remains outstanding. |
| 2026-12-31 | Added activity preferred time-slot sets, teacher maximum gaps per day, and student-set maximum days per week to solver, CSV, project backup, and FET 7.14.2 XML. Updated estimated parity to 54%. | SRS 0.15, SDD 0.15, System Architecture 0.15, FET Parity Tracker | JavaScript syntax checked with Node and `git diff --check` passed. XML fields checked against FET examples; native FET round-trip remains outstanding. |
| 2026-12-31 | Added teacher and student-set maximum consecutive hours to solver scoring, hard timetable checks, manual moves, CSV, project backup, and FET 7.14.2 XML import/export. Updated estimated parity to 55%. | SRS 0.16, SDD 0.16, System Architecture 0.16, FET Parity Tracker | JavaScript syntax checked with Node and `git diff --check` passed. Native FET round-trip remains outstanding. |
| 2026-12-31 | Added activity preferred days, same-starting-day/hour groups, teacher/student daily span limits, teacher/student minimum days, and student-set minimum daily hours to solver, manual checks, CSV, backups, and FET XML. Updated estimated parity to 62%. | SRS 0.17, SDD 0.17, System Architecture 0.17, FET Parity Tracker | JavaScript syntax checked with Node and `git diff --check` passed. Native FET round-trip remains outstanding. |
| 2026-12-31 | Added maximum daily room changes for teachers/student sets and same-room-if-consecutive activity groups. Updated estimated parity to 64%. | SRS 0.18, SDD 0.18, System Architecture 0.18, FET Parity Tracker | JavaScript syntax checked with Node and `git diff --check` passed. XML field shapes checked against FET example data; native FET round-trip remains outstanding. |
| 2026-12-31 | Added room capacity preservation from FET rooms, CSV, and project backups; solver excludes rooms too small for the activity's student set. Updated estimated parity to 67%. | SRS 0.19, SDD 0.19, System Architecture 0.19, FET Parity Tracker | JavaScript syntax checked with Node and `git diff --check` passed. Native FET round-trip remains outstanding. |
| 2026-12-31 | Added maximum distinct-room limits for activity groups with solver enforcement, CSV/backup mapping, manual move validation, and FET XML import/export. Weighted parity estimate reached 70%. | SRS 0.20, SDD 0.20, System Architecture 0.20, FET Parity Tracker | JavaScript syntax checked with Node and `git diff --check` passed. FET XML field shape checked against a sample project; native FET round-trip remains outstanding. |
| 2026-12-31 | Added activity preferred-room lists, import of the legacy FET preferred-starting-times list, and teacher/student-set maximum room changes per week alongside daily limits across solver, CSV, project backup, manual checks, and FET XML. Weighted parity estimate reached 72%. | SRS 0.21, SDD 0.21, System Architecture 0.21, FET Parity Tracker | JavaScript and Python syntax checks passed. Weekly room-change constraint classes were checked against FET engine references. Backend runtime and native FET 7.14.2 round-trip remain outstanding: JayDeBeApi/JPype1 installation was blocked by DNS/network, and FET desktop was not available in the open-app inventory. |
| 2026-12-31 | Added grouped activity preferred time-slot rules with teacher, student-set, subject, activity-tag, and duration filters; integrated CSV, weighted solver checks, backup validation, and FET XML import/export. Weighted parity estimate reached 75%. | SRS 0.22, SDD 0.22, System Architecture 0.22, FET Parity Tracker | JavaScript and Python syntax checks passed and `git diff --check` passed. FET field mapping was checked against constraint references; native FET 7.14.2 round-trip remains outstanding. |
| 2026-12-31 | Added activities-end-students-day constraints with teacher/student-set/subject/activity-tag filters across weighted solver behavior, CSV, manual move checks, backup validation, and FET XML. Weighted parity estimate reached 77%. | SRS 0.23, SDD 0.23, System Architecture 0.23, FET Parity Tracker | JavaScript and Python syntax checks passed and `git diff --check` passed. FET constraint fields were checked against engine references; native FET 7.14.2 round-trip remains outstanding. |
| 2026-12-31 | Added activities-begin-students-day and activities-end-teachers-day filtered constraints through solver scoring, hard placement checks, CSV, backup, manual moves, and FET XML. Weighted parity estimate reached 79%. | SRS 0.24, SDD 0.24, System Architecture 0.24, FET Parity Tracker | JavaScript and Python syntax checks passed and `git diff --check` passed. FET constraint classes were checked against engine references; native FET 7.14.2 round-trip remains outstanding. |
| 2026-12-31 | Added activities-begin-teachers-day filtered constraints through solver scoring, hard placement checks, CSV, backup, manual moves, and FET XML. Weighted parity estimate reached 80%. | SRS 0.25, SDD 0.25, System Architecture 0.25, FET Parity Tracker | JavaScript and Python syntax checks passed and `git diff --check` passed. FET constraint classes were checked against engine references; native FET 7.14.2 round-trip remains outstanding. |
| 2026-12-31 | Added individual activity begin/end student/teacher day constraints alongside filter-based group forms across solver, CSV, backup, manual moves, and FET XML. Weighted parity estimate reached 81%. | SRS 0.26, SDD 0.26, System Architecture 0.26, FET Parity Tracker | JavaScript and Python syntax checks passed and `git diff --check` passed. FET constraint names were checked against engine references; native FET 7.14.2 round-trip remains outstanding. |
| 2026-12-31 | Added two/three activity grouped constraints with consecutive same-day solver behavior, CSV, backup, manual checks, and current/legacy FET XML mappings. Weighted parity estimate reached 82%. | SRS 0.27, SDD 0.27, System Architecture 0.27, FET Parity Tracker | JavaScript and Python syntax checks passed and `git diff --check` passed. XML fields were checked against FET sample project references; native FET 7.14.2 round-trip remains outstanding. |
| 2026-12-31 | Added activity non-overlap constraints for selected ID groups through weighted solver behavior, hard checks, CSV, backup, manual moves, and FET XML. Weighted parity estimate reached 83%. | SRS 0.28, SDD 0.28, System Architecture 0.28, FET Parity Tracker | JavaScript and Python syntax checks passed and `git diff --check` passed. FET 7.12 sample XML contains the activity-list schema; native FET 7.14.2 round-trip remains outstanding. |
| 2026-12-31 | Added selected-slot maximum simultaneity limits for activity ID groups through weighted solver behavior, hard checks, CSV, backup, manual moves, and FET XML. Weighted parity estimate reached 84%. | SRS 0.29, SDD 0.29, System Architecture 0.29, FET Parity Tracker | JavaScript and Python syntax checks passed and `git diff --check` passed. XML fields were checked against a FET sample project; native FET 7.14.2 round-trip remains outstanding. |
| 2026-12-31 | Added selected-slot minimum simultaneity limits for activity ID groups with `Allow_Empty_Slots` behavior through weighted solver behavior, hard checks, CSV, backup, manual moves, and FET XML. Weighted parity estimate reached 85%. | SRS 0.30, SDD 0.30, System Architecture 0.30, FET Parity Tracker | JavaScript and Python syntax checks passed and `git diff --check` passed. FET sample XML fields were inspected; native FET 7.14.2 round-trip remains outstanding. |
| 2026-12-31 | Added minimum gaps between selected activity IDs with `Consecutive_If_Same_Day` behavior across solver, CSV, backup, manual moves, and FET XML. Weighted parity estimate reached 86%. | SRS 0.31, SDD 0.31, System Architecture 0.31, FET Parity Tracker | JavaScript and Python syntax checks passed and `git diff --check` passed. FET constraint field names were checked against engine references; native FET 7.14.2 round-trip remains outstanding. |
| 2026-12-31 | Opened native FET 7.14.2 and created/saved an Official-mode baseline project; inspected the generated XML and documented the boundary of this evidence. | SRS 0.32, SDD 0.32, System Architecture 0.32, FET Parity Tracker | Native FET produced a version 7.14.2 project with the expected top-level lists and compulsory time/space constraints. The app-generated `.fet` import/save round-trip is still outstanding; parity remains 86%. |
| 2026-12-31 | Added FET activity-group maximum and minimum occupied-slot constraints through weighted solver scoring, hard checks, CSV import/export, project backup validation, manual move validation, and FET XML import/export. Weighted estimate reached 90%. | SRS 0.33, SDD 0.33, System Architecture 0.33, FET Parity Tracker | Focused occupied-slot behavior checks, JavaScript syntax, and `git diff --check` passed. XML field names were checked against FET sample files and engine references; ATC-generated native FET round-trip remains pending because browser access was unavailable in this session. |
| 2026-12-31 | Added activity groups that must overlap completely or remain separate, through solver scoring, compulsory checks, CSV, project backups, manual moves, and FET XML. Weighted estimate reached 91%. | SRS 0.34, SDD 0.34, System Architecture 0.34, FET Parity Tracker | FET sample XML field shape was inspected; JavaScript syntax and `git diff --check` passed. Native ATC `.fet` round-trip remains pending. |
| 2026-12-31 | Re-ran the live 14-activity project through the browser solver: all activities were placed with zero hard conflicts and the timetable grid rendered. Revised solver completion to 98% and weighted parity to 97%. | SRS 0.39, SDD 0.39, System Architecture 0.39, FET Parity Tracker | Live solver placed all 14 activities with zero hard conflicts. |
| 2026-12-31 | Opened the exact current ATC `.fet` export in native FET 7.14.2; the Activities dialog reports 14/14 activities and 28/28 duration units. Interchange estimate increased to 93%; weighted parity remains 97%. | SRS 0.40, SDD 0.40, System Architecture 0.40, FET Parity Tracker | Native save/reimport, browser autosave/restore, and broader FET constraint coverage remain outstanding. |
| 2026-12-31 | Successful CSV, `.fet`, and JSON file imports now call the shared project-save function after validation and commit, persisting to browser local storage and queuing H2 save when connected. | SRS 0.41, SDD 0.41, System Architecture 0.41, FET Parity Tracker | Inline JavaScript syntax check and `git diff --check` passed. Browser-to-H2 import persistence still requires live verification. |
| 2026-12-31 | Verified Flask/H2 health, schema-valid project write/read, and persisted read after service restart with an isolated fixture. Updated the weighted parity evidence; browser UI import persistence remains open. | SRS 0.42, SDD 0.42, System Architecture 0.42, FET Parity Tracker | Loopback API check returned health ok, successful save, and the same project after restart. |
| 2026-12-31 | Used Chrome against the Flask/H2-served app: loaded project data, generated 12/12 activities with zero clashes, verified the H2 record, and refreshed to confirm timetable restore. An older `.fet` with an unknown teacher reference was rejected before commit. | SRS 0.43, SDD 0.43, System Architecture 0.43, FET Parity Tracker | Browser-to-H2 save and restore passed; matching-project file-import round-trip remains open. |
| 2026-12-31 | Fixed FET import category initialization from the app catalog. Chrome exported and reimported the matching project; 12 activities, 12 locked placements, and 22 constraints survived H2 persistence and refresh with zero clashes. | SRS 0.44, SDD 0.44, System Architecture 0.44, FET Parity Tracker | Matching-project browser round-trip passed. Native FET verification was still open. |
| 2026-12-31 | Opened the same `.fet` in native FET 7.14.2, confirmed 12/12 activities and 24/24 duration units, and saved a separate workspace copy. Weighted parity estimate is 98.45%, rounded to 98%. | SRS 0.45, SDD 0.45, System Architecture 0.45, FET Parity Tracker | Native FET open and save passed. Reimport of the native-saved copy and wider FET feature coverage remain open. |
| 2026-12-31 | Fixed the FET native-save XML compatibility gap: teacher max-gap constraints now use/accept `<Teacher>`, and preferred starts use/accept `<Day>`/`<Hour>`, retaining legacy aliases. | SRS 0.46, SDD 0.46, System Architecture 0.46, FET Parity Tracker | JavaScript syntax and `git diff --check` passed. Chrome native file-picker automation still blocks live reimport confirmation; parity estimate unchanged. |
| 2026-12-31 | Added drag-and-drop intake for `.fet` and JSON backups, routed through the same validated import and persistence path. | SRS 0.47, SDD 0.47, System Architecture 0.47, FET Parity Tracker | JavaScript syntax and `git diff --check` passed. Native-copy drop import still needs live UI verification. |
| 2026-12-31 | Added a semantic comparator for ATC export versus native FET 7.14.2 save; it passed for resource lists, activities, and time/space constraints. Weighted parity is 98.70%, rounded to 99%; browser import of the native-saved copy remains open. | SRS 0.48, SDD 0.48, System Architecture 0.48, FET Parity Tracker | `tools/verify_fet_roundtrip.py` passed on the ATC export/native-saved pair; JavaScript syntax and `git diff --check` passed. |
| 2026-12-31 | Added cause-based solver failure diagnostics and repair suggestions for unavailable resources, breaks, capacity, and timetable conflicts. | SRS 0.49, SDD 0.49, System Architecture 0.49, FET Parity Tracker | JavaScript syntax, focused break/capacity/teacher-clash diagnostic checks, and `git diff --check` passed. |
| 2026-12-31 | Added room-to-building assignments plus daily/weekly teacher and student-set maximum building-change rules to solver scoring and hard validation, manual moves, CSV, backups, and FET XML import/export. | SRS 0.50, SDD 0.50, System Architecture 0.50, FET Parity Tracker | Inline JavaScript syntax and focused same-building/cross-building rule checks passed. Parity remains conservatively 99% until native FET/browser round-trip with building records and rules is verified. |
| 2026-12-31 | Generated a 12-activity schedule in Chrome with 12/12 placements and zero clashes, then exported and opened the printable HTML and timetable XML. Copied both verified outputs into `output/`. | FET Parity Tracker | HTML displayed all 12 activities; the timetable XML parsed and contained 12 `Activity` elements. Overall parity remains 99% while building-rule round-trip and wider FET coverage remain. |

| 0.79 | 2027-01-03 | Chrome E2E exposed weighted max-gap and preferred-slot import/export compatibility fixes; fixture import passes, but full-constraint solve remains unresolved at 19/28. Added a repeatable isolated Chrome fixture diagnostic. |
| 0.80 | 2027-01-03 | Added branded login, admin/teacher/student role checks, student-set-scoped timetable access and downloads, and admin account management. Removed database-provider status from app UI. |

