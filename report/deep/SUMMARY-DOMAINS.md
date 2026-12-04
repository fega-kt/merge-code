# Tổng hợp đối chiếu Doji (v35 `deploy/doji`) vs v4 (`v2.0.16`) theo 9 miền chức năng (D1–D9)

> **Phạm vi & độ tin cậy:** Tổng hợp từ toàn bộ **82 báo cáo đọc sâu và phản biện chéo** trong `report/deep/` (`a01..a05`, `c01..c77`, `a04/a05.verify`, `verify-be-highrisk`, `verify-fe-highrisk`, `verify-fe-admin-core`). Mọi kết luận suy từ ĐỌC mã và git log (từ mốc `2024-10-08`, đối chiếu đến commit mới nhất tháng 12/2026), chưa chạy build hay staging DB thật. Không chứa secret/mật khẩu/key.
>
> **Repo & mốc đối chiếu:**
> - **v35 (Doji):** `D:\temp7\ngo-backend` (`deploy/doji`, `20cdabf9f`), `D:\temp7\ngo-frontend` (`deploy/doji`)
> - **v4 (Chuẩn):** `D:\temp7\v4\{backend-rfa, backend-core, backend-core-entity, backend-core-lib, frontend-rfa, frontend-admin, frontend-core}` (`v2.0.16`, `backend-rfa` `8782981`)

---

## Tóm tắt điều hành (Executive Summary)

1. **Khối lượng tùy biến Doji cần PORT thực tế gọn hơn dự đoán ban đầu**, nhưng có **9 cụm `[DOJI]` bắt buộc phải port** nếu PM xác nhận Doji vẫn dùng (xem bảng mục A), trong khi nhiều ticket Doji 2024–2026 (`92281`, `05f0a95967`, `97275`, `117452`, `118030` phần FE, `department-service.ts`, `Avatar`/`DepartmentPicker`) **đã có sẵn** trong v4.
2. **Phát hiện 14 lỗi Bảo mật & Bug nghiêm trọng ngay trong code v4 `v2.0.16` (đã xác minh 100% bằng code thật)** — bắt buộc vá trước khi lên UAT/Prod (xem bảng mục B), nổi bật nhất là **Critical IDOR** ở `request.dal.ts` (`AllRequest`), **Critical RCE/DB Wipe** `@Public() mongorestore --drop` ở `DBController` (`backend-core` và cả `ngo-backend`), `activeRequestCategories` soft-delete toàn bộ `RequestTypeEntity` con, và `02.WorkflowDelegationDetail.tsx` chặn toàn bộ user thường tự tạo ủy quyền.
3. **Breaking changes lớn nhất của v4 nằm ở kiến trúc và dữ liệu:** tách 2 API (`core:28290`, `rfa:28291`) + 2 pod `rfa-jobs` (`IS_DIGISIGN_JOB=YES`), tách 3 màn quản trị (CCTC/User/Nhóm) sang `frontend-admin`, đổi schema `hand-over`/`car`, đổi cơ chế Recall → Revoke (bỏ AppSetting sang quyền từng bước), chuyển lưu trữ file sang 9 backend + 16 AppSetting mới, và bỏ cron T2–T6 sang `WorkShift`.

---

## D1. Hạ tầng, Kiến trúc tách repo, Deploy, CORS & Auth/Session
*Nguồn: `c01`, `c02`, `c04`, `c12`, `c33`, `c35`, `c36`, `c42`, `verify-fe-highrisk`*

