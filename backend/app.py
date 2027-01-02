from __future__ import annotations

import glob
import atexit
import base64
import hmac
import json
import os
import shutil
import subprocess
import threading
import tempfile
from pathlib import Path
from typing import Any

from flask import Flask, jsonify, request, send_file, session
from werkzeug.security import check_password_hash, generate_password_hash


BACKEND_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BACKEND_DIR.parent
UI_FILE = Path(os.environ.get("ATC_UI_FILE", PROJECT_DIR / "atc-fet-7-14-2-ui.html")).resolve()
DATA_DIR = Path(os.environ.get("ATC_DATA_DIR", BACKEND_DIR / "data")).resolve()
PORT = int(os.environ.get("ATC_PORT", "8765"))
MAX_PROJECT_BYTES = 10 * 1024 * 1024
FRONTEND_ORIGIN = os.environ.get("ATC_FRONTEND_ORIGIN", "").strip().rstrip("/")
DATABASE_URL = os.environ.get("DATABASE_URL", "").strip()
POSTGRES_ENABLED = bool(DATABASE_URL)
CLOUD_RUNTIME = bool(os.environ.get("VERCEL"))
H2_ENABLED = not POSTGRES_ENABLED and not CLOUD_RUNTIME
ADMIN_PASSWORD = os.environ.get("ATC_ADMIN_PASSWORD", "")
ADMIN_USERNAME = os.environ.get("ATC_ADMIN_USERNAME", "admin").strip().lower() or "admin"
SESSION_SECRET = os.environ.get("ATC_SESSION_SECRET", "")
USERS_FILE = DATA_DIR / "auth_users.json"
USERS_LOCK = threading.RLock()


def find_h2_jar() -> Path:
    configured = os.environ.get("H2_JAR")
    if configured:
        jar = Path(configured).expanduser().resolve()
        if jar.is_file():
            return jar
        raise RuntimeError(f"H2_JAR does not point to a file: {jar}")
    pattern = Path.home() / ".m2" / "repository" / "com" / "h2database" / "h2" / "*" / "h2-*.jar"
    candidates = [Path(item) for item in glob.glob(str(pattern))]
    if not candidates:
        raise RuntimeError("H2 jar not found. Install the requirements and set H2_JAR to an H2 2.x jar.")
    return sorted(candidates, key=lambda item: item.parent.name)[-1]


if not H2_ENABLED:
    H2_JAR = None
    JAVA = None
else:
    H2_JAR = find_h2_jar()
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    JAVA = os.environ.get("JAVA", "") or shutil.which("java")
    if not JAVA:
        raise RuntimeError("Java 17 or newer is required to run the H2 JDBC bridge.")
H2_BRIDGE = BACKEND_DIR / "H2Bridge.java"
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_PROJECT_BYTES
app.config["SECRET_KEY"] = SESSION_SECRET or "local-development-only-change-me"
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = POSTGRES_ENABLED
H2_PROCESS: subprocess.Popen[str] | None = None
H2_LOCK = threading.Lock()


def run_h2(operation: str, payload: str = "") -> str:
    global H2_PROCESS
    if not H2_BRIDGE.is_file():
        raise RuntimeError(f"H2 bridge source not found: {H2_BRIDGE}")
    with H2_LOCK:
        if H2_PROCESS is None or H2_PROCESS.poll() is not None:
            H2_PROCESS = subprocess.Popen(
                [JAVA, "-cp", str(H2_JAR), str(H2_BRIDGE), str(DATA_DIR), "serve", "default"],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                bufsize=1,
            )
        if H2_PROCESS.stdin is None or H2_PROCESS.stdout is None:
            raise RuntimeError("H2 JDBC bridge did not provide its command streams")
        encoded = base64.b64encode(payload.encode("utf-8")).decode("ascii") if operation == "save" else ""
        H2_PROCESS.stdin.write(f"{operation}\t{encoded}\n")
        H2_PROCESS.stdin.flush()
        raw_response = H2_PROCESS.stdout.readline()
        if raw_response == "":
            error = H2_PROCESS.stderr.read().strip() if H2_PROCESS.stderr else ""
            raise RuntimeError(error or "H2 JDBC bridge stopped without a response")
        response = raw_response.rstrip("\r\n")
        if response.startswith("ERROR\t"):
            raise RuntimeError(response.split("\t", 1)[1])
        if operation == "get":
            return base64.b64decode(response).decode("utf-8") if response else ""
        return response


