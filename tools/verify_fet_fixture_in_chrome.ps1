param(
    [Parameter(Mandatory = $true)]
    [string]$FetPath,
    [string]$AppPath = (Join-Path $PSScriptRoot '..\atc-fet-7-14-2-ui.html'),
    [string]$ChromePath = 'C:\Program Files\Google\Chrome\Application\chrome.exe',
    [int]$TimeoutSeconds = 90,
    [switch]$RelaxActivitySpacing,
    [switch]$IgnoreAllFetConstraints,
    [switch]$SummaryOnly,
    [string[]]$DisableCategories = @()
)

$ErrorActionPreference = 'Stop'
$fetFile = (Resolve-Path -LiteralPath $FetPath).Path
$appFile = (Resolve-Path -LiteralPath $AppPath).Path
if (-not (Test-Path -LiteralPath $ChromePath -PathType Leaf)) { throw "Chrome executable not found: $ChromePath" }

$appSource = Get-Content -LiteralPath $appFile -Raw
$fetSource = Get-Content -LiteralPath $fetFile -Raw
$fixtureBase64 = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($fetSource))
$hookIndex = $appSource.IndexOf('// Restore the server project first when available, then render and enable writes.')
if ($hookIndex -lt 0) { throw 'Could not find the app initialization boundary.' }

$testHooks = @'
      window.__fetFixtureTest = {
        importProject: importFetProject,
        start: startSolver,
        running: () => !!S.run,
        snapshot: () => ({mode:S.fetMode,activities:acts.filter(item=>item.on).length,placed:LS.length,clashes:S.conf,hardValid:solverScheduleHardValid(LS),searchNodes:solverNodes,constraints:Object.values(C).reduce((sum,rules)=>sum+rules.filter(rule=>rule[3]).length,0),ruleCounts:Object.fromEntries(Object.entries(C).map(([category,rules])=>[category,rules.filter(rule=>rule[3]).length]).filter(([,count])=>count)),domains:acts.filter(item=>item.on).map(item=>({id:item.id,count:(solverDomains.get(item.id)||[]).length})),unplaced:acts.filter(item=>item.on&&!LS.some(lesson=>lesson.id===item.id)).map(item=>({id:item.id,subject:item.su,teacher:item.te,students:item.st})),messages:S.msgs.slice(0,8)}),
        relaxActivitySpacing: () => {for(const category of ['Min days between','Activities min days','Activities same start'])for(const rule of C[category]||[])rule[3]=0;},
        disableCategories: names => {for(const category of names)for(const rule of C[category]||[])rule[3]=0;},
        ignoreAllConstraints: () => {for(const [category,rules] of Object.entries(C))if(category!=='Room capacities')for(const rule of rules)rule[3]=0;},
        solveSync: () => {
          const oldSetInterval=window.setInterval,oldClearInterval=window.clearInterval;
          window.setInterval=()=>0;window.clearInterval=()=>{};
          try{startSolver();let steps=0;while(S.run&&steps<100000){stepSolver();steps++;}if(S.run)throw new Error('Solver step limit reached.');return window.__fetFixtureTest.snapshot();}
          finally{window.setInterval=oldSetInterval;window.clearInterval=oldClearInterval;}
        },
        fet: buildFetXML,
        csv: timetableCSV,
        scheduleXml: timetableXML,
        html: timetableHTML
      };
