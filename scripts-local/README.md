# Script chạy local (merge Doji -> v3.0.1)

Chạy trong PowerShell, thứ tự: `01-install` -> `02-overlay-local-code` -> `03-typecheck` -> `04-run-backend` / `05-run-frontend`. `run-all.ps1` chạy 01-03.

Vì sao cần bước 02: backend-core/backend-rfa dùng `@ngo/backend`, `@ngo/backend-entity` và frontend-rfa/admin dùng `@ngo/core` **cài từ registry**, không đọc code local. Bước 02 build backend-core-entity/lib rồi ghi đè dist, và chép frontend-core/src, để code đã sửa có hiệu lực. `02b-restore.ps1` hoàn tác.

Chưa kiểm chứng: các script chưa được chạy (cần registry `npm.fanxipan.net`, MongoDB, `.env.development` của backend). Lệnh tsc trỏ tới tsconfig theo cấu trúc repo; nếu sai đường dẫn thì sửa trong 03-typecheck.ps1. Backend cần `.env.development` tự tạo. Frontend mặc định dùng env `ngositonprem` (localhost:28290/28291); env Doji thật cần URL (STT 56).
