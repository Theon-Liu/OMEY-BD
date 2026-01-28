# Claude Project Workspace Initializer
param(
    [string]$ProjectName = "",
    [string]$ProjectPath = "",
    [string]$ProjectType = "general",
    [string]$Description = "",
    [string]$TechStack = "",
    [switch]$UseProxy = $false,
    [switch]$Interactive = $false,
    [switch]$Help = $false
)

$ErrorActionPreference = "Stop"

if ($Help) {
    Write-Host "Claude Project Workspace Initializer" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Usage: init-project.ps1 [options]" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Options:"
    Write-Host "  -ProjectName <name>   Project name"
    Write-Host "  -ProjectPath <path>   Project directory"
    Write-Host "  -ProjectType <type>   Type: general, n8n, web, api"
    Write-Host "  -UseProxy             Include proxy config"
    Write-Host "  -Interactive          Interactive mode"
    Write-Host ""
    Write-Host "Example:"
    Write-Host "  init-project.ps1 -ProjectName 'MyProject' -ProjectPath 'C:\Projects\MyProject'"
    exit 0
}

if ($Interactive) {
    Write-Host "`nClaude Project Workspace Initializer" -ForegroundColor Cyan
    $ProjectName = Read-Host "Project name"
    $ProjectPath = Read-Host "Project path"
    if ([string]::IsNullOrWhiteSpace($ProjectPath)) {
        $ProjectPath = (Get-Location).Path
    }
    Write-Host "`nProject types: 1=general, 2=n8n, 3=web, 4=api"
    $typeChoice = Read-Host "Select type (1-4)"
    $ProjectType = @("general", "n8n", "web", "api")[[int]$typeChoice - 1]
    $Description = Read-Host "Description (optional)"
    $TechStack = Read-Host "Tech stack (optional)"
    $proxyChoice = Read-Host "Use proxy? (y/N)"
    $UseProxy = $proxyChoice -eq "y"
}

if ([string]::IsNullOrWhiteSpace($ProjectName) -or [string]::IsNullOrWhiteSpace($ProjectPath)) {
    Write-Host "Error: ProjectName and ProjectPath are required" -ForegroundColor Red
    exit 1
}

$ProjectPath = [System.IO.Path]::GetFullPath($ProjectPath)

Write-Host "`nInitializing Project" -ForegroundColor Cyan
Write-Host "Name: $ProjectName" -ForegroundColor Green
Write-Host "Path: $ProjectPath" -ForegroundColor Green
Write-Host "Type: $ProjectType" -ForegroundColor Green

if (-not (Test-Path $ProjectPath)) {
    New-Item -ItemType Directory -Path $ProjectPath -Force | Out-Null
    Write-Host "Created directory" -ForegroundColor Green
}

$templateDir = "$env:USERPROFILE\.claude\templates\project-workspace"
if (-not (Test-Path $templateDir)) {
    Write-Host "Error: Template directory not found: $templateDir" -ForegroundColor Red
    exit 1
}

# Prepare variables
$vars = @{}
$vars["PROJECT_NAME"] = $ProjectName
$vars["PROJECT_PATH"] = $ProjectPath
$vars["PROJECT_DESCRIPTION"] = if ($Description) { $Description } else { "$ProjectName project" }
$vars["TECH_STACK"] = if ($TechStack) { $TechStack } else { "To be specified" }

# Proxy config
if ($UseProxy) {
    $vars["PROXY_CONFIG"] = "- Proxy: v2ray SOCKS5 (127.0.0.1:10808)`n- Tools: Docker Desktop, v2ray"
    $vars["PROXY_ENV"] = ",`n    `"HTTPS_PROXY`": `"http://127.0.0.1:10808`",`n    `"HTTP_PROXY`": `"http://127.0.0.1:10808`",`n    `"NO_PROXY`": `"localhost,127.0.0.1`""
} else {
    $vars["PROXY_CONFIG"] = ""
    $vars["PROXY_ENV"] = ""
}

