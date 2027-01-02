# Software Design Description (SDD)

**Product:** ATC Timetable Manager — FET 7.14.2 Simple UI  
**Document version:** 0.80
**Last updated:** 2027-01-03

## Login and authorization design (0.80)

Cloud login uses an environment-seeded administrator plus PostgreSQL-backed teacher/student accounts. Created passwords are stored as Werkzeug password hashes. Flask sessions carry the authenticated username, display name, role, and (for students) assigned student-set name. Project read/write and account-management routes enforce role checks on the server. A student-only timetable route filters active activities and scheduled placements by the assigned student-set hierarchy before returning the response. The client has a branded sign-in panel, a student timetable-only view, and an administrator account-management view.

## FET 7.14 patch-version compatibility (0.78)

`importFetProject` accepts a root version matching `7.14.<patch>` and retains that source version in the activity log. `buildFetXML` continues to emit version `7.14.2`, which is the app's export target. `tools/validate_fet_fixture.ps1` parses a supplied 7.14.x fixture and checks required sections, unique roster names and activity IDs, activity cardinality/references, active constraint activity/time references, and whether every active constraint type is named both in the importer support set and the importer source. This is static fixture validation; it does not call `importFetProject`, execute the solver, or establish native-FET acceptance.

## Multi-resource activity representation (0.77)

The activity record keeps backward-compatible text fields `te` and `st`; multiple references use the display/CSV separator ` | `. `resourceRefs` parses that representation, `teacherSetsOverlap` checks shared teacher names, and `studentSetsOverlap` compares all names through the student hierarchy. FET import joins repeated resource children, while export emits one XML child per reference. Capacity checks count the union of distinct student leaves. CSV import/export and the inline activity editor preserve reference sets. Solver clash, availability, and modeled workload/teacher constraint paths use the shared helpers. Full FET sample import, solve, timetable export, and native FET round-trip still require end-to-end verification; remaining paths that assume one resource must be audited before claiming complete compatibility.

## Teacher maximum-span exception (0.75)

`Teachers max span` stores `{allowOneDayExceptionPlusOne}` in the rule spec. The daily-span evaluator subtracts at most one unit of overage across the teacher's week when enabled, which permits one day at limit plus one period but leaves all other overage compulsory or scored normally. The flag is imported from and exported to FET XML, preserved by constraints CSV and project backup, and used in incremental solver scoring, complete-schedule validation, imported-placement validation, backup restore, and manual moves. The Constraints editor displays a bilingual checkbox for the flag and clears generated placements when it changes. Student-set span rules keep the flag false.

## Legacy student-set reference adapter (0.74)

The backup importer recognizes singular and plural student-set aliases and unwraps names from object references and one-item arrays. Name comparison applies NFKC normalization, removes Unicode format marks, and collapses whitespace before a case-insensitive exact match. Before import, `initializeBackendSync` collects student-set references from cloud activities and student constraints, then adds only missing referenced local sets and their missing parents with browser hierarchy metadata. Successful validation queues this repaired snapshot for persistence. References still unmatched after reconciliation are rejected with the activity ID and value; failed restore preserves the local browser project.

The public deployment displayed a successful Neon connection and confirmed that the repaired cloud project was saved after restore.

## Database status and empty-project bootstrap (0.57)

`backendSync.state` drives the bilingual auth-gate status and the top-bar provider tooltip. States distinguish a healthy but signed-out Neon session from local-only, unavailable, misconfigured, loading, empty, saving, saved, loaded, and request-error conditions. `initializeBackendSync` checks health, then session, then the project snapshot. An authenticated `GET /api/project` 404 marks the database empty; its `finally` block sets `ready` and queues one debounced `PUT /api/project` from the current browser project. Normal successful reads import the saved snapshot. Save and load failures retain browser storage and show a provider-specific warning. Authentication credentials remain server-side and are not embedded in the HTML.

```mermaid
sequenceDiagram
  participant UI as Browser UI
  participant API as Flask API
  participant DB as Neon PostgreSQL
  UI->>API: GET /api/health
  API->>DB: Check database
  DB-->>API: Healthy
  API-->>UI: Provider and auth required
  UI->>API: GET /api/session
  API-->>UI: Sign-in required or authenticated
  opt Signed out
    UI-->>UI: Show sign-in and Neon status
  end
  opt Authenticated
    UI->>API: GET /api/project
    alt Snapshot exists
      API-->>UI: Project JSON
      UI->>UI: Import shared project
    else Snapshot absent (404)
      API-->>UI: 404
      UI->>API: PUT current browser project
      API->>DB: Save initial snapshot
      DB-->>API: Saved
      API-->>UI: Success
    end
  end
```

## Save request diagnostics (0.58)

`queueBackendSave` now sends the same-origin session cookie explicitly. It retries once after a network exception or HTTP 502/503/504, with a short delay; authorization and other HTTP failures are not retried. For a non-success response, the UI reads the API's safe JSON `error` string and reports it with the HTTP status. The top-bar pill retains the provider and a compact English/Kiswahili state after redraws; its title and the sign-in gate provide the full status explanation. Server database exceptions remain in server logs and are not returned to the browser.

## Local-first project persistence (0.59)

`saveProjectToBrowser` writes the current app state directly to `localStorage` and records whether that write succeeded before `queueBackendSave` runs. A remote save failure selects `fallback` when the browser write succeeded or `localError` when it did not; the provider pill and toast communicate the resulting state. Empty-database bootstrap stores the initial snapshot locally before queuing its first cloud write. Local storage remains the active copy while later project edits may retry cloud sync.

## Project read fallback (0.60)

