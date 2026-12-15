# Báo cáo Rà soát Diff Function v3 -> v4 & Hướng dẫn Migrate / Lưu ý nâng cấp DOJI lên v4

**Ngày lập:** 2026-12-10  
**Nguồn đối chiếu trực tiếp:**
- **v3 (DOJI):** `D:\temp7\ngo-backend` (nhánh `deploy/doji`), `D:\temp7\ngo-frontend` (nhánh `deploy/doji`)
- **v4 (Merge DOJI / v3.0.1):** `D:\temp7\v4\{backend-core, backend-core-entity, backend-core-lib, backend-rfa, frontend-core, frontend-rfa, frontend-admin}`
- **Bộ lọc conflict đã xử lý:** `BANG-101-DIEM-CONFLICT-DOJI.xlsx` (101 điểm)

**Phương pháp:** Quét và so sánh trực tiếp toàn bộ API route, class, method (bao gồm cả arrow-function method), entity column, AppSetting, biến môi trường, cron job và diff thân hàm các file DOJI chỉnh sửa giữa v3 và v4. **Các xung đột logic đã có trong bảng 101 điểm được loại trừ** (chỉ giữ lại các điểm mới phát hiện, điểm port sót, rủi ro vận hành/job mới và danh sách migrate/cấu hình khi go-live).

---

## 1. Kết luận nhanh

- **Về mặt chức năng cốt lõi (Core + RFA + Home/Admin):** Phần lớn chức năng của DOJI đã có sẵn trong v4 hoặc đã được chốt phương án trong `BANG-101-DIEM-CONFLICT-DOJI.xlsx`. Nhiều cảnh báo từ diff tên hàm/tên file là **false positive** do v4 đổi sang functional component, thêm tiền tố số cho file (`01.*`), chuyển `ListingConfigEntity` sang `backend-core-entity`, hoặc viết lại signature nhiều dòng.
- **Tuy nhiên, rà soát sâu từng hàm phát hiện 6 vấn đề code/chức năng NGOÀI bảng 101 conflict** (trong đó có **2 lỗi nghiêm trọng** về đóng gói `@ngo/core` + mất badge trạng thái `RFAStatusRender.tsx` bị port sót ở STT 50, và **1 thay đổi phá vỡ cấu hình** ở `RequestService.clone`).
- **Đặc biệt cần lưu ý tầng `rfa-jobs` v4:** Phát hiện **5 rủi ro vận hành từ cron job mới/thay đổi** (trong đó có job quét toàn bộ DB lúc 22h vì bị comment cờ bật/tắt, và job `notificationNeedToHandleMail` đổi giờ + bắt buộc `WorkShift` chưa nằm trong STT 37).

---

## 2. Các vấn đề chức năng / code NGOÀI bảng 101 conflict (Cần xử lý trước khi build & deploy)

