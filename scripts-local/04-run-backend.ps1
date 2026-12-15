# Chạy backend-core (28290) và backend-rfa (28291) ở 2 cửa sổ mới, chế độ dev (yarn dojisit = nx serve api qua fanxipan).
# Cần MongoDB, RabbitMQ... và file apps\api\env\.env.development trong từng repo backend (không có sẵn, tự tạo từ môi trường dev của bạn).
# Dùng -Script nx nếu muốn chạy thẳng `yarn nx serve api` mà không qua fanxipan.
param([ValidateSet('dojisit','nx')][string]$Script = 'dojisit')
. "$PSScriptRoot\config.ps1"
foreach ($be in 'Core','Rfa') {
  $p = $Repos[$be]
  $envFile = Join-Path $p 'apps\api\env\.env.development'
  if (-not (Test-Path $envFile)) {
    Write-Host "THIẾU $envFile (DB_URL, JWT..., xem libs/00.core-shared/src/environments/index.ts). Vẫn chạy nhưng có thể lỗi khởi động." -ForegroundColor Yellow
  }
  $cmd = if ($Script -eq 'nx') { 'yarn nx serve api' } else { 'yarn dojisit' }
  Start-Process powershell -ArgumentList '-NoExit','-Command',"cd '$p'; $cmd"
}
