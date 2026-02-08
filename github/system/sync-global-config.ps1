<#
.SYNOPSIS
    Claude Code global config sync script
.DESCRIPTION
    Sync ~/.claude/ global config to github/system/ for Git backup.
    Uses blacklist mode: syncs everything except excluded items.
.PARAMETER DryRun
    Show what would be synced without actually syncing
.EXAMPLE
    powershell -ExecutionPolicy Bypass -File sync-global-config.ps1
    powershell -ExecutionPolicy Bypass -File sync-global-config.ps1 -DryRun
#>

param(
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"

# Path config
$SourceDir = "$env:USERPROFILE\.claude"
$TargetDir = $PSScriptRoot

# === BLACKLIST MODE ===
# Exclude these files (cache, logs, temp data)
$ExcludeFiles = @(
    "history.jsonl"
)

# Exclude these directories (cache, temp, generated data)
$ExcludeDirs = @(
    "cache"
    "debug"
    "downloads"
    "file-history"
    "image-cache"
    "plans"
    "plugins"
    "projects"
    "shell-snapshots"
    "statsig"
    "tasks"
    "todos"
)

Write-Host "========================================"
Write-Host "  Claude Global Config Sync Tool"
Write-Host "  (Blacklist Mode)"
Write-Host "========================================"
Write-Host ""
Write-Host "Source: $SourceDir"
Write-Host "Target: $TargetDir"
Write-Host ""

if ($DryRun) {
    Write-Host "[DryRun Mode] Only showing what would be synced"
    Write-Host ""
}

# Check source directory
if (-not (Test-Path $SourceDir)) {
    Write-Host "Error: Source directory not found - $SourceDir"
    exit 1
}

# Items that only exist in target (repo-specific), never delete
$ProtectItems = @(
    ".git"
    ".gitignore"
    "sync-global-config.ps1"
)

# Stats
$syncedFiles = 0
$syncedDirs = 0
$skippedFiles = 0
$skippedDirs = 0
$cleanedItems = 0
$errors = @()

# Get all items in source directory
$allItems = Get-ChildItem $SourceDir

# Sync files
Write-Host "--- Syncing config files ---"
$files = $allItems | Where-Object { -not $_.PSIsContainer }
foreach ($file in $files) {
    $fileName = $file.Name

    if ($ExcludeFiles -contains $fileName) {
        Write-Host "  [Exclude] $fileName"
        $skippedFiles++
        continue
    }

    $src = $file.FullName
    $dst = Join-Path $TargetDir $fileName

    if ($DryRun) {
        Write-Host "  [Will sync] $fileName"
    } else {
        try {
            Copy-Item $src $dst -Force
            Write-Host "  [OK] $fileName"
            $syncedFiles++
        } catch {
            Write-Host "  [FAILED] $fileName - $_"
            $errors += $fileName
        }
    }
}

Write-Host ""

# Sync directories
Write-Host "--- Syncing config directories ---"
$dirs = $allItems | Where-Object { $_.PSIsContainer }
foreach ($dir in $dirs) {
    $dirName = $dir.Name

    if ($ExcludeDirs -contains $dirName) {
        Write-Host "  [Exclude] $dirName/"
        $skippedDirs++
        continue
    }

    $src = $dir.FullName
    $dst = Join-Path $TargetDir $dirName
    $count = (Get-ChildItem $src -Recurse -File -ErrorAction SilentlyContinue).Count

    if ($DryRun) {
        Write-Host "  [Will sync] $dirName/ ($count files)"
    } else {
        try {
            if (Test-Path $dst) {
                Remove-Item $dst -Recurse -Force
            }
            Copy-Item $src $dst -Recurse -Force
            Write-Host "  [OK] $dirName/ ($count files)"
            $syncedDirs++
        } catch {
            Write-Host "  [FAILED] $dirName/ - $_"
            $errors += $dirName
        }
    }
}

Write-Host ""

# Clean up stale items in target that no longer exist in source
Write-Host "--- Cleaning stale items ---"
$targetItems = Get-ChildItem $TargetDir
foreach ($item in $targetItems) {
    $itemName = $item.Name

    # Skip protected items (repo-specific files)
    if ($ProtectItems -contains $itemName) { continue }

    # Skip excluded items (not managed by sync)
    if ($item.PSIsContainer -and $ExcludeDirs -contains $itemName) { continue }
    if (-not $item.PSIsContainer -and $ExcludeFiles -contains $itemName) { continue }

    # Check if source still has this item
    $srcPath = Join-Path $SourceDir $itemName
    if (-not (Test-Path $srcPath)) {
        if ($DryRun) {
            Write-Host "  [Will delete] $itemName"
        } else {
            try {
                Remove-Item $item.FullName -Recurse -Force
                Write-Host "  [Deleted] $itemName"
                $cleanedItems++
            } catch {
                Write-Host "  [FAILED] delete $itemName - $_"
                $errors += $itemName
            }
        }
    }
}

# Summary
Write-Host ""
Write-Host "========================================"
if ($DryRun) {
    Write-Host "  DryRun complete, nothing synced"
} else {
    Write-Host "  Sync complete!"
    Write-Host "  Files: $syncedFiles synced, $skippedFiles excluded"
    Write-Host "  Directories: $syncedDirs synced, $skippedDirs excluded"
    Write-Host "  Cleaned: $cleanedItems stale items"
    if ($errors.Count -gt 0) {
        Write-Host "  Failed: $($errors.Count)"
        Write-Host "  Failed items: $($errors -join ', ')"
    }
}
Write-Host "========================================"
