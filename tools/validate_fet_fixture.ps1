param(
    [Parameter(Mandatory = $true)]
    [string]$FetPath,
    [Parameter(Mandatory = $false)]
    [string]$AppPath = (Join-Path $PSScriptRoot '..\atc-fet-7-14-2-ui.html')
)

$ErrorActionPreference = 'Stop'

function Get-Names([System.Xml.XmlNode]$Parent, [string]$ChildName) {
    @($Parent.SelectNodes("./$ChildName") | ForEach-Object { $_.InnerText.Trim() } | Where-Object { $_ })
}

function Assert-UniqueNames([string]$Label, [string[]]$Names) {
    $duplicates = @($Names | Group-Object | Where-Object Count -gt 1 | ForEach-Object Name)
    if ($duplicates.Count) { throw "$Label contains duplicate names: $($duplicates -join ', ')" }
}

$fetFile = (Resolve-Path -LiteralPath $FetPath).Path
$appFile = (Resolve-Path -LiteralPath $AppPath).Path
[xml]$fet = Get-Content -LiteralPath $fetFile -Raw
if ($fet.DocumentElement.Name -ne 'fet' -or $fet.DocumentElement.GetAttribute('version') -notmatch '^7\.14\.\d+$') {
    throw 'Expected a well-formed FET 7.14.x project.'
}

$requiredLists = @('Days_List', 'Hours_List', 'Subjects_List', 'Teachers_List', 'Students_List', 'Activity_Tags_List', 'Rooms_List', 'Activities_List', 'Time_Constraints_List', 'Space_Constraints_List')
foreach ($name in $requiredLists) {
    if (-not $fet.fet.SelectSingleNode("./$name")) { throw "Missing required <$name>." }
}

$days = @(Get-Names $fet.fet.Days_List 'Day/Name')
$hours = @(Get-Names $fet.fet.Hours_List 'Hour/Name')
$subjects = @(Get-Names $fet.fet.Subjects_List 'Subject/Name')
$teachers = @(Get-Names $fet.fet.Teachers_List 'Teacher/Name')
$tags = @(Get-Names $fet.fet.Activity_Tags_List 'Activity_Tag/Name')
$rooms = @(Get-Names $fet.fet.Rooms_List 'Room/Name')
$students = @($fet.fet.Students_List.SelectNodes('.//Year | .//Group | .//Subgroup') | ForEach-Object { $_.SelectSingleNode('./Name').InnerText.Trim() })

foreach ($entry in @(@('Day', $days), @('Hour', $hours), @('Subject', $subjects), @('Teacher', $teachers), @('Activity tag', $tags), @('Room', $rooms), @('Student set', $students))) {
    if ($entry[1].Count -eq 0) { throw "The project has no $($entry[0]) entries." }
    Assert-UniqueNames $entry[0] $entry[1]
}

$activities = @($fet.fet.Activities_List.Activity)
$activityIds = @($activities | ForEach-Object { [string]$_.Id })
Assert-UniqueNames 'Activity ID' $activityIds
$activityIdSet = [System.Collections.Generic.HashSet[string]]::new([string[]]$activityIds, [System.StringComparer]::Ordinal)
$multiTeacher = 0
$multiStudent = 0
foreach ($activity in $activities) {
    $id = [string]$activity.Id
    $duration = 0
    if (-not [int]::TryParse([string]$activity.Duration, [ref]$duration) -or $duration -lt 1 -or $duration -gt 6) { throw "Activity $id has invalid duration '$($activity.Duration)'." }
    $activityTeachers = @(Get-Names $activity 'Teacher')
    $activityStudents = @(Get-Names $activity 'Students')
    $activitySubjects = @(Get-Names $activity 'Subject')
    $activityTags = @(Get-Names $activity 'Activity_Tag')
    $activityRooms = @(Get-Names $activity 'Room')
    if (-not $activityTeachers.Count -or -not $activityStudents.Count -or $activitySubjects.Count -ne 1 -or $activityTags.Count -gt 1) { throw "Activity $id has invalid teacher, student, subject, or tag cardinality." }
    if (@($activityTeachers | Where-Object { $_ -notin $teachers }).Count) { throw "Activity $id references an unknown teacher." }
    if (@($activityStudents | Where-Object { $_ -notin $students }).Count) { throw "Activity $id references an unknown student set." }
    if ($activitySubjects[0] -notin $subjects) { throw "Activity $id references an unknown subject." }
    if ($activityTags.Count -and $activityTags[0] -notin $tags) { throw "Activity $id references an unknown activity tag." }
    if (@($activityRooms | Where-Object { $_ -notin $rooms }).Count) { throw "Activity $id references an unknown room." }
    if ($activityTeachers.Count -gt 1) { $multiTeacher++ }
    if ($activityStudents.Count -gt 1) { $multiStudent++ }
}

