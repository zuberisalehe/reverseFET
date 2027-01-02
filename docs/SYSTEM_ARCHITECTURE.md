# System Architecture

**Product:** ATC Timetable Manager — FET 7.14.2 Simple UI  
**Architecture Document version:** 0.80
**Last updated:** 2027-01-03

## Authentication and role boundaries (0.80)

```mermaid
flowchart LR
  Browser[ATC sign-in and dashboard] -->|username/password| API[Flask API]
  API -->|verify hash or bootstrap admin| Auth[(app_users)]
  API -->|signed session: admin/teacher/student| Browser
  Browser -->|admin or teacher: project read/write| API
  API --> Project[(app_project)]
  Browser -->|student: own timetable only| API
  API -->|filter by assigned student-set hierarchy| Project
  API -->|filtered placements and lesson details| Browser
```

The browser does not receive provider-identifying database status. Authorization is checked in Flask, so hiding editor controls is not the access boundary. Student sessions cannot call the project or user-management APIs.

## FET 7.14 patch-version import boundary (0.78)

The FET adapter accepts `7.14.x` project roots and records the actual source version, while export remains fixed to 7.14.2. A PowerShell fixture validator independently checks the XML structure and names referenced by activities, active constraints, and time slots against both the app's static constraint-type allowlist and importer source. Passing this check only establishes fixture shape and type-name presence; browser import, solving, output round-trip, and native FET acceptance require separate evidence.

## Multi-resource activity model (0.77)

The activity model preserves scalar compatibility by storing multi-resource names in a pipe-separated value and exposing shared parsing/overlap helpers. FET imports repeated child nodes and emits them again on export. UI editing, CSV parsing, core clash/availability checks, student capacity, and modeled teacher rules consume resource sets. The end-to-end sample and native FET save/reimport remain unverified; resource-specific code paths still require review before full parity.

```mermaid
flowchart LR
  FET[7.14.x XML with repeated Teacher / Students nodes] --> Importer
  Importer -->|joins repeated names| Values[Activity teacher/student reference values]
  Values --> Helpers[Reference parsing and set-aware overlap]
  Helpers --> Solver[Clash checks and modeled constraints]
  Helpers --> Output[Grid, CSV, backup, and repeated FET XML nodes]
  Output -->|always emits 7.14.2| XML[.fet export]
  Output -. full fixture round-trip still required .-> Native[Native FET 7.14.2]
```

## Database state and initial project persistence (0.57)

The frontend treats database health, authentication, and project existence as separate states. The health check identifies Neon, the session endpoint determines whether shared access is available, and the project endpoint either returns the saved snapshot or 404. When authenticated access sees an empty database, the UI queues a debounced initial save of the current browser project. The bilingual status message surfaces sign-in requirements and save/load outcomes; browser local storage remains the local fallback. No database password or session secret is placed in frontend assets.

```mermaid
flowchart LR
  UI[Browser UI and local project state]
  Status[Bilingual database status]
  Health[Flask health and session routes]
  Project[Flask project read/write routes]
  Neon[(Neon PostgreSQL)]
  Local[Browser localStorage]
  UI -->|health then session| Health
  Health -->|database health| Neon
  Health --> Status
  UI -->|authenticated read| Project
  Project -->|snapshot or empty 404| UI
  UI -->|first snapshot after 404| Project
  Project -->|save/load| Neon
  UI -->|fallback| Local
```

## Save reliability and diagnostics (0.58)

Project writes carry the same-origin admin session cookie. The browser retries one time for network errors and gateway responses (502–504), while other HTTP errors surface the safe API message and status in a toast and persistent provider-state indicator. Detailed database exceptions remain server-side. This improves transient recovery and diagnosis without disclosing database connection details.

## Local-first fallback path (0.59)

The browser serializes each project mutation to `localStorage` before starting the asynchronous Neon write. Neon failure therefore does not discard the project state; it changes the visible provider state to local fallback and keeps edits on the browser copy. If the local write itself fails, the UI directs the user to download a project backup. The first snapshot bootstrap follows the same local-first order.

## Shared-project read fallback (0.60)

