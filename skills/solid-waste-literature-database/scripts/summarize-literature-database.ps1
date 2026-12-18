[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [string]$ProjectPath
)

$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

$projectFull = (Resolve-Path -LiteralPath $ProjectPath).Path
$screeningPath = Join-Path $projectFull "02_screening\screening.csv"
$observationsPath = Join-Path $projectFull "03_data\observations.csv"
$reportsDir = Join-Path $projectFull "05_reports"
New-Item -ItemType Directory -Path $reportsDir -Force | Out-Null

$screening = @(Import-Csv -LiteralPath $screeningPath)
$observations = @(Import-Csv -LiteralPath $observationsPath)
$lines = [System.Collections.Generic.List[string]]::new()
$lines.Add("# Solid Waste Literature Database Overview")
$lines.Add("")
$lines.Add("Generated at: " + [DateTimeOffset]::Now.ToString("yyyy-MM-dd HH:mm:ss zzz"))
$lines.Add("")
$lines.Add("## Counts")
$lines.Add("")
$lines.Add("| Item | Count |")
$lines.Add("|---|---:|")
$lines.Add("| Screened records | $($screening.Count) |")
$includeCount = @($screening | Where-Object screening_status -eq "include").Count
$excludeCount = @($screening | Where-Object screening_status -eq "exclude").Count
$lines.Add("| Included records | $includeCount |")
$lines.Add("| Excluded records | $excludeCount |")
$lines.Add("| Structured observations | $($observations.Count) |")
$lines.Add("| Verified observations | $(@($observations | Where-Object extraction_status -eq 'verified').Count) |")

function Add-CountSection {
    param(
        [string]$Title,
        [string]$Property
    )

    $lines.Add("")
    $lines.Add("## $Title")
    $lines.Add("")
    $lines.Add("| Category | Observations |")
    $lines.Add("|---|---:|")
    $groups = @($observations | Group-Object -Property $Property | Sort-Object Count -Descending)
    if ($groups.Count -eq 0) {
        $lines.Add("| NR | 0 |")
    } else {
        foreach ($group in $groups) {
            $name = if ([string]::IsNullOrWhiteSpace($group.Name)) { "NR" } else { $group.Name }
            $lines.Add("| $name | $($group.Count) |")
        }
    }
}

Add-CountSection -Title "Waste Types" -Property "waste_type"
Add-CountSection -Title "Utilization Routes" -Property "utilization_route"
Add-CountSection -Title "Study Types" -Property "study_type"
Add-CountSection -Title "Study Scales" -Property "scale"
Add-CountSection -Title "Evidence Quality" -Property "quality_flag"
Add-CountSection -Title "Normalized Metrics" -Property "normalized_metric_name"

$lines.Add("")
$lines.Add("## Missing-Data Rates")
$lines.Add("")
$lines.Add("| Field | Missing or NR | Total | Rate |")
$lines.Add("|---|---:|---:|---:|")
foreach ($field in @("metric_value", "test_method", "standard", "economic_value", "environmental_value", "source_locator", "evidence_quote")) {
    $missing = @($observations | Where-Object {
        $value = $_.$field
        [string]::IsNullOrWhiteSpace($value) -or $value -eq "NR"
    }).Count
    $rate = if ($observations.Count -gt 0) { [Math]::Round(100 * $missing / $observations.Count, 1) } else { 0 }
    $lines.Add("| $field | $missing | $($observations.Count) | $rate% |")
}

$lines.Add("")
$lines.Add("## Notes")
$lines.Add("")
$lines.Add("- This file summarizes explicit records and missing data; it does not infer research conclusions.")
$lines.Add("- Draft and disputed records must not enter final evidence synthesis.")
$lines.Add("- Do not rank materials, products, methods, or functional units from counts alone.")

$outputPath = Join-Path $reportsDir "database-overview.md"
[System.IO.File]::WriteAllText($outputPath, ($lines -join "`n") + "`n", [System.Text.UTF8Encoding]::new($false))
$outputPath