def run_postgres(operation: str, payload: str = "") -> str:
    try:
        import psycopg
    except ImportError as error:
        raise RuntimeError("Install psycopg[binary] to use PostgreSQL storage.") from error
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL is not configured.")
    with psycopg.connect(DATABASE_URL, connect_timeout=10) as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "CREATE TABLE IF NOT EXISTS app_project ("
                "project_key VARCHAR(80) PRIMARY KEY, payload TEXT NOT NULL, "
                "schema_version INTEGER NOT NULL, updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP)"
            )
            cursor.execute("CREATE TABLE IF NOT EXISTS app_users (username VARCHAR(120) PRIMARY KEY, password_hash TEXT NOT NULL, role VARCHAR(20) NOT NULL, student_set VARCHAR(240), display_name VARCHAR(240) NOT NULL, updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP)")
            if operation == "health":
                cursor.execute("SELECT 1")
                cursor.fetchone()
                return "ok"
            if operation == "get":
                cursor.execute("SELECT payload FROM app_project WHERE project_key = %s", ("default",))
                row = cursor.fetchone()
                return row[0] if row else ""
            if operation == "save":
                cursor.execute(
                    "INSERT INTO app_project (project_key, payload, schema_version, updated_at) "
                    "VALUES (%s, %s, %s, CURRENT_TIMESTAMP) "
                    "ON CONFLICT (project_key) DO UPDATE SET payload = EXCLUDED.payload, "
                    "schema_version = EXCLUDED.schema_version, updated_at = CURRENT_TIMESTAMP",
                    ("default", payload, 1),
                )
                return "saved"
    raise RuntimeError(f"Unknown database operation: {operation}")


def read_users() -> dict[str, dict[str, str]]:
    if POSTGRES_ENABLED:
        import psycopg
        with psycopg.connect(DATABASE_URL, connect_timeout=10) as connection:
            with connection.cursor() as cursor:
                cursor.execute("CREATE TABLE IF NOT EXISTS app_users (username VARCHAR(120) PRIMARY KEY, password_hash TEXT NOT NULL, role VARCHAR(20) NOT NULL, student_set VARCHAR(240), display_name VARCHAR(240) NOT NULL, updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP)")
                cursor.execute("SELECT username,password_hash,role,student_set,display_name FROM app_users")
                return {row[0]: {"password_hash": row[1], "role": row[2], "student_set": row[3] or "", "display_name": row[4]} for row in cursor.fetchall()}
    with USERS_LOCK:
        try:
            value = json.loads(USERS_FILE.read_text(encoding="utf-8"))
            return value if isinstance(value, dict) else {}
        except (FileNotFoundError, json.JSONDecodeError):
            return {}


def write_user(username: str, user: dict[str, str]) -> None:
    if POSTGRES_ENABLED:
        import psycopg
        with psycopg.connect(DATABASE_URL, connect_timeout=10) as connection:
            with connection.cursor() as cursor:
                cursor.execute("CREATE TABLE IF NOT EXISTS app_users (username VARCHAR(120) PRIMARY KEY, password_hash TEXT NOT NULL, role VARCHAR(20) NOT NULL, student_set VARCHAR(240), display_name VARCHAR(240) NOT NULL, updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP)")
                cursor.execute("INSERT INTO app_users(username,password_hash,role,student_set,display_name) VALUES(%s,%s,%s,%s,%s) ON CONFLICT(username) DO UPDATE SET password_hash=EXCLUDED.password_hash,role=EXCLUDED.role,student_set=EXCLUDED.student_set,display_name=EXCLUDED.display_name,updated_at=CURRENT_TIMESTAMP", (username, user["password_hash"], user["role"], user.get("student_set") or None, user["display_name"]))
        return
    with USERS_LOCK:
        users = read_users()
        users[username] = user
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        fd, temporary = tempfile.mkstemp(prefix="auth-users-", suffix=".json", dir=DATA_DIR)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as stream:
                json.dump(users, stream, ensure_ascii=False)
            os.replace(temporary, USERS_FILE)
        finally:
            if os.path.exists(temporary): os.unlink(temporary)