| Mức độ | Khu vực | Hạng mục | Hiện trạng v3 (DOJI) vs v4 | Hành động cần làm |
|---|---|---|---|---|
| **CRITICAL** | FE Core / Build | Lệch phiên bản `@ngo/core` & trỏ đường dẫn local cứng | `v4/frontend-core` (`2.4.13`) có 12 file sửa DOJI chưa commit. `v4/frontend-rfa/package.json:163` đang trỏ cứng `"@ngo/core": "file:D:/temp7/v4/frontend-core"`. `v4/frontend-admin/package.json:158` vẫn ghim bản cũ `"@ngo/core": "2.2.50"` (thiếu toàn bộ nâng cấp 2.4.13 và 12 bản vá DOJI) và thư mục `frontend-admin/01.libs/01.core` **chưa tồn tại** dù `vite.config.ts` alias vào đó. | Commit 12 sửa đổi ở `frontend-core`, bump/publish package `@ngo/core` (hoặc đồng bộ chuẩn), gỡ đường dẫn `file:D:/temp7/...` ở `frontend-rfa`, nâng `@ngo/core` ở `frontend-admin` từ `2.2.50` lên bản mới và chạy `yarn copy:core` cho cả 2 repo. |
| **HIGH** | FE Core | Mất badge trạng thái phiếu liên quan (`RFAStatusRender.tsx`) — **Port sót ở STT 50** | v3: `01.core/src/components/related-item/Item.tsx:109` render `<RFAStatusRender type="request" status={data.meta.status} />`. v4: File `RFAStatusRender.tsx` bị xóa và `Item.tsx:174-193` chỉ hiện `code: title`, mất hoàn toàn trạng thái phiếu. (STT 50 chốt `giữ cả 2` gồm hiển thị trạng thái + khóa xóa, nhưng working tree mới chỉ port `autoCreate` khóa xóa ở `Group.tsx` + `related-item-service.ts`). | Port lại `RFAStatusRender.tsx` và gắn lại vào `Item.tsx` trong `v4/frontend-core`, sau đó sync sang `frontend-rfa` và `frontend-admin`. |
| **HIGH** | BE RFA | `RequestService.clone` bỏ cờ clone cũ & đổi chữ ký hàm | v3 (`request.service.ts:1711-1809`): `clone(itemId)` đọc `ENABLE_ONLY_CLONE_MAINCONTENT_RFA` / `requestType.enableCloneOnlyMainContent`, `DISABLE_CLONE_WF_RFA` / `requestType.disableCloneWorkflow`, `ENABLE_CLONE_RFA_WITH_FILE`. v4 (`request.service.ts:2674-2920`): đổi thành `clone(itemId, { newTitle, cloneFiles, cloneWorkflow })`, **bỏ hoàn toàn** 3 cờ/field trên và thay bằng `CLONE_REMOVE_FIELDS` (mảng JSON các trường bị xóa khi nhân bản). | Kiểm tra DB DOJI xem có đang bật `ENABLE_ONLY_CLONE_MAINCONTENT_RFA` hoặc cấu hình `enableCloneOnlyMainContent` / `disableCloneWorkflow` trên từng `RequestType` không. Nếu có, migrate sang `CLONE_REMOVE_FIELDS` hoặc bổ sung kiểm tra tương thích. |
| **MEDIUM** | FE RFA | `RefenrenceExportExcel.tsx` mất lọc `keyword` khi xuất Excel & nguy cơ crash mảng rỗng | v3 (`20.reference-data/RefenrenceExportExcel.tsx:98-107`, Bug 101552): lọc dữ liệu xuất theo `this.props.filterValues?.keyword` và truy cập an toàn `dataExcel[0]?.additional`. v4 (`RefenrenceExportExcel.tsx:123-138`): bỏ qua `filterValues?.keyword` (luôn xuất toàn bộ theo `type`) và gọi `dataExcel[0].additional` không có optional chaining (văng lỗi nếu mảng rỗng). | Port lại đoạn lọc `filterValues?.keyword` và sửa `dataExcel[0]?.additional` ở `v4/frontend-rfa`. |
| **LOW-MED** | BE RFA | `WorkflowRequestToChangeService.breakPermissionAfterApplyChange` đổi đối tượng gỡ quyền Edit | v3 (`workflow-request-to-change.service.ts:350-364`): gỡ quyền `RoleDef.Edit` trên SharePoint của **`request.requester`**. v4 (`lines 994-1019`): gỡ quyền của **`currentUser.dbUser.principal.id`**. | Edge case: nếu Admin/người ủy quyền/người tạo hộ bấm Apply Change thay requester, requester vẫn giữ quyền Edit trên file SharePoint. Cân nhắc gỡ quyền cho cả `request.requester` (hoặc giữ `request.requester` nếu DOJI có nghiệp vụ làm hộ). |
| **LOW** | BE Core | Xóa 2 endpoint: `POST /users/clear-cache-by-login-name` và `POST /misc/postcheck-delay` | v3 có 2 endpoint này; v4 đã bỏ. Đã kiểm tra toàn bộ `ngo-backend` và `ngo-frontend`: **0 nơi gọi nội bộ**. | Chỉ cần xác nhận với đội vận hành DOJI xem có script đồng bộ AD/HR bên ngoài nào gọi `clear-cache-by-login-name` hoặc Load Balancer/probe nào gọi `postcheck-delay` không. Nếu không thì bỏ hẳn. |

