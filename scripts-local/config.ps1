# Cấu hình chung cho các script local. Sửa $Root nếu repo v4 nằm chỗ khác.
$Root = 'D:\temp7\v4'
$Repos = @{
  Entity    = Join-Path $Root 'backend-core-entity'
  Lib       = Join-Path $Root 'backend-core-lib'
  Core      = Join-Path $Root 'backend-core'
  Rfa       = Join-Path $Root 'backend-rfa'
  FeCore    = Join-Path $Root 'frontend-core'
  FeRfa     = Join-Path $Root 'frontend-rfa'
  FeAdmin   = Join-Path $Root 'frontend-admin'
}
$LogDir = Join-Path $PSScriptRoot 'logs'
New-Item -ItemType Directory -Force $LogDir | Out-Null

function Invoke-InRepo([string]$Path, [string]$Cmd, [string]$LogName) {
  Write-Host "==> [$Path] $Cmd" -ForegroundColor Cyan
  Push-Location $Path
  try {
    $log = Join-Path $LogDir "$LogName.log"
    cmd /c "$Cmd" 2>&1 | Tee-Object -FilePath $log | Out-Host
    if ($LASTEXITCODE -ne 0) { Write-Host "!! FAIL (exit $LASTEXITCODE), xem $log" -ForegroundColor Red; return $false }
    return $true
  } finally { Pop-Location }
}
