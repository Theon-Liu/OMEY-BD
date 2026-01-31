<#
.SYNOPSIS
    Claude Code global config sync script
.DESCRIPTION
    Sync ~/.claude/ global config to github/system/ for Git backup
.PARAMETER IncludePlugins
    Include plugins directory
.PARAMETER DryRun
    Show what would be synced without actually syncing
.EXAMPLE
    powershell -ExecutionPolicy Bypass -File sync-global-config.ps1
    powershell -ExecutionPolicy Bypass -File sync-global-config.ps1 -DryRun
    powershell -ExecutionPolicy Bypass -File sync-global-config.ps1 -IncludePlugins
#>

param(
    [switch]$IncludePlugins,
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"

# Path config
$SourceDir = "$env:USERPROFILE\.claude"
$TargetDir = $PSScriptRoot

# Files to sync
$FilesToSync = @(
    "CLAUDE.md",
    "settings.json",
    "settings.local.json"
)

# Directories to sync
$DirsToSync = @(
    "commands",
    "scripts",
    "skills",
    "evolution"
)

# Optional directories
$OptionalDirs = @(
    "plugins"
)

Write-Host "========================================"
Write-Host "  Claude Global Config Sync Tool"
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

# Stats
$syncedFiles = 0
$syncedDirs = 0
$errors = @()

# Sync files
Write-Host "--- Syncing config files ---"
foreach ($file in $FilesToSync) {
    $src = Join-Path $SourceDir $file
    $dst = Join-Path $TargetDir $file

    if (Test-Path $src) {
        if ($DryRun) {
            Write-Host "  [Will sync] $file"
        } else {
            try {
                Copy-Item $src $dst -Force
                Write-Host "  [OK] $file"
                $syncedFiles++
            } catch {
                Write-Host "  [FAILED] $file - $_"
                $errors += $file
            }
        }
    } else {
        Write-Host "  [Skip] $file (not found)"
    }
}

Write-Host ""

# Sync directories
Write-Host "--- Syncing config directories ---"
foreach ($dir in $DirsToSync) {
    $src = Join-Path $SourceDir $dir
    $dst = Join-Path $TargetDir $dir

    if (Test-Path $src) {
        $count = (Get-ChildItem $src -Recurse -File).Count
        if ($DryRun) {
            Write-Host "  [Will sync] $dir/ ($count files)"
        } else {
            try {
                if (Test-Path $dst) {
                    Remove-Item $dst -Recurse -Force
                }
                Copy-Item $src $dst -Recurse -Force
                Write-Host "  [OK] $dir/ ($count files)"
                $syncedDirs++
            } catch {
                Write-Host "  [FAILED] $dir/ - $_"
                $errors += $dir
            }
        }
    } else {
        Write-Host "  [Skip] $dir/ (not found)"
    }
}

# Optional: sync plugins
if ($IncludePlugins) {
    Write-Host ""
    Write-Host "--- Syncing plugins ---"
    foreach ($dir in $OptionalDirs) {
        $src = Join-Path $SourceDir $dir
        $dst = Join-Path $TargetDir $dir

        if (Test-Path $src) {
            $count = (Get-ChildItem $src -Recurse -File).Count
            if ($DryRun) {
                Write-Host "  [Will sync] $dir/ ($count files)"
            } else {
                try {
                    if (Test-Path $dst) {
                        Remove-Item $dst -Recurse -Force
                    }
                    Copy-Item $src $dst -Recurse -Force
                    Write-Host "  [OK] $dir/ ($count files)"
                    $syncedDirs++
                } catch {
                    Write-Host "  [FAILED] $dir/ - $_"
                    $errors += $dir
                }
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
    Write-Host "  Files: $syncedFiles"
    Write-Host "  Directories: $syncedDirs"
    if ($errors.Count -gt 0) {
        Write-Host "  Failed: $($errors.Count)"
        Write-Host "  Failed items: $($errors -join ', ')"
    }
}
Write-Host "========================================"
