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
$logsDir = Join-Path $projectFull "06_logs"
$sourcesDir = Join-Path $projectFull "01_sources"

if (-not (Test-Path -LiteralPath $screeningPath)) {
    throw "Missing screening file: $screeningPath"
}
if (-not (Test-Path -LiteralPath $observationsPath)) {
    throw "Missing observations file: $observationsPath"
}
New-Item -ItemType Directory -Path $logsDir -Force | Out-Null

$screeningFields = @(
    "record_id", "citation_key", "title", "authors", "year", "venue", "doi",
    "language", "source_file", "screening_status", "exclusion_reason", "priority", "notes"
)
$observationFields = @(
    "record_id", "observation_id", "citation_key", "title", "year",
    "waste_type", "waste_source", "country_region", "study_type", "scale",
    "utilization_route", "product", "pretreatment", "formulation",
    "metric_name", "metric_value", "metric_unit", "normalized_metric_name",
    "normalized_value", "normalized_unit", "measurement_basis", "test_method",
    "standard", "economic_metric", "economic_value", "economic_unit",
    "environmental_metric", "environmental_value", "environmental_unit",
    "sample_size", "finding", "limitation", "source_file", "source_locator",
    "evidence_quote", "quality_flag", "extraction_status", "notes"
)

function Test-RequiredColumns {
    param($Rows, [string[]]$Required, [string]$Label)

    $actual = @()
    if ($Rows.Count -gt 0) {
        $actual = @($Rows[0].PSObject.Properties.Name)
    } else {
        $header = [System.IO.File]::ReadLines((Join-Path $projectFull $(if ($Label -eq "screening") { "02_screening\screening.csv" } else { "03_data\observations.csv" }))) | Select-Object -First 1
        $actual = @($header -split ",")
    }
    $missing = @($Required | Where-Object { $_ -notin $actual })
    if ($missing.Count -gt 0) {
        return "$Label is missing columns: $($missing -join ', ')"
    }
    return $null
}

$screening = @(Import-Csv -LiteralPath $screeningPath)
$observations = @(Import-Csv -LiteralPath $observationsPath)
$errors = [System.Collections.Generic.List[string]]::new()
$warnings = [System.Collections.Generic.List[string]]::new()

$columnError = Test-RequiredColumns -Rows $screening -Required $screeningFields -Label "screening"
if ($columnError) { $errors.Add($columnError) }
$columnError = Test-RequiredColumns -Rows $observations -Required $observationFields -Label "observations"
if ($columnError) { $errors.Add($columnError) }