Reads carry same-origin session credentials and retry one time for network and gateway errors. If the shared snapshot still cannot load or import, the current in-memory project is saved locally when possible, cloud sync is disabled for that page session, and the provider state reports local fallback with the returned HTTP/API diagnostic. The local project is preserved across subsequent reloads.

## Mornings-Afternoons real-day rule path (0.70)

The constraint adapters validate real-day span and room/building change rules against the project mode and paired half-day count. For a valid Mornings-Afternoons project, the solver evaluator and complete timetable checks group a placement using `floor(dayIndex / 2)`. CSV, backup, manual move checks, and FET XML import/export consume the same real-day scope. Interval-scoped building changes apply the selected hour bounds to both halves before counting transitions across the real-day pair.

Real-day maximum hours and gaps share the validated scope. Teacher hours sum activity duration, student-set hours count a union across each pseudo-day with the afternoon cells offset, and daily gap counts are accumulated across each pair. Teacher max-gap rules can retain the one-real-day-plus-one exception. The solver, complete schedule validator, locked FET placement checks, manual grid moves, backup validator, and CSV/XML adapters consume this representation.

Student-set maximum continuous hours per real day uses the paired-mode validator and retains the `ConstraintStudentsSetMaxHoursContinuouslyRealDays` type. Solver and manual checks reuse consecutive-run evaluation per pseudo-day, which allows the midday break to interrupt a run. CSV and backup carry the XML type and real-day marker.

Tag-specific maximum daily and consecutive hours share the teacher/student workload evaluators with an optional activity-tag filter. The FET adapter expands global teacher/student forms to per-resource rules, while the project model stores the tag and canonical XML type in the optional rule metadata. CSV and backup preserve the tag; solver, locked validation, manual moves, and export use the same filter.

## Unavailability rule import normalization (0.61)

The project-backup adapter canonicalizes sparse unavailable-time specs at the storage boundary: missing start means the first period, and missing end means after the final period. It validates and stores the canonical range before the solver and timetable checks consume the data, preserving existing full-day and partial-day rule semantics.

## Bounded solver dead-state cache (0.62)

The recursive CSP fallback maintains a per-run cache keyed by canonical activity placements. It reuses only proven failed states, resets before each solve, and clears at a fixed capacity to cap memory. This reduces repeated search work without changing the constraint model or claiming a benchmark improvement; parity scoring remains unchanged until solve-quality and performance are measured on representative FET projects.

## Solver UI and persistence separation (0.63)

Progress and elapsed-time redraws are transient and do not serialize the project or enqueue cloud persistence. Project changes continue using the persistent redraw path, and solver completion writes the returned full or best partial timetable through the regular local-first save path.

## Selected-activity minimum-days constraint (0.64)

The domain model now represents FET minimum-days spacing on an explicit activity-ID set when the rule is not exactly subject-wide. Its pairwise evaluator applies day distance and the `Consecutive_If_Same_Day` exception consistently in candidate scoring, schedule validation, backup load, and manual timetable moves. XML and CSV adapters preserve the selected IDs and flag; subject-wide rules keep their existing compact category.

## Interval-scoped building changes (0.66)

The constraint adapter maps FET daily interval building-change rules to the existing teacher/student-set building-change categories with an hour-bound specification. Global FET rules expand to known resources; scoped XML aliases normalize to per-resource types for reliable export. Solver and validation paths filter activity starts to the selected hour interval before counting transitions. The model intentionally does not reinterpret real-day interval rules until the calendar can identify morning/afternoon day pairs.

## Minimum gaps between building changes (0.67)

The rule evaluator groups each affected teacher or student set's classes by day, orders them by start hour, and measures empty periods only when successive classes use different building values. Weighted deficits feed candidate scoring; compulsory deficits reject a candidate and are checked again for complete schedules, imports, backups, and manual moves. Global FET teacher/student variants expand to available resources and export through specific teacher/student-set FET constraints.

## Activity preferred-time XML compatibility (0.68)

Activity preferred-time slot sets retain a validated FET XML tag in their rule spec. Import accepts the legacy starting-times list and the preferred-time-slots form; export emits the matching count and slot element names. The same slot array feeds solver filtering, manual move checks, backup validation, and the `preferred_slots`/`xml_type` CSV columns.

## Backup activity migration (0.69)

