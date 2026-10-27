[CmdletBinding()]
param(
    [ValidateRange(0.01, 168.0)]
    [double]$Hours = 8.0,

    [ValidateRange(1, 1000)]
    [int]$MaxEpochs = 1000,

    [switch]$DryRun,

    [switch]$Smoke
)

$ErrorActionPreference = "Stop"
$Root = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path
$Python = Join-Path $Root ".venv\Scripts\python.exe"
$Runner = Join-Path $Root "scripts\run_phase25_overnight.py"
$Config = Join-Path $Root "configs\models\phase25e\extended_rare.yaml"
$ArtifactRoot = Join-Path $Root "artifacts\phase25e\extended_rare"
$LauncherState = Join-Path $ArtifactRoot "launcher_state.json"

foreach ($RequiredFile in @($Python, $Runner, $Config)) {
    if (-not (Test-Path -LiteralPath $RequiredFile -PathType Leaf)) {
        throw "Required Phase 25E file not found: $RequiredFile"
    }
}
New-Item -ItemType Directory -Path $ArtifactRoot -Force | Out-Null

$RunnerArguments = @(
    "-u",
    $Runner,
    "--config",
    $Config,
    "--hours",
    $Hours.ToString([System.Globalization.CultureInfo]::InvariantCulture),
    "--max-epochs",
    $MaxEpochs.ToString([System.Globalization.CultureInfo]::InvariantCulture)
)
if ($DryRun) {
    $RunnerArguments += "--dry-run"
}
if ($Smoke) {
    $RunnerArguments += "--smoke"
}

if ($DryRun -or $Smoke) {
    Push-Location $Root
    try {
        & $Python @RunnerArguments
        exit $LASTEXITCODE
    }
    finally {
        Pop-Location
    }
}

$Stamp = [DateTimeOffset]::UtcNow.ToString("yyyyMMddTHHmmssZ")
$StdoutPath = Join-Path $ArtifactRoot "launcher-$Stamp.stdout.log"
$StderrPath = Join-Path $ArtifactRoot "launcher-$Stamp.stderr.log"
$Process = Start-Process `
    -FilePath $Python `
    -ArgumentList $RunnerArguments `
    -WorkingDirectory $Root `
    -WindowStyle Hidden `
    -RedirectStandardOutput $StdoutPath `
    -RedirectStandardError $StderrPath `
    -PassThru

$State = [ordered]@{
    schema_version = "1.0.0"
    phase = "PHASE_25E"
    status = "LAUNCHED"
    pid = $Process.Id
    started_at = [DateTimeOffset]::UtcNow.ToString("o")
    hours = $Hours
    maximum_epochs = $MaxEpochs
    config = $Config
    stdout_log = $StdoutPath
    stderr_log = $StderrPath
    command = "$Python $($RunnerArguments -join ' ')"
}
$State | ConvertTo-Json | Set-Content -LiteralPath $LauncherState -Encoding utf8

Write-Host "Phase 25E matched CETRA-RARE queue launched independently."
Write-Host "PID: $($Process.Id)"
Write-Host "Lifecycle: $Root\evaluation_registry\phase25e\extended_rare\scheduler_state.json"
Write-Host "Training log: $ArtifactRoot\training.log"
Write-Host "Stdout: $StdoutPath"
Write-Host "Stderr: $StderrPath"

