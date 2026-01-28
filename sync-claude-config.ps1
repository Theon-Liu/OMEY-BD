# Claude Config Sync Script
# Sync ~/.claude public configs to project directory
# Usage: .\sync-claude-config.ps1 [-Push]

param(
    [switch]$Push
)

$ErrorActionPreference = "Stop"

$SourceDir = "$env:USERPROFILE\.claude"
$TargetDir = "$PSScriptRoot\github\.claude"

$SyncItems = @("CLAUDE.md", "commands", "scripts", "settings.local.json")

Write-Host "=== Claude Config Sync ===" -ForegroundColor Cyan
Write-Host "Source: $SourceDir"
Write-Host "Target: $TargetDir"
Write-Host ""

if (-not (Test-Path $TargetDir)) {
    New-Item -ItemType Directory -Path $TargetDir -Force | Out-Null
}

foreach ($item in $SyncItems) {
    $src = Join-Path $SourceDir $item
    $dst = Join-Path $TargetDir $item

    if (Test-Path $src) {
        if (Test-Path $src -PathType Container) {
            Write-Host "Sync dir: $item" -ForegroundColor Green
            if (Test-Path $dst) { Remove-Item $dst -Recurse -Force }
            Copy-Item $src $dst -Recurse -Force
        } else {
            Write-Host "Sync file: $item" -ForegroundColor Green
            Copy-Item $src $dst -Force
        }
    } else {
        Write-Host "Skip: $item (not found)" -ForegroundColor Gray
    }
}

Write-Host ""
Write-Host "Sync completed!" -ForegroundColor Cyan

$count = (Get-ChildItem $TargetDir -Recurse -File).Count
Write-Host "Total: $count files"

if ($Push) {
    Write-Host ""
    Write-Host "=== Push to GitHub ===" -ForegroundColor Cyan
    Set-Location $PSScriptRoot
    $status = git status --porcelain
    if ($status) {
        git add github/.claude
        $date = Get-Date -Format "yyyy-MM-dd HH:mm"
        git commit -m "Sync Claude config $date"
        git push
        Write-Host "Push completed!" -ForegroundColor Green
    } else {
        Write-Host "No changes to push" -ForegroundColor Yellow
    }
}
