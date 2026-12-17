# Kế hoạch tổng thể: Nâng cấp khách hàng Doji (v35) lên bản chuẩn v4 (`v2.0.16`), áp dụng AI-deliver & Tự động hóa kiểm thử

> **Cơ sở dữ liệu:** Xây dựng trên toàn bộ **82 báo cáo đọc sâu & phản biện chéo bằng code thật** trong `report/deep/` (`a01..a05`, `c01..c77`, `verify-be-highrisk.md`, `verify-fe-highrisk.md`, `verify-fe-admin-core.md`, `SUMMARY-DOMAINS.md`).
> **Phạm vi:** App **RFA** của Doji (`ngo-backend`/`ngo-frontend` nhánh `deploy/doji`) đối chiếu với **v4 `v2.0.16`** (`backend-rfa`, `frontend-rfa`, 4 repo lõi `backend-core*`/`frontend-core` và 3 màn quản trị chuyển sang `frontend-admin`). Không bao gồm AM/TMS, DMS, TVTL/ECM, Intranet, Dataroom.
> **Mức tin cậy:** 100% dựa trên đọc code và lịch sử git (từ mốc `2024-10-08` đến tháng 12/2026), chưa chạy build hay staging DB thật.

---

## Tổng quan kiến trúc giải bài toán

```mermaid
flowchart TD
    A["Phân tích vênh từng chức năng<br/>Doji (v35) vs Chuẩn (v4 v2.0.16)"] --> B1["1.1 Có ở KH, KHÔNG có ở v4<br/>Check KH khác & conflict → Upstream hoặc Flag DOJI_*"]
    A --> B2["1.2 Có ở v4, KHÔNG có ở KH<br/>Log test với config Doji + Báo PM chốt bật/tắt"]
    A --> B3["1.3 KH và v4 CONFLICT<br/>Thiết kế phương án CẤU HÌNH ĐƯỢC (AppSetting/Fallback)"]

    A -. Song song .-> S1["Luồng song song A: Áp dụng AI-deliver cho v4<br/>(SRS → Plan → Code theo Flag → AI Review → Test → Release)"]
    A -. Song song .-> S2["Luồng song song B: Nâng cấp Auto-Test<br/>(Unit Jest + API Golden-Diff + Migration Check + E2E)"]

    B1 & B2 & B3 --> M["Merge / Port & Cấu hình hóa lên nhánh doji/v2.0.16"]
    S1 & S2 --> M
    M --> T["Kiểm thử 4 vòng sau merge<br/>(Build → Golden-Diff → Ma trận 3 nhóm → UAT)"]
    T --> MIG["Migrate DB + Seed Config + Cutover & Rollback"]
```

---

## Phần 1. Phân tích vênh chi tiết từng chức năng (Doji v35 vs v4 `v2.0.16`)

### 1.1. Có ở KH (Doji), KHÔNG có ở bản mới (v4)

*Nguyên tắc xử lý: Kiểm tra xem các KH khác có dùng không và có conflict không → Nếu dùng chung được và không conflict thì **đưa thẳng lên v4 (upstream)**; nếu chỉ đặc thù Doji thì **để lớp tùy biến bật/tắt bằng AppSetting `DOJI_*` (mặc định tắt)**.*