if ($errors.Count -eq 0) {
    $screeningStatuses = @("pending", "include", "exclude", "maybe")
    $qualityFlags = @("A", "B", "C")
    $extractionStatuses = @("draft", "verified", "disputed")
    $recordIds = @{}
    $screeningStatusById = @{}
    $doiIndex = @{}
    $observationIds = @{}

    foreach ($row in $screening) {
        if ([string]::IsNullOrWhiteSpace($row.record_id)) {
            $errors.Add("Screening row has an empty record_id.")
            continue
        }
        if ($recordIds.ContainsKey($row.record_id)) {
            $errors.Add("Duplicate screening record_id: $($row.record_id)")
        } else {
            $recordIds[$row.record_id] = $true
        }
        if ([string]::IsNullOrWhiteSpace($row.citation_key) -or [string]::IsNullOrWhiteSpace($row.title)) {
            $errors.Add("Screening $($row.record_id) is missing citation_key or title.")
        }
        if ($row.screening_status -notin $screeningStatuses) {
            $errors.Add("Screening $($row.record_id) has invalid screening_status '$($row.screening_status)'.")
        }
        if ($row.screening_status -eq "exclude" -and [string]::IsNullOrWhiteSpace($row.exclusion_reason)) {
            $errors.Add("Screening $($row.record_id) is excluded without exclusion_reason.")
        }
        $screeningStatusById[$row.record_id] = $row.screening_status

        $doiKey = ($row.doi -replace '^\s*https?://(dx\.)?doi\.org/', '').Trim().ToLowerInvariant()
        if ($doiKey) {
            if ($doiIndex.ContainsKey($doiKey)) {
                $warnings.Add("DOI '$doiKey' appears in both $($doiIndex[$doiKey]) and $($row.record_id).")
            } else {
                $doiIndex[$doiKey] = $row.record_id
            }
        }

        if ($row.source_file) {
            $sourcePath = if ([System.IO.Path]::IsPathRooted($row.source_file)) { $row.source_file } else { Join-Path $sourcesDir $row.source_file }
            if (-not (Test-Path -LiteralPath $sourcePath)) {
                $warnings.Add("Source file for $($row.record_id) was not found: $($row.source_file)")
            }
        }
    }

    $observationsByRecord = @{}
    foreach ($row in $observations) {
        if ([string]::IsNullOrWhiteSpace($row.observation_id)) {
            $errors.Add("Observation row has an empty observation_id.")
            continue
        }
        if ($observationIds.ContainsKey($row.observation_id)) {
            $errors.Add("Duplicate observation_id: $($row.observation_id)")
        } else {
            $observationIds[$row.observation_id] = $true
        }
        if (-not $recordIds.ContainsKey($row.record_id)) {
            $errors.Add("Observation $($row.observation_id) references unknown record_id '$($row.record_id)'.")
        } else {
            if ($screeningStatusById[$row.record_id] -ne "include") {
                $warnings.Add("Observation $($row.observation_id) belongs to record $($row.record_id) with screening_status '$($screeningStatusById[$row.record_id])'.")
            }
            $currentCount = if ($observationsByRecord.ContainsKey($row.record_id)) {
                [int]$observationsByRecord[$row.record_id]
            } else {
                0
            }
            $observationsByRecord[$row.record_id] = $currentCount + 1
        }
        if ($row.quality_flag -notin $qualityFlags) {
            $errors.Add("Observation $($row.observation_id) has invalid quality_flag '$($row.quality_flag)'.")
        }
        if ($row.extraction_status -notin $extractionStatuses) {
            $errors.Add("Observation $($row.observation_id) has invalid extraction_status '$($row.extraction_status)'.")
        }
        if (
            -not [string]::IsNullOrWhiteSpace($row.metric_value) -or
            -not [string]::IsNullOrWhiteSpace($row.finding)
        ) {
            if ([string]::IsNullOrWhiteSpace($row.source_locator)) {
                $errors.Add("Observation $($row.observation_id) lacks source_locator.")
            }
            if ([string]::IsNullOrWhiteSpace($row.evidence_quote)) {
                $errors.Add("Observation $($row.observation_id) lacks evidence_quote.")
            }
        }
        if ($row.source_file) {
            $sourcePath = if ([System.IO.Path]::IsPathRooted($row.source_file)) { $row.source_file } else { Join-Path $sourcesDir $row.source_file }
            if (-not (Test-Path -LiteralPath $sourcePath)) {
                $warnings.Add("Observation $($row.observation_id) source file was not found: $($row.source_file)")
            }
        }
    }

    foreach ($recordId in $recordIds.Keys) {
        if ($screeningStatusById[$recordId] -eq "include" -and -not $observationsByRecord.ContainsKey($recordId)) {
            $warnings.Add("Included record $recordId has no observations.")
        }
    }
}

$status = if ($errors.Count -eq 0) { "passed" } else { "failed" }
$report = [ordered]@{
    validated_at = [DateTimeOffset]::Now.ToString("o")
    status = $status
    screening_records = $screening.Count
    observation_records = $observations.Count
    errors = @($errors)
    warnings = @($warnings)
}
$reportPath = Join-Path $logsDir "validation-latest.json"
[System.IO.File]::WriteAllText(
    $reportPath,
    ($report | ConvertTo-Json -Depth 5) + "`n",
    [System.Text.UTF8Encoding]::new($false)
)

$report | ConvertTo-Json -Depth 5
if ($errors.Count -gt 0) {
    exit 1
}
