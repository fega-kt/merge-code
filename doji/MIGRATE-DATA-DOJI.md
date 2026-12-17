# Danh sách data cần migrate khi chuyển DB Doji sang v3.0.1

Nguồn: cột "Cách làm" trong `BANG-101-DIEM-CONFLICT-DOJI.xlsx`, chỉ lấy các dòng **đã chốt**. Chưa chạy gì, làm sau.
Phạm vi: core + rfa. Redis là hạ tầng dựng riêng, không nằm trong file này.
Thông báo (notification) đã chốt không cần migrate (STT 28).

## A. Cần làm (dòng đã chốt)

| # | STT | Collection / dữ liệu | Việc cần làm | Ghi chú |
|---|-----|----------------------|--------------|---------|
| 1 | 31 | `requests`: `currentHandler`, `processedBy` | Chạy job `update-user-handle-request` (`jobs/rfa-jobs/src/app/jobs/update-user-handle-request.ts`, gọi `RequestService.updateUserHandle`) | Tab Đang xử lý / Đã xử lý đọc 2 trường này; job mặc định chạy 22h hằng ngày, nên chạy tay 1 lần sau khi lên |
| 2 | 17, 95 | `workshifts`: `pnl` | Với ca chỉ có `pnl`: gán `department` tương ứng (hoặc chấp nhận BE v3 fallback theo `pnl`) | `getEndDate` lọc theo `department`; ca cũ chỉ có `pnl` có thể không tìm thấy |
| 3 | 34, 88, 100 | Bàn giao công việc (`hand-over`) | **Không migrate.** Bàn giao cũ chưa dùng, coi như chưa có, lên hoàn toàn bản mới | Đã chốt, khỏi chọn `category` mặc định |
| 4 | 92 | `groups` | Copy `displayName` sang `description` (nhóm có `displayName` khác `name`); dựng `unsignedName` cho mọi nhóm cũ | Làm trước khi v3 ghi đè `displayName = name` |
| 5 | 96 | Mẫu email (email template) | Đổi mã `TASK_RECALL` sang `TASK_REVOKE` | Không cần fallback trong code |
| 6 | 97 | Cấu hình quy trình (workflow config) | Đặt `category` mặc định cho quy trình cũ. Việc chia quyền (chuyển `allowNotifyPeopleOrGroup` sang các khóa theo sự kiện) **tách ra migrate riêng sau**, không sao chép mù (STT 85: v3 dùng các khóa này để tự chia sẻ quyền xem) | Đã chốt: chia quyền làm riêng |
| 7 | 91 | `appsettings` | Thêm 3 bản ghi AppSetting cho import Excel đơn vị; đặt file mẫu Excel mới | Repo không có seed AppSetting |
| 8 | 101 | Quyền (permission) | Gán `AccessAdminPage` (và `ManageOnLeave` nếu cần) cho nhóm quản trị | Thiếu thì lối vào admin bị ẩn |
| 9 | 51 | `/data/UserManual` | **Chấp nhận mất tài liệu cũ.** Sau khi lên bản mới phải up lại tài liệu hướng dẫn | Đã chốt, ghi nhớ cần up lại |
| 10 | 8 | `referencedatas` | Kiểm tra `db.referencedatas.distinct('appType')` nằm trong enum v3 | Chỉ kiểm tra, sửa nếu lệch |
| 11 | 77 | `DigiSignAccount` | **Không migrate.** Doji không dùng ký số | Đã chốt |
| 12 | 50 | `relateditems.autoCreate` | Không cần migrate (cột nullable, bản ghi cũ = rỗng = xóa được) | Đã thêm cột ở entity |

## B. Việc cấu hình / build, không phải data

- STT 56: env `doji*` cần thêm `VITE_BACKEND_API_CORE`, `VITE_BACKEND_API_RFA`, `VITE_URL_PDF_WORKER_FILE`; script `build:doji*`.
- STT 3: mỗi app một URL riêng cho mail.
- STT 19: Redis (`REDIS_URL`), dựng hạ tầng riêng.
- STT 40: đã chốt giữ v3, không port `disableSendEmail` (không cần field BE, không cần migrate).

- Việc riêng làm sau: migrate chia quyền xem theo sự kiện từ `allowNotifyPeopleOrGroup` (STT 97/85).
- Sau khi lên: up lại tài liệu hướng dẫn (STT 51).

## C. Chưa làm, chờ PM

STT 22 (không cần migrate nhưng chờ PM), 36 (`[region]`), 57 (thu hồi), 74, 76.

## D. Bỏ qua

Xe, tài xế, phòng họp (STT 33, 78, 79 và các dòng "bỏ"): không migrate, xóa code thừa sau.
