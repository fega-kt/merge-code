# Báo Cáo Rà Soát Chức Năng, Migrate & Lưu Ý Khi Nâng Cấp DOJI Từ v3 Lên v4

- **Nguồn đối chiếu:**
  - **v3 (DOJI):** `D:\temp7\ngo-backend` và `D:\temp7\ngo-frontend` (nhánh `deploy/doji`)
  - **v4:** `D:\temp7\v4` gồm 7 repo (`backend-core`, `backend-core-entity`, `backend-core-lib`, `backend-rfa`, `frontend-core`, `frontend-rfa`, `frontend-admin` — trạng thái nhánh `merge/doji` / `v3.0.1` hiện tại)
  - **Bảng loại trừ conflict:** `BANG-101-DIEM-CONFLICT-DOJI.xlsx` (101 điểm)
- **Nguyên tắc rà soát:** Quét và so sánh từng route, class, method (bao gồm cả arrow method), entity, cron job, AppSetting, biến môi trường và diff body hàm giữa v3 và v4. Mọi xung đột logic đã được ghi nhận trong `BANG-101-DIEM-CONFLICT-DOJI.xlsx` đều được lọc bỏ khỏi danh sách lỗi mới (chỉ ghi chú đối chiếu ở Phụ lục).

---

## Tóm Tắt Nhanh

| Nhóm vấn đề (NGOÀI bảng 101 conflict) | Số lượng | Mức độ |
|---|---:|---|
| Chức năng / logic DOJI bị mất hoặc lệch cần xử lý code | **5** (3 cần sửa/check gấp, 2 endpoint đã bỏ cần kiểm tra caller ngoài) | Cao – TB |
| Rủi ro Cron Job mới / đổi hành vi ở `backend-rfa` (`rfa-jobs`) | **6** (2 mức Cao, 2 mức TB, 2 mức Thấp) | Cao |
| Lỗi đóng gói / đồng bộ repo / env trước khi build CI/CD | **4** | Cao (chặn build/deploy) |
| Hạng mục migrate dữ liệu, AppSetting, Env, Hạ tầng & điểm chờ PM | Đầy đủ checklist ở Mục 4 | Bắt buộc trước Go-Live |

---

## 1. Chức Năng / Logic Bị Mất Hoặc Lệch Ở v4 (Ngoài Bảng 101 Conflict)

### 1.1 [CAO] `RequestService.clone` — Mất cấu hình clone riêng của v3 & đổi chữ ký hàm
- **v3:** `D:\temp7\ngo-backend\libs\rfa\src\services\request\request.service.ts:1711-1809`
  - Chữ ký `clone(itemId: string)` đọc các cấu hình: `requestType.enableCloneOnlyMainContent` / `ENABLE_ONLY_CLONE_MAINCONTENT_RFA`, `requestType.disableCloneWorkflow` / `DISABLE_CLONE_WF_RFA`, và `ENABLE_CLONE_RFA_WITH_FILE`.
- **v4:** `D:\temp7\v4\backend-rfa\libs\rfa\src\services\request\request.service.ts:2674-2920`
  - Đổi chữ ký thành `clone(itemId: string, options: { newTitle: string; cloneFiles: boolean; cloneWorkflow: boolean })`.
  - **Bỏ hoàn toàn** `ENABLE_ONLY_CLONE_MAINCONTENT_RFA` và cờ `requestType.enableCloneOnlyMainContent`, `requestType.disableCloneWorkflow`; thay bằng AppSetting `CLONE_REMOVE_FIELDS` (mảng JSON các field cần xóa khi clone) và chọn trực tiếp trên modal FE.
- **Tác động & Hướng xử lý:** Nếu DOJI đang bật `ENABLE_ONLY_CLONE_MAINCONTENT_RFA` hoặc cấu hình cờ clone theo từng `RequestType`, v4 sẽ **âm thầm bỏ qua**. Cần kiểm tra DB DOJI hiện tại: nếu có dùng thì chuyển cấu hình sang `CLONE_REMOVE_FIELDS` hoặc port lại nhánh kiểm tra cờ `RequestType`.