`initializeBackendSync` includes same-origin credentials in health, session, and project requests. It retries project GET once after a network exception or HTTP 502/503/504. A remaining HTTP error extracts only the API's safe `error` field; a network exception reports its message. The catch path writes the in-memory project to browser storage, disables cloud sync for the current page session, and selects the local fallback or local-storage-error state. A valid local project is marked available during restore and remains intact if remote import fails.

## Unavailability boundary normalization (0.61)

During backup import, the three unavailable-time categories accept omitted `hStart` and `hEnd` as compact boundary notation. The importer copies the rule spec, fills those values with `0` and `nextResources.hours.length`, validates the normalized copy, and stores it in the imported project. Explicit malformed boundaries remain rejected. This matches existing solver, XML export, and editor behavior for rules that start at the first period or end after the last period.

## CSP dead-state cache (0.62)

The complete-search fallback computes a stable state key from sorted `(activityId, day, hour, room)` assignments. It checks a per-run `Set` before domain recomputation and records states with no legal domain, invalid terminal schedules, or exhausted candidate branches. The set is cleared at 60,000 entries to bound memory use. It resets in `startSolver`; a cache hit only skips a previously exhausted state and cannot prune a newly unexplored placement.

## Solver progress rendering (0.63)

`draw(persist = true)` can now render transient progress with persistence disabled. The solver's 30 ms progress tick and elapsed-time refresh use `draw(false)`, avoiding repeated full project JSON serialization and debounce resets while search is active. Solver initialization still saves the current project; `finishSolver` updates the completed or best partial `LS` and calls the default persistent redraw to store the result locally and queue cloud sync.

## Selected activity minimum-days rules (0.64)

`Activities min days` stores a string target of selected activity IDs, a numeric day distance, weight/active fields, and `{ids, consecutiveIfSameDay}`. For each selected pair, `activitiesMinDaysExcess` counts a violation when the day distance is below the limit, except that same-day pairs are allowed when the FET flag is true and the pair is adjacent in either order. Incremental candidate scoring applies weighted penalties or blocks 100% rules; the same helper is used by backup/FET locked-placement checks and manual moves. FET imports remain subject-wide in the legacy model only when IDs equal the subject's full activity set and the consecutive flag is false; partial or flagged rules use the selected-activity model. CSV and `.fet` export retain IDs and flag.

`Activities grouped` stores selected activity IDs and, when imported from FET or constraints CSV, an optional `xmlType`. The parser accepts `ConstraintTwoActivitiesConsecutive` alongside the grouped aliases, then records the exact input tag. XML export reuses the exact valid two-activity tag; solver evaluation still enforces a consecutive same-day block. CSV round-trips the tag through the optional `xml_type` column. Unsupported tag/count combinations are rejected during CSV import.

## Daily building-change intervals (0.66)

Building-change rules may carry `{hStart, hEnd, realDay, xmlType}`. `buildingChangesExcess` filters each daily or paired real-day teacher/student activity sequence to activities whose start hour is in `[hStart, hEnd)`, then counts building transitions. Candidate score deltas, full schedule checks, backup validation, and move validation all pass the same interval. The XML adapter recognizes FET's teacher(s)/students-set day and real-day interval tags and expands global scopes into per-resource rules; export writes the canonical per-resource FET form. Constraints CSV reuses `start_hour`, `end_hour`, and `xml_type`. Real-day intervals require an even number of pseudo-days in Mornings-Afternoons mode.

## Minimum gaps between building changes (0.67)

`minBuildingGapsExcess` sorts each target's same-day activities and, for each adjacent pair in different buildings, adds the deficit between required gaps and actual free periods. Incremental solver scoring uses the change in this deficit; a 100% rule blocks the candidate. Full schedule validation, FET import with locked placements, backup validation, and manual grid moves use the same evaluator. Global teacher/student XML forms expand to the current teacher or student leaf-set roster. Export canonicalizes them to teacher or student-set rules.

## Preferred starting-time list XML type (0.68)

Activity-specific alternative slot lists store an optional `xmlType` for the FET list form. Both `ConstraintActivityPreferredStartingTimes` (legacy) and `ConstraintActivityPreferredTimeSlots` are validated against the activity duration, solved with the same slot-membership evaluator, and emitted with their matching count and child element names. The legacy form uses `Preferred_Starting_Day` and `Preferred_Starting_Hour`; the newer form uses `Day` and `Hour`. CSV stores the optional type in `xml_type`; backup validation accepts only these two tags.

## Backup activity normalization (0.69)

`importProjectBackup` canonicalizes activity IDs, resource references, duration, and active state before strict checks. It accepts internal and legacy teacher/subject/tag/student field names, number strings, boolean/text active flags, and trims references; a case-insensitive normalized match is used only when it uniquely identifies one resource. A blank tag maps to `General`. Unmatched references still fail with the exact invalid field names. When a cloud restore required canonicalization, initialization marks the project for a save after backend readiness so the repaired snapshot replaces the stale representation.

## Cloud persistence addendum (0.51)

The Vercel Python runtime loads `backend.app:app` as a Flask function. With `DATABASE_URL`, the storage adapter uses Neon PostgreSQL; without it, local Flask uses the H2 JDBC bridge. Admin authentication uses an HttpOnly Flask session cookie signed with `ATC_SESSION_SECRET`; the password is provided through `ATC_ADMIN_PASSWORD`. Vercel holds those values as server-side environment variables.

Production verification observed a successful Neon health response, a successful admin login, and a clean 404 for the initially empty project snapshot. No project data was seeded during verification.

## Storage feedback addendum (0.52)