The restore adapter now migrates legacy activity aliases and scalar types before checking resource membership. It trims and normalizes references, resolves a case-insensitive match only when unique, maps an absent tag to `General`, and canonicalizes duration, ID, and active state. Invalid unmatched resources remain rejected with field-specific feedback. A cloud restore that changed activity records sets the existing initial-seed/save flag so the canonical snapshot is written after backend sync becomes ready.

## Student-set reference compatibility (0.74)

The restore boundary recognizes singular/plural student-set activity aliases and unwraps common name-bearing objects and one-item arrays. Reference matching uses NFKC normalization, strips Unicode format marks, collapses whitespace, and compares case-insensitively. Before validating a cloud snapshot, `initializeBackendSync` collects student-set names referenced by activities and student constraints, then merges only missing references found in the browser roster plus any missing hierarchy parents and their metadata. A valid restore queues the canonical merged snapshot for cloud persistence. The importer still rejects ambiguous or unmatched references with the activity ID and value; the fallback path preserves browser state if restore fails.

The deployed UI confirmed that the affected project restored through Neon and that the repaired project snapshot was saved.

## Teacher maximum-span exception (0.75)

The FET adapter maps `Allow_One_Day_Exception_Plus_One` into `Teachers max span` rule metadata and writes it back on export. `dailySpanExcess` applies at most one period of exception across the teacher's days and is shared by candidate scoring, full-schedule checks, FET locked-placement validation, project-backup validation, and manual timetable moves. Constraints CSV uses `allow_one_day_exception_plus_one`; backup snapshots carry the boolean in the existing rule spec. A bilingual checkbox in the Constraints editor updates the rule and clears generated placements so the next solve uses the changed policy.

## Cloud persistence addendum (0.51)

Vercel serves the Flask UI and API from one origin. The API writes the shared project snapshot to Neon PostgreSQL using the server-only `DATABASE_URL`; local mode with no database URL continues using the H2/JDBC bridge. An HttpOnly signed session protects cloud project reads and writes. The Neon free database can scale to zero when idle and is limited by its plan quotas.

The production check confirmed the Neon health route and admin login. The database is currently empty; no live project data was inserted by deployment verification.

## Storage feedback addendum (0.52)

The UI labels project save/load failures with the provider name reported by the health API. A cloud project-load failure is shown to the user before browser-storage fallback, so missing cloud state is not silent.

## Solver review addendum (0.53)

The solver output path includes a post-solve evaluator that applies the candidate scoring function to the returned complete or best partial schedule in stable activity-ID order. Complete schedules receive up to two bounded passes over unlocked activities; legal single-activity moves are kept only when they lower the modeled score. The numeric result and accepted pass count are shown with an explicit scope note. This is an ATC estimate and does not claim native FET cost equivalence or global optimization.

## Global resource-change constraints addendum (0.54)

The FET format adapter recognizes global teacher and student maximum room/building change rules with day/week scope. It expands them to the imported roster before state enters the existing domain and solver pipeline. Exports retain current-roster behavior through individual resource constraints; adding resources later needs corresponding rules.

## Global time-constraint import addendum (0.55)

The same adapter normalization handles supported global teacher/student gap, daily/continuous-hour, daily-span, minimum/maximum-days, and minimum-daily-hours rules. It copies global weights and empty-day behavior into the per-resource domain model before validation and solving. Global teacher rules target all imported teachers; global student rules target leaf student sets to avoid applying a stronger duplicate parent-set rule. Future additions to the resource roster do not inherit previously expanded global rules.

## FET weight precision addendum (0.56)

The `.fet`, CSV, and backup adapters accept finite numeric weights throughout 0–100 and preserve decimals. The presentation layer exposes a 0.1% slider step for editing these values; hard-rule checks continue to use exactly 100% as their cutoff.

## 1. Context and deployment boundary

The browser UI is still delivered as one HTML file. It can be opened directly for browser-only operation or served by Python/Flask. Local Flask binds to loopback and stores one project snapshot in H2. Vercel serves the HTML and JSON API from one origin and stores the snapshot in Neon PostgreSQL; reads and writes require the signed admin session. Neither mode provides multi-user editing.

