# Checklist config / migrate khi lên Doji (base v3.0.1)

Nguồn: `BAO-CAO-MERGE-DOJI-V3.0.1.md` (mục 5, 8) và `MIGRATE-DATA-DOJI.md`. Phạm vi: core + rfa + admin.
Đánh dấu ✅ (màu xanh) khi đã làm xong. DB SIT Doji: `192.168.1.170:27017`, db `rfa-platform` (mật khẩu không ghi vào file này).

## 1. Biến môi trường / build

- [ ] `DB_URL`, `DB_NAME`, `DB_PASSWORD` trỏ về DB SIT Doji
- [ ] Kiểm tra code v3.0.1 có cần `DB_USER` không (chuỗi hiện tại không có user)
- [ ] FE `doji*` (STT 56): thêm `VITE_BACKEND_API_CORE`
- [ ] FE `doji*` (STT 56): thêm `VITE_BACKEND_API_RFA`
- [ ] FE `doji*` (STT 56): thêm `VITE_URL_PDF_WORKER_FILE`
- [ ] FE `doji*` (STT 56): thêm script `build:doji*`
- [ ] URL mail: mỗi app một URL riêng (STT 3)
- <span style="color:#16a34a">✅ `REDIS_URL`, dựng Redis riêng, không dùng chung (STT 19; `resetAll()` xóa toàn bộ khóa)</span>

### Cron của `rfa-jobs` (env, đặt ở pod/service chạy `rfa-jobs`)

Đã đối chiếu với `origin/v3.0.2` (job `rfa-jobs` giống v3.0.1). Giá trị dưới đây giữ đúng lịch mặc định Doji (`deploy/doji`). Dùng cú pháp 6 trường của `@nestjs/schedule` (giây phút giờ ngày tháng thứ).

| Env | Giá trị cho Doji | Mặc định v3.0.2 nếu không đặt | Lịch Doji gốc |
|---|---|---|---|
| `CRON_SEND_MAIL` | `0 0 7 * * 1-5` | mỗi giờ | T2–T6 7h |
| `CRON_SEND_MAIL_SECOND` | `0 0 16 * * 1-5` | 7h mỗi ngày | T2–T6 16h |
| `CRON_NOTIFICATION_NEED_TO_HANDLE_MAIL` | `0 0 15 * * 1-5` | 7h mỗi ngày | T2–T6 15h (Doji gốc hardcode, chưa có env) |
| `CRON_MONTHLY_SUPPLIES_REMINDER` | `0 0 6 * * *` (chỉ khi bật tính năng) | `* 6 * * *` (mỗi phút trong giờ 6h) | Doji chưa có; tính năng mới của v3 |

- <span style="color:#16a34a">✅ `CRON_SEND_MAIL` = `0 0 7 * * 1-5`</span>
- <span style="color:#16a34a">✅ `CRON_SEND_MAIL_SECOND` = `0 0 16 * * 1-5`</span>
- <span style="color:#16a34a">✅ `CRON_NOTIFICATION_NEED_TO_HANDLE_MAIL` = `0 0 15 * * 1-5`</span>
- [ ] `CRON_MONTHLY_SUPPLIES_REMINDER` = `0 0 6 * * *`: **chỉ khi Doji bật nhắc mua văn phòng phẩm hằng tháng** (job `monthly-supplies-reminder.ts`; không có AppSetting `MONTHLY_SUPPLIES_REMINDER_CONFIG` thì job tự bỏ qua, không gửi gì). Nếu Doji không dùng thì bỏ qua dòng này
- Nếu Doji **không** bật nhắc văn phòng phẩm (task 110903): không cần đặt gì cả. Không tạo AppSetting `MONTHLY_SUPPLIES_REMINDER_CONFIG` (hoặc nếu đã có thì đặt `"enable": false`), và không cần đặt env `CRON_MONTHLY_SUPPLIES_REMINDER`. Job vẫn chạy mỗi phút trong giờ 6h nhưng thoát ngay, không gửi gì
- Nếu bật: tạo AppSetting `MONTHLY_SUPPLIES_REMINDER_CONFIG` (`JSON`) `{"enable": true, "day": <1-28>, "requestTypeId": "<ObjectId loại yêu cầu>", "principalIds": ["<id người/nhóm nhận>"]}`, seed email template `MONTHLY_SUPPLIES_REMINDER`, và đặt env `CRON_MONTHLY_SUPPLIES_REMINDER` = `0 0 6 * * *`