The UI uses the provider name returned by the health endpoint in save and load failure messages. If a cloud project load fails after the provider is identified, the UI shows a warning before it falls back to browser storage.

## Solver review addendum (0.53)

When the run ends, `solverModeledSoftPenalty` walks the resulting placements in stable activity-ID order, reconstructs each matching time/room candidate, and accumulates the same incremental weighted penalties used by candidate ranking. A complete schedule then enters at most two deterministic polish passes, each considering up to 1,000 non-current day/hour/room options across unlocked activities. Every accepted move must preserve all modeled hard rules and strictly reduce the aggregate modeled score; locked placements are excluded. The solver message reports the final score and accepted pass count. Partial schedules receive a score but no polish. This is a bounded local search, not native FET cost and not a global optimum.

## Global resource-change import addendum (0.54)

`importFetProject` recognizes FET global `ConstraintTeachersMaxRoomChangesPerDay/Week`, `ConstraintStudentsMaxRoomChangesPerDay/Week`, and matching `MaxBuildingChanges` forms. It validates the global limit against the calendar, then expands it to one existing app rule for every imported teacher or leaf student set. Solver and other adapters continue using their per-resource implementations. FET export writes the expanded rules as individually named constraints, preserving current-roster semantics but not the original global XML node shape.

## Global time-constraint import addendum (0.55)

The adapter normalizes supported `ConstraintTeachers...` and `ConstraintStudents...` global XML rules to the existing per-resource categories for max gaps per day/week, max hours daily/continuously, max span per day, max/min days per week, and min hours daily. Global teacher rules expand to all imported teachers; global student rules expand to leaf student sets so aggregate parent sets do not introduce stronger limits. Student-set-specific rules remain distinct. Global weights and `Allow_Empty_Days` values are copied to each generated rule. This preserves behavior for the imported roster; exports use the existing individual constraint forms.

## FET weight precision addendum (0.56)

FET XML weights are parsed as finite numbers in the inclusive 0–100 range without integer or ten-point-step rounding. CSV imports and project backup validation use the same bound, while `.fet`, CSV, and backup serialization preserve the numeric value. The UI range control uses a 0.1 step so a user edit does not silently snap a decimal FET weight to a coarser preset.

## 1. Design overview

The browser UI remains one HTML document with embedded CSS and JavaScript. A separate Python/Flask backend serves that file and persists an app project snapshot through a storage adapter: H2 via a small Java source-file JDBC bridge locally, or Neon PostgreSQL through `psycopg` in Vercel. When the HTML is opened directly, it continues to use browser `localStorage` and file imports/exports.

```mermaid
flowchart TB
  UI[Views and event handlers]
  State[In-memory state: L, acts, C, LS, studentMeta, S]
  Rules[Clash and constraint helpers]
  Solver[Client-side search engine]
  Formats[CSV, JSON backup, timetable XML]
  FetAdapter[FET XML + global resource-rule normalization]
  Browser[Browser APIs: File, Blob, localStorage, print]
  API[Python Flask API]
  H2[H2 file database]
  UI <--> State
  State --> Rules
  Rules <--> Solver
  State <--> Formats
  State <--> FetAdapter
  Formats <--> Browser
  FetAdapter <--> Browser
  UI --> Browser
  UI <-->|same-origin HTTP| API
  API --> Store[Storage adapter]
  Store --> H2[Local H2]
  Store --> Neon[Neon PostgreSQL]
```

## 2. Main state model

The constraint evaluator calculates consecutive occupied-hour excess and daily span per day for teachers and overlapping student sets. Candidate placements add weighted penalties or are rejected at 100%; complete imported/backup schedules and manual moves use the same rule semantics. Group helpers couple activity starts by time, day, or hour. Minimum-day and daily-hour rules are finalized against complete schedules.

| Name | Shape and responsibility |
|---|---|
| `L` | Resource lists: `days`, `hours`, `subj`, `teach`, `stud`, `room`, and `tags`. |
| `studentMeta` | Student-set map keyed by set name. Each entry contains `{ parent, type, count }`. `type` is `Year`, `Group`, or `Subgroup`. |
| `acts` | Activity records `{ id, te, su, tg, st, du, on }`. |
| `C` | Constraint category map. Rule arrays carry target, human-readable rule, weight, active flag, and optional time range. |
| `LS` | Placed lessons `{ id, d, h, t, te, r, k, tg, n, st, lock }`. |
| `S` | UI and run state: active view, language/theme, selected items, solver progress, and institution/mode. |

Names are used as references across records. Renaming is not a generalized operation; CSV imports replace a module list and may require downstream activity data to be re-imported.

## 3. Student hierarchy and conflict semantics

`studentSetsOverlap(a, b, meta)` returns true for an identical set or where either set is an ancestor of the other. This is used by clash detection, solver placement checks, timetable filtering, backup validation, and FET locked-placement validation. Student CSV import validates parent existence, supported parent/child type transitions, non-negative student counts, and cycles before replacing the hierarchy.

The FET XML importer walks direct nested `Year`, `Group`, and `Subgroup` elements under `Students_List`. The exporter reconstructs that tree from `studentMeta`, emits roots, and nests child sets under their declared parents. The importer preserves hierarchy and supported student max-gap rules; unsupported active constraints cause the whole import to fail before state replacement.

## 4. Solver design

The solver builds feasible time/room candidates for active activities, checks hard conflicts and modeled availability, considers gap/minimum-days rules, orders constrained activities, and searches with backtracking plus recovery heuristics. The search runs in chunks so the browser can update progress and respond to the user. A best partial placement can be retained when a complete schedule cannot be found. Diagnostics report why remaining activities have no currently usable choice. Complete schedules receive a bounded post-search single-activity local-polish pass; partial schedules skip it. At completion, the UI calculates and reports a deterministic modeled soft-rule penalty using the candidate-scoring function. The score is not native FET's cost calculation and the local search does not establish a global optimum.