```mermaid
flowchart LR
  User[Administrator or timetable reader]
  App[ATC Timetable Manager<br/>single HTML file in browser]
  Backend[Python / Flask<br/>local HTTP API]
  H2[H2 file database<br/>local]
  Neon[Neon PostgreSQL<br/>Vercel]
  Files[Local files<br/>CSV, .fet XML, JSON backup]
  Storage[Browser localStorage<br/>optional project persistence]
  Printer[Browser print dialog]
  FET[Native FET 7.14.2<br/>optional external validation]
  User -->|clicks and data entry| App
  Files -->|import| App
  App -->|CSV / XML / .fet / JSON download| Files
  App <-->|fallback persistence| Storage
  App <-->|same-origin project API| Backend
  Backend -->|local adapter| H2
  Backend -->|cloud adapter| Neon
  App --> Printer
  Files <-->|open exported .fet project| FET
```

## 2. Logical architecture

```mermaid
flowchart TB
  subgraph Browser[Browser process]
    Presentation[Presentation layer<br/>views, theme, language, event delegation]
    AppState[Application state<br/>resources, activities, rules, placements]
    Domain[Domain services<br/>validation, hierarchy, clashes, daily and continuous-hour rules]
    Engine[Timetable engine<br/>candidate generation, scoring, search, diagnostics]
    Review[Post-solve modeled soft-rule penalty review]
    Adapters[Format adapters<br/>CSV, timetable XML, project JSON]
    FetAdapter[FET XML adapter<br/>global resource-rule expansion]
    Platform[Browser platform APIs<br/>File input, Blob/download, localStorage, print]
    Presentation <--> AppState
    AppState <--> Domain
    Domain <--> Engine
    Engine --> Review --> Presentation
    AppState <--> Adapters
    AppState <--> FetAdapter
    Presentation --> Platform
    Adapters <--> Platform
    FetAdapter <--> Platform
  end
  subgraph LocalService[Local backend process]
    Flask[Python Flask<br/>UI host and JSON API]
    Bridge[Java source-file JDBC bridge]
    H2[H2 file database]
    Flask --> Bridge --> H2
  end
  Human[User] --> Presentation
  InputFiles[CSV / FET / backup files] <--> Adapters
  Platform <--> Device[User device]
  Presentation <-->|same-origin HTTP| Flask
```

## 3. Component responsibilities

| Component | Responsibility | Main implementation areas |
|---|---|---|
| Presentation | Screenshot-guided workspace dashboard, persistent/collapsible sidebar and top bar, module views, Sky/Dark and language controls, workspace search, timetable grid, inline feedback. | View functions, delegated action handlers, CSS. Sidebar state is kept in browser preferences. |
| Application state | Holds the current institution, resources, constraints, activities, schedule, preferences, and solver progress. | `L`, `studentMeta`, `acts`, `C`, `LS`, `S`. |
| Domain services | Resource references, student ancestry/overlap, clash checks, teacher/student/room availability, break slots, same-start and complete-overlap activity groups, subject/tag room preference sets and teacher/student home rooms, gap/day limits, preferred time-slot lists, occupied-slot group limits, daily maximum-hours, teacher/student maximum-days, minimum-hours, and exact activity time/room preferences. | Helpers including `studentSetsOverlap`, `clash`, `overlapsBreak`, `sameStartGroupsFor`, `activitiesCompleteOverlapViolations`, `preferredRoomRulesFor`, `preferredSlotRuleAllows`, `activitiesMaxOccupiedSlotsExcess`, `activitiesMinOccupiedSlotsDeficit`, `dailyHoursFor`, `maxDaysExcess`, and rule scoring. |
| Timetable engine | Candidate generation, ranking, chunked search, recovery, partial-result diagnostics, bounded single-activity local polish, and modeled soft-rule review. | Solver functions and scheduler callbacks. Every polish move passes complete hard-rule validation. The review score is not native FET cost or a globally optimized objective. |
| CSV adapter | Download module data/templates and parse/validate module imports. | `moduleCSV`, `parseCSV`, `importModuleCSV`. |
| FET adapter | Read supported FET 7.14.x projects and generate FET 7.14.2 project XML, including expansion of global room/building-change and time rules to the imported roster. | `importFetProject`, `buildFetXML`. |
| Timetable/backup adapters | Export a FET-style per-student-set HTML grid, flat CSV, self-contained grid XHTML/XML, and project backup; validate backup restore. | `timetableHTML`, `timetableCSV`, `timetableXML`, `downloadTimetable`. |
| Browser platform adapter | File selection, file download, optional browser persistence, printing. | File input, Blob/object URL, localStorage, print APIs. |
| Python HTTP service | Serves the HTML, provides health and project endpoints, validates the backup envelope and enforces payload size. | `backend/app.py`. |
| H2 persistence adapter | Opens a JDBC connection and reads/writes the single project snapshot row. | `backend/H2Bridge.java`, launched by `backend/app.py` with the H2 JDBC jar. |

