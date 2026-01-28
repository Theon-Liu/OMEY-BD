# Claude Session Export Script
# Export project sessions from global directory to project directory

param(
    [string]$OutputDir = ".\.claude-sessions",
    [switch]$Incremental = $false
)

$ErrorActionPreference = "Stop"

# Get current project path
$ProjectPath = (Get-Location).Path
Write-Host "Current project path: $ProjectPath" -ForegroundColor Cyan

# Find project session directory
$ClaudeProjectsDir = "$env:USERPROFILE\.claude\projects"
if (-not (Test-Path $ClaudeProjectsDir)) {
    Write-Host "Error: Claude projects directory not found: $ClaudeProjectsDir" -ForegroundColor Red
    exit 1
}

# Find matching project directory
$ProjectDirs = Get-ChildItem -Path $ClaudeProjectsDir -Directory
$MatchedDir = $null

foreach ($dir in $ProjectDirs) {
    $metaFile = Join-Path $dir.FullName "meta.json"
    if (Test-Path $metaFile) {
        $meta = Get-Content $metaFile | ConvertFrom-Json
        if ($meta.cwd -eq $ProjectPath) {
            $MatchedDir = $dir.FullName
            Write-Host "Found project session directory: $($dir.Name)" -ForegroundColor Green
            break
        }
    }
}

if (-not $MatchedDir) {
    Write-Host "Warning: Project session data not found" -ForegroundColor Yellow
    Write-Host "This may be because:" -ForegroundColor Yellow
    Write-Host "  1. First time using Claude Code in this project" -ForegroundColor Yellow
    Write-Host "  2. Session data not yet created" -ForegroundColor Yellow
    Write-Host "Please use Claude Code in this project first, then run this script" -ForegroundColor Yellow
    exit 0
}

# Create output directory
if (-not (Test-Path $OutputDir)) {
    New-Item -ItemType Directory -Path $OutputDir | Out-Null
    Write-Host "Created output directory: $OutputDir" -ForegroundColor Green
}

# Export session history
$HistoryFile = Join-Path $MatchedDir "history.jsonl"
$OutputFile = Join-Path $OutputDir "history.jsonl"

if (Test-Path $HistoryFile) {
    if ($Incremental -and (Test-Path $OutputFile)) {
        $ExistingLines = (Get-Content $OutputFile).Count
        $TotalLines = (Get-Content $HistoryFile).Count
        $NewLines = $TotalLines - $ExistingLines

        if ($NewLines -gt 0) {
            Get-Content $HistoryFile | Select-Object -Skip $ExistingLines | Add-Content $OutputFile
            Write-Host "Incremental export: Added $NewLines new session records" -ForegroundColor Green
        }
        else {
            Write-Host "No new session records to export" -ForegroundColor Yellow
        }
    }
    else {
        Copy-Item $HistoryFile $OutputFile -Force
        $LineCount = (Get-Content $OutputFile).Count
        Write-Host "Full export: Exported $LineCount session records" -ForegroundColor Green
    }
}
else {
    Write-Host "Warning: Session history file not found: $HistoryFile" -ForegroundColor Yellow
}

# Export other data
$DataFiles = @("meta.json", "todos.json", "plans")
foreach ($file in $DataFiles) {
    $sourcePath = Join-Path $MatchedDir $file
    if (Test-Path $sourcePath) {
        $destPath = Join-Path $OutputDir $file
        if (Test-Path -Path $sourcePath -PathType Container) {
            Copy-Item $sourcePath $destPath -Recurse -Force
        }
        else {
            Copy-Item $sourcePath $destPath -Force
        }
        Write-Host "Exported: $file" -ForegroundColor Green
    }
}

Write-Host "`nExport completed!" -ForegroundColor Green
Write-Host "Session data saved to: $OutputDir" -ForegroundColor Cyan
