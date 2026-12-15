# Chạy tuần tự: cài -> overlay -> typecheck. Backend/frontend chạy riêng bằng 04, 05.
param([switch]$Force)
& "$PSScriptRoot\01-install.ps1" -Force:$Force
& "$PSScriptRoot\02-overlay-local-code.ps1"
& "$PSScriptRoot\03-typecheck.ps1"