## 4. Data flow: generation and export

```mermaid
sequenceDiagram
  actor User
  participant UI as Browser UI
  participant State as Project state
  participant Rules as Rule and clash checks
  participant Solver as JavaScript solver
  participant Export as Format adapter
  User->>UI: Start solver
  UI->>State: Read active activities and rules
  UI->>Solver: Build domains and search
  loop Candidate placements
    Solver->>Rules: Check resources, hierarchy, time rules
    Rules-->>Solver: Allowed / blocked and score
    Solver-->>UI: Progress and best placement
  end
  Solver-->>State: Complete or partial schedule
  Solver->>Rules: Re-evaluate modeled soft penalties
  Rules-->>UI: ATC estimate and scope note
  User->>UI: Request export
  UI->>Export: Serialize selected format
  Export-->>User: Browser file download or print view
```

## 4.1 Data flow: backend startup and autosave

```mermaid
sequenceDiagram
  participant Browser as Browser UI
  participant Flask as Python Flask
  participant H2 as H2 database
  Browser->>Flask: GET /api/health
  Flask->>H2: SELECT 1
  H2-->>Flask: Connected
  Flask-->>Browser: H2 status
  Browser->>Flask: GET /api/project
  Flask->>H2: Read default project CLOB
  H2-->>Flask: Project JSON or no row
  Flask-->>Browser: JSON or 404
  Note over Browser: Validate restore in app, then debounce edits
  Browser->>Flask: PUT /api/project (project backup JSON)
  Flask->>H2: MERGE default project row
  H2-->>Flask: Commit
  Flask-->>Browser: Saved
```

## 5. Data flow: FET import and safety boundary

```mermaid
flowchart TD
  A[Select .fet file] --> B[Parse XML and verify FET version]
  B --> C[Read resources and nested student hierarchy]
  C --> D[Validate activities and references]
  D --> E[Inspect active constraints]
  E -->|all supported| F[Validate locked placements and clashes]
  E -->|unsupported active rule| X[Reject import with reason]
  F -->|valid| G[Commit project state]
  F -->|invalid| X
```

The FET importer is intentionally fail-closed for active unsupported constraint types. It must not silently drop a rule and present the resulting project as equivalent. `.fet` export uses only the application's supported data and constraints; validate interoperability in native FET when a release depends on it.

The dependency-free `tools/verify_fet_roundtrip.py` compares ATC export and native-saved XML after normalizing known aliases. It checks data preservation at the XML layer and reports that browser import was not exercised; UI import and broader supported-constraint coverage remain separate verification gates.

Solver failure diagnostics inspect the legal time-room domain before reporting an empty-domain cause. They count blocked candidate combinations for breaks, teacher/student/room unavailability, and capacity, then name schedule-conflicting resources or relevant compulsory rules when the search remains incomplete. This gives users repair guidance without relaxing their hard constraints.

Room buildings are represented in the shared constraint map as room-to-building metadata. FET export writes the distinct names to `Buildings_List` and the assignment to each room. Solver and manual validation use this mapping when evaluating teacher/student-set maximum building changes per day or week; CSV, JSON backup, and FET import/export carry the same rule scope.

## 6. Student-set relationship

```mermaid
flowchart TD
  Y[Year] --> G1[Group A]
  Y --> G2[Group B]
  G1 --> S1[Subgroup A1]
  G1 --> S2[Subgroup A2]
  S1 -. overlaps for scheduling .- Y
  S1 -. overlaps for scheduling .- G1
```

Two student sets conflict when they are equal or one is an ancestor of the other. Sibling groups/subgroups do not overlap under the current model. A timetable view for a parent includes placements assigned to its descendants.

