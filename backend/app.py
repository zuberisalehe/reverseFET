from __future__ import annotations

import glob
import atexit
import base64
import json
import os
import shutil
import subprocess
import threading
from pathlib import Path
from typing import Any

from flask import Flask, jsonify, request, send_file


BACKEND_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BACKEND_DIR.parent
UI_FILE = Path(os.environ.get("ATC_UI_FILE", PROJECT_DIR / "atc-fet-7-14-2-ui.html")).resolve()
DATA_DIR = Path(os.environ.get("ATC_DATA_DIR", BACKEND_DIR / "data")).resolve()
PORT = int(os.environ.get("ATC_PORT", "8765"))
MAX_PROJECT_BYTES = 10 * 1024 * 1024
FRONTEND_ORIGIN = os.environ.get("ATC_FRONTEND_ORIGIN", "").strip().rstrip("/")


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


H2_JAR = find_h2_jar()
DATA_DIR.mkdir(parents=True, exist_ok=True)
JAVA = os.environ.get("JAVA", "") or shutil.which("java")
if not JAVA:
    raise RuntimeError("Java 17 or newer is required to run the H2 JDBC bridge.")
H2_BRIDGE = BACKEND_DIR / "H2Bridge.java"
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_PROJECT_BYTES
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
        run_h2("health")
        return jsonify(status="ok", database="H2")
    except Exception:
        app.logger.exception("H2 health check failed")
        return jsonify(status="unavailable", database="H2"), 503


@app.route("/api/project", methods=["GET", "PUT"])
def project():
    if request.method == "GET":
        try:
            payload = run_h2("get")
            if not payload:
                return jsonify(error="No project has been saved yet"), 404
            return app.response_class(payload, mimetype="application/json; charset=utf-8")
        except Exception:
            app.logger.exception("Could not read project from H2")
            return jsonify(error="Database request failed"), 500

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
        run_h2("save", encoded)
        return jsonify(saved=True)
    except Exception:
        app.logger.exception("Could not save project to H2")
        return jsonify(error="Database request failed"), 500


@app.errorhandler(413)
def project_too_large(_error):
    return jsonify(error="Project body exceeds 10 MiB"), 413


if __name__ == "__main__":
    print(f"ATC Timetable Manager: http://127.0.0.1:{PORT}/")
    print(f"H2 database directory: {DATA_DIR}")
    app.run(host=os.environ.get("ATC_HOST", "127.0.0.1"), port=PORT, threaded=True, use_reloader=False)
