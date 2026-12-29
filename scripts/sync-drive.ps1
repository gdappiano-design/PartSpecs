<#
.SYNOPSIS
    Sincronizza C:\AGY\PartSpecs sul mirror Google Drive (G:\Il mio Drive\Antigravity_project\PartSpecs).
.DESCRIPTION
    Esegue opzionalmente il dump dello schema DB e allinea il progetto tramite robocopy /MIR
    escludendo directory pesanti (.git, .venv, node_modules, cache, volumi dati) e file segreti (.env*).
#>
[CmdletBinding()]
param(
    [string]$Source = "C:\AGY\PartSpecs",
    [string]$Destination = "G:\Il mio Drive\Antigravity_project\PartSpecs",
    [switch]$DumpSchema,
    [ValidateSet("dev", "prod")]
    [string]$Env = "dev"
)

$ErrorActionPreference = "Stop"

# Sanity check anti-cancellazione accidentale con robocopy /MIR
if (-not (Test-Path (Join-Path $Source "AGENTS.md"))) {
    throw "Sanity check fallito: '$Source' non sembra essere la root del progetto PartSpecs (AGENTS.md mancante)."
}
if ((Split-Path -Path $Destination -Leaf) -ne "PartSpecs") {
    throw "Sanity check fallito: la cartella di destinazione deve terminare con '\PartSpecs' ('$Destination')."
}

$driveRoot = Split-Path -Path $Destination -Qualifier
if (-not (Test-Path $driveRoot)) {
    throw "Unità Google Drive non raggiungibile ($driveRoot). Verifica che Google Drive for Desktop sia avviato."
}

if ($DumpSchema) {
    $backupScript = Join-Path $Source "scripts\backup-db-schema.ps1"
    if (Test-Path $backupScript) {
        & $backupScript -Env $Env
    }
}

if (-not (Test-Path $Destination)) {
    New-Item -ItemType Directory -Path $Destination -Force | Out-Null
}

$excludeDirs = @(
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    ".mypy_cache",
    "dist",
    "build",
    ".next",
    ".vite",
    "pgdata",
    "minio_data"
)

$excludeFiles = @(
    ".env",
    ".env.dev",
    ".env.prod",
    ".env.local",
    ".env.staging",
    "*.ionapi",
    "*.pem",
    "*.key",
    "*.p12",
    "*.pfx",
    "*.pyc",
    "*.log",
    "*.tmp",
    "*.bak",
    "*.dump"
)

Write-Host "[PartSpecs Mirror] Sincronizzazione: $Source -> $Destination" -ForegroundColor Cyan

$robocopyArgs = @(
    $Source,
    $Destination,
    "/MIR",
    "/R:2",
    "/W:2",
    "/NFL",
    "/NDL",
    "/NP",
    "/XD"
) + $excludeDirs + @("/XF") + $excludeFiles

& robocopy @robocopyArgs
$code = $LASTEXITCODE

# Robocopy exit codes 0..7 indicano successo (copie/sync senza errori fatali)
if ($code -ge 8) {
    throw "Robocopy terminato con errore (exit code $code)."
}

$timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
Write-Host "[PartSpecs Mirror] Completato con successo alle $timestamp (robocopy exit code: $code)." -ForegroundColor Green
