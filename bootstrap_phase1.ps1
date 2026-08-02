$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
if (-not (Test-Path ".git")) {
    git init
}
Write-Host "Phase 1 source gate prepared." -ForegroundColor Green
Write-Host "Canonical plan:" (Test-Path "docs/canonical_200_point_plan.md")
Write-Host "Research context:" (Test-Path "research_sources/research_context.docx")
Write-Host "Capstone scope:" (Test-Path "research_sources/capstone_scope.pdf")
Write-Host "Reference sheet:" (Test-Path "research_sources/references_sheet.pdf")
Write-Host "Paper PDFs:" ((Get-ChildItem "research_sources/papers" -Filter "*.pdf").Count)
git status --short