### 1.2 [CAO] `related-item/RFAStatusRender.tsx` & `Item.tsx` — Mất hiển thị trạng thái phiếu liên quan
- **v3:** `D:\temp7\ngo-frontend\01.libs\01.core\src\components\related-item\RFAStatusRender.tsx` (228 dòng) được render trong `Item.tsx:109` (`<RFAStatusRender type="request" status={data.meta.status} />`).
- **v4:** File `RFAStatusRender.tsx` đã **bị xóa**, còn `D:\temp7\v4\frontend-core\src\components\related-item\Item.tsx:174-193` chỉ render `code: title`, **không hiển thị badge trạng thái**.
- **Lưu ý đối chiếu 101 conflict:** STT 50 (`RelatedItem`, chốt: *giữ cả 2*) có mô tả gồm cả "hiển thị trạng thái và khóa xóa", tuy nhiên phần code port trên `v4/frontend-core` hiện mới xử lý khóa xóa (`Group.tsx`, `related-item-service.ts`), **chưa port `RFAStatusRender.tsx` và `Item.tsx`** (dù BE v4 đã trả thêm trường `status` cho related-item).
- **Hướng xử lý:** Port `RFAStatusRender.tsx` và gắn lại vào `Item.tsx` trong `v4/frontend-core`, sau đó đồng bộ sang `frontend-rfa` và `frontend-admin`.

### 1.3 [TRUNG BÌNH] `RefenrenceExportExcel.tsx` — Mất lọc theo `keyword` khi xuất Excel & lỗi crash khi mảng rỗng
- **v3:** `D:\temp7\ngo-frontend\01.libs\01.rfa\src\pages\06.setting\20.reference-data\RefenrenceExportExcel.tsx:98-107` (DOJI Bug 101552) lọc dữ liệu xuất theo `this.props.filterValues?.keyword` (`$or` trên `type`/`title`) và truy cập an toàn `dataExcel[0]?.additional`.
- **v4:** `D:\temp7\v4\frontend-rfa\01.libs\01.rfa\src\pages\06.setting\20.reference-data\RefenrenceExportExcel.tsx:123-138` bỏ qua `filterValues?.keyword` (luôn xuất toàn bộ bản ghi của `type`) và truy cập `dataExcel[0].additional` không có optional chaining (sẽ throw lỗi nếu kết quả rỗng).
- **Hướng xử lý:** Bổ sung lại lọc `filterValues?.keyword` và optional chaining `dataExcel[0]?.additional` trong `v4/frontend-rfa`.

### 1.4 [THẤP] `WorkflowRequestToChangeService.breakPermissionAfterApplyChange` — Đổi đối tượng gỡ quyền Edit SharePoint
- **v3:** `D:\temp7\ngo-backend\libs\rfa\src\services\workflow\workflow-request-to-change.service.ts:350-364` gỡ `RoleDef.Edit` của **`request.requester`**.
- **v4:** `D:\temp7\v4\backend-rfa\libs\rfa\src\services\workflow\workflow-request-to-change.service.ts:994-1019` gỡ `RoleDef.Edit` của **`currentUser.dbUser.principal.id`**.
- **Tác động:** Edge case khi Admin/người được ủy quyền thực hiện `apply-change` hộ người tạo phiếu — `request.requester` có thể vẫn còn quyền Edit trên thư mục SharePoint. Nên cân nhắc gỡ cho cả `request.requester` nếu khác `currentUser`.

### 1.5 [THẤP] 2 Endpoint BE Core bị gỡ bỏ (cần xác nhận không có caller ngoài)
- `POST /users/clear-cache-by-login-name` (`UserController.clearCacheByLoginName` & `UserService.clearCacheByLoginName`) — Đã kiểm tra **0 caller** trong toàn bộ `ngo-backend` và `ngo-frontend`. Chỉ rủi ro nếu DOJI có tool đồng bộ AD/HR bên ngoài gọi trực tiếp endpoint này.
- `POST /misc/postcheck-delay` (`MiscController.postcheckDelay`, endpoint `@Public()` sleep 30s để test timeout) — **0 caller** nội bộ; chỉ cần chắc chắn không có healthcheck/probe bên ngoài gọi tới.