$appSource = Get-Content -LiteralPath $appFile -Raw
$supportedMatch = [regex]::Match($appSource, 'const supported = new Set\(\[(.*?)\]\);', [System.Text.RegularExpressions.RegexOptions]::Singleline)
if (-not $supportedMatch.Success) { throw 'Could not find the FET constraint support list in the app.' }
$importStart = $appSource.IndexOf('function importFetProject(')
$backupStart = $appSource.IndexOf('function importProjectBackup(')
if ($importStart -lt 0 -or $backupStart -le $importStart) { throw 'Could not isolate the FET project importer in the app.' }
$importSource = $appSource.Substring($importStart, $backupStart - $importStart)
$supportedTypes = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::Ordinal)
foreach ($match in [regex]::Matches($supportedMatch.Groups[1].Value, "'([^']+)'")) { [void]$supportedTypes.Add($match.Groups[1].Value) }
$activeTypes = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::Ordinal)
$activeConstraints = @()
foreach ($listName in @('Time_Constraints_List', 'Space_Constraints_List')) {
    foreach ($constraint in $fet.fet.$listName.ChildNodes | Where-Object NodeType -eq 'Element') {
        $activeText = $constraint.SelectSingleNode('./Active')
        if ($activeText -and $activeText.InnerText.Trim().ToLowerInvariant() -eq 'false') { continue }
        [void]$activeTypes.Add($constraint.Name)
        $activeConstraints += $constraint
        foreach ($idNode in $constraint.SelectNodes(".//*[self::Activity_Id or contains(local-name(), '_Activity_Id') ]")) {
            $id = $idNode.InnerText.Trim()
            if ($id -and -not $activityIdSet.Contains($id)) { throw "$($constraint.Name) references unknown activity ID $id." }
        }
        foreach ($nodeName in @('Day', 'Preferred_Day', 'Selected_Day')) {
            foreach ($node in $constraint.SelectNodes(".//$nodeName")) {
                if ($node.InnerText.Trim() -and $node.InnerText.Trim() -notin $days) { throw "$($constraint.Name) references unknown day '$($node.InnerText.Trim())'." }
            }
        }
        foreach ($nodeName in @('Hour', 'Preferred_Hour', 'Selected_Hour')) {
            foreach ($node in $constraint.SelectNodes(".//$nodeName")) {
                if ($node.InnerText.Trim() -and $node.InnerText.Trim() -notin $hours) { throw "$($constraint.Name) references unknown hour '$($node.InnerText.Trim())'." }
            }
        }
    }
}
$unsupportedTypes = @($activeTypes | Where-Object { -not $supportedTypes.Contains($_) } | Sort-Object)
if ($unsupportedTypes.Count) { throw "Active constraint types not recognized by the app: $($unsupportedTypes -join ', ')" }
$unmappedTypes = @($activeTypes | Where-Object { -not $importSource.Contains($_) } | Sort-Object)
if ($unmappedTypes.Count) { throw "Active constraint types missing from the importer adapter: $($unmappedTypes -join ', ')" }

Write-Output 'FET fixture validation passed.'
Write-Output "  FET source version: $($fet.fet.GetAttribute('version')); app export target remains 7.14.2"
Write-Output "  Activities: $($activities.Count)"
Write-Output "  Multi-teacher activities: $multiTeacher"
Write-Output "  Multi-student-set activities: $multiStudent"
Write-Output "  Active constraint types: $($activeTypes.Count) (all named in support list and importer adapter)"
Write-Output "  Active constraints: $($activeConstraints.Count)"
Write-Output '  This validates XML structure, roster/activity references, IDs, time names, and type-name coverage; it does not execute browser import or solving.'