> **Lưu ý về trạng thái Git hiện tại:** Toàn bộ code đã port cho DOJI ở `backend-core` (2 file), `backend-rfa` (15 file), `frontend-core` (12 file), `frontend-rfa` (8 file), `frontend-admin` (6 file) hiện mới nằm ở **working tree (chưa commit, chưa build/typecheck)**. Cần commit đầy đủ và chạy build + typecheck cả 7 repo trước khi đóng gói.

---

## 3. Rủi ro vận hành từ Cron Jobs mới / thay đổi ở `rfa-jobs` v4 (NGOÀI bảng 101 conflict)

Tất cả các job dưới đây được đăng ký mặc định trong `D:\temp7\v4\backend-rfa\jobs\rfa-jobs\src\app\jobs\index.ts:19-33` và sẽ tự chạy ngay khi bật `rfa-jobs`:

1. **[HIGH] `update-user-handle-request.ts` — Bị comment cờ bật/tắt, nguy cơ quét toàn bộ DB lúc 22h mỗi đêm**
   - File: `backend-rfa/jobs/rfa-jobs/src/app/jobs/update-user-handle-request.ts:34-63`.
   - Cron: `EVERY_DAY_AT_10PM`. Hai dòng kiểm tra `ENABLE_JOB_UPDATE_USER_HANDLE` (dòng 38–39) đang bị **comment out**. Nếu DOJI không cấu hình `JOB_UPDATE_USER_HANDLE_LIMIT_CREATE`, `queryConfig` sẽ rỗng `{}` -> job phân trang và ghi lại **toàn bộ phiếu khác Draft trong cả database** lúc 22h hằng đêm.
   - **Khắc phục:** Bỏ comment guard `ENABLE_JOB_UPDATE_USER_HANDLE` trước khi deploy (sau khi chạy tay 1 lần để migrate `currentHandler`/`processedBy` theo STT 31), hoặc đặt `JOB_UPDATE_USER_HANDLE_LIMIT_CREATE` (ví dụ giới hạn 7–30 ngày gần nhất).

2. **[HIGH] `notificationNeedToHandleMail.ts` — Đổi lịch chạy & bắt buộc có `WorkShift` (STT 37 không bao phủ job này)**
   - File: `backend-rfa/jobs/rfa-jobs/src/app/jobs/notificationNeedToHandleMail.ts:40-59`.
   - v3 chạy T2–T6 lúc 15h và **không** kiểm tra `WorkShift`. v4 đổi mặc định sang **7h sáng mỗi ngày** (kể cả T7, CN nếu không đặt `CRON_NOTIFICATION_NEED_TO_HANDLE_MAIL`) và **thêm bước đếm `WorkShiftEntity` của ngày hôm nay** (dòng 48–55).
   - **Rủi ro:** Nếu DOJI không duy trì dữ liệu `WorkShift` hằng ngày, job này sẽ **âm thầm ngừng gửi toàn bộ email nhắc việc cần xử lý**.
   - **Khắc phục:** Cấu hình `CRON_NOTIFICATION_NEED_TO_HANDLE_MAIL` đúng lịch T2–T6 của DOJI và đảm bảo dữ liệu `workshifts` hợp lệ.