---

## 2. Rủi Ro Cron Job Mới & Đổi Hành Vi Ở v4 (`backend-rfa / rfa-jobs`)

Các job sau được đăng ký mặc định trong `D:\temp7\v4\backend-rfa\jobs\rfa-jobs\src\app\jobs\index.ts:19-33` và sẽ **tự động chạy** ngay khi bật `rfa-jobs` (khi `isDigiSignJob = false`):

| Mức độ | File job v4 | Vấn đề phát hiện | Hành động bắt buộc trước khi chạy v4 |
|---|---|---|---|
| **CAO** | `update-user-handle-request.ts:34-63` | Chạy `22:00` mỗi ngày. **Cờ bật `ENABLE_JOB_UPDATE_USER_HANDLE` ở dòng 38–39 đang bị comment out!** Nếu DOJI không cấu hình `JOB_UPDATE_USER_HANDLE_LIMIT_CREATE`, `queryConfig = {}` sẽ quét và update **toàn bộ phiếu non-Draft trong cả DB mỗi đêm**. | Mở lại cờ kiểm tra `ENABLE_JOB_UPDATE_USER_HANDLE` hoặc set `JOB_UPDATE_USER_HANDLE_LIMIT_CREATE` (chỉ chạy full 1 lần lúc migrate data). |
| **CAO** | `notificationNeedToHandleMail.ts:40-55` | *(STT 37 chỉ xử lý `overdue-mail.ts`, chưa ghi nhận job này.)* v3 chạy `T2–T6 15:00` và không check ca làm việc. v4 đổi mặc định sang **hàng ngày 07:00** và **bắt buộc đếm `WorkShiftEntity` của ngày hôm nay** (dòng 48–55). Nếu DOJI không tạo dữ liệu `WorkShift` theo ngày, job sẽ **im lặng không gửi bất kỳ mail nào**. | Set env `CRON_NOTIFICATION_NEED_TO_HANDLE_MAIL` về lịch T2–T6 15:00 như cũ và xác nhận dữ liệu `WorkShift` trên DB DOJI. |
| **TRUNG BÌNH** | `alert-request-advance.ts:36-74` | Chạy `07:00` mỗi ngày (khi có WorkShift). Không return sớm khi `ID_REQUEST_TYPE_ADVANCE` rỗng -> vẫn chạy `eforms.aggregate` với `$toDate: '$dataEform.return_time'` trên **toàn bộ collection `eforms`** (nguy cơ nghẽn DB hoặc lỗi `$toDate` nếu eform DOJI có field `return_time` sai định dạng ngày). | Thêm điều kiện return sớm nếu `ID_REQUEST_TYPE_ADVANCE` rỗng trước khi deploy. |
| **TRUNG BÌNH** | `monthly-supplies-reminder.ts:35-48` | Cron mặc định bị lỗi cú pháp **`'* 6 * * *'`** (chạy **mỗi phút từ 6:00 đến 6:59**, tức 60 lần/sáng). Hiện chưa chạy do return sớm khi chưa có `MONTHLY_SUPPLIES_REMINDER_CONFIG`, nhưng sẽ spam 60 mail/ngày nếu sau này bật. | Sửa mặc định thành `'0 6 * * *'` hoặc luôn set env `cronMonthlySuppliesReminder`. |
| **THẤP–TB** | `sync-business-trip-report.ts`, `sync-kpi-evaluation-report.ts`, `sync-work-confirmation-report.ts` | Cả 3 job chạy mặc định **12 giờ/lần**, không có cờ bật/tắt ở lớp cron wrapper. | Kiểm tra log sau khi bật `rfa-jobs` hoặc tắt/gắn cờ nếu DOJI không dùng 3 báo cáo này. |
| **THẤP** | `save-status-integration.ts`, `remind-meeting-schedule.ts` | `save-status-integration` chạy 2h/lần (chỉ xử lý nếu có phiếu `clonedByReqId` + `item1` + `drUrl`, lưu ý có `secretKey` hardcode); `remind-meeting-schedule` đổi từ mỗi phút sang `*/5` (phòng họp đã bỏ theo STT 32/81). | Kiểm tra không cấu hình appSetting phòng họp trên v4. |

