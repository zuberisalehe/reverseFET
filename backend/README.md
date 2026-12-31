# ATC Timetable Manager Python Backend

The application backend is written in Python with Flask. It stores one complete ATC project snapshot in an embedded H2 file database through a small Java source-file JDBC bridge. This uses the installed Java runtime and H2 jar directly, so Flask does not need a Python-to-JVM bridge package. Locally, Flask serves the HTML from the same origin. The production container serves the API; the Vercel UI accepts an API base URL and Flask allows only the configured frontend origin.

## Requirements

- Python 3.11 or newer.
- Java 17 or newer (H2 is a Java database engine and the bridge uses Java source-file launch mode).
- H2 Database Engine 2.x jar.
- Flask from `requirements.txt`.

## Windows setup

From the repository root, create a virtual environment and install the Python requirements:

```powershell
py -3 -m venv .\backend\.venv
.\backend\.venv\Scripts\python.exe -m pip install -r .\backend\requirements.txt
```

The launcher uses an H2 jar from `%USERPROFILE%\.m2\repository\com\h2database\h2` when present. Otherwise set the `H2_JAR` environment variable to an H2 2.x jar path. The Java bridge source is `backend/H2Bridge.java`; Java compiles it in source-file mode on demand. The Flask process keeps one bridge/JDBC connection alive and serializes requests through it, avoiding repeated H2 file-lock handoffs.

Start the app:

```powershell
powershell -ExecutionPolicy Bypass -File .\backend\run.ps1
```

Open [http://127.0.0.1:8765/](http://127.0.0.1:8765/). Leave the terminal running while using the app and press `Ctrl+C` to stop. On first start, the service creates `backend/data/atc_timetable.mv.db`.

## API

| Method | Path | Behavior |
|---|---|---|
| `GET` | `/api/health` | Checks the service and H2 connection. |
| `GET` | `/api/project` | Returns the stored project-backup JSON, or `404` if no project was saved. |
| `PUT` | `/api/project` | Validates and stores the ATC FET 7.14.2 project-backup JSON, up to 10 MiB. |

When opened through this backend, the UI loads the saved H2 project at startup and saves changes after a short debounce. It also keeps browser storage and downloadable JSON backup behavior as fallbacks. Opening the HTML directly continues to run in browser-only mode.

## H2 data model

`APP_PROJECT` stores `PROJECT_KEY`, `PAYLOAD` (CLOB), `SCHEMA_VERSION`, and `UPDATED_AT`. The JSON payload follows the app backup contract and includes resources, student hierarchy, activities, constraints, placements, and preferences. This keeps current CSV/FET behavior intact while using durable H2 storage. A future multi-project or multi-user feature should migrate the payload to normalized resource and activity tables.

## Security boundary

The development service binds to `127.0.0.1` only and has no authentication. Do not expose it to a network or use it as a public production deployment. Production hosting needs authentication, authorization, HTTPS termination, backup/restore operations, and a deployment-specific database plan.

## Cloud database mode

When `DATABASE_URL` is set, Flask uses PostgreSQL instead of the local H2 bridge. The Vercel deployment uses Neon through its server-side pooled connection string. It never stores the database password in browser code. Cloud database project reads and writes require an admin session; configure both `ATC_ADMIN_PASSWORD` and `ATC_SESSION_SECRET` as sensitive Vercel environment variables. If either value is missing, the API refuses project reads and writes.

Neon Free currently includes 1 GB of PostgreSQL storage and 100 compute-hours per project per month; compute scales to zero when idle. See [Neon Free plan limits](https://neon.com/docs/introduction/plans). Local development without `DATABASE_URL` continues to use H2 and Java 17.