3. **[MEDIUM] `alert-request-advance.ts` — Chạy aggregate `$toDate` toàn bộ collection `eforms` dù chưa cấu hình**
   - File: `backend-rfa/jobs/rfa-jobs/src/app/jobs/alert-request-advance.ts:36-74`.
   - Chạy lúc 7h sáng mỗi ngày có `WorkShift`. Không return sớm khi `ID_REQUEST_TYPE_ADVANCE` rỗng; vẫn chạy `eforms.aggregate` có `$toDate: '$dataEform.return_time'` trên toàn bộ bảng `eforms` (gây tải DB hoặc văng lỗi nếu DOJI có eform chứa `return_time` không phải ngày).
   - **Khắc phục:** Thêm điều kiện `if (!idRequestTypeAdvance) return;` trước khi query `eforms`.

4. **[MEDIUM] `monthly-supplies-reminder.ts` — Lỗi cú pháp cron mặc định `'* 6 * * *'` (bắn 60 lần/giờ)**
   - File: `backend-rfa/jobs/rfa-jobs/src/app/jobs/monthly-supplies-reminder.ts:35-48`.
   - Biểu thức `'* 6 * * *'` chạy **mỗi phút từ 6:00 đến 6:59 sáng**. Hiện an toàn nếu DOJI không cấu hình `MONTHLY_SUPPLIES_REMINDER_CONFIG` (return sớm dòng 47), nhưng nếu sau này bật lên mà không đặt `CRON_MONTHLY_SUPPLIES_REMINDER='0 6 * * *'` sẽ gửi 60 email trùng lặp.

5. **[LOW-MEDIUM] 4 job đồng bộ/tích hợp mới tự chạy không có cờ tắt ở vòng ngoài**
   - `sync-business-trip-report.ts`, `sync-kpi-evaluation-report.ts`, `sync-work-confirmation-report.ts` (mỗi 12h) và `save-status-integration.ts` (mỗi 2h, có `secretKey` hardcode, chỉ gửi request nếu có phiếu chứa `clonedByReqId` + `item1` + `drUrl`). Nên kiểm tra log trên môi trường SIT/UAT xem có phát sinh lỗi query hay không.

---

## 4. Checklist Migrate Dữ liệu, Cấu hình, Env & Hạ tầng khi nâng cấp DOJI

### 4.1 Cấu hình AppSettings bắt buộc kiểm tra / seed trên DB DOJI
> **Quy tắc bắt buộc ở v4:** Mọi bản ghi `appsettings` thêm mới **phải có trường `dataType`** (ví dụ `Boolean`, `String`, `Json`).

| Nhóm | Key AppSetting | Giá trị khuyến nghị cho DOJI | Lý do / Nguồn |
|---|---|---|---|
| **Cờ tính năng DOJI (mặc định `false`)** | `HOME_OPTION2_GRID_ENABLED` | `true` | Bật lại trang Home 2 cột + badge số lượng ở `frontend-admin` (`ContentOption2Grid.tsx`). Nếu không bật sẽ rơi về giao diện 1 cột cũ. |
| | `PEOPLEPICKER_SORT_JOB_LEVEL_ENABLED` | `true` | Sắp xếp PeoplePicker theo `jobLevel` (STT 9). |
| | `PEOPLEPICKER_LIMIT_BY_PNL_ENABLED` | `true` | Giới hạn OrgChart trong PeoplePicker theo đơn vị (STT 47). |
| | `RELATED_ITEM_LOCK_AUTO_CREATE_ENABLED` | `true` | Khóa xóa phiếu liên quan tự tạo (STT 50). |
| | `LOGO_APP_CUSTOM_HTML_ENABLED` | `true` | Giữ logo HTML tùy biến (STT 66). |
| | `RFA_CREATE_FROM_RFA_INHERIT_RELATED_ITEMS_ENABLED` | `true` | Kế thừa chuỗi phiếu liên quan khi tạo phiếu từ phiếu (Ticket 92935). |
| | `PREVIEW_UNSUPPORTED_WARNING_ENABLED` | `false` (hoặc `true` nếu cần) | Cảnh báo file preview không hỗ trợ (lưu ý danh sách DOJI cũ chặn nhầm video). |
| **Cấu hình vận hành & tương thích** | `TYPE_UPLOAD` | `{"RFA":"BackendSharepointBE"}` | Giữ luồng upload SharePoint của DOJI. |
| | `NON_AWAIT_BREAK_PMS_REQUEST` | `true` | Không chặn luồng khi break permission. |
| | `DEFAULT_ACTION_TRIGGER_POPOVER_PEOPLE_PICKER` | Theo giá trị DB DOJI hiện tại | Giữ hành vi popover PeoplePicker. |
| | `JOB_UPDATE_USER_HANDLE_LIMIT_CREATE` | Ví dụ số ngày gần nhất | Tránh job 22h quét toàn bộ DB (mục 3.1). |
| | `CLONE_REMOVE_FIELDS` | Kiểm tra theo DB DOJI | Thay thế nếu DOJI đang dùng `ENABLE_ONLY_CLONE_MAINCONTENT_RFA` (mục 2). |
| | 3 AppSetting import Excel đơn vị | Theo mẫu v4 | Phục vụ import OrgChart Excel (STT 91). |