The solver is a JavaScript implementation for this app. It is not the native FET engine and does not implement the full FET constraint catalogue. Its output is “complete” only relative to the app's modeled hard rules. Review every partial result and validate important `.fet` output in FET itself.

Teacher and student-set maximum-hours-per-day rules calculate per-day excess. Teacher hours sum activity durations. Student-set hours use the occupied-hour union across the target set and its descendants, so simultaneous lessons assigned to sibling subgroups do not count the same clock hour more than once for an ancestor rule. A 100% rule blocks a candidate; lower weights add a solver penalty.

Teacher minimum hours per day adds a soft penalty during search and validates hard (100%) rules once all active activities are placed. `Allow_Empty_Days=true` skips days with no teacher lessons; false requires the minimum even on empty days. CSV stores this flag in `allow_empty_days`. The FET adapter maps the rule to `ConstraintTeacherMinHoursDaily`.

Activity preferred starting-time rules store the target activity ID and exact day/hour. The solver penalizes a mismatch by the rule weight, or rejects it at 100%. CSV uses `category=Activity preferred start`, activity ID in `target`, and `day`/`start_hour`; FET maps to `ConstraintActivityPreferredStartingTime` with `Permanently_Locked=false`. Permanent FET locks remain schedule placements. The current data model accepts one exact preferred slot per row and does not model a list of alternative slots as one combined constraint.

Activity preferred-room rules store activity ID and one or more eligible preferred rooms. Solver candidates outside the list receive a weight-scaled penalty, or are rejected at 100%. CSV uses `category=Activity preferred room`, activity ID in `target`, and `preferred_rooms` (pipe-separated; `preferred_room` is accepted for a single room). FET import accepts `ConstraintActivityPreferredRoom` and `ConstraintActivityPreferredRooms`; export chooses the singular or plural form based on list size. Permanent room locks remain encoded as schedule placements. The legacy `ConstraintActivityPreferredStartingTimes` list form is also imported into the app's activity slot-set model.

Teacher and student-set room-change rules accept `N / day` or `N / week` in CSV and project data. The solver computes per-day excess or aggregate weekly excess, applies hard and weighted behavior, and carries the scope into manual move and restored-backup validation. FET import/export uses the corresponding `ConstraintTeacherMaxRoomChangesPerDay/Week` and `ConstraintStudentsSetMaxRoomChangesPerDay/Week` families.

Room-building assignments are stored as room/building pairs in the `Room buildings` category and emitted in each FET `Room` record; unique non-empty names are emitted in `Buildings_List`. Teacher and student-set building-change rules use the same day/week limit model as room changes, comparing the building field of consecutive lessons. Solver scoring, complete-schedule validation, manual move checks, CSV import, backup validation, and the four supported FET daily/weekly building-change constraint types share this behavior. Browser/native FET round-trip for a project containing these new rules remains to be verified.

In `Mornings-Afternoons` mode, paired FET pseudo-days (`floor(dayIndex / 2)`) form one real day. Teacher/student-set maximum span and room/building change evaluators group placements by that real-day key. A real-day room or building count includes transitions in chronological order across both half-days; real-day span uses the earliest start and latest end across the pair. CSV and project backup rules use an `N / real day` description, and FET import/export retains the applicable `PerRealDay` element. The import boundary rejects these rules unless the mode is Mornings-Afternoons and the pseudo-day count is even. Real-day interval-scoped building-change rules select the same hour range in each half-day, then count transitions across the selected placements in chronological order. Their interval bounds and FET XML type remain in the shared rule metadata.

Maximum hours and gaps per real day use the same pair key. Teacher hours add activity durations across both pseudo-days; student-set hours use a union of occupied cells with the afternoon offset, preserving hierarchy-aware aggregation without collisions between half-days. Gap counting sums gaps internal to each half-day and applies one real-day maximum; the teacher exception permits one real day to exceed that limit by one gap. Solver search scoring, complete-schedule and locked/imported-placement checks, manual moves, project backups, constraints CSV, and FET XML preserve the scope and exception.

Student-set maximum consecutive hours per real day uses FET's `ConstraintStudentsSetMaxHoursContinuouslyRealDays` XML type. It retains the existing consecutive-run evaluator for each pseudo-day, so the morning/afternoon break interrupts a run. The import boundary requires paired days in Mornings-Afternoons mode; CSV and JSON backups preserve the XML type and scope metadata.

Teacher and student-set maximum daily and consecutive hours can be restricted to activities with one activity tag. The daily-hours evaluator filters scheduled lessons by `tg` before counting duration or occupied student cells; the consecutive evaluator builds each run from matching tagged lessons. Global teacher/student XML forms expand to individual teachers or leaf student sets; exports use their resource-specific forms. The tag and XML type are retained in CSV and backup metadata and consumed by solving, complete/locked schedule validation, and manual moves.

Grouped activity preferred-time rules store optional teacher, student-set, subject, activity-tag, and duration selectors with a shared day/hour slot list. Empty selectors match all values; student-set matching includes descendants. The solver applies a weight-scaled penalty or rejects starts outside the slot set at 100%. CSV stores selectors in `teacher_name`, `students_name`, `subject_name`, `activity_tag_name`, and `duration`, with `preferred_slots` encoded as `Day :: Hour` pairs separated by `|`. FET maps the rule to `ConstraintActivitiesPreferredTimeSlots`; backup validation preserves selectors and slots and checks hard constraints against placed activities.