---

## 3. Lỗi Đóng Gói, Đồng Bộ Repo & Env Cần Sửa Trước Khi Build CI/CD

1. **[CHẶN BUILD] `frontend-core` chưa publish & `frontend-admin` bị lệch phiên bản nghiêm trọng:**
   - `D:\temp7\v4\frontend-core` (`@ngo/core@2.4.13`) đang có **12 file sửa đổi DOJI chưa commit** (cùng `src/utils/preview-support.ts` untracked).
   - `D:\temp7\v4\frontend-rfa\package.json:163` đang trỏ cứng đường dẫn máy local: `"@ngo/core": "file:D:/temp7/v4/frontend-core"` -> sẽ **fail ngay trên CI/CD**.
   - `D:\temp7\v4\frontend-admin\package.json:158` vẫn ghim bản cũ **`"@ngo/core": "2.2.50"`** (thiếu toàn bộ bản vá lên `2.4.13` lẫn 12 thay đổi DOJI), đồng thời thư mục `D:\temp7\v4\frontend-admin\01.libs\01.core` **chưa tồn tại** dù `vite.config.ts:111,114` alias `@core` / `@ngo/core` vào đó.
   - **Cách xử lý:** Commit & publish `@ngo/core` phiên bản mới (sau khi bổ sung `RFAStatusRender.tsx` ở mục 1.2), cập nhật version đồng nhất cho cả `frontend-rfa` và `frontend-admin`, xóa đường dẫn `file:D:/temp7/...`, rồi chạy `yarn copy:core` và build/typecheck kiểm chứng cả 7 repo.
2. **Thay đổi port DOJI đang ở trạng thái working tree chưa commit:**
   - `backend-core` (2 file), `backend-rfa` (15 file), `frontend-core` (12 file), `frontend-rfa` (8 file), `frontend-admin` (6 file) đều mới sửa ở working tree, chưa commit, chưa chạy typecheck/build đầy đủ.
3. **Thiếu bộ cấu hình môi trường `dojiuat`, `dojiprod` và script `build:doji*`:**
   - v3 có đủ 3 môi trường: `dojisit`, `dojiuat`, `dojiprod`.
   - v4 (`frontend-rfa` và `frontend-admin`) hiện mới có `env/dojisit` (untracked), chưa có `dojiuat`, `dojiprod` và các script `build:doji*`.
4. **Lệch cấu hình proxy `serve:dojisit` ở `frontend-admin`:**
   - `frontend-rfa/02.apps/01.main/package.json` đang dùng `--mount-path=eofficev4 --path=doji-rfa`.
   - `frontend-admin/02.apps/01.main/package.json` lại đang trỏ `--mount-path=eofficev3 --path=dojisit` (cần thống nhất về `eofficev4`).

---

## 4. Checklist Migrate & Lưu Ý Toàn Diện Khi Nâng Cấp DOJI Lên v4

### 4.1 Cấu hình AppSetting cần seed trên DB v4
> **Lưu ý quan trọng:** Mọi bản ghi AppSetting tạo mới trên v4 **bắt buộc có trường `dataType`**.