### 4.2 Biến môi trường (Env) & Build Scripts
- **Frontend (`frontend-rfa`, `frontend-admin`):**
  - Hiện mới tạo `02.apps/01.main/env/dojisit/` ở working tree; **chưa tạo `env/dojiuat/` và `env/dojiprod/`** (trong khi v3 có đủ 3 môi trường `dojisit`, `dojiuat`, `dojiprod`) và **chưa có script `build:doji*`** trong `package.json`.
  - Bắt buộc khai báo đầy đủ: `VITE_BACKEND_API_CORE`, `VITE_BACKEND_API_RFA`, `VITE_URL_PDF_WORKER_FILE`, và cấu hình URL riêng cho từng app để link trong email trỏ đúng (STT 3, 56).
  - Kiểm tra giữ lại các biến `VITE_UNAUTHORIZED_DESCRIPTION`, `VITE_UNAUTHORIZED_DESCRIPTION_AFTER`, `VITE_UNAUTHORIZED_SUPPORT_LINK` (đã xác nhận v4 vẫn hỗ trợ tại `frontend-core/src/misc/config.ts:74-80`).
- **Backend (`backend-core`, `backend-rfa`, `rfa-jobs`):**
  - `REDIS_URL`: **Bắt buộc dựng Redis riêng** cho eOffice DOJI (không dùng chung DB Redis với app khác vì `MasterDataCacheService.resetAll()` trong v4 xóa toàn bộ key trên Redis — STT 19).
  - `CURRENT_USER_CACHE_TTL=600`: giữ TTL cache user 10 phút như DOJI v3 (mặc định v4 là 1800 giây — STT 2).
  - Biến cron cho `rfa-jobs` (để chỉ chạy T2–T6 như DOJI v3): `CRON_SEND_MAIL`, `CRON_SEND_MAIL_SECOND`, `CRON_NOTIFICATION_NEED_TO_HANDLE_MAIL`, và `CRON_MONTHLY_SUPPLIES_REMINDER="0 6 * * *"`.

### 4.3 Thứ tự Migrate Dữ liệu MongoDB (tổng hợp cùng `MIGRATE-DATA-DOJI.md`)
1. **Trước khi bật service v4 (Backup DB trước!):**
   - `groups`: Copy `displayName` -> `description` (với nhóm có `displayName != name`) và sinh `unsignedName` cho toàn bộ nhóm cũ (STT 92 — làm trước khi v4 ghi đè `displayName = name`).
   - `emailtemplates`: Đổi mã `TASK_RECALL` -> `TASK_REVOKE` (STT 96).
   - `workshifts`: Gán trường `department` tương ứng cho các ca làm việc cũ chỉ có `pnl` (STT 17, 95).
   - `workflowconfigs`: Gán `category` mặc định cho các quy trình cũ. *(Lưu ý: việc chuyển `allowNotifyPeopleOrGroup` sang khóa chia quyền theo sự kiện tách ra migrate riêng sau, không copy mù — STT 85, 97).*
   - `referencedatas`: Kiểm tra `db.referencedatas.distinct('appType')` đảm bảo nằm trong enum v4 (STT 8).
   - `roles` / `permissions`: Gán quyền `AccessAdminPage` (và `ManageOnLeave` nếu dùng) cho nhóm quản trị (STT 101 — thiếu sẽ ẩn lối vào trang Admin).
   - `appsettings`: Seed các key ở mục 4.1 (đầy đủ `dataType`).