| Thay đổi | Loại | Doji v35 | v4 (`v2.0.16`) | Nhãn | Rủi ro |
|---|---|---|---|---|---|
| Tách monorepo & 2 cổng API cứng | ĐỔI | 1 monolith API dùng `PORT` (26293), chạy `coreSeed` + `rfaSeed` | 2 API tách biệt: `backend-core` (cứng `28290`, chạy `coreSeed`) và `backend-rfa` (cứng `28291`, chỉ chạy `rfaSeed`), gọi chéo qua `BACKEND_API_CORE`/`BACKEND_API_RFA` | `[V4]` | **Cao** |
| `ensureIndexes` trên RFA API | ĐỔI | `ensureIndexes: true` | RFA API đặt **`ensureIndexes: false`** (core/jobs `true`) → bắt buộc start core/jobs trước hoặc tạo index riêng | `[V4]` | **Cao** |
| `webpack.config.js` production | THÊM | Trống | `DefinePlugin` nhúng toàn bộ `process.env` lúc build → env runtime Docker bị bỏ qua với biến đã thay thế | `[V4]` | **Cao** |
| FE tách URL & thiếu `env/doji*` | ĐỔI | 1 URL API; có `env/doji*` | Tách `VITE_BACKEND_API_CORE` + `VITE_BACKEND_API_RFA`; chưa có thư mục `env/doji*` ở `frontend-rfa` & `frontend-admin` | `[V4]` | **Cao** |
| CORS headers trên `ServiceBase` | ĐỔI | Đã có `fx-request-id` | Thêm mới 2 header **`x-session-id`**, **`fx-authorization-type`** (và `fx-request-id` đổi sang `uuidv4()`) + xử lý single-session mã `60001`/`60002` | `[V4]` | **TB** |
| Bỏ tự đăng xuất (`ENABLE_AUTO_LOGOUT`) | BỎ | `main/App.tsx` tự logout theo `TIME_AUTO_LOGOUT` | `frontend-rfa/02.apps/01.main/src/app/App.tsx` **bỏ hoàn toàn** (`frontend-admin` vẫn giữ) | `[V4]` | **Cao** |
| Sidebar chính & nút Tạo mới | ĐỔI | Có `menuSetting` trên sidebar; `isSystemAdmin` tạo phiếu không cần `RFAAdd` | Xóa `menuSetting` khỏi sidebar chính; chuyển Tổ chức/User/Nhóm sang `ADMIN_URLS`; nút Tạo mới bỏ bypass `isSystemAdmin` (bắt buộc quyền `RFAAdd`); `ClientLogo` bỏ `settingLogo` | `[V4]` | **Cao** |

---

## D2. Luồng xử lý & Quy trình RFA (Workflow Engine, Recall/Revoke, Rule Engine, SLA, Delegation)
*Nguồn: `c13`, `c14`, `c15b`, `c16`, `c22`, `c23`, `c24`, `c40`, `c41`, `c58`, `c72`, `c73`, `c74`, `verify-be-highrisk`, `verify-fe-highrisk`*

