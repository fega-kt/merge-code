# Ghi đè code đã sửa vào các package @ngo/* mà repo khác đang cài từ registry.
#  - backend-core-entity + backend-core-lib: build, rồi chép dist vào node_modules/@ngo/backend(-entity) của backend-core, backend-rfa
#  - frontend-core: chép nguyên src + index.ts vào node_modules/@ngo/core của frontend-rfa, frontend-admin
# Bản gốc được sao lưu 1 lần (dist.orig / core.orig) để hoàn tác bằng 02b-restore.ps1.
param([switch]$SkipBuild, [switch]$IncludeAdmin) # frontend-admin dùng @ngo/core 2.2.50 (lệch bản với frontend-core), mặc định bỏ qua
. "$PSScriptRoot\config.ps1"

if (-not $SkipBuild) {
  if (-not (Invoke-InRepo $Repos.Entity 'yarn build-ts' 'build-Entity')) { exit 1 }
  # lib phụ thuộc @ngo/backend-entity: ghi đè entity vừa build vào node_modules của lib trước khi build lib
  $libEnt = Join-Path $Repos.Lib 'node_modules\@ngo\backend-entity'
  if (Test-Path $libEnt) {
    if (-not (Test-Path "$libEnt\dist.orig")) { Copy-Item "$libEnt\dist" "$libEnt\dist.orig" -Recurse }
    robocopy (Join-Path $Repos.Entity 'dist') "$libEnt\dist" /MIR /NFL /NDL /NJH /NJS | Out-Null
  }
  if (-not (Invoke-InRepo $Repos.Lib 'yarn build-ts' 'build-Lib')) { exit 1 }
}

foreach ($be in 'Core','Rfa') {
  $nm = Join-Path $Repos[$be] 'node_modules\@ngo'
  foreach ($pair in @(@('backend-entity', $Repos.Entity), @('backend', $Repos.Lib))) {
    $dst = Join-Path $nm $pair[0]; $src = Join-Path $pair[1] 'dist'
    if (-not (Test-Path $dst)) { Write-Host "bỏ qua $be/$($pair[0]) (chưa cài)"; continue }
    if (-not (Test-Path "$dst\dist.orig")) { Copy-Item "$dst\dist" "$dst\dist.orig" -Recurse }
    robocopy $src "$dst\dist" /MIR /NFL /NDL /NJH /NJS | Out-Null
    Write-Host "OK $be <- $($pair[0])"
  }
}

foreach ($fe in $(if ($IncludeAdmin) { 'FeRfa','FeAdmin' } else { 'FeRfa' })) {
  $dst = Join-Path $Repos[$fe] 'node_modules\@ngo\core'
  if (-not (Test-Path $dst)) { Write-Host "bỏ qua $fe (chưa cài)"; continue }
  if (-not (Test-Path "$dst.orig")) { Copy-Item $dst "$dst.orig" -Recurse }
  robocopy (Join-Path $Repos.FeCore 'src') "$dst\src" /MIR /NFL /NDL /NJH /NJS | Out-Null
  Copy-Item (Join-Path $Repos.FeCore 'index.ts') "$dst\index.ts" -Force
  Write-Host "OK $fe <- @ngo/core (frontend-core/src)"
  # copyCore.js sao chép node_modules/@ngo/core sang 01.libs/01.core
  Push-Location $Repos[$fe]; node scripts/copyCore.js | Out-Null; Pop-Location
}
Write-Host 'Xong overlay.' -ForegroundColor Green