2. **Ngay sau khi bật service v4 (trước khi mở cho end-user):**
   - Chạy tay 1 lần job `update-user-handle-request` để điền `currentHandler` và `processedBy` cho các phiếu cũ (STT 31 — thiếu thì tab Đang xử lý / Đã xử lý sẽ thiếu dữ liệu).
   - Up lại tài liệu Hướng dẫn sử dụng lên hệ thống mới (STT 51 — v4 lưu DB `UserManualDocEntity`, không đọc thư mục `/data/UserManual` cũ).
   - Kiểm tra list-config màn `/admin/users` xem đã có các cột export `jobTitle`, `code`, `directManager.fullName` (đã xác nhận BE v4 `UserService.getDataUsers` **đã populate sẵn** `directManager` và `groups` khi `exportExcel: true`).
3. **Không cần migrate (đã chốt):**
   - Bàn giao công việc `hand-over` (STT 34, 88, 100 — lên bản mới sạch), thông báo `notifications` (STT 28), ký số `DigiSignAccount` (STT 77), cột `relateditems.autoCreate` (nullable, bản ghi cũ xóa bình thường — STT 50), đặt xe & phòng họp (STT 32, 33, 78–83).

### 4.4 Kiến trúc triển khai & Các module ngoài phạm vi Core/RFA
- **Tách 2 tiến trình BE:** v4 tách `backend-core` (cổng `28290`, `ensureIndexes: true`) và `backend-rfa` (cổng `28291`, `ensureIndexes: false`). Hai file `nginx.conf` mẫu trong repo hiện nghe cùng cổng `26292` nhưng tách rời -> **cần dựng cấu hình Nginx chung** chia route `/api/` giữa Core và RFA (STT 3).
- **Các module có trong v3 nhưng KHÔNG có trong 7 repo v4 này:** `AM` (gồm cả `AppOfficeAddin` Outlook Add-in, `EXTEND_DEADLINE_URGEN`, `TMS_ICON_CLOCK_NOT_LATE`), `DMS`, `TVTL`, `TVTL-TT`, `Dataroom`, `Intranet`. Cần xác nhận DOJI có đang vận hành production các phân hệ này không để bố trí nâng cấp repo tương ứng hoặc chạy song song.

---

## 5. Danh sách 5 điểm trong bảng 101 conflict vẫn đang chờ PM DOJI chốt

(Không bỏ qua khi go-live vì ảnh hưởng trực tiếp nghiệp vụ nếu chưa chốt xong):
1. **STT 22 (BE Core U30):** Một số field entity lõi.
2. **STT 36 (BE RFA U24):** Token `[region]` trong công thức sinh mã phiếu (`RequestService.generateCode`).
3. **STT 57 (FE RFA-A U01):** Nghiệp vụ Thu hồi (Recall -> Revoke), bao gồm `ActionBar`, `RFARecallModal` và **nút thu hồi trên mobile RFA** (v3 có, v4 không có).
4. **STT 74 (FE RFA-B U10):** Dashboard RFA (gộp — kiểm tra xem DOJI có bật không).
5. **STT 76 (FE RFA-B U19):** Sơ đồ tiến trình phê duyệt (`WorkflowStage` — xử lý hiển thị action cũ khi thu hồi / Bug 97311).
