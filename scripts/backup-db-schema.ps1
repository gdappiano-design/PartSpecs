<#
.SYNOPSIS
    Esporta lo schema SQL aggiornato (senza dati/segreti) dal container PostgreSQL di PartSpecs.
#>
[CmdletBinding()]
param(
    [ValidateSet("dev", "prod")]
    [string]$Env = "dev",
    [string]$OutputFile = "C:\AGY\PartSpecs\docs\db_schema_latest.sql"
)

$ErrorActionPreference = "Stop"

$container = "partspecs_postgres_$Env"
$dbName = "partspecs_$Env"
$dbUser = "partspecs"

$running = docker ps --filter "name=^/$container$" --format "{{.Names}}" 2>$null
if (-not $running) {
    Write-Warning "Container '$container' non in esecuzione: dump schema saltato."
    exit 0
}

$outDir = Split-Path -Path $OutputFile -Parent
if (-not (Test-Path $outDir)) {
    New-Item -ItemType Directory -Path $outDir -Force | Out-Null
}

Write-Host "[DB Schema Backup] Esportazione schema da $container ($dbName)..." -ForegroundColor Cyan
$dumpOutput = docker exec $container pg_dump -U $dbUser -d $dbName --schema-only --no-owner --no-privileges 2>&1
if ($LASTEXITCODE -ne 0) {
    throw "pg_dump fallito su $container (exit code $LASTEXITCODE): $($dumpOutput -join "`n")"
}

$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText($OutputFile, ($dumpOutput -join "`n") + "`n", $utf8NoBom)
Write-Host "[DB Schema Backup] Salvato in $OutputFile (UTF-8 senza BOM)" -ForegroundColor Green
