<#
.SYNOPSIS
  Run frozen Terrarium analysis v4 and downstream visualization only.
.EXAMPLE
  .\run_terrarium_analysis.ps1 -ExperimentRoot C:\work\Terrarium
.EXAMPLE
  .\run_terrarium_analysis.ps1 -ExperimentRoot $exp -Design prompts\design.json -SkipDiagnostics
.NOTES
  Does not invoke generation, evaluation, or diagnostics. Does not overwrite
  existing analysis/visualization directories unless -ReplaceOutputs is given.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$ExperimentRoot,
    [string]$Python,
    [string]$Evaluations = 'results/evaluations/evaluation_v1.jsonl',
    [string]$Diagnostics = 'results/diagnostics/execution_details.jsonl',
    [string]$Design,
    [string]$Probes,
    [int]$OntologyLevels = 3,
    [int]$ObjectiveLevels = 3,
    [string]$AnalysisOut = 'results/analyses_v4',
    [string]$VisualizationOut = 'results/visualizations_v4',
    [switch]$SkipDiagnostics,
    [switch]$SkipVisualization,
    [switch]$ReplaceOutputs
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path -LiteralPath $ExperimentRoot).Path
function Resolve-Input([string]$value) {
    if ([IO.Path]::IsPathRooted($value)) { return [IO.Path]::GetFullPath($value) }
    return [IO.Path]::GetFullPath((Join-Path $root $value))
}
function Require-File([string]$path) {
    if (-not (Test-Path -LiteralPath $path -PathType Leaf)) { throw "Required input missing: $path" }
}
function Invoke-Checked([string]$program, [string[]]$arguments) {
    & $program @arguments
    if ($LASTEXITCODE -ne 0) { throw "Command failed (exit $LASTEXITCODE): $program" }
}
if (-not $Python) {
    $candidates = @('env/enve/Scripts/python.exe', 'env/Scripts/python.exe', '.venv/Scripts/python.exe')
    $Python = $null
    foreach ($candidate in $candidates) {
        $path = Resolve-Input $candidate
        if (Test-Path -LiteralPath $path -PathType Leaf) { $Python = $path; break }
    }
    if (-not $Python) { throw 'No Python environment found; supply -Python.' }
} elseif ([IO.Path]::IsPathRooted($Python)) {
    $Python = [IO.Path]::GetFullPath($Python)
} elseif (Test-Path -LiteralPath (Resolve-Input $Python) -PathType Leaf) {
    $Python = Resolve-Input $Python
} # Otherwise allow executable name on PATH.

$analyzer = Resolve-Input 'harness/analyze.py'
$visualizer = Resolve-Input 'harness/visualization.py'
$landscape = Resolve-Input 'harness/landscape.py'
$evalPath = Resolve-Input $Evaluations
$analysisPath = Resolve-Input $AnalysisOut
$visualizationPath = Resolve-Input $VisualizationOut
Require-File $analyzer
Require-File $landscape
Require-File $evalPath
if (-not $SkipVisualization) { Require-File $visualizer }
if ($analysisPath -eq $visualizationPath) { throw 'Analysis and visualization outputs must be different.' }
$inputPaths = @($analyzer,$landscape,$evalPath)
$arguments = @($analyzer, '--evaluations', $evalPath, '--out', $analysisPath)
if (-not $SkipDiagnostics) {
    $diagPath = Resolve-Input $Diagnostics
    Require-File $diagPath
    $inputPaths += $diagPath
    $arguments += @('--diagnostics', $diagPath)
}
if ($Design) {
    $designPath = Resolve-Input $Design
    Require-File $designPath
    $inputPaths += $designPath
    $arguments += @('--design', $designPath)
} else {
    $arguments += @('--ontology-levels', "$OntologyLevels", '--objective-levels', "$ObjectiveLevels")
}
if ($Probes) {
    $probePath = Resolve-Input $Probes
    Require-File $probePath
    $inputPaths += $probePath
    $arguments += @('--probes', $probePath)
}
foreach ($path in $inputPaths) {
    if ($path.StartsWith($analysisPath + [IO.Path]::DirectorySeparatorChar, [StringComparison]::OrdinalIgnoreCase) -or
        $path.StartsWith($visualizationPath + [IO.Path]::DirectorySeparatorChar, [StringComparison]::OrdinalIgnoreCase)) {
        throw "An input is inside an output directory: $path"
    }
}
foreach ($dir in @($analysisPath, $visualizationPath)) {
    if ((Test-Path -LiteralPath $dir) -and -not $ReplaceOutputs) {
        throw "Output directory already exists: $dir. Choose another output or specify -ReplaceOutputs."
    }
}
Write-Host 'Running read-only analysis of frozen evaluations...'
Invoke-Checked $Python $arguments
if (-not $SkipVisualization) {
    Write-Host 'Rendering downstream figures...'
    Invoke-Checked $Python @($visualizer, '--analysis', $analysisPath, '--out', $visualizationPath, '--evaluations', $evalPath)
}
Write-Host "Analysis: $analysisPath"
if (-not $SkipVisualization) { Write-Host "Figures: $visualizationPath" }