- **Các cờ tính năng DOJI (mặc định `false` trong code v4 -> DOJI phải seed `true` nếu muốn giữ hành vi v3):**
  - `HOME_OPTION2_GRID_ENABLED` = `true` *(bắt buộc nếu muốn giữ giao diện Home 2 cột + badge số lượng ở `frontend-admin`)*
  - `PEOPLEPICKER_SORT_JOB_LEVEL_ENABLED` = `true` *(STT 9 — sắp xếp theo `jobLevel`)*
  - `PEOPLEPICKER_LIMIT_BY_PNL_ENABLED` = `true` *(STT 47 — giới hạn org-chart theo đơn vị)*
  - `RELATED_ITEM_LOCK_AUTO_CREATE_ENABLED` = `true` *(STT 50 — khóa xóa phiếu liên quan tự tạo)*
  - `LOGO_APP_CUSTOM_HTML_ENABLED` = `true` *(STT 66 — logo HTML tùy biến)*
  - `RFA_CREATE_FROM_RFA_INHERIT_RELATED_ITEMS_ENABLED` = `true` *(Ticket 92935 — kế thừa chuỗi phiếu liên quan khi tạo phiếu từ phiếu)*
  - `PREVIEW_UNSUPPORTED_WARNING_ENABLED` = `true/false` *(tùy chọn; lưu ý danh sách chặn của DOJI trước đây chặn nhầm video)*
- **Các AppSetting vận hành cần rà soát / bổ sung:**
  - `TYPE_UPLOAD` = `{"RFA":"BackendSharepointBE"}`
  - `NON_AWAIT_BREAK_PMS_REQUEST` = `true`
  - `DEFAULT_ACTION_TRIGGER_POPOVER_PEOPLE_PICKER` = *(theo giá trị DOJI hiện tại)*
  - `CLONE_REMOVE_FIELDS` = *(nếu DOJI cần giữ hành vi chỉ clone nội dung chính thay cho `ENABLE_ONLY_CLONE_MAINCONTENT_RFA`)*
  - `JOB_UPDATE_USER_HANDLE_LIMIT_CREATE` = *(giới hạn phạm vi quét cho job 22h đêm)*
  - 3 bản ghi AppSetting cho import Excel đơn vị + đặt file mẫu Excel mới (STT 91).
  - List-config `/admin/users`: cấu hình thêm cột export `jobTitle`, `code`, `directManager.fullName` (đã xác minh BE v4 `UserService.getDataUsers` có populate `directManager` khi `exportExcel: true`).

### 4.2 Biến môi trường (Env) & Hạ tầng
- **Tách 2 tiến trình BE & dựng Nginx chung (STT 3):**
  - `backend-core` (cổng `28290`, `ensureIndexes: true`) và `backend-rfa` (cổng `28291`, `ensureIndexes: false`).
  - Hai file `nginx.conf` trong repo đang cấu hình riêng lẻ cùng cổng `26292` -> cần dựng cấu hình Nginx chung chia route `/api/` giữa Core và RFA.
  - Mỗi app cần 1 URL riêng ở FE để gắn link gửi mail.
- **Biến môi trường FE (`dojisit`, `dojiuat`, `dojiprod`):**
  - Bổ sung `VITE_BACKEND_API_CORE`, `VITE_BACKEND_API_RFA`, `VITE_URL_PDF_WORKER_FILE`.
  - Giữ lại các biến `VITE_UNAUTHORIZED_DESCRIPTION`, `VITE_UNAUTHORIZED_DESCRIPTION_AFTER`, `VITE_UNAUTHORIZED_SUPPORT_LINK` (đã xác minh v4 vẫn hỗ trợ đầy đủ).
- **Biến môi trường BE & Redis:**
  - Dựng hạ tầng **Redis riêng** (`REDIS_URL`, STT 19 — không dùng chung Redis với hệ thống khác vì `MasterDataCacheService.resetAll()` xóa toàn bộ key Redis).
  - Đặt `CURRENT_USER_CACHE_TTL=600` (giữ TTL cache 10 phút như v3 thay vì mặc định 1800s của v4, STT 2).
  - Cấu hình cron env chạy T2–T6: `CRON_SEND_MAIL`, `CRON_SEND_MAIL_SECOND`, `CRON_NOTIFICATION_NEED_TO_HANDLE_MAIL`, và `cronMonthlySuppliesReminder` (`'0 6 * * *'`).

