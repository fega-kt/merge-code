# Kiểm kiểu (không emit) cho các repo đã sửa. Log ở scripts-local\logs\. Chạy sau 01 và 02.
. "$PSScriptRoot\config.ps1"
$results = @()
$jobs = @(
  @('Entity','npx tsc -p tsconfig.app.json --noEmit'),
  @('Lib','npx tsc -p tsconfig.app.json --noEmit'),
  @('Core','npx tsc -p apps/api/tsconfig.app.json --noEmit'),
  @('Rfa','npx tsc -p apps/api/tsconfig.app.json --noEmit'),
  # FeCore: tsconfig kế thừa ../../tsconfig.json (không có trong repo riêng), nên type-check qua FeRfa sau khi overlay
  @('FeRfa','npx tsc -p 02.apps/01.main/tsconfig.json --noEmit'),
  @('FeAdmin','npx tsc -p 02.apps/01.main/tsconfig.json --noEmit')
)
foreach ($j in $jobs) {
  if (-not (Test-Path (Join-Path $Repos[$j[0]] 'node_modules'))) { Write-Host "bỏ qua $($j[0]) (chưa cài node_modules)" -ForegroundColor Yellow; continue }
  $ok = Invoke-InRepo $Repos[$j[0]] $j[1] "tsc-$($j[0])"
  $results += [pscustomobject]@{ Repo = $j[0]; Ok = [bool]$ok }
}
$results | Format-Table -AutoSize
Write-Host 'Lỗi TS có sẵn từ v3.0.1 cũng sẽ hiện: so với `git stash` để biết lỗi nào do thay đổi merge.' -ForegroundColor Yellow