- [ ] Không đặt (để mặc định): `CRON_SKIP_TASK_OVERDUE` (cùng lịch Doji `0 */30 6-18 * * *`), `CRON_SEND_MAIL_SERVICE_MEETING` (phòng họp, ngoài phạm vi)
- [ ] Các job báo cáo mới, mặc định mỗi 12 giờ: `CRON_SYNC_WORK_CONFIRMATION_REPORT`, `CRON_SYNC_KPI_EVALUATION_REPORT`, `CRON_SYNC_BUSINESS_TRIP_REPORT`, `CRON_JOBS_CREATE_CERT`: PM chốt Doji dùng hay không, nếu không thì cần cách tắt (mặc định cron tự chạy)
- [ ] Ghim 1 replica cho pod `rfa-jobs` (không có lock, nhiều replica sẽ gửi trùng)

Lưu ý hành vi mới của v3.0.2 (không có cờ tắt, đã kiểm code): job `overdue-mail` và `notificationNeedToHandleMail` **chỉ gửi khi hôm nay có `WorkShift`** (ngày không có ca thì bỏ qua). Vì vậy bảng `workshifts` trên DB Doji phải có ca cho các ngày T2–T6 (xem mục 3).

## 2. AppSetting cần seed (bắt buộc có `dataType`)

### Cờ bật tính năng Doji (`true`)

- <span style="color:#16a34a">✅ `HOME_OPTION2_GRID_ENABLED` = `true` (đã có trong DB)</span>
- <span style="color:#16a34a">✅ `RFA_CREATE_FROM_RFA_INHERIT_RELATED_ITEMS_ENABLED` = `true` (đã có trong DB)</span>
- <span style="color:#16a34a">✅ `RELATED_ITEM_LOCK_AUTO_CREATE_ENABLED` = `true` (đã có trong DB)</span>
- <span style="color:#16a34a">✅ `PEOPLEPICKER_SORT_JOB_LEVEL_ENABLED` = `true` (đã có trong DB)</span>
- <span style="color:#16a34a">✅ `PEOPLEPICKER_LIMIT_BY_PNL_ENABLED` = `true` (đã có trong DB)</span>
- <span style="color:#16a34a">✅ `LOGO_APP_CUSTOM_HTML_ENABLED` = `true` (đã có trong DB)</span>
- <span style="color:#16a34a">✅ `PREVIEW_UNSUPPORTED_WARNING_ENABLED` = `true` (đã có trong DB; lưu ý danh sách Doji chặn nhầm video)</span>

### Giá trị theo Doji

- [ ] `TYPE_UPLOAD` (`JSON`): **DB đang có** `{"RFA":"BackendSharepointBE","ADMIN":"BackendSharepointBE"}` (ghi chú "set theo doji"), **thiếu `ECM`**. Cần thêm `"ECM":"BackendSharepointBE"` để đủ: `{"RFA":"BackendSharepointBE","ADMIN":"BackendSharepointBE","ECM":"BackendSharepointBE"}`
  - Khóa là tên app, giá trị là kiểu lưu trữ. Code v3.0.2 tra theo từng app: `frontend-rfa` dùng `RFA` (kèm vài chỗ `ADMIN`), `frontend-admin` dùng `ADMIN` (tài liệu hướng dẫn, chữ ký người dùng) và `ECM` (modal import Excel đơn vị, nhóm)
  - Thiếu khóa của app nào thì upload ở app đó lỗi: FE log `TYPE_UPLOAD không được hỗ trợ cho app ...`, BE ném `Key TYPE_UPLOAD chưa config cho app ...`
  - `BackendSharepointBE` giả định `ADMIN` và `ECM` cùng lưu SharePoint như `RFA`. Cần đối chiếu với DB SIT Doji xem giá trị thật; kiểu hợp lệ: `BackendSharepointBE`, `BackendSharepointFE`, `BackendMinio`, `BackendMinioBE`, `BackendAzureStorage`, `BackendAzureStorageBE`, `BackendAzureFileStorage`, `BackendAzureFileStorageBE`
