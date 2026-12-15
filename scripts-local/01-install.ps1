# Cài dependency cho 5 repo có thể build/chạy. Cần truy cập registry https://npm.fanxipan.net
# (nếu 401/404: chạy `npm login --registry=https://npm.fanxipan.net/` trước).
param([switch]$Force)
. "$PSScriptRoot\config.ps1"
corepack enable 2>$null
foreach ($k in 'Entity','Lib','Core','Rfa','FeRfa','FeAdmin') {
  $p = $Repos[$k]
  if (-not $Force -and (Test-Path (Join-Path $p 'node_modules'))) { Write-Host "skip $k (đã có node_modules, dùng -Force để cài lại)"; continue }
  Invoke-InRepo $p 'yarn install' "install-$k" | Out-Null
}
# frontend-core là package @ngo/core: chỉ cần dependency để type-check, cài bằng yarn 1 (đã khai báo trong package.json)
if ($Force -or -not (Test-Path (Join-Path $Repos.FeCore 'node_modules'))) { Invoke-InRepo $Repos.FeCore 'yarn install' 'install-FeCore' | Out-Null }
