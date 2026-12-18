[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [string]$ProjectPath,

    [string]$ProjectName = "Solid waste literature database",

    [string[]]$WasteTypes = @(),

    [switch]$Force
)

$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

$skillRoot = Split-Path $PSScriptRoot -Parent
$screeningTemplate = Join-Path $skillRoot "assets\screening-template.csv"
$observationsTemplate = Join-Path $skillRoot "assets\observations-template.csv"
if (-not (Test-Path -LiteralPath $screeningTemplate) -or -not (Test-Path -LiteralPath $observationsTemplate)) {
    throw "Skill CSV templates are missing."
}

$projectFull = [System.IO.Path]::GetFullPath($ProjectPath)
if (Test-Path -LiteralPath $projectFull) {
    $existing = @(Get-ChildItem -LiteralPath $projectFull -Force -ErrorAction Stop)
    if ($existing.Count -gt 0 -and -not $Force) {
        throw "Project directory is not empty. Use -Force only after confirming it is safe to add database files."
    }
}

$directories = @(
    $projectFull,
    (Join-Path $projectFull "01_sources"),
    (Join-Path $projectFull "02_screening"),
    (Join-Path $projectFull "03_data"),
    (Join-Path $projectFull "04_analysis"),
    (Join-Path $projectFull "05_reports"),
    (Join-Path $projectFull "06_logs")
)
foreach ($directory in $directories) {
    New-Item -ItemType Directory -Path $directory -Force | Out-Null
}

$screeningTarget = Join-Path $projectFull "02_screening\screening.csv"
$observationsTarget = Join-Path $projectFull "03_data\observations.csv"
foreach ($target in @($screeningTarget, $observationsTarget)) {
    if ((Test-Path -LiteralPath $target) -and -not $Force) {
        throw "Database file already exists: $target. Use -Force to replace the empty template."
    }
}

Copy-Item -LiteralPath $screeningTemplate -Destination $screeningTarget -Force
Copy-Item -LiteralPath $observationsTemplate -Destination $observationsTarget -Force

$projectInfo = [ordered]@{
    project_name = $ProjectName
    waste_types = @($WasteTypes)
    schema_version = "1.0"
    created_at = [DateTimeOffset]::Now.ToString("o")
    canonical_format = "CSV UTF-8"
    screening_file = "02_screening/screening.csv"
    observations_file = "03_data/observations.csv"
}
$projectInfoPath = Join-Path $projectFull "06_logs\project-info.json"
[System.IO.File]::WriteAllText(
    $projectInfoPath,
    ($projectInfo | ConvertTo-Json -Depth 4) + "`n",
    [System.Text.UTF8Encoding]::new($false)
)

[pscustomobject]@{
    ProjectPath = $projectFull
    Screening = $screeningTarget
    Observations = $observationsTarget
    ProjectInfo = $projectInfoPath
}