'@
$appSource = $appSource.Insert($hookIndex, $testHooks)
$relaxScript = if ($IgnoreAllFetConstraints) { 'window.__fetFixtureTest.ignoreAllConstraints();' } elseif ($RelaxActivitySpacing) { 'window.__fetFixtureTest.relaxActivitySpacing();' } else { '' }
if ($DisableCategories.Count) { $categoriesJson = ConvertTo-Json -InputObject @($DisableCategories) -Compress; $relaxScript += "window.__fetFixtureTest.disableCategories($categoriesJson);" }
$testScript = @"
<script>
(() => {
  const status = document.getElementById('fet-e2e-result');
  const report = value => {
    status.textContent = JSON.stringify(value);
    document.title = 'ATC FET fixture e2e ' + (value.ok ? 'PASS' : 'FAIL');
  };
  try {
    const xml = new TextDecoder().decode(Uint8Array.from(atob('$fixtureBase64'), c => c.charCodeAt(0)));
    const imported = window.__fetFixtureTest.importProject(xml);
    $relaxScript
    try {
        const state = window.__fetFixtureTest.solveSync();
        if(state.placed!==state.activities||state.clashes!==0||!state.hardValid){report({ok:false,imported,state});return;}
        const fet = window.__fetFixtureTest.fet();
        const csv = window.__fetFixtureTest.csv();
        const scheduleXml = window.__fetFixtureTest.scheduleXml();
        const html = window.__fetFixtureTest.html();
        const parseXml = source => {
          const doc = new DOMParser().parseFromString(source, 'application/xml');
          if (doc.querySelector('parsererror')) throw new Error('Generated XML is invalid.');
          return doc;
        };
        const fetDoc = parseXml(fet), scheduleDoc = parseXml(scheduleXml);
        const fetActivityCount = fetDoc.querySelectorAll('Activities_List > Activity').length;
        const scheduleActivityCount = scheduleDoc.querySelectorAll('Activity').length;
        const rows = csv.trim().split(/\r?\n/).length - 1;
        const ok = state.placed === state.activities && state.clashes === 0 && state.hardValid && fetDoc.documentElement.getAttribute('version') === '7.14.2' && fetActivityCount === state.activities && scheduleActivityCount === state.placed && rows > 0 && html.includes('<table');
        report({ok,imported,state,fetActivityCount,scheduleActivityCount,csvRows:rows,htmlBytes:html.length,exportVersion:fetDoc.documentElement.getAttribute('version')});
    } catch (error) { report({ok:false,error:String(error?.stack || error)}); }
  } catch (error) { report({ok:false,error:String(error?.stack || error)}); }
})();
</script>
"@
$bodyIndex = $appSource.LastIndexOf('</body>')
if ($bodyIndex -lt 0) { throw 'Could not find the HTML document closing body tag.' }
$appSource = $appSource.Insert($bodyIndex, "<pre id=`"fet-e2e-result`">running</pre>`r`n$testScript`r`n")

$tempRoot = Join-Path ([IO.Path]::GetTempPath()) ('atc-fet-e2e-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $tempRoot | Out-Null
$tempHtml = Join-Path $tempRoot 'fixture-test.html'
$profile = Join-Path $tempRoot 'chrome-profile'
$stdout = Join-Path $tempRoot 'chrome.stdout.txt'
$stderr = Join-Path $tempRoot 'chrome.stderr.txt'
try {
    Set-Content -LiteralPath $tempHtml -Value $appSource -Encoding utf8
    $arguments = @('--headless=new','--disable-gpu','--no-sandbox','--no-first-run','--no-default-browser-check','--disable-extensions',"--user-data-dir=$profile",'--virtual-time-budget=120000','--dump-dom',([Uri]$tempHtml).AbsoluteUri)
    $process = Start-Process -FilePath $ChromePath -ArgumentList $arguments -PassThru -Wait -NoNewWindow -RedirectStandardOutput $stdout -RedirectStandardError $stderr
    $output = Get-Content -LiteralPath $stdout -Raw -ErrorAction SilentlyContinue
    $marker = [regex]::Match($output, '<pre id="fet-e2e-result">([^<]*)</pre>')
    if (-not $marker.Success) {
        $errorText = Get-Content -LiteralPath $stderr -Raw -ErrorAction SilentlyContinue
        throw "Chrome did not return a fixture result (exit $($process.ExitCode)). $errorText"
    }
    if ($marker.Groups[1].Value -eq 'running') {
        $title = [regex]::Match($output, '<title>(.*?)</title>', [System.Text.RegularExpressions.RegexOptions]::Singleline).Groups[1].Value
        $previews = [regex]::Matches($output, '<pre id="fet-e2e-result">.*?</pre>') | ForEach-Object Value
        throw "Chrome did not finish the fixture hook; page title was '$title'; results: $($previews -join ' | ')."
    }
    $result = $marker.Groups[1].Value | ConvertFrom-Json
    if ($SummaryOnly) {
        [pscustomobject]@{ok=$result.ok;placed=$result.state.placed;activities=$result.state.activities;clashes=$result.state.clashes;searchNodes=$result.state.searchNodes;unplaced=@($result.state.unplaced | ForEach-Object id);ruleCounts=$result.state.ruleCounts;exportVersion=$result.exportVersion;csvRows=$result.csvRows} | ConvertTo-Json -Compress -Depth 5
    } else { $result | ConvertTo-Json -Depth 10 }
    if (-not $result.ok) { exit 1 }
} finally {
    $resolvedTemp = (Resolve-Path -LiteralPath $tempRoot).Path
    $tempBase = [IO.Path]::GetFullPath([IO.Path]::GetTempPath()).TrimEnd('\') + '\'
    if (-not $resolvedTemp.StartsWith($tempBase, [StringComparison]::OrdinalIgnoreCase)) { throw 'Refusing to remove a path outside the temporary directory.' }
    Remove-Item -LiteralPath $resolvedTemp -Recurse -Force
}