## 7. Trust boundaries and operational considerations

- Imported files are untrusted input and must be parsed and validated before project mutation.
- The optional backend uses loopback HTTP and local H2 file storage; it does not expose a remote service.
- Browser `localStorage` is device/browser-specific and can be cleared or unavailable; JSON project backup is the portable recovery path.
- Downloaded files may contain institution and timetable information. File handling and sharing remain the user's responsibility.
- Large search spaces may consume browser time; solver work is chunked for UI responsiveness, but performance depends on activity count, resource count, and constraints.

## 8. Architecture decisions and limitations

| Decision | Reason / consequence |
|---|---|
| One self-contained HTML UI plus an optional Python backend | Preserves direct file use while enabling H2 persistence; backend users need Python, Flask, Java 17+, and H2. |
| Client-side JavaScript solver | Runs without a server; not native FET and supports only the modeled constraint subset. |
| String names as resource keys | Simple CSV and UI handling; renames and duplicate names must be handled carefully. |
| Explicit FET constraint whitelist | Prevents silent loss of unsupported active constraints; reduces the range of accepted `.fet` files. |
| Browser local storage plus JSON backup | Convenient persistence with explicit portable backup; no multi-user synchronization. |
| Store one project JSON CLOB in H2 | Uses the app's validated backup contract and keeps current features compatible; not optimized for reporting or multiple projects. |

## 9. Revision record