| # | Chức năng cụ thể ở Doji | Commit / Ticket & vị trí | KH khác có không / Có conflict không? | Phương án xử lý khuyến nghị |
|---|---|---|---|---|
| 1 | **Chặn thu hồi khi có tác vụ `pingpongTasks` & hiển thị mô tả `RECALL_TASK` trên sơ đồ quy trình** | `1da2aea581` (#97649) ở `RFARevokeModal`, `892a446c50` (#97311) ở `09.workflow-stage/99.WorkflowStage.tsx` | **Dùng chung được**, không conflict với v4 (chỉ bổ sung điều kiện chặn giống `supportTasks`) | **Đưa lên v4 (Upstream)** — sửa trực tiếp vào luồng Revoke của v4 |
| 2 | **Thu hồi (Recall) trên giao diện Mobile** | `8d5eb21901`, `1513dd1254` ở `03.rfa-mobile-detail` | Chưa rõ KH khác có bật Mobile không; không conflict nếu dùng quyền `runningRevokeCurrentTaskMode` của v4 | **Hỏi PM:** nếu Doji dùng Mobile thì đưa lên v4 theo cơ chế Revoke mới |
| 3 | **Chuỗi phiếu liên kết tổ tiên (`idsRelatedItems`), trả `status` ở `related-item`, khóa xóa khi `autoCreate`** | `c99d175a36`/`1256282e05` (#92935), `569fc834cb` (#92430), `43d365a01e`/`39dc4fd426` (`request.service.ts`, `related-item.service.ts`, `Group.tsx`) | **Dùng chung được** (field bổ sung `idsRelatedItems` không đụng `relatedItems` hiện có; khóa xóa `autoCreate` tránh xóa nhầm) | **Đưa lên v4 (Upstream)** hoặc bọc cờ `ENABLE_RELATED_CHAIN_LOCK` nếu KH khác cho phép xóa phiếu `autoCreate` |
| 4 | **In chữ ký theo tên bước (`EXPORT_EFORM_MERGE_FIELD_CONFIG`)** | #91809, #91358 (`request-service.ts:1068` FE v35; v4 không còn tham chiếu) | Có thể dùng chung nếu cấu hình qua AppSetting (mặc định rỗng thì không chạy) | **Đưa lên v4 qua AppSetting** `EXPORT_EFORM_MERGE_FIELD_CONFIG` (không cấu hình = hành vi chuẩn v4) |
| 5 | **Gộp API `updateReferrersAndNotify` & `requestTaskAttachments` trong workflow action** | `098050283b` (Task #118030) ở `WorkflowActionsController`, `request.service.ts` (FE v4 đã gộp 1 phần ở `00.RFADetail` nhưng BE v4 bỏ khỏi Joi validation) | Không conflict nếu để `shareOutside` & `requestTaskAttachments` là **optional** trong Joi schema | **Đưa lên v4 (Upstream)** + đồng bộ lại `ActionBar`, `StampModal`, `Mobile` cho thống nhất 1 hợp đồng API |
| 6 | **Thêm nhanh user AD trạng thái `syncStatus='draft'` từ màn CCTC** | `670a2fddc4` (Ticket #92488) ở `01.org-chart`, `user.entity.ts`, `UserDetail` (v4 bỏ hoàn toàn khi tách `frontend-admin`) | Đặc thù quy trình đồng bộ AD của Doji; dễ conflict với luồng tạo user chuẩn của `frontend-admin` | **Hỏi PM** → nếu giữ, tách thành **lớp tùy biến `DOJI_ENABLE_QUICK_DRAFT_USER`** trong `frontend-admin` + `backend-core` |
| 7 | **Tùy chọn "Không nhận thông báo email" (`disableSendEmail`)** | `a6410368ff`, `b8cb802f5e` (#90732) ở `NotificationLimitsModal.tsx`, `user.entity.ts` | Dùng chung được (checkbox mặc định `false`, chỉ set khung giờ chặn mail cả ngày) | **Đưa lên v4 qua AppSetting** `ENABLE_USER_DISABLE_EMAIL_OPTION` |
| 8 | **Truyền `setLoading` ra ngoài khi đăng trao đổi (comment)** | `a6aa15016a` (#91985) ở `fe/core/src/components/comment/*` | Dùng chung được (optional prop `setLoading?`), không conflict | **Đưa lên v4 (Upstream)** |
| 9 | **Chuỗi fix định dạng số tiền/thập phân VN** | `680f3c1196..e347ff29a3` *(lưu ý: không port lẻ `fd7e415e17` vì đã bị `4bf9b1313e` gỡ do lỗi Enter mất số)* | Cần kiểm tra KH khác có dùng định dạng số quốc tế không | **Hỏi PM** → nếu khác giữa các KH thì cấu hình theo `NUMBER_FORMAT_LOCALE` |
| 10 | **Tự động đăng xuất khi không thao tác (`ENABLE_AUTO_LOGOUT` / `TIME_AUTO_LOGOUT`)** | `main/App.tsx` ở v35 (`frontend-admin` v4 vẫn giữ, nhưng `frontend-rfa/main/App.tsx` đã xóa) | Dùng chung được (đã có sẵn AppSetting bật/tắt!) | **Khôi phục lên v4 (Upstream)** trong `frontend-rfa/02.apps/01.main/src/app/App.tsx` |
| 11 | **2 commit BE Core 2026 mới phát hiện** | `0c69b364c` (`principal.dal.ts`), `fb7dfe5c33` (Bug #104127) | Cần đọc diff chi tiết trước khi phân loại | Kiểm tra diff ở đầu Giai đoạn 2 rồi phân loại như trên |

*(Ghi chú: Đã xác minh **ĐÃ CÓ SẴN ở v4, không cần port**: nút tạo phiếu từ phiếu đã duyệt `#92281`, chọn toàn bộ user trong nhóm `05f0a95967`, chống race condition khi duyệt `#97275`, `Bug #117452`, 5 commit `department-service.ts`, `Avatar`/`DepartmentPicker`, `REMOVE_APPROVE`.)*

---

### 1.2. Có ở bản mới (v4), KHÔNG có ở KH (Doji)

*Nguyên tắc xử lý: **Log toàn bộ để test với cấu hình hiện tại của Doji** (đặc biệt các mục thiếu seed sẽ hỏng im lặng hoặc tự chạy ngoài ý muốn) và **gửi bảng này cho PM quyết định bật/tắt**.*

| # | Chức năng mới ở v4 | Tác động khi nâng Doji | Log cần test với config của Doji | Cần PM xác nhận |
|---|---|---|---|---|
| 1 | **Rule Engine quy trình** (chọn người theo rule `rulesSelectApprover`, nhảy bước `stepJumpRules`, SLA theo rule `slaRules` dùng `expr-eval`, `COPY_STEP`) | Quy trình cũ của Doji mặc định `approverType: 'fixed'`, nhưng nếu mở sửa và lưu lại cần test không làm mất cấu hình cũ | Seed `FIELDS_RULE_WORKFLOW`, `ENABLE_CONFIG_CHECKBOX_VALIDATE_ACTION`, `ENABLE_ECM_SETTINGS=false`; test mở-lưu lại workflow thật của Doji | PM có muốn bật Rule Engine cho Doji không? |
| 2 | **Kiến trúc lưu trữ đa backend (9 storage: SP/MinIO/Azure) & 4 engine Preview (OnlyOffice/WOPI/SP/PDF Range 206)** | **Bắt buộc cấu hình:** thiếu 16 AppSetting mới sẽ **tắt hẳn upload & preview** | Test upload/download/preview với bộ 16 AppSetting (`TYPE_UPLOAD`, `TYPE_PREVIEW` theo `appName`, `SP_URL`, `API_ONLY_OFFICE`...) đúng hạ tầng Doji | Chốt Doji dùng SharePoint, MinIO hay Azure? Có dùng OnlyOffice không? |
| 3 | **Ký số 3 nhà cung cấp (CMC / VNPay / Internal)** & `UpdatePositionDigitalSignModal` | Thay thế hoàn toàn `DigitalSignModal` cũ; `DIGI_SIGN_EXCHANGE` ở v4 mặc định **rỗng** (ném lỗi nếu thiếu) | Test ký CMC thật trên staging với `DIGI_SIGN_EXCHANGE`, `DIGI_SIGN_QUEUE`, `IS_DIGISIGN_JOB=YES`, `API_ESIGN_SERVER_CMC`; tắt `ENABLE_VNPAY_ACCOUNT`, `ENABLE_INTERNAL_ACCOUNT` nếu không dùng | Xác nhận Doji chỉ dùng CMC hay có dùng thêm VNPay/Internal? |
| 4 | **Tách kiến trúc 2 API (`core:28290`, `rfa:28291`), 2 pod `rfa-jobs`, và tách app `frontend-admin`** | Proxy/Traefik cũ trỏ cổng 26293 hỏng; 3 màn CCTC/Nhóm/User chuyển sang `/admin/*` | Test gọi chéo `BACKEND_API_CORE`/`BACKEND_API_RFA`, CORS (`x-session-id`, `fx-authorization-type`), `ADMIN_URLS`, quyền `AccessAdminPage` | Xác nhận hạ tầng Doji sẵn sàng chạy tách service + app Admin |
| 5 | **Cơ chế `isAdminRFA` / `groupAdmin` override quyền bước workflow** | User có quyền `AdminRFA` hoặc `groupAdmin` trên `RequestCategory` được sửa phiếu & vượt quyền bước | Test toàn bộ role của Doji đảm bảo không ai bị cấp nhầm `AdminRFA`/`groupAdmin` | PM rà soát lại danh sách role được gán `AdminRFA` |
| 6 | **Đăng nhập một phiên (`SINGLE_SESSION_ENABLED`)** | Nếu bật, đăng nhập mới sẽ đá phiên cũ (mã lỗi `60001`/`60002`) | Test hành vi đăng nhập 2 thiết bị / hết phiên với giá trị cờ đã chốt | PM chốt bật hay tắt `SINGLE_SESSION_ENABLED`? |
| 7 | **Realtime qua RabbitMQ (`ENABLED_REALTIME_SOCKET`)** | Thay `socket.io-client` bằng publish RabbitMQ (`socketIoExchange`/`socketIoRoutingKey`) | Test nhận thông báo realtime khi duyệt/trình phiếu với RabbitMQ của Doji | Xác nhận hạ tầng RabbitMQ của Doji |
| 8 | **Async Export Excel qua `.NET Core /ReportExport`** (FA Control Sheet & các báo cáo lớn) | BE Node đẩy `mongoUri` + `MAIL_CONFIG` sang `.NET Core /ReportExport`; thiếu service mới sẽ lỗi xuất Excel | Test xuất Excel FA Control Sheet với `.NET Core` bản mới + seed `REPORT_EXPORT_SP_FOLDER` + 2 template mail | Xác nhận kế hoạch nâng đồng bộ `.NET Core` |
| 9 | **Các module & màn hình mới trong RFA** (`02.todoForPm`, `02.rfa-listing-for-pm`, `18.search-for-pm`, `on-leave`, `office-support`, `stationarylist`, 3 báo cáo KPI/Công tác/Xác nhận công, `ExportSetting`) | Nhiều màn/job mới tự hiển thị hoặc cron mặc định tự chạy nếu không cấu hình | Test menu sidebar, quyền ẩn/hiện, kiểm tra `CRON_*` để tránh job mới chạy ngoài ý muốn | PM chốt ẩn/bật từng module mới cho Doji |
| 10 | **`Request` hỗ trợ tạo phiếu liên thông (`integration-request`) & `request_users_viewed`** | Thêm collection & API mới | Test mở chi tiết phiếu, ghi nhận đã xem không làm chậm truy vấn | PM chốt có dùng liên thông không |

---

### 1.3. KH (Doji) và bản mới (v4) CONFLICT — Phương án để CẤU HÌNH ĐƯỢC

*Nguyên tắc: Không sửa cứng theo Doji làm hỏng KH khác. Mọi điểm conflict đều đưa ra cơ chế **AppSetting / Fallback / Strategy**.*

| # | Điểm Conflict | Doji (v35) làm gì | v4 (`v2.0.16`) làm gì | Phương án cấu hình hóa (chạy chung 1 bản code v4) |
|---|---|---|---|---|
| C1 | **Recall vs Revoke (route, nút bật, mẫu mail)** | `POST /recall-workflow`, bật toàn cục bằng `RFA_SHOW_RECALL_BUTTON`, mẫu mail `TASK_RECALL`, action `HAS_RECALL_TASK` | `POST /revoke-workflow`, bật theo từng bước `runningRevokeCurrentTaskMode`, mẫu mail `TASK_REVOKE`, action `HAS_REVOKE_TASK` | **Cấu hình + Migrate:** dùng chuẩn `/revoke-workflow` của v4; thêm AppSetting `REVOKE_GLOBAL_FALLBACK` (nếu bật và workflow cũ chưa set quyền theo bước thì tự cho phép thu hồi) + chạy migrate M5/M6 |
| C2 | **Sinh mã phiếu `generateCode` biến `[region]`** | Đọc `requestedDepartment?.regionCode` | Đọc `requestedDepartment?.otherCode` | **AppSetting** `GENERATE_CODE_REGION_FIELD` (`'regionCode'` \| `'otherCode'`, mặc định `'otherCode'`; Doji đặt `'regionCode'`) — hoặc fallback `otherCode \|\| regionCode` |
| C3 | **Lọc ủy quyền khi đặt đồng thời `requestTypes` & `workflows`** | `checkForType \|\| checkForSetting` (OR, có bug khi chỉ set 1 tiêu chí) | `checkForType && checkForSetting` (AND) | Giữ fix không lỗi khi chỉ set 1 tiêu chí; nếu đặt **cả 2**, thêm AppSetting `DELEGATION_MATCH_MODE` (`'AND'` \| `'OR'`, mặc định `'AND'`) |
| C4 | **Đổi phòng ban cha (`updateDepartmentRecursion`)** | Giữ nguyên đuôi mã phòng ban con + đồng bộ `users.departmentInfo` | Đánh lại toàn bộ mã con theo `newCode.ORG...`, không đồng bộ `departmentInfo` | **AppSetting** `ORG_CHART_KEEP_CHILD_CODE_SUFFIX` (boolean, Doji bật `true`) + luôn đồng bộ `departmentInfo` & `managers` (fix chung) |
| C5 | **Định dạng cột ngày màn Mua sắm & Search (#113900)** | Đọc `colConfig.format` | `01.RFAList.tsx` đọc `colConfig.formatDate` (`01.SearchList.tsx` thiếu hẳn) | **Fallback cấu hình:** đọc `colConfig.formatDate \|\| colConfig.format` ở cả `01.RFAList.tsx` và `01.SearchList.tsx` → tương thích cả cấu hình cũ lẫn mới |
| C6 | **Cấu hình notification workflow (3 khóa chung → 11 khóa riêng) & `RFA_CAN_SEND_SHARE_MAIL`** | 3 khóa chung (`allowNotifyPeopleOrGroup`, `withPeopleOrGroup`, `approversOfFollowingSteps`) + 5 bộ lọc `without*`; start luôn gửi mail chia sẻ | Bỏ 3 khóa chung, tách 11 khóa theo sự kiện; start đòi thêm AppSetting `RFA_CAN_SEND_SHARE_MAIL` | **Adapter đọc ngược + Migrate M6:** lúc chạy, nếu workflow chưa có 11 khóa mới thì map fallback từ 3 khóa cũ; seed `RFA_CAN_SEND_SHARE_MAIL=true` cho Doji |
| C7 | **Nhảy bước cũ (`updateStepJump`)** | Đọc `jumpSetting_approved` / `jumpSetting_returned` (`string`) | Chỉ đọc `stepJumpRules` / `stepUuid`, đổi `jumpSetting_returned` sang `string[]` | **Fallback + Migrate M6:** hỗ trợ cả `string` lẫn `string[]` khi đọc và fallback sang `jumpSetting_*` khi `stepJumpRules` rỗng |
| C8 | **Ca làm việc (`WorkShift`) & `rfa-jobs`** | Ca gắn `pnl` bắt buộc; ngày nghỉ có `DayType`/`Date`; `/get-enddate` nhận `pnl`; `rfa-jobs` chạy cron T2–T6, nhắc 15h, tính theo ngày | Ca đổi sang `department`/`principals` (`pnl` optional), `/get-enddate` bỏ `pnl` & truy vấn theo `department`; bỏ `DayType`/`Date` chỉ còn `FromDate`–`ToDate`; `rfa-jobs` bắt buộc có `WorkShift` ngày hôm nay, nhắc 7h, tính theo giờ | **Migrate + Cấu hình:** migrate ca cũ gán `department` từ `pnl` (M8) + đổi ngày nghỉ `Date` → `FromDate`/`ToDate`; đặt rõ `CRON_*` (giữ 15h nếu Doji muốn), quy đổi `*_BEFORE_DAYS × 24`, thêm cờ `JOB_REQUIRE_WORKSHIFT` (fallback T2–T6 nếu tắt) |
| C9 | **`07.document-template` bỏ `PublishingStatus` & đổi sang xóa cứng** | Có `DRAFT`/`ARCHIVED`, xóa mềm | Lọc `deleted != true`, nút Xóa là xóa vĩnh viễn | **AppSetting** `DOC_TEMPLATE_SOFT_DELETE` (`true` cho Doji) + migrate M8 xử lý bản ghi `DRAFT`/`ARCHIVED` cũ |
| C10 | **Đổi schema `hand-over` & `car` (`driver` → `DriverEntity`)** | `hand-over` (`from: Principal`, `title`, `to`); `car` (`driver: string`, `tel`, `email`) | `hand-over` (`from: User`, `reason` bắt buộc, `history`); `car` (`driver: ObjectId`) | **Bắt buộc Migrate dữ liệu (M1, M2)** — không nên giữ 2 schema song song |
| C11 | **Màn `12.signature` (tạo/xóa chữ ký) & `removeSignature` quyền** | Cho tạo/xóa chữ ký, check `HISTORY_SIGN_REGISTRATION_FORM`, bỏ `ManageUser` ở `removeSignature` | Bỏ tạo/xóa chữ ký ở `12.signature` (chuyển sang quản lý theo `DigiSignAccount`), thêm lại `ManageUser` ở `removeSignature` | **AppSetting** phân quyền & hiển thị nút theo cấu hình ký số; chốt chuẩn với PM (khuyến nghị theo v4 vì gắn với kiến trúc ký số mới) |
| C12 | **Nút Tạo phiếu mới & Sidebar mất `menuSetting`** | `isSystemAdmin` tạo phiếu không cần `RFAAdd`; có `menuSetting` trên sidebar | Bỏ bypass `isSystemAdmin` (bắt buộc `RFAAdd`); chuyển sang `ADMIN_URLS` | **Cấu hình phân quyền:** gán đủ `RFAAdd` + `AccessAdminPage` cho role Admin của Doji trong script seed |
| C13 | **Import/Export Excel & `ListingConfig` `pathName` ở `frontend-admin` & `16.app-settings`** | Header đồng nhất; `pathName` `/settings/*`; mẫu Excel AppSetting không có `dataType` | Header export ≠ import ở 3 màn Admin; FE gọi `/admin/*` còn BE lưu `/settings/*`; mẫu AppSetting thêm cột `dataType` | **Chuẩn hóa template + Fallback `pathName`:** đồng bộ header export=import (vá upstream v4), hỗ trợ tìm `ListingConfig` theo cả `/admin/*` lẫn `/settings/*` |
| C14 | **`request.dal.ts` bỏ `collation: vi` một phần** | Có `collation: vi` | Gỡ ở `request.dal.ts` (sót 1 chỗ), còn ở `form-template`... | **Đồng nhất 1 kiểu** (theo `DB_COLLATION_LOCALE` env) và kiểm tra lại index Mongo trước khi chạy |

---

## Phần 2. Hai luồng chạy SONG SONG với phân tích & merge

### 2.1. Luồng song song A — Áp dụng `AI-deliver` cho phiên bản mới (v4) để chạy full quy trình

**Mục tiêu:** Chấm dứt hoàn toàn việc tách nhánh riêng theo từng khách hàng sau khi nâng lên v4; mọi ticket mới trên v4 đi qua 1 quy trình chuẩn khép kín do AI hỗ trợ và kiểm soát.

**Chuẩn bị nền tảng trên các repo v4 (làm ngay song song Giai đoạn 1–2):**
1. **Chuẩn hóa tài liệu ngữ cảnh cho AI (AI-ready repo):**
   - Bổ sung file quy tắc dự án (`AGENTS.md` / `CLAUDE.md` / `.agents/rules/`) cho cả 7 repo v4: kiến trúc tách repo, hợp đồng gọi chéo `core ↔ rfa`, quy ước đặt tên AppSetting, **luật cứng cấm hardcode logic theo tên khách hàng** (mọi đặc thù bắt buộc đi qua AppSetting mặc định tắt + thư mục/strategy riêng + seed).
   - Chuẩn hóa **kho SRS sống (Living SRS)** theo 9 miền chức năng (D1–D9) — khởi tạo ngay từ `report/deep/SUMMARY-DOMAINS.md` để AI có chuẩn đối chiếu logic khi review và sinh test.
2. **Thiết lập 6 bước full quy trình `AI-deliver` trên v4:**
   - **Bước 1 — Intake & SRS Check:** Từ ticket/yêu cầu KH, AI đối chiếu với Living SRS & danh sách AppSetting hiện có để phát hiện sớm xem yêu cầu có xung đột với KH khác không.
   - **Bước 2 — Plan & Config Design:** AI lập plan thay đổi (BE/FE/Entity/Seed/Migration), bắt buộc chỉ rõ có breaking schema hay cần AppSetting mới không; Dev/PM duyệt plan trước khi code.
   - **Bước 3 — AI Implement:** AI code trên nhánh tính năng theo đúng quy tắc (không sửa cứng, có comment `[TICKET]`, kèm file seed AppSetting & migration script nếu đụng entity).
   - **Bước 4 — AI Code Review (tự động trên PR):** AI review bắt buộc 5 mục: (a) bảo mật/phân quyền (`@Public`, `queryByPermissions`, không log secret), (b) tương thích ngược schema/DTO, (c) có ảnh hưởng chéo tính năng KH khác không, (d) đồng bộ 2 bản `backend-rfa`/`backend-core-entity`, (e) đủ seed AppSetting & i18n.
   - **Bước 5 — AI Test Generation & Execution:** AI tự sinh/cập nhật unit test (Jest) + API test cho ticket vừa làm và chạy qua CI gate.
   - **Bước 6 — Release & Living Docs:** Tự động cập nhật changelog, danh sách AppSetting mới, migration note và Living SRS trước khi tag bản mới.

---

### 2.2. Luồng song song B — Nâng cấp phần Test tự động (từ 0 file test → tự động test khi nâng cấp)

**Thực trạng:** Cả 9 repo v35 và v4 hiện có **0 file test tự động**; CI chỉ build Docker và deploy. Nếu không dựng bộ test song song, mỗi lần nâng cấp KH sẽ phải test tay toàn bộ và cực dễ sót hồi quy.

**Kiến trúc bộ test tự động 4 tầng (xây song song Giai đoạn 1–3):**

| Tầng | Công cụ | Phạm vi tự động hóa | Giá trị khi nâng cấp KH |
|---|---|---|---|
| **Tầng 1: Unit Test logic thuần** | `Jest` + `ts-jest` trên `backend-rfa` & `frontend-core` | `scanWorkflowConfig`, `evaluateRule`, `evaluateStepJumpRule`, `generateCode` (cả `regionCode`/`otherCode`), `delegation` (AND/OR), `format` số tiền/ngày, `workflow-permission` | Chạy < 30 giây trên CI; lấy thẳng JSON `workflow-setting` thật của Doji làm fixture đầu vào |
| **Tầng 2: API Contract & Golden-Diff Test** | Script Node/Playwright API hoặc Newman chạy song song v35 vs v4 trên **2 bản sao cùng DB Doji** | Toàn bộ vòng đời phiếu (tạo → trình → duyệt → trả lại → thu hồi → hủy → ủy quyền), danh sách (`MyRequests`, `AllRequest`, `Processed`, `Processing`), tìm kiếm, báo cáo, phân quyền theo từng role | Tự động diff JSON response (sau khi chuẩn hóa id/timestamp/token) + **diff trạng thái collection Mongo** (`requests`, `workflow-tasks`, `notifications`, `activity-logs`) sau mỗi thao tác |
| **Tầng 3: Migration & Config Audit Script** | Script Node/MongoDB chạy tự động sau bước Migrate & Seed | Kiểm tra 100% bản ghi sau migrate (`hand-over`, `car`, `notification`, `workflow-setting`, `proposal-document-template`, `request.processedBy`), kiểm tra đủ 100% khóa AppSetting & ENV bắt buộc, kiểm tra index Mongo | Chặn lỗi "thiếu config hỏng im lặng" và lỗi crash UI do dữ liệu cũ chưa migrate |
| **Tầng 4: E2E UI Smoke Test** | `Playwright` (chỉ phủ luồng chính, chạy trên staging) | Đăng nhập (SSO/thường), tạo & trình phiếu, duyệt/thu hồi (kèm case chặn `pingpongTasks`), ký số (mock/staging), mở màn Admin (CCTC/User/Nhóm), tạo ủy quyền bằng **user thường**, mở `CarList`/báo cáo | Xác nhận FE + BE + Admin + Gateway/CORS khớp nhau hoàn chỉnh |

**Bổ sung CI Gate:** Thêm bước `lint` + `tsc --noEmit` + `jest` vào Azure Pipeline **trước** bước `docker build` cho cả 7 repo v4.

---

## Phần 3. Khi merge xong thì TEST như thế nào?

Sau khi port xong các mục Doji được PM chốt (Mục 1.1), cấu hình hóa các điểm conflict (Mục 1.3) và đồng bộ version package `@ngo/*`:

### Vòng 1 — Kiểm tra tĩnh & Unit Test (Dev + CI)
- Build xanh 100% các repo trong phạm vi theo đúng thứ tự: `backend-core-entity` → `backend-core-lib` → `backend-core` & `backend-rfa` → `frontend-core` → `frontend-rfa` & `frontend-admin`.
- Chạy pass 100% bộ **Unit Test (Tầng 1)** với bộ `workflow-setting` thật trích từ DB Doji.
- Kiểm tra đồng bộ giữa `backend-rfa` và `backend-core-entity` (3 file `workflow-permission` đang tồn tại song song).

### Vòng 2 — Test Migrate + Seed + Golden-Diff API trên Staging (QA + AI)
- Dựng staging từ **bản sao DB Doji ẩn danh** → chạy toàn bộ script Migrate (Phần 4) + Seed AppSetting/ENV → chạy **Tầng 3 (Migration & Config Audit)** xác nhận 0 bản ghi lỗi, đủ index, đủ AppSetting.
- Chạy **Tầng 2 (API Golden-Diff)** giữa v35 và v4:
  - Mọi khác biệt đều phải nằm trong danh sách thay đổi có chủ đích đã được PM ký.
  - Kiểm tra phân quyền theo từng role (tạo phiếu, danh sách phiếu, quản trị `/admin/*`, thao tác quy trình).

### Vòng 3 — Test Ma trận 3 nhóm vênh (QA + Playwright)
- **Nhóm 1.1 (Tính năng Doji đã port):** thu hồi bị chặn khi có `pingpongTasks` & `supportTasks`, hiển thị `RECALL_TASK` trên sơ đồ, `idsRelatedItems` + khóa xóa `autoCreate`, in chữ ký theo tên bước, gộp API `#118030`, `syncStatus='draft'` (nếu giữ), `disableSendEmail`, số tiền thập phân, `ENABLE_AUTO_LOGOUT`.
- **Nhóm 1.2 (Tính năng mới v4 với config Doji):** upload/preview đủ định dạng file Doji dùng qua 16 AppSetting mới; ký số CMC thật qua 2 pod `rfa-jobs`; mở-sửa-lưu workflow cũ của Doji không mất cấu hình; async export FA Control Sheet qua `.NET Core`; realtime qua RabbitMQ; truy cập `/admin/*` với `AccessAdminPage`.
- **Nhóm 1.3 (Các điểm Conflict đã cấu hình hóa):** kiểm chứng bật/tắt từng cờ cấu hình (`GENERATE_CODE_REGION_FIELD`, `DELEGATION_MATCH_MODE`, `ORG_CHART_KEEP_CHILD_CODE_SUFFIX`, `formatDate || format`, `WorkShift`, `DOC_TEMPLATE_SOFT_DELETE`) cho ra đúng hành vi kỳ vọng.

### Vòng 4 — UAT & Chạy thử Cutover (PM + Người dùng Doji)
- PM/đại diện Doji chạy kịch bản nghiệp vụ thật trên staging và ký biên bản UAT.
- Diễn tập **Dry-run Cutover + Rollback** trên bản sao DB để đo chính xác thời gian downtime (cửa sổ bảo trì).

**Tiêu chí qua cổng để Go-live:** 0 lỗi Critical/High mở; 100% bộ test Tầng 1–4 xanh; diễn tập migrate + rollback thành công trọn vẹn; PM ký xác nhận.

---

## Phần 4. Khi nâng KH lên v4 thì cần chạy MIGRATE gì?

**Trả lời trực tiếp: CÓ — và hiện cả v35 lẫn v4 đều chưa có script migrate, phải viết mới toàn bộ** (yêu cầu: mọi script phải **idempotent** — chạy lại nhiều lần không hỏng dữ liệu — và có **script đảo ngược/rollback**).

### 4.1. Nhóm A — Bắt buộc Migrate dữ liệu MongoDB (schema / dữ liệu thay đổi)

| # | Collection | Thay đổi cần migrate | Điều kiện chạy |
|---|---|---|---|
| M1 | `hand-over` → `hand-over-history` | Map `from` (`Principal` → `User`), điền `reason` mặc định, tách `to` cũ sang `hand-over-history` kèm `category` mặc định | Nếu Doji có dữ liệu bàn giao |
| M2 | `car` → `drivers` | Gom `driver` + `tel` + `email` tạo bản ghi `DriverEntity`, thay `car.driver` bằng `ObjectId` | Nếu Doji có dữ liệu đặt xe |
| M3 | `notification` | `updateMany`: đổi `notifAction: 'HAS_RECALL_TASK'` → `'HAS_REVOKE_TASK'` (nếu không, thông báo cũ không hiển thị trên UI v4) | Luôn chạy |
| M4 | `workflow-setting` | (1) Chuyển các quy trình đang bật `RFA_SHOW_RECALL_BUTTON` sang bật quyền `runningRevokeCurrentTaskMode` ở từng bước; (2) Map 3 khóa notification cũ → 11 khóa mới; (3) Bọc mảng `jumpSetting_returned` (`string` → `string[]`) | **Luôn chạy** |
| M5 | `proposal-document-template` | Kiểm kê bản ghi `DRAFT`/`ARCHIVED` (do v4 bỏ `PublishingStatus`); đánh dấu `deleted: true` hoặc phân loại trước khi mở v4 | Nếu Doji dùng mẫu văn bản |
| M6 | `request` (`processedBy`, `currentHandler`) | Kiểm tra tỷ lệ bản ghi thiếu `processedBy`/`currentHandler` (v4 dựa vào 2 trường này cho tab Đã xử lý / Đang xử lý) → chạy script backfill nếu thiếu | Luôn kiểm & backfill nếu thiếu |
| M7 | `listing-configs` | Chuẩn hóa `pathName` giữa `/admin/*` và `/settings/*` cho màn User/Group (hoặc xử lý bằng fallback ở BE) | Luôn kiểm |
| M8 | `workshift` | Gán `department` tương ứng từ `pnl` cho các bản ghi ca cũ (vì `getEndDate` v4 truy vấn theo `department`); chuyển ngày nghỉ ngoại lệ dạng `DayType: 'day'` + `Date` sang `FromDate`–`ToDate` | **Luôn chạy** |

### 4.2. Nhóm B — Bắt buộc Seed cấu hình mới (thiếu là tắt hoặc hỏng im lặng)

| # | Hạng mục Seed | Chi tiết bắt buộc |
|---|---|---|
| S1 | **Mẫu email** | Clone mẫu mail `TASK_RECALL` → `TASK_REVOKE`; seed thêm 2 mẫu mail cho Async Export `.NET Core` |
| S2 | **16 AppSetting Attachment** | `TYPE_UPLOAD`, `TYPE_PREVIEW` (theo `appName`), `SP_URL`, `API_ONLY_OFFICE`, `SUPPORTED_ONLYOFFICE_EXTENSIONS`, cấu hình storage (SP/MinIO/Azure) |
| S3 | **AppSetting RFA, Rule Engine & Cấu hình hóa Conflict** | `FIELDS_RULE_WORKFLOW`, `RFA_CAN_SEND_SHARE_MAIL=true`, `ENABLE_ECM_SETTINGS=false`, `DASHBOARD_RFA_VERSION`, `INDEX_ROW_NEED_IMPORT_APP_SETTINGS`, `REPORT_EXPORT_SP_FOLDER`, `ENABLED_REALTIME_SOCKET`, `CUSTOM_STATUS_VALIDATE_ROOM`, `ENABLE_REPORTS_CAR_BOOKING`, các cờ cấu hình conflict mới (`GENERATE_CODE_REGION_FIELD`, `DELEGATION_MATCH_MODE`, `DOJI_*`...) |
| S4 | **Dữ liệu `WorkShift` & Phân quyền** | Seed lịch `WorkShift` cho các ngày làm việc (thiếu là **tắt 100% mail nhắc việc**); gán quyền `AccessAdminPage` & `RFAAdd` cho role Admin Doji |
| S5 | **ENV, Vault & Hạ tầng** | Vault `eofficev4`: `BACKEND_API_CORE` (28290), `BACKEND_API_RFA` (28291), `IS_BACKEND_API_CORE=YES`, `DIGI_SIGN_EXCHANGE` (đặt tường minh!), `DIGI_SIGN_QUEUE`, `IS_DIGISIGN_JOB=YES` (pod riêng), `API_ESIGN_SERVER_CMC`, `RFA_APP_ENABLED=YES`, `CRON_*`, `JOB_UPDATE_USER_HANDLE_LIMIT_CREATE`; mở CORS `x-session-id`, `fx-authorization-type`; tạo `env/doji*` ở `frontend-rfa` & `frontend-admin` |

### 4.3. Nhóm C — Kiểm kê trước (chỉ migrate nếu DB Doji có dữ liệu)

- `workflow-task`: kiểm tra có bản ghi `REMOVE_STEP` đang dùng không (v4 đã bỏ enum này).
- `request.idsRelatedItems`: dữ liệu vẫn nằm nguyên trong DB; nếu port P2 thì dùng tiếp, không cần migrate.
- Index MongoDB (`ensureIndexes` & `collation: vi`): RFA API v4 đặt `ensureIndexes: false` → bắt buộc khởi động `backend-core`/`rfa-jobs` trước hoặc chạy script tạo index riêng; kiểm tra index đang dựng với `collation: vi`.
- `DBSeed`: môi trường mới/SIT trống cần chèn tay dữ liệu seed ban đầu (user/phòng/Counter).

### 4.4. Trình tự thực thi Cutover & Rollback an toàn

1. **B0 (Đóng băng & Sao lưu):** Dừng ghi v35 → `mongodump` toàn bộ DB + giữ nguyên image Docker v35.
2. **B1 (Migrate DB):** Chạy script Nhóm A (M1–M7) + script kiểm chứng Tầng 3. Không xóa collection/field cũ cho tới khi chạy ổn định ít nhất 1–2 tuần.
3. **B2 (Seed cấu hình):** Chạy script Seed Nhóm B (S1–S5).
4. **B3 (Deploy đồng bộ):** Nâng `.NET Core /ReportExport` → Start `backend-core` (28290, tạo index) → Start `backend-rfa` (28291) → Start **2 pod `rfa-jobs`** (1 pod `IS_DIGISIGN_JOB=YES`, 1 pod cron job — tối đa **1 replica**) → Deploy `frontend-rfa` + `frontend-admin` cùng lúc (không trộn FE v35 với BE v4) → Chuyển routing Traefik/Proxy & healthcheck (`/api/misc/healthcheck`, `/api/rfa/misc/healthcheck`).
5. **B4 (Smoke Test):** Chạy Playwright Smoke Test + kiểm tra đăng nhập, tạo phiếu, duyệt, thu hồi, ký số, gửi mail.
6. **Rollback (nếu B4 fail):** Trỏ lại Traefik về image v35 + restore `mongodump` (hoặc chạy script đảo ngược M1–M7).

---

## Phần 5. Lộ trình tổng thể & Các quyết định cần chốt để bắt đầu

| Giai đoạn | Việc chính | Song song | Đầu ra / Cổng qua |
|---|---|---|---|
| **GĐ 0: Chốt phạm vi** | Họp PM chốt bảng 1.1 (giữ/bỏ), 1.2 (bật/tắt), 1.3 (chuẩn hành vi), kiểm kê DB thật Doji | — | Biên bản chốt D1–D4 & danh sách tính năng |
| **GĐ 1: Dựng nền tảng** | Dựng staging + DB Doji ẩn danh; đồng bộ version `@ngo/*` và xử lý drift `workflow-permission` | Thiết lập khung **`AI-deliver`** trên 7 repo v4 (rules + Living SRS + CI gate) | Build xanh 7 repo v4; sẵn sàng staging |
| **GĐ 2: Port & Cấu hình hóa** | Port các mục 1.1 được duyệt & làm AppSetting/Fallback cho 1.3 trên nhánh `doji/v2.0.16` | Viết bộ **Auto-Test Tầng 1–2** (Unit Jest + API Golden-Diff) & **viết script Migrate/Seed** | Đủ commit port + CI xanh + có script migrate |
| **GĐ 3: Test 4 vòng** | Chạy Migrate thử trên staging → Golden-Diff → Ma trận 3 nhóm → Playwright E2E → UAT | Hoàn thiện **Tầng 3–4** + thử vận hành `AI-deliver` trên 1–2 ticket sửa lỗi UAT | 0 lỗi Critical/High; PM ký UAT |
| **GĐ 4: Cutover & Hậu go-live** | Cutover theo B0–B4; đẩy các tính năng dùng chung lên upstream v4 | Vận hành 100% quy trình **`AI-deliver`** + Auto-Test cho các bản release & KH tiếp theo | Go-live ổn định; đóng nhánh v35 |

### 6 câu hỏi cần PM & đội hạ tầng Doji chốt ngay ở GĐ 0
1. **Xác nhận danh sách Mục 1.1:** Doji có bắt buộc giữ `syncStatus='draft'` (#92488), Recall trên Mobile, in chữ ký theo tên bước (#91809), tắt nhận mail (`disableSendEmail`), `ENABLE_AUTO_LOGOUT` không?
2. **Xác nhận danh sách Mục 1.2:** Doji bật hay tắt Rule Engine, `SINGLE_SESSION_ENABLED`, các module mới (`on-leave`, `todoForPm`, báo cáo KPI/Công tác)?
3. **Hạ tầng tích hợp:** Doji đang dùng storage nào (SharePoint/MinIO/Azure), ký số nào (chỉ CMC hay có VNPay/Internal), có dùng OnlyOffice, RabbitMQ, `.NET Core /ReportExport`, `core-jobs` không?
4. **Dữ liệu mở rộng:** Doji có đang dùng Bàn giao (`hand-over`), Đặt xe (`carbooking`), Phòng họp (`meeting-room`), Mẫu văn bản (`proposal-document-template`) không?
5. **Phạm vi chéo:** AM/TVTL/DMS của Doji có dùng chung DB/collection với RFA không?
6. **Môi trường:** Khi nào có bản sao DB Doji ẩn danh, staging (gồm `.NET Core`) và quyền Vault `eofficev4`?