def delete_user(username: str) -> bool:
    if POSTGRES_ENABLED:
        import psycopg
        with psycopg.connect(DATABASE_URL, connect_timeout=10) as connection:
            with connection.cursor() as cursor:
                cursor.execute("DELETE FROM app_users WHERE username=%s AND role <> 'admin'", (username,))
                return cursor.rowcount > 0
    with USERS_LOCK:
        users = read_users()
        if username not in users or users[username].get("role") == "admin": return False
        del users[username]
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        USERS_FILE.write_text(json.dumps(users, ensure_ascii=False), encoding="utf-8")
        return True


def current_role() -> str:
    role = str(session.get("atc_role", ""))
    if role in {"teacher", "student"}:
        user = read_users().get(str(session.get("atc_username", "")))
        if not user or user.get("role") != role:
            session.clear()
            return ""
    if role: return role
    return "admin" if H2_ENABLED else ""


def require_editor_access():
    if current_role() not in {"admin", "teacher"}:
        return jsonify(error="Teacher or administrator access is required"), 403
    return None


def stored_project() -> dict[str, Any] | None:
    raw = run_store("get")
    if not raw: return None
    try: value = json.loads(raw)
    except json.JSONDecodeError: return None
    return value if isinstance(value, dict) else None


def run_store(operation: str, payload: str = "") -> str:
    if POSTGRES_ENABLED:
        return run_postgres(operation, payload)
    if H2_ENABLED:
        return run_h2(operation, payload)
    raise RuntimeError("DATABASE_URL is not configured for the Vercel runtime.")


def require_project_access():
    if POSTGRES_ENABLED and (not ADMIN_PASSWORD or not SESSION_SECRET):
        return jsonify(error="Cloud database authentication is not configured"), 503
    if current_role() not in {"admin", "teacher"}:
        return jsonify(error="Teacher or administrator access is required"), 403
    return None


def stop_h2() -> None:
    global H2_PROCESS
    if H2_PROCESS is None or H2_PROCESS.poll() is not None:
        return
    try:
        if H2_PROCESS.stdin is not None:
            H2_PROCESS.stdin.write("stop\t\n")
            H2_PROCESS.stdin.flush()
        H2_PROCESS.wait(timeout=5)
    except Exception:
        H2_PROCESS.terminate()


atexit.register(stop_h2)


if H2_ENABLED:
    run_h2("health")


@app.after_request
def security_headers(response):
    origin = request.headers.get("Origin", "").rstrip("/")
    if FRONTEND_ORIGIN and origin == FRONTEND_ORIGIN:
        response.headers["Access-Control-Allow-Origin"] = FRONTEND_ORIGIN
        response.headers["Vary"] = "Origin"
        response.headers["Access-Control-Allow-Methods"] = "GET, PUT, OPTIONS"
        response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Cache-Control"] = "no-store"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self' 'unsafe-inline' data: blob:; connect-src 'self'; frame-ancestors 'none'"
    )
    return response


@app.get("/")
@app.get("/index.html")
def index():
    if not UI_FILE.is_file():
        return jsonify(error=f"UI HTML file not found: {UI_FILE}"), 404
    return send_file(UI_FILE, mimetype="text/html", conditional=False)


@app.get("/api/health")
def health():
    try:
        run_store("health")
        return jsonify(
            status="ok",
            database="PostgreSQL" if POSTGRES_ENABLED else "H2" if H2_ENABLED else "unconfigured",
            authRequired=POSTGRES_ENABLED,
        )
    except Exception:
        app.logger.exception("Database health check failed")
        return jsonify(status="unavailable", database="PostgreSQL" if POSTGRES_ENABLED else "H2" if H2_ENABLED else "unconfigured"), 503