Activities-end-students-day rules use the same optional teacher, student-set, subject, and activity-tag selectors. A matching activity violates the rule when another activity for overlapping students starts at or after its end on the same day. Incremental solver scoring counts newly introduced violations; 100% rules reject those placements. Manual moves and restored backups run the same check. CSV stores the filters in the shared constraint columns, and FET maps them to `ConstraintActivitiesEndStudentsDay`.

Activities-begin-students-day uses the same selector scope and counts a violation when another lesson for overlapping students occurs earlier on that day. Activities-begin/end-teachers-day count earlier/later lessons for the same teacher around a matching activity. These rules use the same weighted incremental scoring, compulsory-placement, manual-move, and backup checks as the student end-of-day rule. Their FET forms are `ConstraintActivitiesBeginStudentsDay`, `ConstraintActivitiesBeginTeachersDay`, and `ConstraintActivitiesEndTeachersDay`.

Individual activity start/end day constraints reuse the boundary violation evaluator with an activity-ID selector. The FET adapter maps the four cases to `ConstraintActivityBeginsStudentsDay`, `ConstraintActivityEndsStudentsDay`, `ConstraintActivityBeginsTeachersDay`, and `ConstraintActivityEndsTeachersDay`.

Grouped activity constraints preserve two or three activity IDs in `spec.ids`. A rule is satisfied only when every member is placed on the same day and each member starts immediately after the prior member's duration. The solver evaluates the rule once all members are placed, which supports soft penalties and compulsory backtracking. CSV uses comma-separated IDs in `target`; FET imports legacy and current two/three activity grouped nodes and exports the current `ConstraintTwoActivitiesGrouped` or `ConstraintThreeActivitiesGrouped` node.

Activities-not-overlapping rules store two or more activity IDs. The solver counts overlapping pairs within the set, applies the weight to new overlaps, and rejects them at 100%. Manual moves and backup restoration run the same pair check. FET uses `ConstraintActivitiesNotOverlapping` with `Number_of_Activities` and repeated `Activity_Id` elements.

Complete-overlap-or-separate rules store a group of activity IDs. For each pair, no overlap is allowed unless both lessons share the same day, start hour, and duration. The solver scores new partial overlaps and rejects them at 100%; manual moves and backup/FET locked placements run the same check. CSV stores the activity IDs in `target`. FET uses `ConstraintActivitiesOverlapCompletelyOrDoNotOverlap` with `Number_of_Activities` and repeated `Activity_Id` elements.

Maximum-simultaneity rules store an activity-ID set, a maximum, and selected day/hour slots. The solver counts the selected activities that occupy each selected slot, sums excess above the maximum, and applies weighted or compulsory behavior. The same calculation checks manual moves and backup/locked placements. FET uses `ConstraintActivitiesMaxSimultaneousInSelectedTimeSlots`.

Minimum-simultaneity rules use the same selected activity and time-slot scope. After all selected activities are placed, the solver adds a deficit when a selected slot has fewer activities than the minimum; empty slots are skipped when `Allow_Empty_Slots=true`. FET uses `ConstraintActivitiesMinSimultaneousInSelectedTimeSlots`.

Maximum and minimum occupied-slot rules count distinct selected day/hour cells occupied by any member activity, including cells inside multi-hour activities. The maximum rule applies an excess penalty; the minimum rule applies a deficit only after every selected activity has been placed. Both honor hard weights during search, locked-placement checks, manual moves, and backup restoration. CSV stores selected cells in `preferred_slots` as `Day :: Hour` values and the limit in `rule`. FET maps the rules to `ConstraintActivitiesOccupyMaxTimeSlotsFromSelection` and `ConstraintActivitiesOccupyMinTimeSlotsFromSelection` with repeated `Selected_Time_Slot` elements containing `Selected_Day` and `Selected_Hour`.

Minimum-gap rules store two or more activity IDs and a minimum number of free hours between each same-day pair. A pair with zero free hours is accepted when `Consecutive_If_Same_Day=true`. Search, manual moves, restored projects, and locked imports evaluate the same gap excess. CSV stores IDs in `target`, the required gap count in `rule`, and the consecutive flag in `consecutive_if_same_day`; FET uses `ConstraintMinGapsBetweenActivities`.

Break times are stored as `Break times` rules with a day/hour pair, `All` target, and compulsory 100% weight. The solver rejects any activity whose duration overlaps a break slot. Manual moves, imported locked placements, and restored backups are checked against the same rule. CSV uses `day` and `start_hour`; FET serializes all active slots in one `ConstraintBreakTimes` node.

Same-start groups store the member activity IDs in `spec.ids`. Search requires every placed member of a 100% group to have the same day and start hour; lower weights add a penalty when a member differs from already placed peers. FET uses `ConstraintActivitiesSameStartingTime`. CSV represents the group as comma-separated IDs in `target`. A hard group's manual moves and restored schedules are validated. This does not create one compound activity, so member activities still require independent room/resource assignments and can fail if their own clashes make simultaneity impossible.

Preferred room-set rules apply by subject, activity tag, or an exact subject/tag pair. They store a room list and FET XML form in `spec`; candidate rooms outside a rule's list incur that rule's weight, while a 100% rule filters those rooms out. CSV uses `preferred_rooms` with `|` separators; subject/tag pair targets use `Subject :: ActivityTag`. FET's single-room and plural-room node forms are preserved on import/export.

