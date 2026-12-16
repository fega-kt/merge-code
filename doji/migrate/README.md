# Migrate data Doji lên v3.0.2 (chạy 1 lệnh)

Không cần sửa file nào. Chỉ đặt biến môi trường kết nối DB rồi chạy.

```bash
cd doji/migrate
npm install

# Windows PowerShell
$env:DB_URL="mongodb://<host>:27017"; $env:DB_NAME="<ten-db>"; $env:DB_USER="<user>"; $env:DB_PASSWORD="<mat-khau>"
# Linux / Git Bash
export DB_URL=mongodb://<host>:27017 DB_NAME=<ten-db> DB_USER=<user> DB_PASSWORD=<mat-khau>

node migrate-doji.js --dry-run     # chỉ đếm, không ghi gì (chạy cái này trước)
node migrate-doji.js               # chạy thật
node migrate-doji.js --rollback migrate-backup-<thời-gian>   # hoàn tác
```

`DB_AUTH_SOURCE` mặc định là `admin`. Tên biến trùng với env của app nên có thể dùng lại bộ env sẵn có.

## Script tự làm

| # | Việc | Điều kiện / cách làm |
|---|---|---|
| 1 | `workshift`: gán `department` = `pnl` | Chỉ ca có `pnl` mà chưa có `department` ([chi tiết](../MIGRATE-WORKSHIFT-DOJI.md)) |
| 2 | `groups`: copy `displayName` sang `description` | Chỉ nhóm có `displayName` khác `name` và chưa có `description` |
| 3 | `groups`: dựng `unsignedName` | Chỉ nhóm chưa có; cùng công thức với `GroupService` của v3.0.2 |
| 4 | `workflow_emails`: đổi mã `TASK_RECALL` thành `TASK_REVOKE` | Bỏ qua nếu đã có `TASK_REVOKE` |
| 5 | `roles`: thêm quyền `AccessAdminPage` | Vai trò `Quản trị hệ thống RFA` |
| 6 | `app-settings`: thêm khóa còn thiếu | 7 cờ Doji, `NON_AWAIT_BREAK_PMS_REQUEST`, `DASHBOARD_RFA_VERSION` = `v2`, `UPCOMING_DUE_JOB_SEND_MAIL_BEFORE_HOURS` = `24`, `TYPE_UPLOAD` (thêm khóa `RFA`/`ADMIN`/`ECM` còn thiếu). **Không ghi đè khóa đã có** |

Chạy lại nhiều lần vẫn an toàn: mỗi bước chỉ sửa bản ghi chưa migrate. Trước khi sửa, script lưu giá trị cũ vào thư mục `migrate-backup-<thời-gian>` để rollback.

## Script không tự làm (chỉ báo số liệu cuối lần chạy)

| Việc | Lý do |
|---|---|
| `workflow-settings` thiếu `category` | Cần chọn category mặc định, không suy ra được từ data |
| Số đơn vị `isPnl` đang hoạt động | v3.0.2 chọn đơn vị đầu tiên; cần chốt chỉ còn 1 |
| Job `update-user-handle-request` | Chạy bằng job của `rfa-jobs`, không phải script DB |
| Tạo ca làm việc năm mới | Script chỉ báo ngày hết hạn của ca cuối cùng |
| 3 AppSetting import Excel đơn vị | Phụ thuộc nơi lưu file mẫu của Doji |
| `/data/UserManual` | Up lại tài liệu hướng dẫn bằng tay |

## Kết quả dry-run trên SIT (16/12/2026)

```
     0  workshift: gan department = pnl            (đã migrate trước đó)
  1216  groups: copy displayName -> description
  1354  groups: dung unsignedName
     1  email: doi TASK_RECALL -> TASK_REVOKE
     1  roles: them AccessAdminPage cho vai tro quan tri
     2  app-settings: them khoa con thieu (UPCOMING_DUE_JOB_SEND_MAIL_BEFORE_HOURS, TYPE_UPLOAD(+ECM))
    21  CAN LAM TAY: workflow-settings dang dung thieu category
     2  CAN CHOT: so don vi isPnl dang hoat dong
  2385  CAN CHAY JOB update-user-handle-request
     0  CAN TAO CA LAM VIEC: ca cuoi cung het han 2026-12-31
```

Lưu ý: chế độ `--rollback` chưa được chạy thử trên DB thật.
