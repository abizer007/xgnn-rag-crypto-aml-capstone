[CmdletBinding()]
param(
    [ValidateRange(0.01, 168.0)]
    [double]$Hours = 8.0,

    [ValidateRange(1, 2000)]
    [int]$MaxEpochs = 1000,

    [switch]$Foreground,

    [switch]$DryRun
)

$ErrorActionPreference = "Stop"
$Root = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path
$Python = Join-Path $Root ".venv\Scripts\python.exe"
$Runner = Join-Path $Root "scripts\run_phase25_overnight.py"
$Config = Join-Path $Root "configs\models\phase25\overnight_training.yaml"
$ArtifactRoot = Join-Path $Root "artifacts\phase25_overnight"
$PidPath = Join-Path $ArtifactRoot "launcher.pid"

if (-not (Test-Path -LiteralPath $Python -PathType Leaf)) {
    throw "Project Python environment not found: $Python"
}
if (-not (Test-Path -LiteralPath $Runner -PathType Leaf)) {
    throw "Overnight runner not found: $Runner"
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

if ($Foreground) {
    Write-Host "Starting Phase 25 overnight training in this console. Press Ctrl+C for a safe epoch-boundary checkpoint."
    Push-Location $Root
    try {
        & $Python @RunnerArguments
        exit $LASTEXITCODE
    }
    finally {
        Pop-Location
    }
}

$Process = Start-Process `
    -FilePath $Python `
    -ArgumentList $RunnerArguments `
    -WorkingDirectory $Root `
    -WindowStyle Normal `
    -PassThru

$LauncherState = [ordered]@{
    pid = $Process.Id
    started_at = [DateTimeOffset]::UtcNow.ToString("o")
    hours = $Hours
    maximum_epochs = $MaxEpochs
    command = "$Python $($RunnerArguments -join ' ')"
}
$LauncherState | ConvertTo-Json | Set-Content -LiteralPath $PidPath -Encoding utf8

Write-Host "Phase 25 overnight training started independently of Codex."
Write-Host "PID: $($Process.Id)"
Write-Host "Progress log: $ArtifactRoot\overnight_training.log"
Write-Host "Morning report: $Root\docs\phase25\overnight_training_summary.md"
Write-Host "To request graceful stop, focus the training window and press Ctrl+C."