# Project type config
$vars["CUSTOM_PERMISSIONS"] = ""
if ($ProjectType -eq "n8n") {
    $vars["TECH_STACK"] = "n8n workflow automation, Docker"
    $vars["CUSTOM_PERMISSIONS"] = ",`n      `"Bash(docker:*)`",`n      `"WebFetch(domain:docs.n8n.io)`""
} elseif ($ProjectType -eq "web") {
    $vars["TECH_STACK"] = "Web frontend development"
    $vars["CUSTOM_PERMISSIONS"] = ",`n      `"Bash(npm:*)`",`n      `"Bash(node:*)`""
} elseif ($ProjectType -eq "api") {
    $vars["TECH_STACK"] = "API/Backend development"
    $vars["CUSTOM_PERMISSIONS"] = ",`n      `"Bash(python:*)`",`n      `"Bash(pip:*)`""
}

# Read global settings
$globalSettings = "$env:USERPROFILE\.claude\settings.local.json"
if (Test-Path $globalSettings) {
    $global = Get-Content $globalSettings | ConvertFrom-Json
    $vars["ANTHROPIC_AUTH_TOKEN"] = $global.env.ANTHROPIC_AUTH_TOKEN
    $vars["ANTHROPIC_BASE_URL"] = $global.env.ANTHROPIC_BASE_URL
} else {
    $vars["ANTHROPIC_AUTH_TOKEN"] = ""
    $vars["ANTHROPIC_BASE_URL"] = "https://api.anthropic.com"
}

Write-Host "`nCopying template files..." -ForegroundColor Cyan

# Function to replace variables
function Replace-Vars {
    param([string]$content, [hashtable]$variables)
    foreach ($key in $variables.Keys) {
        $content = $content -replace [regex]::Escape("{{$key}}"), $variables[$key]
    }
    return $content
}

# Copy CLAUDE.md
$claudeMdTemplate = Join-Path $templateDir "CLAUDE.md.template"
$claudeMdPath = Join-Path $ProjectPath "CLAUDE.md"
$content = Get-Content $claudeMdTemplate -Raw -Encoding UTF8
$content = Replace-Vars $content $vars
Set-Content -Path $claudeMdPath -Value $content -Encoding UTF8
Write-Host "  Created: CLAUDE.md" -ForegroundColor Green

# Create .claude directory
$claudeDir = Join-Path $ProjectPath ".claude"
if (-not (Test-Path $claudeDir)) {
    New-Item -ItemType Directory -Path $claudeDir | Out-Null
}

# Copy settings.local.json
$settingsTemplate = Join-Path $templateDir ".claude\settings.local.json.template"
$settingsPath = Join-Path $claudeDir "settings.local.json"
$content = Get-Content $settingsTemplate -Raw -Encoding UTF8
$content = Replace-Vars $content $vars
Set-Content -Path $settingsPath -Value $content -Encoding UTF8
Write-Host "  Created: .claude\settings.local.json" -ForegroundColor Green

# Copy export script
$exportScript = Join-Path $templateDir ".claude\export-sessions.ps1"
$exportDest = Join-Path $claudeDir "export-sessions.ps1"
Copy-Item $exportScript $exportDest -Force
Write-Host "  Created: .claude\export-sessions.ps1" -ForegroundColor Green

# Create .claude-sessions directory
$sessionsDir = Join-Path $ProjectPath ".claude-sessions"
if (-not (Test-Path $sessionsDir)) {
    New-Item -ItemType Directory -Path $sessionsDir | Out-Null
}

# Copy README
$readmeTemplate = Join-Path $templateDir ".claude-sessions\README.md"
$readmeDest = Join-Path $sessionsDir "README.md"
Copy-Item $readmeTemplate $readmeDest -Force
Write-Host "  Created: .claude-sessions\README.md" -ForegroundColor Green

# Copy .gitignore
$gitignoreTemplate = Join-Path $templateDir ".gitignore.template"
$gitignoreDest = Join-Path $ProjectPath ".gitignore"
if (Test-Path $gitignoreTemplate) {
    Copy-Item $gitignoreTemplate $gitignoreDest -Force
    Write-Host "  Created: .gitignore" -ForegroundColor Green
}

Write-Host "`nInitialization Complete!" -ForegroundColor Green
Write-Host "`nNext steps:" -ForegroundColor Cyan
Write-Host "  1. cd $ProjectPath"
Write-Host "  2. Review CLAUDE.md"
Write-Host "  3. Start Claude Code: claude"
Write-Host "`nTo export sessions: .\.claude\export-sessions.ps1" -ForegroundColor Cyan