| Thay đổi | Loại | Doji v35 | v4 (`v2.0.16`) | Nhãn | Rủi ro |
|---|---|---|---|---|---|
| Recall → Revoke (route, nút, điều kiện chặn) | ĐỔI + MẤT FIX | `POST /workflow-actions/recall-workflow`, bật bằng AppSetting `RFA_SHOW_RECALL_BUTTON`, chặn cả `supportTasks` lẫn `pingpongTasks` (Bug #96943, #97649), hiển thị `actDescription` từ `RECALL_TASK` (Bug #97311) | Đổi thành `/revoke-workflow`, bỏ AppSetting sang quyền từng bước `runningRevokeCurrentTaskMode`, **thiếu chặn `pingpongTasks` (#97649)**, **mất `RECALL_TASK` ở `99.WorkflowStage.tsx` (#97311)** *(riêng chống race condition #97275 đã có ở v4)* | `[DOJI]` `8d38c20284`, `1da2aea581`, `892a446c50` vs `[V4]` | **Cao** |
| Rule Engine (chọn người, nhảy bước, SLA) | THÊM | Chỉ có người duyệt cố định/vai trò, `jumpSetting_approved`/`returned` (string), `dueDate` tĩnh | Thêm `approverType: 'rule'`, `rulesSelectApprover`, `stepJumpRules`, `slaMode: 'rule-based'` + `slaRules` dùng `expr-eval` (FE+BE); `StepJumpSetting.jumpSetting_returned` đổi `string` → `string[]`; `updateStepJump` bỏ fallback đọc `jumpSetting_approved`/`returned` cũ | `[V4]` | **Cao** |
| Tách 3 khóa notification workflow | ĐỔI | `allowNotifyPeopleOrGroup`, `withPeopleOrGroup`, `approversOfFollowingSteps`, 5 bộ lọc `without*` | Bỏ 3 khóa chung, tách thành 11 khóa theo từng sự kiện; bỏ 5 bộ lọc `without*` khỏi `allowNotifyApprovers`; `startWorkflow` đòi thêm AppSetting `RFA_CAN_SEND_SHARE_MAIL` | `[V4]` | **Cao** |
| Gộp API quy trình Task 118030 (`shareOutside`, `requestTaskAttachments`) | MẤT Ở BE | `098050283b`: gộp `updateReferrersAndNotify` + `requestTaskAttachments` vào action workflow | FE `00.RFADetail` đã gộp `startWorkflow` (nhưng `ActionBar`/`StampModal`/`Mobile` vẫn gọi lẻ); **BE v4 bỏ khỏi Joi validation & không gọi `updateReferrersAndNotify`** | `[DOJI]` `098050283b` | **Cao** |
| Ủy quyền (`workflow-delegation`) | ĐỔI + BUG | BE lọc `checkForType \|\| checkForSetting` (có bug khi chỉ set 1 tiêu chí); FE cho user thường tự tạo | BE đổi thành `&&` (đổi ngữ nghĩa OR→AND khi set cả 2); **FE v4 có bug chặn 100% user không có quyền `CanDelegation` tự tạo/sửa ủy quyền** + `catch` thiếu `return` | `[V4]` | **Cao** |
| Drift `workflow-permission` & `start/:id` | BUG | `services/workflow-permission` 1 bản | 236 file chuyển sang `backend-core-entity` nhưng bản cũ ở `backend-rfa` vẫn còn và lệch 3 file lõi; `WorkflowActionsController.start/:id` viết `return new C403Exception` thay vì `throw` | `[V4]` | **Cao** |
| Chọn toàn bộ user trong nhóm (`05f0a95967`) | ĐÃ CÓ | Đọc AppSetting `SHOW_BTN_IN_SUGGESTION_GROUP_PEOPLE_PICKER` | Đã có `canSelectAllUsersInGroup` ở v4 nhưng bỏ check AppSetting (nút luôn hiện khi `multiple && !type`) | `[DOJI]` `05f0a95967` | **Thấp** |

---

## D3. Phiếu RFA, Chi tiết, Danh sách, Tìm kiếm, Mobile & Phiếu liên kết
*Nguồn: `c15a`, `c20`, `c21`, `c32`, `c43`, `c44`, `c48`, `c49`, `c51`, `c52`, `c54`, `c55`, `c71`, `verify-be-highrisk`, `verify-fe-highrisk`*

| Thay đổi | Loại | Doji v35 | v4 (`v2.0.16`) | Nhãn | Rủi ro |
|---|---|---|---|---|---|
| **`MyRequestsType.AllRequest` IDOR** | BUG BẢO MẬT | Lọc theo `queryByPermissions` + `viewers` | **Bỏ qua `queryByPermissions`** và lọc sai field `{ viewer: { $ne } }` → mọi user gọi `POST /getMyRequests` đọc được toàn bộ phiếu trong DB | `[V4]` | **Critical** |
| `01.rfa-detail-new` thay `01.rfa-detail` | ĐỔI | `01.rfa-detail` | Đổi tên thư mục sang `01.rfa-detail-new` (không chạy song song theo cờ); thêm cơ chế `isAdminRFA` (`AdminRFA` / `groupAdmin`) override quyền bước workflow | `[V4]` | **Cao** |
| Chuỗi phiếu liên kết `idsRelatedItems` & `autoCreate` | MẤT Ở V4 | `idsRelatedItems` (#92935), `related-item` trả `status` (#92430), khóa xóa khi `autoCreate` (`43d365a01e`/`39dc4fd426`) | Thiếu hoàn toàn `idsRelatedItems`, thiếu `status` ở `related-item.service.ts`, mất khóa xóa `autoCreate` ở `Group.tsx` *(riêng nút tạo phiếu từ phiếu đã duyệt #92281 đã có sẵn ở v4)* | `[DOJI]` `c99d175a36`, `569fc834cb`, `43d365a01e` | **Cao** |
| `generateCode` & `collation: vi` & `hasNext` | ĐỔI + BUG | `[region]` dùng `regionCode`; `collation: vi`; `hasNext` có `lookupFirst` | `[region]` đổi sang **`otherCode`**; bỏ `collation: vi` ở `request.dal.ts` (sót 1 chỗ); `hasNext` mất `lookupFirst`; `Processed`/`Processing` dựa vào `processedBy`/`currentHandler` (cần backfill) | `[V4]` | **Cao** |
| Danh sách & Định dạng ngày/số tiền | MẤT FIX | Task 113900 dùng `colConfig.format`; chuỗi fix số tiền/thập phân `680f3c1196..e347ff29a3` | `01.RFAList.tsx` đọc `colConfig.formatDate` (lệch `format`, `01.SearchList.tsx` thiếu hẳn); thiếu chuỗi fix số tiền thập phân Doji | `[DOJI]` `8996e03b5c`, `680f3c1196..` | **Cao** |
| Mobile (`03.rfa-mobile-detail`) | MẤT TÍNH NĂNG | Có Recall (`8d5eb21901`) và `DigitalSignModal` | Mất hoàn toàn Recall và `embeddedSign`/`DigitalSignModal` (chỉ còn `DigitalSigningCard` + `stampModal`) | `[DOJI]` `8d5eb21901` vs `[V4]` | **Cao** |
| `POST /requests/clone-request` | BREAKING DTO | Payload cũ | Bắt buộc thêm object `options` (`newTitle`, `cloneFiles`, `cloneWorkflow`) | `[V4]` | **TB** |

---

## D4. Ký số (CMC / VNPay / Internal) & In chữ ký
*Nguồn: `c03`, `c07`, `c08`, `c29`, `c34`, `c43`, `c44`, `c63`, `c64`, `c74`, `a04`*

| Thay đổi | Loại | Doji v35 | v4 (`v2.0.16`) | Nhãn | Rủi ro |
|---|---|---|---|---|---|
| Kiến trúc ký số 3 nhà cung cấp | VIẾT LẠI | Chỉ CMC + `DigitalSignModal`; `12.signature` có tạo/xóa chữ ký + check `HISTORY_SIGN_REGISTRATION_FORM` | 3 loại (`CMC`, `VNPay`, `Internal`), thay bằng `UpdatePositionDocumentSign` / `UpdatePositionDigitalSignModal`; bỏ tạo/xóa chữ ký ở `12.signature`, chuyển sang quản lý ảnh theo `DigiSignAccountEntity`; `SignPicker` bắt buộc `typeSignDigital` | `[V4]` | **Cao** |
| In chữ ký theo tên bước (`91809`) | MẤT Ở V4 | FE v35 đọc `EXPORT_EFORM_MERGE_FIELD_CONFIG` | Không còn tham chiếu nào trong toàn bộ 7 repo v4 → **cần port** nếu Doji dùng | `[DOJI]` `91809` | **Cao** |
| Env RabbitMQ ký số | ĐỔI | `DIGI_SIGN_EXCHANGE` mặc định `'digisign'` | Mặc định **rỗng** (ném lỗi `Missing RabbitMQ exchange` nếu thiếu); bắt buộc pod `rfa-jobs` riêng với `IS_DIGISIGN_JOB=YES`, `API_ESIGN_SERVER_CMC` | `[V4]` | **Cao** |

---

## D5. Đính kèm, Lưu trữ (SharePoint / MinIO / Azure) & Preview/OnlyOffice
*Nguồn: `c03`, `c07`, `c08`, `c27`, `c34`, `verify-fe-highrisk`*

| Thay đổi | Loại | Doji v35 | v4 (`v2.0.16`) | Nhãn | Rủi ro |
|---|---|---|---|---|---|
| Đa backend lưu trữ & Preview mới | VIẾT LẠI | Chủ yếu SharePoint (`useBackendService`) | Bỏ `useBackendService`, bắt buộc `appName`, hỗ trợ 9 backend (SP/MinIO/Azure Blob/Azure File) + 4 engine preview (OnlyOffice/WOPI/SP/PDF Range 206); bắt buộc seed **16 AppSetting mới** (`TYPE_UPLOAD`, `TYPE_PREVIEW`, `SP_URL`, `API_ONLY_OFFICE`...) — thiếu là tắt hẳn upload/preview | `[V4]` | **Cao** |
| Cảnh báo file không hỗ trợ preview | ĐÃ ĐỔI KIẾN TRÚC | 4 commit Doji (`117564`, `118214`) dùng `preview-support.ts` | v4 có `<PreviewUnavailable />` cho OnlyOffice nhưng không chặn trước toàn bộ extension như Doji — cần test với định dạng Doji hay dùng | `[DOJI]` `e67a9d3fca..` vs `[V4]` | **TB** |
| Trao đổi (`comment`) | ĐỔI + MẤT FIX | Doji `a6aa15016a` (#91985) truyền `setLoading` | v4 mất `setLoading`, bắt buộc `appName` và đổi `requiredContent = true` | `[DOJI]` `a6aa15016a` vs `[V4]` | **TB** |

---

## D6. Thông báo, Email, Realtime (RabbitMQ) & Jobs nền (`rfa-jobs`, `core-jobs`)
*Nguồn: `c05`, `c08`, `c09`, `c10`, `c11`, `c24`, `c25`, `c31`, `c66`, `verify-be-highrisk`*

| Thay đổi | Loại | Doji v35 | v4 (`v2.0.16`) | Nhãn | Rủi ro |
|---|---|---|---|---|---|
| Action & mẫu mail thu hồi | ĐỔI TÊN | `HAS_RECALL_TASK` / mẫu mail `TASK_RECALL` | `HAS_REVOKE_TASK` / mẫu mail `TASK_REVOKE` → cần `updateMany` DB + clone mẫu mail | `[DOJI]` `8d38c20284` vs `[V4]` | **Cao** |
| Tắt nhận email (`disableSendEmail`) | MẤT Ở V4 | Checkbox `disableSendEmail` trong `NotificationLimitsModal` (Task 90732) | Bỏ hoàn toàn ở FE và BE entity/validation | `[DOJI]` `a6410368ff` | **TB** |
| Realtime socket → RabbitMQ | ĐỔI HẠ TẦNG | `socket.io-client` | `notification.service.ts` publish RabbitMQ (`socketIoExchange`/`socketIoRoutingKey`) + đổi cờ `ENABLE_WEB_SOCKET` → `ENABLED_REALTIME_SOCKET` | `[V4]` | **Cao** |
| `rfa-jobs` chuyển từ Cron T2–T6 sang `WorkShift` | ĐỔI LOGIC | Cron cố định T2–T6; `OverDueMail` tính theo ngày (`*_BEFORE_DAYS`); nhắc việc lúc 15h | Kiểm tra bản ghi `WorkShift` ngày hôm nay (thiếu là **tắt 100% mail nhắc việc**); đổi sang `*_BEFORE_HOURS`; đổi giờ nhắc mặc định 15h → 7h | `[V4]` | **Cao** |
| Bug cron & email v4 | BUG | Không có | `MonthlySuppliesReminder` cron `* 6 * * *` (spam **60 mail/ngày**); `UpdateUserHandleRequest` comment mất cờ bật/tắt (quét toàn DB 22h); `email.service.ts` lỗi `value \|\| showNotAvailable ? 'Không có' : ''` và `[approver_action_name]` đọc `oldTask` | `[V4]` | **Cao** |

---

## D7. Quản trị hệ thống, CCTC, User/Group/Role (`frontend-admin` & `06.setting`)
*Nguồn: `a01..a05`, `c03`, `c04`, `c06`, `c10`, `c11`, `c60`, `c62..c70`, `verify-fe-admin-core`, `verify-be-highrisk`, `verify-fe-highrisk`*

| Thay đổi | Loại | Doji v35 | v4 (`v2.0.16`) | Nhãn | Rủi ro |
|---|---|---|---|---|---|
| Chuyển CCTC/User/Nhóm sang `frontend-admin` | ĐỔI | Nằm trong RFA `/settings/*` | Chuyển sang `/admin/*` (cần quyền `AccessAdminPage` — đã có trong màn Phân quyền RFA v4; riêng sửa Phòng ban BE bắt `checkSystemAdmin()`) | `[V4]` | **Cao** |
| Thêm nhanh user AD `syncStatus='draft'` (92488) | MẤT Ở V4 | `670a2fddc4`: thêm user draft từ CCTC | Bỏ hoàn toàn khỏi `frontend-admin`, `frontend-core` và BE core v4 | `[DOJI]` `670a2fddc4` | **Cao** |
| Đổi phòng ban cha đánh lại toàn bộ mã con | ĐỔI | Giữ đuôi mã phòng ban con + đồng bộ `departmentInfo` | `updateDepartmentRecursion` đánh lại toàn bộ `newCode.ORG...`, không đồng bộ `departmentInfo` kiêm nhiệm, sót `managers` | `[DOJI]` `f74e8c2710` vs `[V4]` | **Cao** |
| Lệch header Excel export ↔ import & `ListingConfig` | BUG/ĐỔI | Đồng nhất | Lệch header export vs import ở Phòng ban, Nhóm, User và `16.app-settings` (thêm `dataType`); lệch `pathName` `ListingConfig` (`/admin/*` vs `/settings/*`) | `[V4]` | **Cao** |
| `07.document-template` bỏ `PublishingStatus` & xóa cứng | BREAKING | Có `DRAFT`/`ARCHIVED`, xóa mềm | Dữ liệu `ARCHIVED`/`DRAFT` cũ (`deleted != true`) hiện như đang hoạt động; nút Xóa xóa vĩnh viễn | `[V4]` | **Cao** |
| Bug `activeRequestCategories` & `presentationCode` & `AppSettingsDetail` | BUG | Không có | BE `activeRequestCategories` copy-paste nhầm set `deleted: true` cho toàn bộ `RequestTypeEntity` con; FE `01.RequestTypeDetail.tsx:610` đảo điều kiện `presentationCode`; `02.AppSettingsDetail` `finally` luôn đóng modal khi trùng key | `[V4]` | **Cao** |

---

## D8. Báo cáo, Dashboard & Async Export (.NET Core)
*Nguồn: `c19`, `c56`, `c57`, `c59`*

| Thay đổi | Loại | Doji v35 | v4 (`v2.0.16`) | Nhãn | Rủi ro |
|---|---|---|---|---|---|
| Async Export Excel qua `.NET Core /ReportExport` | ĐỔI KIẾN TRÚC | Xuất trực tiếp ở FE (`xlsx`) hoặc BE Node | Đẩy `mongoUri` + `MAIL_CONFIG` giải mã sang `.NET Core /ReportExport` (`report-export.helper.ts`, `fa-control-sheet`) → cần nâng `.NET Core` tương ứng + seed `REPORT_EXPORT_SP_FOLDER` + 2 template mail | `[V4]` | **Cao** |
| Dashboard RFA | ĐỔI | Cờ `OLD_DASHBOARD_RFA` | Đổi sang `DASHBOARD_RFA_VERSION`; bản mới ẩn `CheckerReportCard` và `waitingForCancellation` | `[V4]` | **TB** |
| 3 bảng báo cáo đồng bộ mới (KPI, Công tác, Xác nhận công) | THÊM | Không có | Thêm entity + job đồng bộ; cần seed `KPI_EVALUATION_CATEGORY_CODE`, `BUSINESS_TRIP_CATEGORY_CODE` nếu dùng | `[V4]` | **Thấp** |

---

## D9. Nghiệp vụ mở rộng trong RFA (Đặt xe, Phòng họp, Bàn giao, Nghỉ phép, Hỗ trợ VP, VPP)
*Nguồn: `c15a`, `c17`, `c18`, `c70`, `c71`, `c75`, `c76`, `c77`, `verify-fe-highrisk`*

| Thay đổi | Loại | Doji v35 | v4 (`v2.0.16`) | Nhãn | Rủi ro |
|---|---|---|---|---|---|
| `hand-over` breaking schema | BREAKING | `from` (`Principal`), `title`, `to` | `from` (`User`), `reason` bắt buộc, bỏ `title`/`to` chuyển sang `hand-over-history` có `category` bắt buộc; BE siết `@Permissions` | `[V4]` | **Cao** |
| `car` breaking schema & crash FE | BREAKING + BUG | `driver` (string), `tel`, `email` | Tách `DriverEntity` (`ObjectId`); `CarList.tsx:256` đọc `record.driver.fullName` không `?.` → **crash nếu data cũ chưa migrate**; `car.service.ts` vẫn regex trên field cũ; `BookingReport` trống nếu thiếu `ENABLE_REPORTS_CAR_BOOKING` | `[V4]` | **Cao** |
| `meeting-room` | ĐỔI | Hardcode `Registered`; đọc `record.additional`; upload ảnh SP | Đổi sang `CUSTOM_STATUS_VALIDATE_ROOM` & `FORM_TEMPLATE_MEETING_ID`; báo cáo đọc `record.eForm[0]`; đổi upload ảnh sang `fileService` | `[V4]` | **TB** |
| `on-leave`, `office-support`, `stationarylist`, `search-for-pm` | THÊM/ĐỔI | Một phần hoặc chưa có | Module mở rộng mới của v4 (lưu ý `50.dms` nằm ngoài phạm vi RFA) | `[V4]` | **Thấp** |

---

## Mục A. Danh sách tổng hợp `[DOJI]` cần PORT (đã kiểm chứng)

| # | Hạng mục `[DOJI]` | Commit / Ticket | Trạng thái ở v4 | Quyết định khuyến nghị |
|---|---|---|---|---|
| P1 | Chặn thu hồi khi có `pingpongTasks` + hiển thị `actDescription` từ `RECALL_TASK` ở WorkflowStage + Recall trên Mobile | `1da2aea581` (#97649), `892a446c50` (#97311), `8d5eb21901` | **Thiếu** (v4 đổi thành Revoke, bỏ `RFA_SHOW_RECALL_BUTTON`) | **PORT** phần chặn `pingpongTasks` vào `RFARevokeModal` + `WorkflowStage`; hỏi PM về Mobile |
| P2 | Chuỗi phiếu liên kết `idsRelatedItems` + `related-item` trả `status` + khóa xóa khi `autoCreate` | `c99d175a36`/`1256282e05` (#92935), `569fc834cb` (#92430), `43d365a01e`/`39dc4fd426` | **Thiếu** | **PORT** (3 file BE/FE nhỏ, độc lập) |
| P3 | In chữ ký theo tên bước (`EXPORT_EFORM_MERGE_FIELD_CONFIG`) | #91809, #91358 | **Thiếu** | **PORT** logic in nếu PM xác nhận Doji đang dùng |
| P4 | Gộp API `updateReferrersAndNotify` & `requestTaskAttachments` trong workflow action | `098050283b` (Task #118030) | **Thiếu ở BE** (FE đã gộp 1 phần) | **PORT** hoặc đồng bộ lại hợp đồng FE↔BE |
| P5 | Thêm nhanh user AD `syncStatus='draft'` từ CCTC & giữ đuôi mã phòng ban con khi đổi cha | `670a2fddc4` (#92488), `f74e8c2710` | **Thiếu** (v4 chuyển sang `frontend-admin` & đánh lại mã con) | **Hỏi PM** — nếu dùng quy trình AD draft thì PORT vào `frontend-admin` + `backend-core` |
| P6 | `colConfig.format` (fallback cho `formatDate`) màn Mua sắm & Search + chuỗi định dạng số tiền thập phân | `8996e03b5c` (#113900), `680f3c1196..e347ff29a3` | **Lệch / Thiếu** | **PORT** fallback `formatDate \|\| format` + chuỗi số tiền thập phân |
| P7 | Tắt nhận mail `disableSendEmail` + `setLoading` khi đăng comment | `a6410368ff` (#90732), `a6aa15016a` (#91985) | **Thiếu** | **PORT** nếu PM giữ tính năng |
| P8 | `updateStepJump` fallback `jumpSetting_approved`/`returned` cũ | `3b6facc8f3` | **Thiếu** | **Kiểm dữ liệu** workflow Doji trước khi quyết định port hay migrate sang `stepJumpRules` |
| P9 | Rà soát 2 commit BE Core 2026 mới thấy (`0c69b364c` `principal.dal.ts`, `fb7dfe5c33` Bug #104127) | `0c69b364c`, `fb7dfe5c33` | **Chưa kiểm chi tiết diff** | Đọc diff trước khi khóa nhánh port |

*(Đã xác nhận **ĐÃ CÓ ở v4, KHÔNG cần port**: nút tạo phiếu từ phiếu đã duyệt `#92281`, chọn toàn bộ user trong nhóm `05f0a95967`, chống race condition `#97275`, `Bug #117452`, `Task #118030` phần FE `00.RFADetail`, 5 commit `department-service.ts`, `Avatar`/`DepartmentPicker`, `REMOVE_APPROVE`.)*

---

## Mục B. Danh sách Bảo mật & Bug của v4 (`v2.0.16`) bắt buộc vá TRƯỚC go-live (đã xác minh 100%)

| # | Mức | Vị trí (`file:dòng`) | Mô tả lỗi đã xác minh |
|---|---|---|---|
| B1 | **Critical** | `backend-rfa/.../request.dal.ts` (`MyRequestsType.AllRequest`) | **IDOR**: bỏ qua `queryByPermissions`, dùng sai field `{ viewer: { $ne } }` (đúng là `viewers`) → mọi user đọc được toàn bộ phiếu trong DB |
| B2 | **Critical** | `backend-core/libs/00.core/src/controllers/index.ts:62` (và `ngo-backend/.../index.ts:32`) | **RCE / DB Wipe**: `DBController` (`@Public()`) chạy `mongorestore --drop` (command injection qua `:id`) & `mongodump` đang **MOUNT ACTIVE** ở cả v35 lẫn v4 `backend-core` → **xóa/gỡ mount ngay** |
| B3 | **High** | `backend-rfa/.../integration-request.controller.ts` | `@Public() POST /integration-request/sync` hardcode & `console.log` secretKey; ngoài ra `AuthService.login` log mật khẩu |
| B4 | **High** | `backend-rfa/.../request-category.service.ts` (`activeRequestCategories`) | Copy-paste nhầm set `deleted: true` (soft-delete) cho toàn bộ `RequestTypeEntity` con khi kích hoạt lại danh mục |
| B5 | **High** | `frontend-rfa/.../04.workflow-delegation/02.WorkflowDelegationDetail.tsx:234-245,296-301` | Pre-check `!rawValue.originalApprover` chặn **100% user thường không có `CanDelegation`** tự tạo/sửa ủy quyền; nhánh `catch` quên `return` nên báo thành công và đóng modal |
| B6 | **High** | `backend-rfa/.../workflow-actions.controller.ts` (`start/:id`) | Viết `return new C403Exception(...)` thay vì `throw`, trả HTTP 200 kèm object lỗi |
| B7 | **High** | `backend-rfa/.../email.service.ts` (`sendEmailUploadDataRoom` & `oldTask`) | Lỗi ưu tiên toán tử `value \|\| showNotAvailable ? 'Không có' : ''` ghi đè mọi giá trị thành `'Không có'`; `[approver_action_name]` đọc `oldTask` dễ rỗng |
| B8 | **High** | `backend-rfa/jobs/rfa-jobs/...` (`MonthlySuppliesReminder`, `UpdateUserHandleRequest`) | Cron mặc định `* 6 * * *` spam **60 mail/ngày**; `UpdateUserHandleRequest` bị comment cờ bật/tắt (quét toàn DB lúc 22h) |
| B9 | **High** | `frontend-rfa/.../12.request-type/06.RequestTypeDetail/01.RequestTypeDetail.tsx:610` | Bug đảo điều kiện `if (newFormData?.presentationCode)` (thiếu `!`) luôn ép `allowChangePresentationCode = false` khi tạo mới |
| B10 | **High** | `frontend-rfa/.../14.carbooking/.../CarList.tsx:256` | Đọc `record.driver.fullName` không optional chaining `?.` → crash UI nếu có bản ghi chưa migrate `DriverEntity` |
| B11 | **Medium** | `frontend-rfa/.../16.app-settings/02.AppSettingsDetail.tsx:199-206` | `finally` luôn gọi `closeModal()` làm mất dữ liệu đang nhập khi trùng khóa |
| B12 | **Medium** | `frontend-rfa/.../08.workflow-config/00.condition/{01.ApproverRuleDetail.tsx, condition-func.ts}` | Lệch chỉ số `filteredOperators` khi save; dùng `.find()` cho toán tử `BETWEEN` |
| B13 | **Medium** | `backend-rfa/.../request.dal.ts` (`hasNext`) | Bỏ `lookupFirst` gây sai `hasNext` khi lọc theo eForm/xe/phòng họp |
| B14 | **Medium** | `backend-core-lib/.../seeds/db.seed.ts` | Đẩy collection vào `existedCollections` trước khi kiểm tra `!existedCollections.includes(...)` nên không bao giờ chèn dữ liệu seed trên DB mới |