### 4.3 Migrate Dữ liệu MongoDB (tổng hợp thực thi khi Go-Live)
1. **`requests` (`currentHandler`, `processedBy`):** Chạy tay 1 lần job `update-user-handle-request` sau khi lên v4 để tab Đang xử lý / Đã xử lý hiển thị đủ dữ liệu cũ (STT 31).
2. **`workshifts`:** Gán `department` tương ứng cho các ca cũ chỉ có `pnl`, đồng thời đảm bảo có lịch `WorkShift` theo ngày để các job mail v4 không bị dừng (STT 17, 95 & Mục 2).
3. **`groups`:** Copy `displayName` -> `description` (với nhóm có `displayName != name`) và dựng `unsignedName` cho nhóm cũ trước khi v4 ghi đè `displayName = name` (STT 92).
4. **Email template:** Đổi mã `TASK_RECALL` -> `TASK_REVOKE` (STT 96).
5. **Cấu hình quy trình (`workflowconfigs`):** Gán `category` mặc định cho quy trình cũ. Việc migrate `allowNotifyPeopleOrGroup` sang các khóa chia quyền theo sự kiện tách làm đợt riêng sau, không copy mù (STT 85, 97).
6. **Phân quyền (`roles` / `permissions`):** Gán quyền `AccessAdminPage` (và `ManageOnLeave` nếu dùng) cho nhóm quản trị để không bị ẩn menu Admin (STT 101).
7. **`referencedatas`:** Kiểm tra `db.referencedatas.distinct('appType')` khớp enum của v4 (STT 8).
8. **Tài liệu hướng dẫn (`UserManual`):** Chấp nhận mất file cũ ở `/data/UserManual`, cần upload lại sau khi lên v4 (STT 51).
9. **Không migrate:** Bàn giao cũ (`hand-over`, STT 34/88/100), Thông báo cũ (`notifications`, STT 28), Tài khoản ký số (`DigiSignAccount`, STT 77), `relateditems.autoCreate` (nullable, STT 50), Xe & Phòng họp (STT 32/33/78–83).

### 4.4 Phân hệ ngoài Core + RFA (Cần xác nhận lộ trình)
Trong v3 `ngo-backend` và `ngo-frontend`, DOJI có chứa các phân hệ mà **7 repo v4 (Core + RFA + Admin) không bao gồm**:
- **BE:** `am`, `am-jobs`, `dms`, `dms-jobs`, `tvtl`, `tvtl-tt`, `tvtl-jobs`, `dataroom`, `intranet`
- **FE:** `02.dms`, `03.am`, `05.tvtl`, `06.tvtl-tt`, và `AppOfficeAddin.tsx` (Outlook Add-in của AM)

Nếu DOJI đang chạy song song bất kỳ phân hệ nào ở trên (đặc biệt là AM/DMS/TVTL), cần có kế hoạch triển khai repo v4 tương ứng hoặc định tuyến tách biệt trên Nginx.

### 4.5 Các điểm trong bảng 101 conflict hiện vẫn đang "check với PM" (cần chốt trước khi đóng gói)
- **STT 22:** Field entity lõi.
- **STT 36:** Sinh mã phiếu có biến `[region]` trong `RequestService.generateCode`.
- **STT 57:** Luồng thu hồi sang "Phê duyệt lại" (`ActionBar`, `RFARecallModal`, và nút thu hồi trên mobile RFA).
- **STT 74:** Dashboard RFA (gộp — kiểm tra có bật cho DOJI không).
- **STT 76:** Sơ đồ tiến trình phê duyệt (`WorkflowStage`, `RECALL_TASK` / giữ hay xóa action cũ).

---

## Phụ Lục: Các Điểm Khác Biệt Đã Kiểm Tra & Loại Trừ