@app.get("/api/session")
def session_status():
    return jsonify(
        authRequired=POSTGRES_ENABLED,
        authenticated=bool(current_role()),
        configured=bool(ADMIN_PASSWORD and SESSION_SECRET) if POSTGRES_ENABLED else True,
        user={"username": session.get("atc_username", "local"), "displayName": session.get("atc_display_name", "Local administrator"), "role": current_role(), "studentSet": session.get("atc_student_set", "")},
    )


@app.post("/api/login")
def login():
    if POSTGRES_ENABLED and (not ADMIN_PASSWORD or not SESSION_SECRET):
        return jsonify(error="Cloud database authentication is not configured"), 503
    if not request.is_json:
        return jsonify(error="Content-Type must be application/json"), 415
    body = request.get_json(silent=True)
    username = str(body.get("username", "")).strip().lower() if isinstance(body, dict) else ""
    password = body.get("password", "") if isinstance(body, dict) else ""
    if not username or not isinstance(password, str) or len(password) > 1024: return jsonify(error="Enter a valid username and password"), 400
    user = read_users().get(username)
    if username == ADMIN_USERNAME and ADMIN_PASSWORD and hmac.compare_digest(password, ADMIN_PASSWORD):
        user = {"role": "admin", "display_name": "Administrator", "student_set": ""}
    elif not user or not check_password_hash(user.get("password_hash", "!invalid"), password):
        return jsonify(error="Incorrect username or password"), 401
    if user.get("role") not in {"admin", "teacher", "student"}:
        return jsonify(error="This account has no valid access role"), 403
    session.clear()
    session["atc_username"] = username
    session["atc_display_name"] = user.get("display_name") or username
    session["atc_role"] = user["role"]
    session["atc_student_set"] = user.get("student_set", "")
    return jsonify(authenticated=True, user={"username": username, "displayName": session["atc_display_name"], "role": user["role"], "studentSet": session["atc_student_set"]})


@app.post("/api/logout")
def logout():
    session.clear()
    return jsonify(authenticated=False)


@app.route("/api/project", methods=["GET", "PUT"])
def project():
    denied = require_project_access()
    if denied:
        return denied
    if request.method == "GET":
        try:
            payload = run_store("get")
            if not payload:
                return jsonify(error="No project has been saved yet"), 404
            return app.response_class(payload, mimetype="application/json; charset=utf-8")
        except Exception:
            app.logger.exception("Could not read project from %s", "PostgreSQL" if POSTGRES_ENABLED else "H2")
            return jsonify(error="Database request failed"), 500


@app.get("/api/timetable")
def student_timetable():
    if current_role() != "student": return jsonify(error="Student access is required"), 403
    project_data = stored_project()
    if not project_data: return jsonify(error="No timetable is available yet"), 404
    set_name = str(session.get("atc_student_set", ""))
    resources = project_data.get("resources") or {}
    students = resources.get("stud") or []
    meta = project_data.get("studentMeta") or {}
    def overlaps(value: Any) -> bool:
        refs = [str(item).strip() for item in value] if isinstance(value, list) else [part.strip() for part in str(value or "").split("|")]
        def ancestors(name: str) -> set[str]:
            result: set[str] = set(); current = name
            while current and current not in result:
                result.add(current); parent = (meta.get(current) or {}).get("parent"); current = str(parent) if parent else ""
            return result
        assigned_ancestors = ancestors(set_name)
        for ref in refs:
            if ancestors(ref) & assigned_ancestors: return True
        return False
    activities = {item.get("id"): item for item in project_data.get("activities", []) if isinstance(item, dict) and item.get("on", 1)}
    lessons = [item for item in project_data.get("timetable", []) if isinstance(item, dict) and item.get("id") in activities and overlaps(activities[item.get("id")].get("st"))]
    return jsonify(institution=project_data.get("institution", "ATC"), studentSet=set_name, days=resources.get("days", []), hours=resources.get("hours", []), activities=[activities[item["id"]] for item in lessons], timetable=lessons)