- <span style="color:#16a34a">✅ `MANAGE_SIGNATURE` = `true` (`boolean`): bật quản lý chữ ký số của chính người dùng. Doji gốc (`eoffice.app-settings.json`) là `true`, DB `rfav2-doji` là `false`, DB `rfa-platform` đã bật `true`</span>
  - Ảnh hưởng màn Admin > Người dùng, thẻ "Thiết lập ký số": `true` hiện bảng tài khoản ký số (username/password), `false` chuyển sang chế độ chữ ký ảnh
  - Nếu để `false` mà user đang có tài khoản ký số CMC còn hiệu lực (collection `digi-sign-accounts`), lưu user báo 2 lỗi "tên đăng nhập / mật khẩu tài khoản ký số" dù không thấy ô nào. Bảng không được render nên `form.getFieldsValue()` không trả về giá trị, mà `03.UserDetail.tsx:327` vẫn validate. Lỗi code của `frontend-admin`, chưa sửa
- <span style="color:#16a34a">✅ `NON_AWAIT_BREAK_PMS_REQUEST` = `true` (đã có trong DB)</span>
- <span style="color:#16a34a">✅ `DEFAULT_ACTION_TRIGGER_POPOVER_PEOPLE_PICKER`: DB Doji **không có** bản ghi này, nên chạy mặc định `hover`, không cần seed</span>

### Dashboard RFA

Đã đối chiếu `Dashboard.tsx` ở `origin/v3.0.2`, khóa `DASHBOARD_RFA_VERSION` (`dataType` = `STRING`) quyết định giao diện trang chủ:

| Giá trị | Giao diện |
|---|---|
| `v1` | Dashboard cũ (banner + biểu đồ tròn cũ) |
| `v2` | Dashboard có banner kiểu Doji |
| để trống | Nếu DB có khóa cũ `OLD_DASHBOARD_RFA`: `true` thì như `v1`, `false` thì như `v2`. Nếu không có cả hai thì dùng dashboard mới `DashboardContent` |

Doji gốc dùng khóa cũ `OLD_DASHBOARD_RFA` (bool). Nếu DB Doji đang có khóa này thì v3.0.2 vẫn tự quy đổi đúng, không bắt buộc seed. Nhưng nên seed tường minh để khỏi phụ thuộc cơ chế quy đổi.

- <span style="color:#16a34a">✅ DB Doji còn khóa cũ `OLD_DASHBOARD_RFA` = `false`, không ảnh hưởng vì `DASHBOARD_RFA_VERSION` = `v2` được ưu tiên</span>
- <span style="color:#16a34a">✅ `DASHBOARD_RFA_VERSION` = `v2` (đã có trong DB)</span>
- [ ] Cân nhắc `HIDE_DASHBOARD_UPCOMING_BOX` (bool) nếu Doji không muốn hiện ô "sắp tới"

### Mốc gửi mail nhắc hạn (đổi từ ngày sang giờ)

Đã đối chiếu với `origin/v3.0.2` (job `overdue-mail.ts` dòng 98, 108, 144, 154). v3.0.2 chỉ đọc khóa `..._BEFORE_HOURS`; khóa `..._BEFORE_DAYS` còn trong consts nhưng job không đọc. Doji gốc đọc khóa `..._BEFORE_DAYS`, để trống thì mặc định 1 ngày.

| Khóa (AppSetting, `dataType` = `NUMBER`) | Giá trị | Cách tính |
|---|---|---|
| `UPCOMING_DUE_JOB_SEND_MAIL_BEFORE_HOURS` | **24** | Doji để trống `..._BEFORE_DAYS` thì 1 ngày = 24 giờ. Nếu DB Doji đang có `..._BEFORE_DAYS` = N thì đặt N × 24 |
| `UPCOMING_OVER_DUE_JOB_SEND_MAIL_BEFORE_HOURS` | **24** | Cách tính như trên. Mặc định code v3.0.2 khi để trống cũng là 24 |

