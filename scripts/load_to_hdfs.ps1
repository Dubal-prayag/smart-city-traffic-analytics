# load_to_hdfs.ps1
# Windows PowerShell helper. This script simply calls the Linux script
# INSIDE the running namenode container, because HDFS client tools only
# exist inside the Hadoop containers, not on Windows itself.
#
# Usage (from the project root, in PowerShell):
#   docker compose exec namenode bash /data/scripts/load_to_hdfs.sh
#
# This .ps1 file is a convenience wrapper around that single command.

Write-Host "== Loading dataset into HDFS via the namenode container ==" -ForegroundColor Cyan

$composeCheck = docker compose ps 2>$null
if (-not $composeCheck) {
    Write-Host "ERROR: Docker Compose services do not appear to be running." -ForegroundColor Red
    Write-Host "Run 'docker compose up -d' first, then re-run this script." -ForegroundColor Yellow
    exit 1
}

docker compose exec namenode bash /data/scripts/load_to_hdfs.sh

if ($LASTEXITCODE -eq 0) {
    Write-Host "Dataset successfully loaded into HDFS." -ForegroundColor Green
} else {
    Write-Host "Loading failed. See TROUBLESHOOTING.md for common fixes." -ForegroundColor Red
}