### A. Đã nằm trong `BANG-101-DIEM-CONFLICT-DOJI.xlsx` (đã đối chiếu, bỏ qua theo yêu cầu)
- **BE Core:** `ActivityLogController.addLogAddin` (STT 4), `DigiSignController` / `validSigns` (STT 12, 23, 55), `GroupController.getDataGroups` (STT 6), `UserService` (`getDataUsers`, `updateSignatures`, `convertDataUsers`, `importDataUsers` — STT 6, 12, 16, 93), `PrincipalService.search` (STT 9 — đã port), `DepartmentService` (STT 10, 11), `UserFavouriteService._buildQuery` (STT 21), `WebSocketService` (STT 39), `getDocsManual`/`removeDocsManual` (STT 51).
- **BE RFA:** `recallWorkflow` / `WorkflowRecallService` (STT 57, 76, 96), `runAfterWfAction` / `runExtrasAfterWfAction` / `runAfterStartWorkflow` (Task 118030 — STT 26, 67, 84), `WorkflowTaskService.getTodo` / `getAllTaskActive` (STT 30, 31), `generateCode` `[region]` (STT 36), `overdue-mail.ts` (STT 37).
- **FE Core & RFA:** `UserService.getDocsManual`/`removeDocsManual` (STT 51, 60), `WorkShiftService.checkExist` (STT 17, 54, 95), `formatDecimalNumber` (STT 42, 43), `department-service.ts` (STT 47, 86, 89), `RFA_SHOW_RECALL_BUTTON` / `RFARecallModal` / `recallBtn` (STT 57), `embeddedSignBtn` / `DigitalSignModal` (STT 58), `EXPORT_EFORM_MERGE_FIELD_CONFIG` / `getInfoStepWithSign` / `getBase64Signature` (STT 87), `WorkflowActionModal` helpers (STT 84), nhóm `06.setting/*` (STT 89–101), `RFATodoList` (STT 65), `WorkflowConfigStepPO` (STT 75), `WorkflowStage` (STT 76).

### B. False Positive (đã xác minh vẫn còn trong v4 sau khi đọc code trực tiếp)
- **BE:** `ListingConfigEntity` (chuyển sang `backend-core-entity`); `HourDueDate` (đã bị comment sẵn từ v3); 7 hàm `DepartmentService`, `PrincipalService.search`, `UserService.getDataUsers`/`updateSignatures`, `WorkflowSendEmailService.sendMailToApproves`, 5 hàm `RequestService` (`evaluateConfig`, `handleLogicFollowConfig`, `createdNewRequestFromRequest`, `copyFileRFA`, `ensureFolder`), `WorkflowTaskService.buildQueryMatchFirst` đều **vẫn tồn tại đầy đủ** ở v4 (chỉ đổi xuống dòng chữ ký hàm); logic DOJI trong `updateReferrersAndNotify`, `checkPermissionView`, `changeRequester`, `getAllApproverOfRequest`, `parseDataEform`, `WorkflowApproverAndStepService`, `WorkflowExpandedService`, `WorkflowApproveService` đều được bảo toàn.
- **FE:** `VITE_UNAUTHORIZED_*` (vẫn có ở `frontend-core/src/misc/config.ts:74-80`); `17.office-support/*`, `04.workflow-delegation/*`, `AppSettingsImportExcelModal`, `ReferenceDataList` (chỉ thêm/đổi tiền tố số); `ReportWrapper.checkPermissionViewReport` (chuyển thành hàm module-level giữ nguyên logic); `creatBTER` -> sửa typo thành `createBTER`, `createBTERFromBTA`, `cloneRequest`, `evaluateConfig`/`evaluateCondition`, `DepartmentPicker.loadOptions`, và các fix DOJI trên `RFAList`, `RFATodoList`, `SearchList`, `RFAFormWrapper`, `WorkflowConfigStepPO` đều **đã có trong v4**; `EXTEND_DEADLINE_URGEN`, `TMS_ICON_CLOCK_NOT_LATE`, `AppOfficeAddin.tsx` chỉ thuộc phân hệ AM/TMS, không dùng trong RFA.
