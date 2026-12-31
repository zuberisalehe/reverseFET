$ErrorActionPreference = 'Stop'
$backendRoot = $PSScriptRoot
$workspaceRoot = Split-Path -Parent $backendRoot
$pythonBase = Join-Path $env:LOCALAPPDATA 'Programs\Python\Python314\python.exe'
if (-not (Test-Path -LiteralPath $pythonBase)) { $pythonBase = (Get-Command py -ErrorAction Stop).Source }
$venvPython = Join-Path $backendRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $venvPython)) {
    & $pythonBase -m venv (Join-Path $backendRoot '.venv')
    if ($LASTEXITCODE -ne 0) { throw 'Could not create the backend Python virtual environment.' }
}
$python = $venvPython

$env:ATC_UI_FILE = Join-Path $workspaceRoot 'atc-fet-7-14-2-ui.html'
if (-not $env:ATC_DATA_DIR) { $env:ATC_DATA_DIR = Join-Path $backendRoot 'data' }
if (-not $env:H2_JAR) {
    $m2Root = Join-Path $env:USERPROFILE '.m2\repository\com\h2database\h2'
    $candidate = Get-ChildItem -Path $m2Root -Recurse -Filter 'h2-*.jar' -ErrorAction SilentlyContinue |
        Sort-Object FullName -Descending | Select-Object -First 1
    if ($candidate) { $env:H2_JAR = $candidate.FullName }
}

& $python -c 'import flask' 2>$null
if ($LASTEXITCODE -ne 0) {
    throw "Python dependencies are missing. Run: `"$python`" -m pip install -r .\backend\requirements.txt"
}
if (-not (Get-Command java -ErrorAction SilentlyContinue)) { throw 'Java 17 or newer is required for the H2 JDBC bridge.' }
& $python (Join-Path $backendRoot 'app.py')
if ($LASTEXITCODE -ne 0) { throw "Backend stopped with exit code $LASTEXITCODE" }
