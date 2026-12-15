# Chạy frontend-rfa (vite dev) ở cửa sổ mới. Dùng env có sẵn; mặc định ngositonprem trỏ localhost:28290/28291.
# Env Doji (tenant, graph app id, logo...) chưa có trong repo: truyền -EnvFolder <tên> khi đã tạo.
param([string]$EnvFolder = 'ngositonprem', [int]$Port = 5173)
. "$PSScriptRoot\config.ps1"
$app = Join-Path $Repos.FeRfa '02.apps\01.main'
$envDir = Join-Path $app "env\$EnvFolder"
if (-not (Test-Path $envDir)) { Write-Host "Không có $envDir" -ForegroundColor Red; exit 1 }
Push-Location $Repos.FeRfa; node scripts/copyCore.js | Out-Null; Pop-Location
Start-Process powershell -ArgumentList '-NoExit','-Command',"cd '$app'; npx cross-env ENV_FOLDER=$EnvFolder npx vite --host --port $Port"