Cách job v3.0.2 dùng giá trị (`overdue-workflow-task.ts`): mail đến hạn lấy task có hạn trong khoảng từ bây giờ đến bây giờ + X giờ; mail quá hạn lấy task có hạn trong khoảng từ bây giờ - X giờ đến bây giờ. Doji gốc tính theo ngày lịch (mặc định 1 ngày = hết hôm nay / từ đầu hôm nay), nên `24` là giá trị tương đương gần nhất chứ không khớp từng phút: cửa sổ v3 trượt theo giờ chạy job (ví dụ job 16h quá hạn sẽ quét từ 16h hôm qua), còn Doji quét theo ngày lịch.

Lưu ý: nếu **không** seed `UPCOMING_DUE_JOB_SEND_MAIL_BEFORE_HOURS` thì code v3.0.2 dùng mặc định **1 giờ** (nhắc trước 1 giờ), khác Doji (trước 1 ngày). Vì vậy phải seed khóa này.

- [ ] `UPCOMING_DUE_JOB_SEND_MAIL_BEFORE_HOURS` = `24` (hoặc `..._BEFORE_DAYS` của Doji × 24)
- [ ] `UPCOMING_OVER_DUE_JOB_SEND_MAIL_BEFORE_HOURS` = `24`: **không bắt buộc**, để trống thì code v3.0.2 tự dùng 24. Chỉ tạo nếu muốn ghi rõ
- <span style="color:#16a34a">✅ Đã đối chiếu DB Doji: có `UPCOMING_DUE_JOB_SEND_MAIL_BEFORE_DAYS` = `'1'`, **không có** `UPCOMING_OVER_DUE_JOB_SEND_MAIL_BEFORE_DAYS` (mặc định 1 ngày) và chưa có hai khóa `..._BEFORE_HOURS`. 1 ngày × 24 = `24`, giá trị đặt ở trên là đúng</span>

### Import Excel đơn vị (STT 91)

Modal `03.ImportExcelDepartmentModal.tsx` (frontend-admin v3.0.2) đọc 3 AppSetting, **không phải env**:

| Khóa | `dataType` | Giá trị cần đặt |
|---|---|---|
| `SITE_RELATIVE_URL_TEMPLATE_IMPORT_EXCEL_DEPARTMENT` | `STRING` | Đường dẫn tương đối của file mẫu Excel đơn vị trên site Doji (nối sau `ROOT_DOMAIN`). Tùy nơi Doji up file mẫu |
| `INDEX_ROW_NEED_IMPORT_DEPARTMENT` | `NUMBER` | Số thứ tự dòng bắt đầu dữ liệu trong file mẫu (code đọc từ dòng này trừ 1; nhỏ hơn hoặc bằng 1 thì đọc từ dòng 2). Lấy theo file mẫu mới, thường bằng giá trị `INDEX_ROW_NEED_IMPORT_GROUP` / `INDEX_ROW_NEED_IMPORT_USER` đang có |
| `DEPARTMENT_TEMPLATE_IMPORT_EXCEL_INFO` | `JSON` | Thông tin file mẫu, có đủ 6 trường dưới đây |

Mẫu giá trị `DEPARTMENT_TEMPLATE_IMPORT_EXCEL_INFO` (DB SIT không có bản ghi USER/GROUP để copy, nên tự điền theo nơi lưu file mẫu thực tế của Doji):

```json
{
  "docLibName": "<giống bản ghi USER/GROUP>",
  "folderServerRelativeUrl": "<giống bản ghi USER/GROUP>",
  "siteServerRelativeUrl": "<giống bản ghi USER/GROUP>",
  "extension": "xlsx",
  "useBackendService": "<giống bản ghi USER/GROUP>",
  "name": "<tên file mẫu đơn vị, không gồm đuôi>"
}
```

Các giá trị `<...>` phụ thuộc site lưu file của Doji, không suy ra được từ code; DB SIT không có bản ghi mẫu để tham chiếu, cần hỏi nơi lưu file mẫu của Doji.

- [ ] Thêm `SITE_RELATIVE_URL_TEMPLATE_IMPORT_EXCEL_DEPARTMENT` (`STRING`). **DB SIT hiện:** chưa có cả 3 khóa này, cũng không có `USER_/GROUP_TEMPLATE_IMPORT_EXCEL_INFO` và `INDEX_ROW_NEED_IMPORT_USER/GROUP` để copy mẫu, nên phải tự tạo từ đầu. `ROOT_DOMAIN` = `https://1work.sharepoint.com`
- [ ] Thêm `INDEX_ROW_NEED_IMPORT_DEPARTMENT` (`NUMBER`)
- [ ] Thêm `DEPARTMENT_TEMPLATE_IMPORT_EXCEL_INFO` (`JSON`)
- [ ] Up file mẫu Excel đơn vị mới lên site Doji