Teacher and student-set home-room rules use one or more rooms and apply to activities for the teacher or matching student set/descendants. If any activity/subject/tag preferred-room rule applies, those preferred-room rules take precedence and home-room rules are skipped for that activity. Home-room weights and single/list node type are preserved; FET 7.14 list nodes use `Number_of_Home_Rooms` and `Home_Room` (legacy `Preferred_Room` is accepted on import). CSV uses `Teacher home rooms` or `Students home rooms` and the `preferred_rooms` field.

Activity preferred time-slot sets hold exact `(day,hour)` pairs. A candidate outside the list receives the constraint weight as penalty, or is rejected at 100%; FET serializes `ConstraintActivityPreferredTimeSlots` with `Preferred_Time_Slot` children. CSV uses `preferred_slots` with `Day :: Hour` pairs separated by `|`. Teacher maximum gaps supports day and week units, and student-set maximum days counts distinct occupied days with hierarchy-aware scope.

Student-set not-available times use the same day/hour range data as teacher and room unavailability. A rule attached to a Year or Group applies to activities assigned to that set or its descendants. FET import/export uses `ConstraintStudentsSetNotAvailableTimes`; the app treats availability rules as compulsory. Teacher maximum days per week counts distinct occupied days and supports the FET weight as a hard limit or soft penalty.

## 5. Import and export design

### 5.1 CSV

`moduleCSV` creates downloadable templates/data. `parseCSV` parses quoted CSV cells. `importModuleCSV` validates the selected module before committing it. Student CSV uses `name,type,parent,count`; a name-only student CSV remains accepted and initializes root Years with a default count. The app also handles institution, activities, and constraint CSV data.

### 5.2 FET 7.14.2 XML

`importFetProject` checks XML well-formedness, root/version, required lists, references, activities, known constraints, and any imported locked placements. It does not partially load an unsupported active constraint set.

`buildFetXML` writes the FET 7.14.2 project structure. It serializes resources, nested student sets, activities, supported time/space constraints, and permanent placement constraints when the app has a complete valid schedule. It does not emit unsupported FET constructs.

### 5.3 Other timetable outputs

`downloadTimetable` creates a flat CSV, a printable FET-style HTML report, and a self-contained XHTML document serialized as XML. Chrome renders the XML as one weekday-by-period grid per student set without a sidecar file. A hidden `atc:Source_Data` block preserves namespaced activity records with ID, day, hour, duration, subject, teacher, student set, room, and tag. This remains distinct from FET project `.fet` XML. Project backup JSON includes all app state needed by the restore path, including student hierarchy.

## 6. Persistence and validation

Browser preferences are stored separately from the project snapshot. `saveProject` stores app project state under the `atc-fet-project` key. Persistence is best-effort: private browsing, browser policy, or storage limits can make it unavailable. A JSON project backup provides an explicit file-based alternative.

When the UI is served over HTTP and `/api/health` identifies a configured backend, startup requests `/api/project`. A successful response is passed through the same `importProjectBackup` validator used for file restore. Edits enqueue a debounced, serialized `PUT /api/project`. Successful CSV, `.fet`, and JSON file imports call `saveProject` after their validators commit the imported state, routing the new snapshot to local storage and the configured database debounce path. Local Flask/H2 health, schema-valid write/read, and read after service restart passed with an isolated fixture. In Chrome, the UI loaded a project from H2, generated 12/12 placements with zero clashes, saved the project, and restored it after refresh. Production Neon health and admin login passed; project save/restore in Neon remains unverified. The matching Chrome-generated `.fet` export then imported successfully: 12 activities, 12 locked placements, and 22 constraints remained visible after a further refresh, with zero clashes. An older `.fet` referencing a teacher absent from its project was rejected before state commit. The importer initializes its category map from the app's authoritative catalog so newly added rule categories are not omitted. If the API is absent, startup continues in browser-only mode. H2 stores a single `APP_PROJECT` record with a schema version and project JSON CLOB; Neon stores the JSON snapshot in one PostgreSQL row. Python validates JSON shape and size before storage; detailed domain validation still runs in the browser when restoring the response.

Import validation should be completed using temporary candidate values before mutating the active project. FET and JSON restore paths validate referenced resources and clash conditions before committing state. New formats or fields must be included in both persistence and backup/restore paths when they are part of the project model.

`tools/verify_fet_roundtrip.py` compares an ATC-generated FET 7.14.2 file with a copy saved by native FET. It normalizes known teacher-name and preferred-start field aliases plus empty optional fields, then checks resources, activities, time constraints, and space constraints. This verifies XML data preservation; it does not execute the browser importer or certify unsupported FET features.

## 7. UI and interaction design

The visual baseline follows the user-provided workspace screenshot: fixed dark sidebar, workspace top bar, overview banner, and metric cards. Existing ATC data, workflow, and export actions remain in the content area. The sidebar collapse state is stored in browser preferences and changes the workspace grid width. CSS variables drive Crisp Sky Light (default) and Dark mode. English/Kiswahili selection is stored as a preference in the top bar. The top-bar theme control toggles between the two themes. The workspace search routes to a matching module or filters activities. Timetable blocks are selected by click; selecting a free slot requests a move. A locked lesson cannot be moved until unlocked. Toasts provide brief inline status; the app does not rely on modal pop-ups.

## 8. Error handling

- CSV parsing and validation errors identify missing columns, invalid values, or row numbers where available.
- FET import reports unsupported active constraint names and makes no project change for rejected files.
- Backup restore validates resource references, schedule collisions, and hierarchy before commit.
- Solver partial results remain visible with placement diagnostics rather than being labeled complete.
- An activity with an empty domain reports counts by break, teacher/student/room unavailability, and room capacity, then suggests relevant setup changes. Activities blocked by already placed lessons name the conflicting teacher, student set, or room. Other partial-search failures name matching compulsory rules when available.
- Storage failures are tolerated; explicit backup export remains available.

