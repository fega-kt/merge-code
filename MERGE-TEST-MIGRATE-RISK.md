# Kế hoạch Merge `deploy/doji` (v35) với `v2.0.16` (v4): Cần làm gì, Migrate gì, Test gì & Rủi ro

> **Tài liệu đối chiếu đi kèm:** [FEATURES-V35-VS-V4.md](FEATURES-V35-VS-V4.md) (bảng đầy đủ chức năng, AppSetting và Quyền giữa v35 và v4).
> **Phạm vi:** App **RFA + Core + Admin** (`D:\temp7\ngo-backend`, `ngo-frontend` nhánh `deploy/doji` → 7 repo `D:\temp7\v4\*` nhánh `v2.0.16`).
> **Chiến lược:** Lấy **`v2.0.16` làm gốc**, cắt nhánh `doji/v2.0.16` trên từng repo v4, port các tùy biến Doji được duyệt và cấu hình hóa các điểm conflict.

---

## 1. Cần làm những gì để merge `deploy/doji` với `v2.0.16`?

### Bước 0 — Chốt đầu vào trước khi đụng code
- [ ] **Khóa commit mốc** của `deploy/doji` (BE đang ở `20cdabf9f`, FE lấy hash mới nhất) để không trôi code trong lúc merge.
- [ ] **Họp PM Doji chốt giữ / bỏ** các mục có ở Doji nhưng thiếu ở `v2.0.16`:
  - Thu hồi trên Mobile (`8d5eb21901`)
  - In chữ ký theo tên bước (`EXPORT_EFORM_MERGE_FIELD_CONFIG`, #91809)
  - Thêm nhanh user AD `syncStatus='draft'` (#92488)
  - Tắt nhận mail `disableSendEmail` (#90732)
  - Tự động đăng xuất `ENABLE_AUTO_LOGOUT`
  - Bật/tắt các tính năng mới của `v2.0.16` (Rule Engine, `SINGLE_SESSION_ENABLED`, `on-leave`, `todoForPm`, báo cáo KPI/Công tác/IT Ticket).
- [ ] **Kiểm kê DB thật của Doji:** xác nhận có dùng chung DB với AM/DMS/TVTL không; đếm bản ghi ở `hand-over`, `car`, `workshift`, `proposal-document-template`, `workflow-setting`, `request` thiếu `processedBy`/`currentHandler`.
- [ ] **Đọc diff 2 commit BE Core 2026 mới phát hiện** (`0c69b364c` `principal.dal.ts`, `fb7dfe5c33` Bug #104127) để chốt có cần port không.

### Bước 1 — Đồng bộ nền `v2.0.16` (làm trước khi port code)
- [ ] **Đồng bộ version package `@ngo/*`** giữa 7 repo (hiện `backend-rfa` kéo 2 bản `@ngo/backend-entity` `0.2.24` & `0.2.25` trong khi nguồn là `0.2.26`; `frontend-admin` dùng `@ngo/core` `2.2.50` còn `frontend-rfa` dùng `2.4.13`).
- [ ] **Xử lý drift nội bộ `workflow-permission`:** đồng bộ 3 file lệch nhau (`01.IJsonWorkflowConfig`, `01.WorkflowConfig`, `02.WorkflowStepConfig`) giữa `backend-rfa` và `backend-core-entity`.
- [ ] **Cắt nhánh `doji/v2.0.16`** trên các repo cần sửa; đảm bảo build xanh nhánh nền theo thứ tự:
  `backend-core-entity` → `backend-core-lib` → `backend-core` & `backend-rfa` → `frontend-core` → `frontend-rfa` & `frontend-admin`.

### Bước 2 — Port tùy biến Doji & Cấu hình hóa Conflict theo từng Repo

*(Mỗi mục làm 1 commit riêng, ghi rõ hash + ticket gốc v35; mọi đặc thù riêng Doji bọc AppSetting tiền tố `DOJI_*` mặc định tắt.)*

#### A. `backend-core-entity` & `backend-core-lib` & `backend-core`
- [ ] **Ca làm việc (`workshift`):** hỗ trợ migrate/đọc ca theo `department` + ngày nghỉ `FromDate`–`ToDate`.
- [ ] **Đổi phòng ban cha (`department.service.ts`):** thêm AppSetting `ORG_CHART_KEEP_CHILD_CODE_SUFFIX` (Doji bật `true` để giữ đuôi mã con như `f74e8c2710`) + đồng bộ `users.departmentInfo` & `managers`.
- [ ] **`ListingConfig`:** hỗ trợ fallback `pathName` cho cả `/admin/*` và `/settings/*`.
- [ ] *(Nếu PM giữ #92488)* `user.entity.ts` + `user.service.ts`: thêm `syncStatus` (`'draft'`/`'active'`) cho luồng thêm nhanh user AD.
- [ ] *(Nếu PM giữ #90732)* `user.entity.ts` + `user.validation.ts`: giữ trường `disableSendEmail`.
- [ ] **Quyền & Seed:** đảm bảo không thiếu `AccessAdminPage`, `RFAAdd`, `CanAccessHandOver`; xử lý seed môi trường mới.

#### B. `backend-rfa` (API + `rfa-jobs`)
- [ ] **Phiếu liên kết (#92935, #92430):** port `idsRelatedItems` vào `request.entity.ts` & `request.service.ts`; trả thêm `status` trong `related-item.service.ts`.
- [ ] **Gộp API quy trình (#118030):** bổ sung optional `shareOutside` & `requestTaskAttachments` vào Joi validation của `WorkflowActionsController` và gọi `updateReferrersAndNotify`.
- [ ] **Sinh mã phiếu `generateCode`:** thêm AppSetting `GENERATE_CODE_REGION_FIELD` (`'regionCode'` \| `'otherCode'`, Doji đặt `'regionCode'`) để không đổi mã phiếu có biến `[region]`.
- [ ] **Ủy quyền (`workflow-delegation-setting.service.ts`):** thêm AppSetting `DELEGATION_MATCH_MODE` (`'AND'` \| `'OR'`) khi đặt đồng thời `requestTypes` và `workflows`.
- [ ] **Tương thích ngược cấu hình workflow cũ:** fallback đọc 3 khóa notification cũ khi 11 khóa mới chưa có; fallback đọc `jumpSetting_approved`/`returned` (cả `string` lẫn `string[]`) khi `stepJumpRules` rỗng.
- [ ] **Mẫu văn bản (`proposal-document-template`):** thêm AppSetting `DOC_TEMPLATE_SOFT_DELETE` nếu Doji giữ xóa mềm.
- [ ] **Jobs nền (`rfa-jobs`):** thêm cờ `JOB_REQUIRE_WORKSHIFT` (fallback T2–T6 nếu tắt); cấu hình lại `CRON_*` (giữ 15h nếu Doji muốn) và quy đổi `*_BEFORE_DAYS × 24` sang `*_BEFORE_HOURS`.

#### C. `frontend-core`
- [ ] **Khóa xóa phiếu liên kết `autoCreate`** (`related-item/Group.tsx`, `43d365a01e`/`39dc4fd426`).
- [ ] **Comment `setLoading`** (#91985, `a6aa15016a`): thêm optional prop `setLoading?` vào `comment/*`.
- [ ] **Định dạng số tiền/thập phân:** port cả chuỗi fix `680f3c1196..e347ff29a3` *(không port lẻ `fd7e415e17`)*.
- [ ] *(Nếu PM giữ #90732)* `NotificationLimitsModal.tsx`: giữ checkbox `disableSendEmail`.

#### D. `frontend-rfa`
- [ ] **Thu hồi (Revoke):**
  - Port check chặn **`pingpongTasks`** (#97649, `1da2aea581`) vào `RFARevokeModal.tsx`.
  - Port nhánh hiển thị `actDescription` từ `RECALL_TASK` (#97311, `892a446c50`) vào `09.workflow-stage/99.WorkflowStage.tsx`.
  - *(Nếu PM giữ)* khôi phục nút Thu hồi trên `03.rfa-mobile-detail`.
- [ ] **Định dạng ngày cột Mua sắm & Tìm kiếm (#113900):** đọc `colConfig.formatDate || colConfig.format` ở cả `01.RFAList.tsx` và `01.SearchList.tsx`.
- [ ] **Đồng bộ gọi API `#118030`:** rà lại `ActionBar.tsx`, `StampModal.tsx`, `03.rfa-mobile-detail` cho thống nhất với BE.
- [ ] *(Nếu PM giữ #91809)* In chữ ký theo tên bước: port logic đọc `EXPORT_EFORM_MERGE_FIELD_CONFIG`.
- [ ] *(Nếu PM giữ)* Khôi phục cơ chế `ENABLE_AUTO_LOGOUT` / `TIME_AUTO_LOGOUT` trong `02.apps/01.main/src/app/App.tsx`.
- [ ] **Cấu hình build Doji:** tạo thư mục `02.apps/01.main/env/doji*` với `VITE_BACKEND_API_CORE`, `VITE_BACKEND_API_RFA`, `VITE_GRAPH_APP_ID`.

#### E. `frontend-admin`
- [ ] Tạo thư mục `env/doji*` tương ứng.
- [ ] *(Nếu PM giữ #92488)* Port luồng thêm nhanh user AD `syncStatus='draft'` vào `01.org-chart` + `05.users` (bọc cờ `DOJI_ENABLE_QUICK_DRAFT_USER`).

### Bước 3 — Hạ tầng & Pipeline triển khai
- [ ] Tạo Vault secret path Doji trên mount `eofficev4` (sao từ `eofficev3` + bổ sung biến mới ở Mục 2.2).
- [ ] Tạo pipeline & docker-compose/k8s cho Doji v4: **2 API** (`backend-core:28290`, `backend-rfa:28291`), **2 pod `rfa-jobs`** (1 pod `IS_DIGISIGN_JOB=YES`, 1 pod cron — tối đa **1 replica**), **2 app FE** (`frontend-rfa`, `frontend-admin`).
- [ ] Cập nhật Traefik/Proxy routing (`/api/rfa` ưu tiên sang 28291, `/api` sang 28290), healthcheck (`/api/misc/healthcheck`, `/api/rfa/misc/healthcheck`), và mở CORS `Access-Control-Allow-Headers` cho **`x-session-id`**, **`fx-authorization-type`**, `fx-request-id`.
- [ ] Nâng đồng bộ dịch vụ **`.NET Core /ReportExport`** cho Async Export Excel.

---

## 2. Khi nâng KH Doji lên `v2.0.16` thì cần chạy Migrate gì không?

### 2.1. Câu trả lời trực tiếp & Lý do thực tế
**CÓ — bắt buộc phải chạy cả Migrate dữ liệu MongoDB lẫn Seed cấu hình trước khi mở traffic.**

Lý do từ thực tế mã nguồn:
1. Cả `ngo-backend` (v35) lẫn 7 repo `v4` đều **không có công cụ migration DB** (`migrations.json` là của Nx, không phải MongoDB).
2. `backend-rfa` ở `v2.0.16` đặt `ensureIndexes: false` (v35 là `true`), và `DBSeed` không chạy lại trên DB đã có dữ liệu.
3. v4 thay đổi schema ở nhiều collection (`hand-over`, `car`, `workshift`, `workflow-setting`, `proposal-document-template`) và chuyển hàng loạt hằng số cứng sang AppSetting **nhưng không tự seed** — nếu trỏ thẳng code v4 vào DB Doji hiện tại, hệ thống sẽ **lỗi ngay hoặc hỏng âm thầm** (tắt upload/preview, mất nút thu hồi, tắt 100% mail nhắc việc, hiện nhầm mẫu văn bản cũ).

> **Nguyên tắc viết script migrate:**
> - Toàn bộ script viết mới bằng Node.js/MongoDB driver, hỗ trợ cờ `--dry-run` (in thống kê & mẫu diff mà không ghi DB).
> - Mọi script phải **idempotent** (chạy lại 2–3 lần vẫn ra đúng 1 kết quả, không nhân đôi bản ghi).
> - **Không xóa collection/field cũ** trong 1–2 tuần đầu sau go-live (chỉ thêm field mới hoặc lưu backup nhẹ `_v35_backup` / dump riêng từng collection) để đảm bảo rollback nhanh.

### 2.2. Phân tích chi tiết 8 hạng mục Migrate MongoDB (M1–M8)

| # | Collection | DB Doji (v35) đang lưu gì | v4 (`v2.0.16`) đọc kiểu gì | Hậu quả nếu KHÔNG migrate | Logic script migrate & Cách kiểm chứng |
|---|---|---|---|---|---|
| **M1** | `hand-over` → `hand-over-history` | `from: PrincipalId`, `title`, `to: PrincipalId[]`, không có `reason` bắt buộc | `from: UserId`, `reason` bắt buộc, bỏ `title`/`to`, tách sang collection `hand-over-history` (mỗi dòng có `category: ListHandoverCategory` bắt buộc & `content`) | Danh sách & chi tiết bàn giao cũ lỗi hiển thị / lỗi populate `from` & lịch sử bàn giao | **Migrate:** Map `from` (`Principal` → `User` qua `userId`/`loginName`), điền `reason` mặc định (vd `"Dữ liệu migrate từ v35"`), tạo bản ghi `hand-over-history` tương ứng cho từng phần tử `to` cũ kèm `category` mặc định.<br>**Verify:** Tổng số `hand-over` không đổi; 0 bản ghi `from` null; populate `history` thành công 100%. *(Chạy nếu Doji có dùng bàn giao.)* |
| **M2** | `car` → `drivers` | `driver: string` (tên tài xế), `tel: string`, `email: string` lưu trực tiếp trên `car` | `driver: ObjectId` tham chiếu `DriverEntity` (`fullName`, `phoneNumber`, `email`); bỏ `tel`/`email` trên `car` | Màn danh sách xe (`CarList`) lỗi hiển thị hoặc crash khi đọc `record.driver.fullName`; tìm kiếm xe theo tài xế sai | **Migrate:** Gom nhóm duy nhất theo `(driver.trim().toLowerCase(), tel, email)` tạo bản ghi trong `drivers`, sau đó thay `car.driver` bằng `ObjectId` tương ứng (lưu tên/sđt cũ vào `_v35_driver_backup`).<br>**Verify:** 0 bản ghi `car` có `typeof driver === 'string'`; số lượng xe trước = sau. *(Chạy nếu Doji có dùng đặt xe.)* |
| **M3** | `notification` | Thông báo thu hồi lưu `notifAction: 'HAS_RECALL_TASK'` | `NotificationCard` chỉ map `'HAS_REVOKE_TASK'` (không có key `HAS_RECALL_TASK`) | Toàn bộ thông báo thu hồi cũ trong chuông thông báo hiển thị trống/undefined | **Migrate:** Lưu danh sách `_id` khớp `notifAction: 'HAS_RECALL_TASK'` ra file backup, chạy `updateMany` đổi sang `'HAS_REVOKE_TASK'`.<br>**Verify:** `count({ notifAction: 'HAS_RECALL_TASK' }) === 0`. |
| **M4** | `workflow-setting` *(Rủi ro cao nhất)* | (1) Thu hồi bật toàn cục qua AppSetting `RFA_SHOW_RECALL_BUTTON`;<br>(2) Cấu hình mail dùng 3 khóa chung (`allowNotifyPeopleOrGroup`, `withPeopleOrGroup`, `approversOfFollowingSteps`) + 5 bộ lọc `without*`;<br>(3) `jumpSetting_returned` là `string` | (1) Thu hồi kiểm tra quyền từng bước `runningRevokeCurrentTaskMode`;<br>(2) Tách thành 11 khóa notification theo từng sự kiện;<br>(3) `jumpSetting_returned` là `string[]` | (1) **100% quy trình cũ của Doji mất nút Thu hồi**;<br>(2) Mở sửa quy trình cũ rồi lưu sẽ **mất cấu hình gửi mail**;<br>(3) Lỗi đọc cấu hình nhảy bước khi trả lại | **Migrate:** Dump riêng `workflow-setting` trước khi chạy. Với mỗi quy trình active: (1) bật `runningRevokeCurrentTaskMode` cho các bước tương ứng; (2) map 3 khóa mail cũ sang 11 khóa mới tương đương; (3) nếu `jumpSetting_returned` là `string` khác rỗng thì bọc thành `[val]`. Chạy `--dry-run` xuất diff JSON cho BA/PM duyệt trước khi ghi.<br>**Verify:** Chạy Unit Test `scanWorkflowConfig` trên 100% bản ghi sau migrate: 0 lỗi parse. |
| **M5** | `proposal-document-template` | Có trường `publishingStatus` (`PUBLISHED`, `DRAFT`, `ARCHIVED`) | Bỏ `publishingStatus`, truy vấn chỉ lọc `deleted: { $ne: true }` | Các mẫu văn bản nháp (`DRAFT`) và đã lưu trữ (`ARCHIVED`) cũ **bất ngờ hiện ra như mẫu đang hoạt động** cho nhân viên chọn | **Migrate:** Xuất danh sách bản ghi `publishingStatus in ['DRAFT', 'ARCHIVED'] && deleted != true` để PM xác nhận → đánh dấu `deleted: true` kèm `_v35_publishingStatus` để rollback.<br>**Verify:** Số mẫu hiển thị trên UI v4 khớp chính xác số mẫu `PUBLISHED` của v35. *(Chạy nếu Doji có dùng mẫu văn bản.)* |
| **M6** | `request` (`processedBy`, `currentHandler`) | Một số phiếu cũ có thể thiếu hoặc chưa đồng bộ đủ mảng `processedBy` / `currentHandler` | Tab "Đang xử lý" / "Đã xử lý" ở `request.dal.ts` lọc trực tiếp dựa trên `currentHandler` và `processedBy` | User mở tab Đang xử lý / Đã xử lý bị **hụt phiếu cũ** so với v35 | **Migrate:** Chạy query kiểm kê số phiếu thiếu 2 mảng này. Nếu > 0, chạy script backfill từ collection `workflow-task` (nhóm theo `requestId`: task đang xử lý → `currentHandler`, task đã hoàn tất → `processedBy`).<br>**Verify:** Đếm số phiếu ở tab Đang/Đã xử lý của 5 user mẫu trên v4 khớp v35. |
| **M7** | `listing-configs` | Lưu `pathName: '/settings/users'`, `'/settings/groups'`; cột ngày màn Mua sắm lưu `colConfig.format` (#113900) | `frontend-admin` gọi `pathName: '/admin/users'`, `'/admin/groups'`; `01.RFAList.tsx` đọc `colConfig.formatDate` | Mất cấu hình cột tùy chỉnh ở màn User/Group; cột ngày màn Mua sắm hiển thị chuỗi thô | **Migrate:** Nhân bản bản ghi `listing-configs` `/settings/users` → `/admin/users`, `/settings/groups` → `/admin/groups` (giữ bản cũ); copy `format` → `formatDate` ở các cột ngày (kết hợp fallback trong code).<br>**Verify:** Mở màn User, Group, Mua sắm thấy đúng cột & định dạng ngày. |
| **M8** | `workshift` *(Rủi ro cao cho SLA & Job)* | Ca gắn bắt buộc theo **`pnl`**; ngày nghỉ ngoại lệ có `DayType: 'day'` + `Date` hoặc `'about-day'` + `FromDate`–`ToDate` | `getEndDate` truy vấn theo **`department: pnl.id`** (`pnl` thành optional, thêm `department` + `principals`); bỏ `DayType`/`Date`, chỉ đọc `FromDate`–`ToDate` | Tính hạn xử lý SLA (`getEndDate`) **không khớp ca cũ**; ngày nghỉ lễ nhập theo `Date` bị bỏ qua; `rfa-jobs` không thấy ca hôm nay sẽ **tắt 100% mail nhắc việc** | **Migrate:** Với mọi ca active, gán `department` tương ứng từ `pnl`; chuyển mọi ngoại lệ có `Date` sang `FromDate = Date, ToDate = Date`; bổ sung lịch ca cho tháng hiện tại và tháng kế tiếp nếu chưa có.<br>**Verify:** Gọi `getEndDate` trên 5 mốc ngày (gồm cuối tuần & ngày lễ) cho ra cùng hạn xử lý với v35. |

### 2.3. Phân tích chi tiết 5 nhóm Seed cấu hình & Hạ tầng bắt buộc (S1–S5)

*Đây là nguyên nhân số 1 gây "hỏng im lặng" khi nâng lên v4 vì v4 không tự seed dữ liệu cấu hình:*

- **S1 — Mẫu email (`workflow-email`):**
  - Clone mẫu `TASK_RECALL` → `TASK_REVOKE` (thiếu thì không gửi được mail khi thu hồi).
  - Seed 2 mẫu email mới cho luồng Async Export Excel qua `.NET Core /ReportExport`.
- **S2 — 16 AppSetting Đính kèm & Preview (`app-setting`):**
  - Bắt buộc seed `TYPE_UPLOAD` và `TYPE_PREVIEW` theo đúng `appName` (RFA) — **thiếu 2 mã này sẽ tắt hẳn upload và preview file**.
  - Seed kèm `SP_URL`, `API_ONLY_OFFICE`, `SUPPORTED_ONLYOFFICE_EXTENSIONS`, cấu hình kho lưu trữ tương ứng hạ tầng Doji (SharePoint / MinIO / Azure).
- **S3 — AppSetting RFA, Rule Engine & Cấu hình hóa Conflict (`app-setting`):**
  - Bắt buộc cho vận hành chuẩn v4: `RFA_CAN_SEND_SHARE_MAIL=true` (thiếu là mất mail chia sẻ khi trình phiếu), `FIELDS_RULE_WORKFLOW`, `ENABLE_ECM_SETTINGS=false`, `DASHBOARD_RFA_VERSION`, `INDEX_ROW_NEED_IMPORT_APP_SETTINGS`, `REPORT_EXPORT_SP_FOLDER`, `ENABLED_REALTIME_SOCKET`, `CUSTOM_STATUS_VALIDATE_ROOM`, `FORM_TEMPLATE_MEETING_ID`, `ENABLE_REPORTS_CAR_BOOKING`, `STATUS_IN_REPORT_CAR`, `CUSTOM_STATUS_IN_REPORT_CAR`, `UPCOMING_DUE_JOB_SEND_MAIL_BEFORE_HOURS`, `UPCOMING_OVER_DUE_JOB_SEND_MAIL_BEFORE_HOURS`, `NUMBER_OF_BACKDATE_DAYS`.
  - Bắt buộc cho các điểm cấu hình hóa Conflict Doji: `GENERATE_CODE_REGION_FIELD=regionCode`, `DELEGATION_MATCH_MODE`, `ORG_CHART_KEEP_CHILD_CODE_SUFFIX=true`, `DOC_TEMPLATE_SOFT_DELETE`, `JOB_REQUIRE_WORKSHIFT`, các cờ `DOJI_*` được PM chốt giữ.
  - Bổ sung `dataType` cho các AppSetting cũ nếu màn quản trị / import Excel lọc theo cột này.
- **S4 — Quyền mới cho các Role thật của Doji (`roles`):**
  - Gán tường minh **`RFAAdd`** cho role Admin (do v4 bỏ bypass `isSystemAdmin` ở nút Tạo phiếu).
  - Gán **`AccessAdminPage`** cho các role được phép vào quản lý CCTC / Nhóm / User trên `frontend-admin`.
  - Rà soát và gán đúng đối tượng cho **`CanAccessHandOver`**, **`AdminRFA`**, **`ManageOnLeave`**, và kiểm tra lại 2 quyền báo cáo danh mục (`ViewCategoryReport` / `ViewAllCategoryReport`) bị bỏ ở BE RFA.
- **S5 — Biến môi trường, Vault, Index & Hạ tầng (`eofficev4`):**
  - `BACKEND_API_CORE` (cổng `28290`), `BACKEND_API_RFA` (cổng `28291`), `IS_BACKEND_API_CORE=YES` (thiếu thì container core chỉ chạy nginx, healthcheck fail).
  - Ký số & RabbitMQ: **`DIGI_SIGN_EXCHANGE`** (v4 mặc định rỗng — thiếu sẽ ném lỗi ngay!), `DIGI_SIGN_QUEUE=sign`, `IS_DIGISIGN_JOB=YES` (trên pod ký số riêng), `API_ESIGN_SERVER_CMC`, cấu hình RabbitMQ cho realtime socket.
  - Job nền: `RFA_APP_ENABLED=YES`, `JOB_UPDATE_USER_HANDLE_LIMIT_CREATE`, rà toàn bộ `CRON_*` (tắt các job mới Doji không dùng vì cron mặc định tự chạy khi go-live).
  - Lưu ý build: `webpack.config.js` production của v4 nhúng cứng `process.env` lúc build → phải kiểm tra file `.env.production` / biến build pipeline, không chỉ dựa vào env runtime Docker.
  - Kiểm kê thêm trước khi chạy: kiểm tra `workflow-task` có `REMOVE_STEP` không; kiểm tra index Mongo đang dựng với `collation: vi`; khởi động `backend-core`/`rfa-jobs` trước để tạo index vì RFA API đặt `ensureIndexes: false`.

### 2.4. Trình tự Cutover thực tế & Điều kiện Rollback

| Mốc | Việc thực hiện | Kiểm soát |
|---|---|---|
| **T-7 ngày** | Chạy thử toàn bộ M1–M8 + S1–S5 trên bản sao DB Doji ở Staging; diễn tập cả chiều Rollback | Đo chính xác tổng thời gian downtime để chốt cửa sổ bảo trì |
| **B0 (Đóng băng)** | Dừng ghi v35 (bật trang bảo trì) → `mongodump --gzip` toàn bộ DB Doji; giữ nguyên image Docker v35 | Xác nhận file dump khôi phục được |
| **B1 (Migrate DB)** | Chạy script M1–M8 theo thứ tự → chạy ngay script Audit kiểm chứng số bản ghi & kiểu dữ liệu | 0 lỗi schema; không xóa collection/field cũ |
| **B2 (Seed)** | Chạy script Seed S1–S4; xác nhận Vault S5 | Script Audit báo đủ 100% AppSetting/Mail/WorkShift |
| **B3 (Deploy)** | Nâng `.NET Core /ReportExport` → start `backend-core` (28290) → start `backend-rfa` (28291) → start **2 pod `rfa-jobs`** (1 pod `IS_DIGISIGN_JOB=YES`, 1 pod cron tối đa **1 replica**) → deploy `frontend-rfa` + `frontend-admin` đồng bộ → chuyển Traefik & healthcheck | **Tuyệt đối không trộn FE v35 với BE v4** (hợp đồng API không tương thích chéo) |
| **B4 (Smoke Test)** | Chạy bộ Smoke Test (đăng nhập, tạo phiếu, trình, duyệt, thu hồi, ký số, upload/preview, gửi mail) | Mở traffic chính thức khi 100% smoke test xanh |
| **Rollback (nếu B4 fail)** | Nếu lỗi nghiêm trọng ở đăng nhập / tạo phiếu / duyệt / ký số / mất dữ liệu → trỏ lại Traefik về image v35 + `mongorestore` từ dump B0 | Trả lại hệ thống v35 trong vòng cửa sổ bảo trì |
| **T+14 ngày** | Sau khi v4 chạy ổn định 2 tuần, mới dọn các field `_v35_*` backup và tắt image v35 | Có biên bản xác nhận ổn định từ PM |

---

## 3. Khi merge xong thì TEST như thế nào?

### 3.1. Bài toán thực tế khi test đợt merge này
1. **0 file test tự động** ở cả 9 repo → không có lưới an toàn sẵn.
2. **Phạm vi thay đổi cực lớn** (> 1.400 file active, tách 1 monolith → 2 API + 2 pod job + 2 app FE) → test tay toàn bộ rất dễ sót lỗi ảnh hưởng chéo (chức năng A không conflict code nhưng làm hỏng chức năng B).
3. **Nhiều tích hợp ngoài** (ký số CMC, SharePoint/MinIO/Azure, RabbitMQ, Mail, `.NET Core /ReportExport`) → bắt buộc phải test trên môi trường staging có dữ liệu thật (ẩn danh) và tích hợp thật/mock sát thực tế.

### 3.2. Cách dựng môi trường Test song song (Golden-Diff Setup)
Trước khi bắt đầu Vòng 2, dựng **2 môi trường từ cùng 1 bản `mongodump` ẩn danh của Doji**:
- **`Env-Ref (v35)`:** chạy nhánh `deploy/doji` hiện tại (làm chuẩn hành vi cũ).
- **`Env-Target (v4)`:** chạy nhánh `doji/v2.0.16` đã merge + chạy đủ Migrate M1–M8 + Seed S1–S5.
- **Bắt buộc bật `EMAIL_WHITELIST` (hoặc trỏ SMTP sang MailHog/hộp thư QA)** trên cả 2 môi trường để test job nền & luồng duyệt mà không gửi mail thật cho nhân viên Doji.

### 3.3. Lộ trình Test 4 vòng (từ rẻ/nhanh đến sâu/thật)

| Vòng | Đối tượng & Công cụ | Chạy gì | Tiêu chí qua vòng (Exit Gate) |
|---|---|---|---|
| **Vòng 1: Build & Unit Test** | Dev + CI (`tsc`, `lint`, `Jest + ts-jest`) | Build xanh đủ 7 repo theo đúng thứ tự `@ngo/*`. Chạy Unit Test cho các hàm logic thuần nạp **100% `workflow-setting` & `workshift` thật của Doji**: `generateCode` (mọi loại phiếu có `[region]`), `getEndDate` (so v35 vs v4 trên ngày thường/cuối tuần/ngày lễ), `delegation` (3 case AND/OR), `scanWorkflowConfig`/`evaluateRule`/`evaluateStepJumpRule`, định dạng số tiền thập phân & ngày | Build xanh 7/7 repo; 100% Unit Test xanh; 0 lỗi parse trên toàn bộ `workflow-setting` thật của Doji |
| **Vòng 2: Migration Audit & API Golden-Diff** | QA + Script tự động trên `Env-Ref` vs `Env-Target` | **(2a) Migration & Config Audit:** chạy script kiểm tra 0 bản ghi `HAS_RECALL_TASK`, 0 `car.driver` dạng string, 0 `workshift` active thiếu `department`, đủ 100% AppSetting S2–S3.<br>**(2b) API Golden-Diff:** dùng tài khoản đại diện từng role thật của Doji gọi cùng bộ API đọc (`getMyRequests`, `search`, `detail`, `todo`, `count-sidebar`, `reports`) trên cả 2 môi trường rồi diff JSON; chạy chuỗi API ghi (Tạo→Trình→Duyệt→Trả lại→Thu hồi→Hủy) rồi **diff trực tiếp document MongoDB** (`requests`, `workflow-tasks`, `notifications`, `activity-logs`) | Audit xanh 100%; mọi điểm diff JSON/DB giữa v35 và v4 đều nằm trong danh sách thay đổi đã được PM chấp nhận |
| **Vòng 3: Chức năng chuyên sâu & Tích hợp** | QA + Playwright E2E trên `Env-Target` | Chạy trọn bộ **11 nhóm kịch bản chi tiết ở Mục 3.4** (gồm cả test tích hợp CMC, Storage, RabbitMQ, `.NET Core`, Job nền và các case âm tính/biên hay gây sập production) | 100% test case P0/P1 pass; 0 lỗi Critical/High mở |
| **Vòng 4: UAT & Dry-run Cutover** | PM + Người dùng đại diện các phòng ban Doji | Người dùng Doji chạy 10–15 luồng nghiệp vụ thật (mua sắm, tạm ứng, thanh toán, đặt xe, phòng họp, bàn giao, ký số, xuất báo cáo) + **diễn tập Cutover & Rollback thật** trên bản sao DB để đo downtime | PM ký biên bản UAT; diễn tập Cutover + Rollback thành công |

### 3.4. Ma trận chi tiết: Test những gì & Soi kỹ điểm nào?

| # | Nhóm chức năng | Kịch bản test cụ thể (Positive + Edge/Negative Case) | Dấu hiệu lỗi cần đặc biệt soi |
|---|---|---|---|
| **T1** | **Đăng nhập, Phiên, CORS & Gọi chéo** | Đăng nhập thường, SSO/MSAL; đăng nhập 2 trình duyệt kiểm tra `SINGLE_SESSION_ENABLED` (mã `60001`/`60002`); để idle kiểm tra `ENABLE_AUTO_LOGOUT`; mở DevTools kiểm tra toàn bộ request sang `/api` (28290) và `/api/rfa` (28291) | Lỗi CORS thiếu `x-session-id` hoặc `fx-authorization-type`; lỗi `Chưa initialize` do thiếu `BACKEND_API_CORE/RFA` |
| **T2** | **Vòng đời Quy trình & Thu hồi (Revoke)** | Tạo → Trình → Duyệt → Từ chối → Trả lại → Yêu cầu bổ sung → Hỗ trợ → Hủy → Bỏ qua trên **quy trình cũ của Doji đã migrate**. **Case biên:** (a) bấm Thu hồi khi đang có `supportTasks` và khi đang có `pingpongTasks` (#97649) → phải chặn; (b) mở 2 tab bấm Duyệt/Thu hồi cùng lúc (#97275); (c) kiểm tra sơ đồ tiến trình hiển thị `RECALL_TASK` (#97311); (d) kiểm tra mail chia sẻ khi trình (`RFA_CAN_SEND_SHARE_MAIL`) & mail thu hồi (`TASK_REVOKE`); (e) test gộp API `#118030` | Mất nút Thu hồi trên quy trình cũ; thu hồi lọt khi có `pingpongTasks`; không gửi được mail thu hồi/chia sẻ; 404 do FE còn gọi `/recall-workflow` |
| **T3** | **Cấu hình Quy trình & Rule Engine** | Mở – xem – chỉnh nhẹ – lưu lại **5 quy trình phức tạp nhất của Doji**; tạo mới quy trình dùng `rulesSelectApprover`, `stepJumpRules`, `slaMode: 'rule-based'`; test nút "Chọn tất cả user trong nhóm" | Lưu lại quy trình cũ làm **mất cấu hình mail (3→11 khóa)** hoặc mất `jumpSetting`; lỗi `expr-eval` khi evaluate rule |
| **T4** | **Ủy quyền (`workflow-delegation`)** | Dùng **tài khoản user thường (không có `CanDelegation`)** tự tạo, sửa, xóa ủy quyền; dùng Admin tạo ủy quyền cho người khác; test đủ 3 trường hợp lọc (chỉ `requestTypes`, chỉ `workflows`, cả 2 cùng lúc theo `DELEGATION_MATCH_MODE`) | User thường không tạo/sửa được ủy quyền của chính mình; sai người nhận task khi đặt đồng thời loại phiếu & quy trình |
| **T5** | **Phiếu, Danh sách, Tìm kiếm & Phiếu liên kết** | Tạo phiếu kiểm tra `generateCode` với `[region]`; tạo phiếu từ phiếu đã duyệt (#92281); clone phiếu qua hộp thoại `options`; tạo chuỗi phiếu liên kết `idsRelatedItems` (#92935) + kiểm tra cột `status` (#92430) + thử xóa phiếu `autoCreate` (phải chặn); kiểm tra định dạng cột ngày màn Mua sắm & Tìm kiếm (#113900) và nhập/Enter số tiền thập phân; lọc danh sách có điều kiện eForm kiểm tra nút trang tiếp (`hasNext`); đối chiếu số lượng tab Đang xử lý / Đã xử lý với v35 | Mã phiếu bị đổi vùng (`otherCode` thay `regionCode`); ngày hiện chuỗi ISO thô; nhấn Enter mất số tiền; hụt phiếu cũ ở tab Đang/Đã xử lý |
| **T6** | **Ký số CMC & In chữ ký** | Thực hiện ký số thật trên staging với chứng thư CMC qua `UpdatePositionDigitalSignModal` (kiểm tra queue RabbitMQ `DIGI_SIGN_EXCHANGE` + pod `IS_DIGISIGN_JOB=YES`); xuất PDF kiểm tra in chữ ký theo tên bước (#91809 nếu giữ); mở màn `12.signature` & tab tài khoản ký số trong User | Lỗi `Missing RabbitMQ exchange`; ký xong không cập nhật trạng thái phiếu; mất ảnh chữ ký trên file xuất |
| **T7** | **Đính kèm, Lưu trữ & Preview (16 AppSetting)** | Upload file nhỏ & file lớn (chunk), tải xuống, xóa, xem trước đủ các loại Doji dùng: PDF (kiểm tra Range 206 + watermark), Word/Excel (OnlyOffice/WOPI), ảnh, và file định dạng không hỗ trợ (vd `.zip`/`.rar`) | Nút upload/preview không hoạt động do thiếu `TYPE_UPLOAD`/`TYPE_PREVIEW`; lỗi preview file cũ từ SharePoint |
| **T8** | **Quản trị (`frontend-admin`) & Cài đặt RFA** | Vào `/admin` bằng role Admin Doji (`AccessAdminPage`), tạo/sửa/đổi phòng ban cha (kiểm tra mã phòng ban con theo `ORG_CHART_KEEP_CHILD_CODE_SUFFIX` & `departmentInfo`); Import/Export Excel ở Phòng ban, Nhóm, User, `16.app-settings` (mẫu mới có `dataType`); kiểm tra `07.document-template` không hiện mẫu `DRAFT`/`ARCHIVED` cũ; test `syncStatus='draft'` (#92488 nếu giữ) | Admin bị 403 khi vào `/admin` hoặc mất nút Tạo phiếu (`RFAAdd`); export Excel ra file rồi import lại bị lỗi lệch header; `ListingConfig` không nạp được cột |
| **T9** | **Ca làm việc (`WorkShift`) & Job nền (`rfa-jobs`)** | Tính hạn SLA trên ca cũ đã migrate `department`; tạo/sửa ca mới & ngày nghỉ ngoại lệ (`FromDate`–`ToDate`); chạy thử job nhắc việc/quá hạn trên ngày **có `WorkShift`** và ngày **không có `WorkShift`**, kiểm tra hộp thư MailHog xem đúng giờ (15h/7h), đúng mốc `*_BEFORE_HOURS` và không bị bắn mail từ các job mới chưa bật | Không tính được hạn xử lý trên ca cũ; tắt 100% mail nhắc việc; bắn spam mail từ job mới |
| **T10** | **Báo cáo, Dashboard & Mở rộng** | Xuất Excel FA Control Sheet (kiểm tra gọi `.NET Core /ReportExport` & nhận mail kết quả); mở Dashboard (`DASHBOARD_RFA_VERSION`); mở màn Đặt xe (`CarList`, tạo chuyến, báo cáo xe `ENABLE_REPORTS_CAR_BOOKING`); mở Đặt phòng họp (đặt lịch trùng trạng thái `CUSTOM_STATUS_VALIDATE_ROOM`, xem báo cáo); mở Bàn giao cũ & tạo bàn giao mới; mở Mobile (`03.rfa-mobile-detail`) | Lỗi 500 khi xuất báo cáo async; crash danh sách xe do `driver` chưa migrate; trống báo cáo đặt xe; báo cáo phòng họp trắng cột |
| **T11** | **Ma trận Phân quyền (`Role × Endpoint × Màn hình`)** | Quét toàn bộ danh sách role thật của Doji (từ nhân viên thường đến System Admin) trên các màn hình chính & endpoint nhạy cảm | User thường nhìn thấy phiếu không thuộc quyền; Admin thiếu `AccessAdminPage`/`RFAAdd`; cấp nhầm `AdminRFA` cho role thường; lỗi 403 ở `hand-over` (`CanAccessHandOver`) hoặc `removeSignature` (`ManageUser`) |

### 3.5. Điều kiện Go / No-Go (Chốt lên Production)
1. **Build & CI:** 7/7 repo build xanh, Unit Test logic thuần pass 100%.
2. **Migrate:** Chạy trọn vẹn M1–M8 + S1–S5 trên bản sao DB Doji thật, Audit Tầng 3 báo 0 lỗi.
3. **Golden-Diff:** Không còn chênh lệch ngoài danh sách thay đổi đã được PM ký xác nhận.
4. **Chức năng:** 100% kịch bản P0/P1 ở T1–T11 pass; 0 lỗi Critical/High còn mở.
5. **Hạ tầng:** Đã test thật tích hợp CMC ký số, Storage, RabbitMQ, `.NET Core /ReportExport` và 2 pod `rfa-jobs` trên staging.
6. **UAT & Rollback:** PM Doji ký biên bản UAT và đã diễn tập thành công Dry-run Cutover + Rollback trong khung thời gian bảo trì.

---

## 4. Đánh giá Rủi ro khi merge `deploy/doji` → `v2.0.16`

| # | Rủi ro | Mức | Khả năng | Tác động | Giảm thiểu |
|---|---|---|---|---|---|
| **R1** | Thiếu AppSetting/ENV bắt buộc của v4 (`TYPE_UPLOAD`/`TYPE_PREVIEW`, `DIGI_SIGN_EXCHANGE`, `WorkShift`, `RFA_CAN_SEND_SHARE_MAIL`, `BACKEND_API_CORE/RFA`) | **Cao** | Cao | Tắt hẳn upload/preview, lỗi ký số, tắt 100% mail nhắc việc, lỗi gọi chéo API | Script Seed S1–S5 + script Audit kiểm đủ 100% khóa trước khi mở traffic |
| **R2** | Migrate `workflow-setting` (M4) hoặc `workshift` (M8) thiếu sót | **Cao** | TB | Mất nút thu hồi, sai người nhận mail, tính sai hạn SLA trên quy trình đang chạy | Chạy thử trên 100% dữ liệu thật trích từ DB Doji ở staging |
| **R3** | Dữ liệu cũ chưa migrate sạch ở `hand-over`, `car`, `notification`, `proposal-document-template`, `request` | **Cao** | TB | Lỗi hiển thị danh sách/thông báo, hiện nhầm mẫu `ARCHIVED`, thiếu phiếu ở tab Đang/Đã xử lý | Chạy thử M1–M8 trên bản sao DB, kiểm số lượng bản ghi & mẫu ngẫu nhiên |
| **R4** | Bỏ sót tính năng Doji hoặc phát sinh commit mới trên `deploy/doji` khi đang merge | **Cao** | TB | Mất tính năng đang vận hành, phải hotfix sau go-live | Khóa hash mốc ở Bước 0, PM ký chốt danh sách, chạy diff bổ sung trước cutover |
| **R5** | Không có test tự động sẵn ở cả 9 repo trong khi phạm vi đổi > 1.400 file | **Cao** | Cao | Sót lỗi hồi quy và ảnh hưởng chéo giữa các màn hình | Chạy API Golden-Diff v35 vs v4 trên cùng DB sao + E2E Smoke Test trước UAT |
| **R6** | Đổi kiến trúc hạ tầng (1 monolith → 2 API + 2 pod `rfa-jobs` + 2 app FE + RabbitMQ + `.NET Core`), `webpack` nhúng `process.env` lúc build, RFA API `ensureIndexes: false` | **Cao** | TB | Lỗi deploy/CORS, env Docker bị bỏ qua, thiếu index Mongo | Dựng staging giống 100% prod; diễn tập Dry-run Cutover + Rollback |
| **R7** | Lệch version `@ngo/*` giữa 7 repo & drift 3 file `workflow-permission` | **TB** | Cao | Lỗi build hoặc lệch metadata MikroORM lúc chạy | Đồng bộ & publish lại thống nhất bộ `@ngo/*` ở Bước 1 |
| **R8** | Thay đổi phân quyền (`RFAAdd`, `AccessAdminPage`, `checkSystemAdmin`, `ManageUser`, `AdminRFA`) | **TB** | TB | Admin mất quyền thao tác hoặc cấp nhầm quyền quá rộng | Chạy ma trận test phân quyền mục 3.11 trên toàn bộ role thật của Doji |
| **R9** | AM/DMS/TVTL của Doji dùng chung DB/collection với RFA | **TB** | Chưa rõ | Ảnh hưởng chéo sang app khác đang chạy trên v35 | Xác minh ngay ở Bước 0 trước khi migrate |
| **R10** | Vận hành `rfa-jobs` (không có lock nếu > 1 replica; cron mặc định tự chạy) | **TB** | TB | Trùng mail/xử lý hoặc chạy job ngoài ý muốn | Ghim 1 replica cho pod cron; rà toàn bộ `CRON_*` trước khi start |