## 3. Migrate data trong DB

**Chạy tự động:** [doji/migrate/README.md](doji/migrate/README.md) (`node migrate-doji.js`, không cần sửa file, có `--dry-run` và `--rollback`). Script làm các mục: `workshift`, `groups` (2 mục), email template, `AccessAdminPage`, AppSetting còn thiếu. Các mục còn lại là việc tay hoặc cần quyết định.

- <span style="color:#16a34a">✅ `requests` (STT 31): điền `currentHandler`, `processedBy` bằng query trực tiếp thay cho job `update-user-handle-request`: [doji/migrate-requests-handler.mongosh.js](doji/migrate-requests-handler.mongosh.js). Đã chạy trên DB SIT: `currentHandler` 1063 → 1110, `processedBy` 1470 → 1474 (3448 phiếu, 2018 phiếu không phải `draft` được xử lý; phiếu `draft` giữ nguyên). Backup giá trị cũ ở collection `requests_handler_backup`. Trên prod chạy dry-run (`APPLY = false`) trước</span>
- <span style="color:#16a34a">✅ `workshifts` (STT 17, 95): đã gán `department` = `pnl` cho **1246/1246** ca trên DB SIT (collection `workshift`, kiểm lại: 0 ca thiếu `department`, 1246 ca `department == pnl`). Rollback: `$unset department` theo danh sách id lưu ở scratchpad `workshift-migrated-ids.json`</span>
Script và chi tiết migrate: [doji/MIGRATE-WORKSHIFT-DOJI.md](doji/MIGRATE-WORKSHIFT-DOJI.md). **Nếu ca đã có `pnl` và `department` bằng nhau thì không cần migrate.** Trên prod chạy bước đếm trước, ra 0 thì bỏ qua
- [ ] `workshifts`: tạo ca làm việc **năm 2027** cho đơn vị `DOJI GROUP` (id `671b1f5c19c89288b518f165`). Ca hiện chỉ phủ tới 31/12/2026, thiếu thì hai job mail im lặng và `getEndDate` báo "Không có ca làm việc"
- <span style="color:#16a34a">✅ `workshifts`: DB SIT có **2 đơn vị `isPnl`** đang hoạt động: `DOJI GROUP` (96 ca năm 2026) và `Trụ sở chính` (1150 ca năm 2024–2025). v3.0.2 `getEndDate` chọn đơn vị `isPnl` đầu tiên theo code, hiện ra `DOJI GROUP`, nên ca 2024–2025 của `Trụ sở chính` không còn dùng được khi tính hạn. **Chỉ xảy ra trên SIT. Prod chỉ có 1 đơn vị `isPnl` nên bỏ qua, không cần làm gì.** (SIT: nếu muốn thì tắt `isPnl` của `Trụ sở chính`)</span>
- <span style="color:#16a34a">✅ `groups` (STT 92): copy `displayName` sang `description` nếu khác `name` (làm **trước** khi chạy BE v3). Đã chạy trên DB SIT bằng [doji/migrate-groups.mongosh.js](doji/migrate-groups.mongosh.js) (làm chung với dòng dưới): 1216/1354 nhóm được copy `description`. Backup giá trị cũ ở collection `groups_migrate_backup`</span>
- <span style="color:#16a34a">✅ `groups` (STT 92): dựng `unsignedName` cho mọi nhóm cũ. Đã chạy cùng script trên, 1354/1354 nhóm đã có `unsignedName` (kiểm lại: còn thiếu 0). Trên prod chạy dry-run (`APPLY = false`) trước</span>
- <span style="color:#16a34a">✅ `groups` + `reference-data`: gán **"Phân hệ sử dụng" = "Toàn bộ"** cho mọi nhóm. Trường `app` là tính năng mới của v4 (Admin > Nhóm, bắt buộc, dropdown lấy từ `reference-data` có `type = "Phân hệ sử dụng"`), Doji cũ không có. Trước khi chạy: 0 bản ghi danh mục, 0/1314 nhóm có `app` -> mở nhóm nào cũng đỏ ô này, không lưu được. Afo (`afotechsit`) có 5 giá trị và gán `Toàn bộ` cho 132/142 nhóm. **Đã chạy trên DB `rfa-platform`:** có danh mục `Toàn bộ`, 1314/1314 nhóm còn hoạt động có `app = ["Toàn bộ"]` (thiếu 0), backup `groups_app_backup_20261217030130`. DB `rfav2-doji` (nguồn prod) chưa chạy: trên prod chạy dry-run trước rồi `APPLY = true`</span>
  - Script (một lệnh, không cần sửa file ngoài cờ `APPLY`): [doji/migrate-group-app.mongosh.js](doji/migrate-group-app.mongosh.js): thêm danh mục `Toàn bộ` nếu chưa có, rồi đặt `app = ["Toàn bộ"]` cho nhóm chưa có `app` (bỏ qua nhóm đã xóa). Có dry-run (`APPLY = false`), backup `groups_app_backup_<thời gian>` và dòng rollback in ra cuối
  - Chạy lại được, không ghi đè nhóm đã chọn phân hệ. Muốn thêm giá trị khác giống Afo (`Quản lý điều hành`, `Quản lý văn bản`, `Quản lý Quy trình phê duyệt`, `Cổng thông tin nội bộ`): thêm vào mảng `SEED_TITLES` hoặc tạo tay ở `RFA > Cài đặt > Tham chiếu dữ liệu` (`/rfa/setting/ref-data`, Loại = `Phân hệ sử dụng`)
