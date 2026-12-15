# Hoàn tác overlay: trả lại bản @ngo/* gốc từ registry.
. "$PSScriptRoot\config.ps1"
foreach ($be in 'Core','Rfa') { foreach ($n in 'backend','backend-entity') {
  $d = Join-Path $Repos[$be] "node_modules\@ngo\$n"
  if (Test-Path "$d\dist.orig") { robocopy "$d\dist.orig" "$d\dist" /MIR /NFL /NDL /NJH /NJS | Out-Null; Write-Host "restored $be/$n" } } }
foreach ($fe in 'FeRfa','FeAdmin') {
  $d = Join-Path $Repos[$fe] 'node_modules\@ngo\core'
  if (Test-Path "$d.orig") { robocopy "$d.orig" $d /MIR /NFL /NDL /NJH /NJS | Out-Null; Write-Host "restored $fe/core" } }
