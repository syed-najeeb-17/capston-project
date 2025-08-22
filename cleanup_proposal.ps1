# This script proposes a cleanup by listing files that are likely not needed to RUN scans locally on Windows.
# It DOES NOT delete anything by default. To delete, run with -Confirm:$false -DoCleanup.

param(
    [switch]$DoCleanup
)

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $root

$relative = @(
    'vulscan\utilities',
    'vulscan\update.sh',
    'vulscan\update.ps1',
    'vulscan\_config.yml',
    'vulscan\logo.png',
    'vulscan\COPYING.TXT',
    'vulscan\README.md'
)

$candidates = $relative | ForEach-Object { Join-Path $root $_ }

Write-Host "Proposed deletions (review carefully):" -ForegroundColor Yellow
$existing = @()
foreach ($item in $candidates) {
    if (Test-Path $item) {
        $existing += $item
        Write-Host "  $item"
    }
}

if (-not $DoCleanup) {
    Write-Host "\nNo changes made. To delete these items, run:" -ForegroundColor Cyan
    Write-Host "  powershell -ExecutionPolicy Bypass -File `"$PSCommandPath`" -DoCleanup" -ForegroundColor Cyan
    exit 0
}

Write-Host "\nDeleting..." -ForegroundColor Red
foreach ($item in $existing) {
    try {
        if (Test-Path $item -PathType Container) {
            Remove-Item -Recurse -Force -LiteralPath $item
        } else {
            Remove-Item -Force -LiteralPath $item
        }
        Write-Host "Deleted: $item"
    } catch {
        Write-Warning "Failed to delete: $item : $_"
    }
}

Write-Host "\nDone." -ForegroundColor Green