- [ ] Email template (STT 96): đổi mã `TASK_RECALL` thành `TASK_REVOKE`. **DB SIT hiện (collection `workflow_emails`):** 1 bản `TASK_RECALL`, 0 bản `TASK_REVOKE`
- <span style="color:#16a34a">✅ Workflow config (STT 97): đặt `category` mặc định cho quy trình cũ. **DB SIT hiện (collection `workflow-settings`):** 327 quy trình, 301 đã có `category`, còn **26 thiếu** (5 trong số đó đã xóa mềm, tức 21 đang dùng, phần lớn là quy trình test tạo từ 2022–2023). **Không bắt buộc:** thiếu `category` không gây lỗi, chỉ khiến quy trình không hiện khi lọc theo nhóm yêu cầu ở màn Workflow setting (trừ khi có quy tắc `workflow-rules` trỏ tới nó) và cột nhóm để trống. Dev không biết quy trình nào thuộc nhóm nào nên không tự gán. **Trên prod: bên QA xác nhận** quy trình nào cần gán nhóm nào, rồi gán bằng giao diện admin hoặc query `updateMany` đặt `category` = `_id` của `request-categories`</span>
- <span style="color:#16a34a">✅ Permission (STT 101): gán `AccessAdminPage` cho nhóm quản trị. **DB SIT hiện:** quyền lưu dạng chuỗi trong `roles.rights`; 0/63 vai trò có `AccessAdminPage`. Vai trò quản trị: `Quản trị hệ thống RFA`. Quyền mới của v4, code Doji cũ không có; v3.0.2 dùng nó để cho vào trang Admin (người không phải quản trị hệ thống thiếu quyền này sẽ không vào được). **QA sẽ thêm quyền này cho admin** (qua màn quản lý vai trò, hoặc query `$addToSet` vào `roles.rights`), kể cả các vai trò quản trị khác nếu cần</span>
- <span style="color:#16a34a">✅ Permission (STT 101): gán `ManageOnLeave` nếu cần (hiện 0/63 vai trò có). **Không bắt buộc.** Quyền mới của v4, Doji cũ không có. Dùng để quản lý số ngày phép còn lại của nhân viên (thêm, sửa `remainingDays`/`monthOff`, import/export Excel; API `on-leaves`, menu nghỉ phép ở sidebar). Quản trị hệ thống vẫn dùng được không cần quyền này; mọi người dùng xem được số ngày phép của chính mình. Chỉ cần nếu Doji dùng chức năng này. **QA xác nhận và thêm vào `roles.rights`** cho vai trò nhân sự nếu cần (màn quản lý vai trò hoặc query `$addToSet`)</span>
- <span style="color:#16a34a">✅ `referencedatas` (STT 8): DB SIT có `appType` = `dms`, `tt-tvtl`. Entity v3.0.2 khai báo `appType` là chuỗi thường, không có enum nên không lệch (hai giá trị thuộc app ngoài phạm vi)</span>
- [ ] `/data/UserManual` (STT 51): chấp nhận mất tài liệu cũ, up lại tài liệu hướng dẫn sau khi lên. **DB SIT hiện:** `user_manual_docs` rỗng (0 bản ghi)