## 9. Change impact checklist

When editing the app, inspect and update all relevant areas:

1. State model and local persistence (`L`, `studentMeta`, `acts`, `C`, `LS`, `S`).
2. Relevant CSV template, parser, validation, and import/export mappings.
3. FET import/export mappings and supported-constraint validation.
4. Solver, clash detection, timetable editing, and backup validation.
5. English and Kiswahili UI text, accessibility labels, and both themes where UI changes.
6. SRS requirements/status, this SDD, architecture diagrams, and `DOCUMENTATION_CHANGELOG.md`.
7. Record checks performed and any limitation that remains; never mark an unverified capability complete.
8. Keep Python dependencies in `backend/requirements.txt` and the H2 jar configurable through `H2_JAR`; do not commit generated database files or a local virtual environment.

## 10. Revision record

| Version | Date | Change |
|---|---|---|
| 0.2 | 2026-12-30 | Initial maintained design baseline, including hierarchy-aware student model, browser-only solver and format boundaries. |
| 0.3 | 2026-12-30 | Added Python/Flask API, H2 CLOB project persistence, startup restore and debounced save design. |
| 0.4 | 2026-12-31 | Documented screenshot-guided workspace dashboard, top-bar search, Sky Light default, and Dark mode toggle. |
| 0.5 | 2026-12-31 | Added persistent sidebar collapse behavior and moved language control into the top bar to keep it available while collapsed. |
| 0.6 | 2026-12-31 | Documented max-hours-per-day rule evaluation and FET/CSV mapping, and linked the weighted FET parity tracker. |
| 0.7 | 2026-12-31 | Documented inherited student-set unavailability and teacher maximum-days-per-week evaluation and serialization. |
| 0.8 | 2026-12-31 | Documented teacher minimum-hours-per-day semantics, hard complete-schedule validation, CSV flag, and FET XML mapping. |
| 0.9 | 2026-12-31 | Documented activity preferred starting-time scoring, hard-rule checks, CSV columns, and FET XML serialization/import. |
| 0.10 | 2026-12-31 | Documented activity preferred-room solver scoring, hard checks, CSV field, backup validation, and FET mapping. |
| 0.11 | 2026-12-31 | Documented break-time representation, solver and move checks, CSV fields, backup validation, and FET XML mapping. |
| 0.12 | 2026-12-31 | Documented same-start group representation, search scoring, hard checks, CSV IDs, and FET mapping. |
| 0.13 | 2026-12-31 | Documented subject, tag, and subject/tag preferred-room-set semantics and XML/CSV mapping. |
| 0.14 | 2026-12-31 | Documented home-room scope, hierarchy matching, preferred-room override, and FET 7.14 XML fields. |
| 0.15 | 2026-12-31 | Documented preferred-time-slot lists, daily teacher gap rules, and student maximum-days rules. |
| 0.16 | 2026-12-31 | Documented continuous-hour rule scoring, hard checks, manual-move validation, and FET/CSV/backup mapping. |
| 0.17 | 2026-12-31 | Documented preferred activity days, day/hour groups, max span, weekly minimum days, and student-set minimum daily hours. |
| 0.18 | 2026-12-31 | Documented daily room-change scoring/validation and consecutive same-room activity grouping. |
| 0.19 | 2026-12-31 | Documented room capacity lookup, candidate filtering, and FET/CSV/backup serialization. |
| 0.20 | 2026-12-31 | Documented activity-group distinct-room counting, solver penalties/hard checks, serialization, and the weighted 70% estimate. |
| 0.21 | 2026-12-31 | Documented activity preferred-room sets, legacy preferred-time list import, daily/weekly room-change enforcement and interchange, and the weighted 72% estimate. |
| 0.22 | 2026-12-31 | Documented grouped activity preferred-time filters and their solver, CSV, backup, and FET adapter behavior; parity estimate is 75%. |
| 0.23 | 2026-12-31 | Documented student-day-end rule matching, incremental scoring, hard validation, serialization, and the weighted 77% estimate. |
| 0.24 | 2026-12-31 | Documented student-day-start and teacher-day-end matching and validation; weighted estimate is 79%. |
| 0.25 | 2026-12-31 | Documented teacher-day-start matching and validation; weighted estimate is 80%. |
| 0.26 | 2026-12-31 | Documented individual activity day-boundary rules and the weighted 81% estimate. |
| 0.27 | 2026-12-31 | Documented consecutive two/three activity grouping and the weighted 82% estimate. |
| 0.28 | 2026-12-31 | Documented selected activity non-overlap scoring, validation, interchange, and the weighted 83% estimate. |
| 0.29 | 2026-12-31 | Documented selected-slot activity simultaneity limits and the weighted 84% estimate. |
| 0.30 | 2026-12-31 | Documented minimum selected-slot simultaneity and `Allow_Empty_Slots`; weighted estimate is 85%. |
| 0.31 | 2026-12-31 | Documented minimum same-day activity gaps and consecutive-if-same-day semantics; weighted estimate is 86%. |
| 0.32 | 2026-12-31 | Recorded the native FET baseline XML inspection; no parity score change because ATC output round-trip is pending. |
| 0.33 | 2026-12-31 | Added activity-group maximum/minimum occupied-slot evaluation and CSV/FET/backup/manual validation mappings; estimate is 90%. |
| 0.34 | 2026-12-31 | Added complete-overlap-or-separate activity group evaluation and CSV/FET/backup/manual validation mappings; estimate is 91%. |
| 0.35 | 2026-12-31 | Replaced JayDeBeApi/JPype with a Java source-file JDBC bridge used by Flask and H2, removing two Python runtime dependencies. |
| 0.36 | 2026-12-31 | Verified the persistent H2 JDBC bridge with Flask health, empty-project read, validated project write, and read-back; documented Java 17+ runtime. |
| 0.37 | 2026-12-31 | Verified bridge restart persistence and UI serving; revised the parity rubric to account for unsupported FET interchange coverage. |
| 0.38 | 2026-12-31 | Recorded native FET opening evidence and live solver state; browser-to-loopback integration was blocked by process network isolation. |
| 0.39 | 2026-12-31 | Revalidated the live browser solver on the current 14-activity project (14 placed, zero hard conflicts) and documented the 97% weighted parity estimate. |
| 0.40 | 2026-12-31 | Recorded native FET 7.14.2 opening of the exact current ATC export and its 14/14 activity, 28/28 duration report. Native save/reimport and broader FET constraint support remain pending. |
| 0.41 | 2026-12-31 | Successful file imports now invoke shared local-storage and H2 persistence after validation and commit; live browser-to-H2 import persistence remains unverified. |
| 0.42 | 2026-12-31 | Verified Flask/H2 health, project write/read, and read persistence after service restart using an isolated fixture; browser-driven import remains unverified. |
| 0.43 | 2026-12-31 | Verified Chrome H2 startup, 12/12 zero-clash solve, project save, and timetable restore after refresh. Recorded safe rejection of a mismatched old `.fet`; matching-project UI reimport remains open. |
| 0.44 | 2026-12-31 | Fixed FET importer category initialization and verified matching Chrome export/import plus H2 save and refresh restore for 12 activities, 12 locked placements, and 22 constraints. |
| 0.45 | 2026-12-31 | Opened the matching Chrome export in native FET 7.14.2, verified 12 activities and 24 duration units, and saved a native `.fet` copy in the workspace. |
| 0.46 | 2026-12-31 | Updated FET constraint field adapters for native-saved `<Teacher>`, `<Day>`, and `<Hour>` tags while preserving legacy import compatibility. |
| 0.47 | 2026-12-31 | Added a document-level drop handler for `.fet` projects and JSON backups; the handler shares the existing import validation, save, and render path. |
| 0.48 | 2026-12-31 | Added a semantic XML round-trip checker for native FET 7.14.2 save compatibility and recorded its scope and limits. |
| 0.49 | 2026-12-31 | Specified cause-based, actionable solver diagnostics for empty domains and clashes with placed lessons. |
| 0.50 | 2026-12-31 | Added room-building metadata and building-change constraint evaluation, validation, backup, CSV, and FET XML mappings. |
| 0.52 | 2026-12-31 | Documented provider-aware save/load errors and clarified local H2 versus cloud Neon behavior and remaining verification boundaries. |
| 0.53 | 2026-12-31 | Added a bounded post-solve local-polish stage and documented the modeled score's limits relative to native FET cost and global optimization. |
| 0.54 | 2026-12-31 | Documented import and resource expansion of global FET room/building change limits. |
| 0.55 | 2026-12-31 | Documented normalization of global FET teacher/student time rules into the existing per-resource model. |
| 0.56 | 2026-12-31 | Documented decimal constraint-weight preservation and 0.1-step editing. |
| 0.57 | 2026-12-31 | Documented database status states and initial snapshot seeding after an authenticated empty read. |
| 0.58 | 2026-12-31 | Documented same-origin session use, bounded transient retries, and safe save failure diagnostics. |
| 0.59 | 2026-12-31 | Documented local-first persistence and clear fallback status when cloud or browser writes fail. |
| 0.60 | 2026-12-31 | Documented authenticated project-read retry, error feedback, and browser fallback without clearing local data. |
| 0.61 | 2026-12-31 | Documented canonicalization of omitted unavailable-time range boundaries during project import. |
| 0.62 | 2026-12-31 | Documented bounded memoization of failed CSP search states. |
| 0.63 | 2026-12-31 | Documented non-persistent progress redraws and durable timetable save at solver completion. |
| 0.64 | 2026-12-31 | Documented selected-activity minimum-days constraint modeling and adapters. |
| 0.65 | 2026-12-31 | Documented exact FET consecutive-pair XML type preservation and inactive grouped-rule checking. |
| 0.66 | 2026-12-31 | Documented interval-scoped maximum building-change rules and their FET adapters. |
| 0.67 | 2027-01-02 | Documented minimum free periods required between building transitions. |
| 0.68 | 2027-01-02 | Documented preservation of both FET activity-specific preferred-time list XML forms. |
| 0.69 | 2027-01-02 | Documented backward-compatible activity normalization during project restore and cloud save. |
| 0.70 | 2027-01-03 | Documented paired real-day span and room/building change evaluation, import validation, and FET XML mapping. Weighted planning estimate is 81%. |
| 0.71 | 2027-01-03 | Documented real-day maximum-hours and maximum-gaps calculation, the teacher exception, and adapter validation. Weighted planning estimate is 85%. |

Related documents: [SRS](SRS.md), [System Architecture](SYSTEM_ARCHITECTURE.md), [FET Parity Tracker](FET_PARITY_TRACKER.md), [Documentation Change Log](DOCUMENTATION_CHANGELOG.md).

## Chrome fixture verification (0.79)
A repeatable isolated Chrome harness exercises the actual import, solver, and exporters with the university .fet fixture. It confirmed import and exposed a full-rule solver shortfall (19/28). Diagnostic relaxation reached 28/28 but is not a release acceptance result. The harness removes its temporary profile and HTML after each run.