@app.route("/api/users", methods=["GET", "POST"])
def users():
    if current_role() != "admin": return jsonify(error="Administrator access is required"), 403
    if request.method == "GET":
        accounts = [{"username": name, "displayName": item.get("display_name", name), "role": item.get("role", "student"), "studentSet": item.get("student_set", "")} for name, item in read_users().items()]
        if ADMIN_PASSWORD: accounts.insert(0, {"username": ADMIN_USERNAME, "displayName": "Administrator", "role": "admin", "studentSet": ""})
        return jsonify(users=accounts)
    body = request.get_json(silent=True)
    if not isinstance(body, dict): return jsonify(error="Account details are required"), 400
    username = str(body.get("username", "")).strip().lower()
    display_name = str(body.get("displayName", "")).strip()
    role = str(body.get("role", ""))
    password = body.get("password", "")
    student_set = str(body.get("studentSet", "")).strip()
    if len(username) < 3 or len(username) > 120 or not username.replace(".", "").replace("_", "").replace("-", "").isalnum(): return jsonify(error="Username must be 3–120 letters or numbers (dot, underscore, and dash allowed)"), 400
    if username == ADMIN_USERNAME: return jsonify(error="This username is reserved for the environment administrator"), 400
    if role not in {"teacher", "student"}: return jsonify(error="Choose teacher or student access"), 400
    if not isinstance(password, str) or not 10 <= len(password) <= 256: return jsonify(error="Password must contain 10–256 characters"), 400
    if not display_name: return jsonify(error="Enter the account holder's name"), 400
    if role == "student":
        project_data = stored_project()
        known_sets = ((project_data or {}).get("resources") or {}).get("stud") or []
        if student_set not in known_sets: return jsonify(error="Choose a student set from the timetable project"), 400
    elif student_set: return jsonify(error="Teacher accounts do not use a student set"), 400
    write_user(username, {"password_hash": generate_password_hash(password), "role": role, "student_set": student_set, "display_name": display_name})
    return jsonify(saved=True), 201


@app.delete("/api/users/<username>")
def remove_user(username: str):
    if current_role() != "admin": return jsonify(error="Administrator access is required"), 403
    if username.strip().lower() == ADMIN_USERNAME: return jsonify(error="The environment administrator cannot be removed here"), 400
    if not delete_user(username.strip().lower()): return jsonify(error="Account not found"), 404
    return jsonify(deleted=True)

    if not request.is_json:
        return jsonify(error="Content-Type must be application/json"), 415
    try:
        payload: Any = request.get_json()
    except Exception:
        return jsonify(error="Request body must be valid JSON"), 400
    if not isinstance(payload, dict):
        return jsonify(error="Project body must be a JSON object"), 400
    if payload.get("format") != "atc-fet-project" or payload.get("version") != 1 or payload.get("fetVersion") != "7.14.2":
        return jsonify(error="Expected an ATC FET 7.14.2 project backup"), 400
    if not isinstance(payload.get("resources"), dict) or not isinstance(payload.get("activities"), list):
        return jsonify(error="Project is missing required resources or activities"), 400
    if not isinstance(payload.get("constraints"), dict) or not isinstance(payload.get("timetable"), list):
        return jsonify(error="Project is missing required constraints or timetable data"), 400

    encoded = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    try:
        run_store("save", encoded)
        return jsonify(saved=True)
    except Exception:
        app.logger.exception("Could not save project to %s", "PostgreSQL" if POSTGRES_ENABLED else "H2")
        return jsonify(error="Database request failed"), 500


@app.errorhandler(413)
def project_too_large(_error):
    return jsonify(error="Project body exceeds 10 MiB"), 413


if __name__ == "__main__":
    print(f"ATC Timetable Manager: http://127.0.0.1:{PORT}/")
    print(f"H2 database directory: {DATA_DIR}")
    app.run(host=os.environ.get("ATC_HOST", "127.0.0.1"), port=PORT, threaded=True, use_reloader=False)