## 4. List-config trong admin

- [ ] `/admin/users`: thêm cột export `jobTitle`
- [ ] `/admin/users`: thêm cột export `code`
- [ ] `/admin/users`: thêm cột export `directManager.fullName`
- [ ] Kiểm tra BE `getDataUsers` có populate `directManager`

## 5. Không cần làm (đã chốt)

- Bàn giao công việc `hand-over` (STT 34, 88, 100): không migrate
- `DigiSignAccount` (STT 77): không migrate
- `relateditems.autoCreate` (STT 50): cột nullable, không cần migrate
- Notification (STT 28): không migrate
- `disableSendEmail` (STT 40): giữ v3, không port

## 6. Việc làm sau / còn mở

- [ ] Migrate chia quyền xem theo sự kiện từ `allowNotifyPeopleOrGroup` (STT 97/85), làm riêng
- [ ] Chốt Redis (STT 19): ghi chú "thêm redis" còn mơ hồ
- [ ] Chốt STT 4 (`log-add-in`): bỏ hay làm
- [ ] Chốt Task 118030 (gộp API quy trình): port hay không
- [ ] Kiểm cột export `allowManageSignature` / Job level ở UserList v3.0.1
- [ ] Chờ PM: STT 22, 36 (`[region]`), 57 (thu hồi, kể cả nút thu hồi mobile RFA), 74, 76
- [ ] Kiểm index và dữ liệu cũ cho field `idsRelatedItems` mới ở entity request
- [ ] Build / type-check 7 repo (chưa có `node_modules`)

## 7. Task / ticket tham chiếu (bên v4, tra từ git log `origin/v3.0.2`)

Chỉ ghi id lấy được từ lịch sử git. Phần lớn mục config của v3 đi vào qua commit gộp (`Copy code v35 to v4`, `Big update`, `update code 1.2.0`) nên **không có id task riêng**.

| Mục config | Task / commit | Ghi chú |
|---|---|---|
| `CRON_MONTHLY_SUPPLIES_REMINDER`, `MONTHLY_SUPPLIES_REMINDER_CONFIG`, mail `MONTHLY_SUPPLIES_REMINDER` | Task **110903** (PR 29173/31417; sửa giờ chạy PR 31524, sửa link PR 31546) | Nhắc tạo phiếu hằng tháng, cấu hình ở thiết lập Loại yêu cầu; plan: `.plans/PLAN-110903.md` (backend-rfa) |
| Màn hình văn phòng phẩm liên quan | Task **107793**, Task **107794** | Đề nghị mua văn phòng phẩm; tạo đơn đặt hàng từ danh sách |
| `HIDE_DASHBOARD_UPCOMING_BOX` | Task **111171** | Khóa ẩn ô "Sắp xử lý" ở dashboard (PR 31716) |
| `CRON_NOTIFICATION_NEED_TO_HANDLE_MAIL`, kiểm `WorkShift` ở job mail, job `update-user-handle-request` | Task **104695** (commit `e8a4320`, 2025-12-25) | Merge code ký số, ký nội bộ; commit gộp lớn, không có task riêng cho từng job |
| `UPCOMING_*_BEFORE_HOURS`, `DASHBOARD_RFA_VERSION`, `TASK_REVOKE` | Không có id riêng | Vào v4 qua commit `Copy code v35 to v4` (2025-11-27) |
| `INDEX_ROW_NEED_IMPORT_DEPARTMENT`, `SITE_RELATIVE_URL_TEMPLATE_IMPORT_EXCEL_DEPARTMENT` | Không có id riêng | Vào qua commit gộp `update code 1.2.0` / `Big update` (2025-11-12) |
| `DEPARTMENT_TEMPLATE_IMPORT_EXCEL_INFO` | Bug **106188** | Lỗi tải file import template CCTC/user/group |