| Version | Date | Change |
|---|---|---|
| 0.2 | 2026-12-30 | Initial architecture record for the current HTML implementation and student hierarchy changes. |
| 0.3 | 2026-12-30 | Added Python/Flask local service, H2 storage, same-origin API, and startup/autosave flow. |
| 0.4 | 2026-12-31 | Updated presentation architecture for screenshot-guided dashboard, top-bar search, Sky default, and Dark mode toggle. |
| 0.5 | 2026-12-31 | Added persisted sidebar collapse state and top-bar language control. |
| 0.6 | 2026-12-31 | Added maximum-hours-per-day constraint handling to the solver and FET interchange flow. |
| 0.7 | 2026-12-31 | Added student-set unavailability and teacher maximum-days-per-week handling to the solver and FET interchange flow. |
| 0.8 | 2026-12-31 | Added teacher minimum-hours-per-day constraint through solver scoring/final validation and CSV/FET adapters. |
| 0.9 | 2026-12-31 | Added activity preferred starting-time processing through import, solver scoring/hard validation, backup validation, CSV, and FET export. |
| 0.10 | 2026-12-31 | Added activity preferred-room processing through solver candidate scoring/hard checks, CSV, project backup, and FET XML. |
| 0.11 | 2026-12-31 | Added break-time enforcement in placement/search/restore paths and CSV/FET serialization. |
| 0.12 | 2026-12-31 | Added same-start group XML/CSV mapping and solver/move/backup enforcement. |
| 0.13 | 2026-12-31 | Added subject/tag/subject-tag preferred-room sets across solver, CSV, backup, and FET XML interchange. |
| 0.14 | 2026-12-31 | Added teacher/student home-room rules with hierarchy-aware application and preferred-room precedence. |
| 0.15 | 2026-12-31 | Added activity preferred time-slot lists, teacher daily max gaps, and student-set weekly max days. |
| 0.16 | 2026-12-31 | Added teacher/student-set maximum consecutive hours to domain rules, manual move validation, and FET/CSV/backup adapters. |
| 0.17 | 2026-12-31 | Extended domain rules and adapters with preferred days, same-day/hour activity groups, daily span, minimum days, and student minimum daily hours. |
| 0.18 | 2026-12-31 | Added domain room-change counters and same-room-if-consecutive group evaluation to solver and format adapters. |
| 0.19 | 2026-12-31 | Added room capacity data flow from FET/CSV/backup to solver room-domain filtering and FET room export. |
| 0.20 | 2026-12-31 | Added activity-group room-diversity evaluation and FET/CSV/backup adapters; parity tracker now estimates 70%. |
| 0.21 | 2026-12-31 | Extended constraint adapters and validation for activity preferred-room lists, legacy preferred-time lists, and teacher/student daily or weekly room-change limits; parity tracker now estimates 72%. |
| 0.22 | 2026-12-31 | Added grouped activity preferred-time selectors through CSV, solver, backup, and FET adapters; parity tracker now estimates 75%. |
| 0.23 | 2026-12-31 | Added activities-end-students-day selector rules through solver, CSV, backup, manual validation, and FET adapters; parity tracker now estimates 77%. |
| 0.24 | 2026-12-31 | Added activities-begin-students-day and activities-end-teachers-day selectors through solver, CSV, backup, manual validation, and FET adapters; parity tracker now estimates 79%. |
| 0.25 | 2026-12-31 | Added activities-begin-teachers-day selector through solver, CSV, backup, manual validation, and FET adapters; parity tracker now estimates 80%. |
| 0.26 | 2026-12-31 | Added individual activity begin/end student/teacher day rules through solver, CSV, backup, manual validation, and FET adapters; parity tracker now estimates 81%. |
| 0.27 | 2026-12-31 | Added two/three activity grouped constraints through solver, CSV, backup, manual validation, and FET adapters; parity tracker now estimates 82%. |
| 0.28 | 2026-12-31 | Added selected activity non-overlap constraints through solver, CSV, backup, manual validation, and FET adapters; parity tracker now estimates 83%. |
| 0.29 | 2026-12-31 | Added selected-slot maximum activity simultaneity through solver, CSV, backup, manual validation, and FET adapters; parity tracker now estimates 84%. |
| 0.30 | 2026-12-31 | Added selected-slot minimum activity simultaneity and empty-slot behavior through solver, CSV, backup, manual validation, and FET adapters; parity tracker now estimates 85%. |
| 0.31 | 2026-12-31 | Added selected activity minimum-gap constraints through solver, CSV, backup, manual validation, and FET adapters; parity tracker now estimates 86%. |
| 0.32 | 2026-12-31 | Recorded the local FET 7.14.2 Official-mode baseline file and XML inspection; app-generated project interoperability remains pending. |
| 0.33 | 2026-12-31 | Added maximum/minimum occupied selected time-slot constraints for activity groups across solver, CSV, backup, manual checks, and FET XML; estimate is 90%. |
| 0.34 | 2026-12-31 | Added complete-overlap-or-separate activity-group constraints across solver, CSV, backup, manual checks, and FET XML; estimate is 91%. |
| 0.35 | 2026-12-31 | Replaced the Python/JVM bridge packages with a Java source-file JDBC subprocess bridge; the Flask API remains the HTTP and validation layer. |
| 0.36 | 2026-12-31 | Documented the persistent JDBC bridge lifecycle and verified the H2 health/read/write path through Flask. |
| 0.37 | 2026-12-31 | Verified H2 data survives bridge restart and recorded the remaining native FET and browser integration verification boundaries. |
| 0.38 | 2026-12-31 | Recorded successful native FET opening of an existing ATC-named project; browser loopback testing is isolated from the backend process environment. |
| 0.39 | 2026-12-31 | Re-ran the client-side solver on the live 14-activity project with complete placement and zero hard conflicts; overall parity estimate is 97%. |
| 0.40 | 2026-12-31 | Recorded native FET 7.14.2 opening of the current ATC export with 14/14 activities and 28/28 duration units. Save/reimport, browser autosave/restore, and uncovered FET constraint families remain verification and implementation gaps. |
| 0.41 | 2026-12-31 | Successful file imports now join the existing UI-to-local-storage/H2 persistence path after validation and state commit; end-to-end browser H2 verification remains open. |
| 0.42 | 2026-12-31 | Verified loopback Flask/H2 health, schema-valid write/read, and read after service restart using an isolated fixture. Browser-driven import persistence remains unverified. |
| 0.43 | 2026-12-31 | Verified the Chrome UI loading from H2, generating a 12/12 zero-clash timetable, saving, and restoring it after refresh. An older mismatched FET project was rejected without changing the current project. |
| 0.44 | 2026-12-31 | FET import now initializes its rule map from the UI model catalog. A Chrome-generated FET export reimported with 12 activities, 12 locked placements, and 22 constraints; H2 restored the same state on refresh. |
| 0.45 | 2026-12-31 | The matching export opened in native FET 7.14.2 with 12/12 activities and 24/24 duration units and was saved as a separate workspace `.fet` copy. Native-copy reimport remains pending. |
| 0.46 | 2026-12-31 | FET XML adapters now read/write the canonical teacher and preferred-start field names observed after native FET save, with legacy aliases retained for existing exports. |
| 0.47 | 2026-12-31 | Browser file intake supports drag-and-drop for `.fet` and JSON files through the same client-side validation and persistence flow as file-picker imports. |
| 0.48 | 2026-12-31 | Documented a semantic XML comparator for native FET save round-trips and its boundary relative to browser importer validation. |
| 0.49 | 2026-12-31 | Documented cause-based solver diagnostics and their separation from hard-rule enforcement. |
| 0.50 | 2026-12-31 | Documented room-to-building metadata and the building-change rule path through solver, interchange, and manual schedule checks. |
| 0.52 | 2026-12-31 | Documented provider-aware storage errors and made the local H2/cloud Neon boundary explicit. |
| 0.53 | 2026-12-31 | Added bounded local polish and modeled soft-rule review to the architecture; recorded the non-native cost and non-global optimization limits. |
| 0.54 | 2026-12-31 | Added global room/building change constraint normalization at the FET import boundary. |
| 0.55 | 2026-12-31 | Added global time-constraint normalization for gaps, hours, span, and workdays. |
| 0.56 | 2026-12-31 | Added decimal weight preservation across format adapters and the UI control. |
| 0.57 | 2026-12-31 | Added explicit database/auth status and initial snapshot bootstrap for an empty Neon database. |
| 0.58 | 2026-12-31 | Added transient write retry and safe HTTP/API diagnostics for public database saves. |
| 0.59 | 2026-12-31 | Added explicit local-first persistence and fallback state when Neon writes fail. |
| 0.60 | 2026-12-31 | Added resilient shared-project reads and local fallback when Neon load fails. |
| 0.61 | 2026-12-31 | Canonicalized omitted start/end periods in imported unavailability constraints. |
| 0.62 | 2026-12-31 | Added bounded per-solve memoization of CSP dead-end states. |
| 0.63 | 2026-12-31 | Separated transient solver redraws from local/cloud persistence writes. |
| 0.64 | 2026-12-31 | Added selected-activity minimum-days rules through the solver, validation, and interchange adapters. |
| 0.65 | 2026-12-31 | Added exact FET consecutive-pair XML tag preservation through constraints CSV and XML adapters. |
| 0.66 | 2026-12-31 | Added interval-scoped building-change evaluation and FET XML/CSV adapters. |
| 0.67 | 2027-01-02 | Added minimum gaps between building-change transitions to solver and interchange layers. |
| 0.68 | 2027-01-02 | Preserved legacy FET activity preferred starting-time list tags across interchange. |
| 0.69 | 2027-01-02 | Added migration of legacy activity fields during cloud and project backup restore. |
| 0.70 | 2027-01-03 | Added a validated paired real-day scope for maximum span and room/building changes across solver and interchange layers. |
| 0.71 | 2027-01-03 | Extended the paired real-day scope to maximum hours and gaps, including the teacher exception; weighted planning estimate is 85%. |
| 0.72 | 2027-01-03 | Added paired real-day interval building-change constraints through adapters, solver, backup, and manual validation. |
| 0.73 | 2027-01-03 | Added student-set maximum consecutive hours per real day through FET interchange, CSV, backup, solver, and manual checks. |
| 0.74 | 2027-01-03 | Added teacher and student-set daily maximum hours scoped to an activity tag. |
| 0.75 | 2027-01-03 | Added teacher and student-set consecutive-hour caps scoped to an activity tag. |

Related documents: [SRS](SRS.md), [SDD](SDD.md), [FET Parity Tracker](FET_PARITY_TRACKER.md), [Documentation Change Log](DOCUMENTATION_CHANGELOG.md).

## Browser fixture verification path (0.79)
The verification harness injects the fixture into an isolated copy of the single-file client and runs import, solve, and XML/CSV/print generation in headless Chrome. It does not connect to Neon or modify saved project data. Current full-constraint solve result is incomplete (19/28); exports are only asserted on complete schedules.

