# Báo cáo merge Doji (`deploy/doji`) lên v3.0.1

Trạng thái: code đã sửa ở **working tree, chưa commit**, trong `D:/temp7/v4/*` (nhánh `merge/doji`, tạo từ v3.0.1). Các commit port tạm trước đó đã được reset về v3.0.1, nên toàn bộ thay đổi hiện chỉ là file đã sửa. **Chưa build, chưa test** (chưa có `node_modules`).
Phạm vi: core + rfa + admin. Quy tắc: v3.0.1 thắng khi trùng chức năng; chỗ xung đột theo `BANG-101-DIEM-CONFLICT-DOJI.xlsx`. Chi tiết từng commit Doji: `report/merge-doji/*.md`.

## 1. Kết quả

Đã quét 142 commit BE và 170 commit FE của Doji (từ merge-base v35). Phần lớn rơi vào "v3.0.1 đã có sẵn" hoặc "v3.0.1 thắng". Code thực sự được port gồm 8 nhóm, tất cả đều nằm sau cờ AppSetting mặc định tắt (tắt = hành vi v3.0.1) trừ chỗ ghi khác.

| # | Việc port | Repo | Cờ / Ghi chú | Nguồn |
|---|---|---|---|---|
| 1 | Sắp xếp người theo cấp bậc (`jobLevel`) trong chọn người | backend-core-lib, backend-core, frontend-core | `PEOPLEPICKER_SORT_JOB_LEVEL_ENABLED` | STT 9 |
| 2 | Giới hạn org chart theo đơn vị | frontend-core | `PEOPLEPICKER_LIMIT_BY_PNL_ENABLED` | STT 47 |
| 3 | Khóa xóa phiếu liên quan tự tạo | backend-core-entity, backend-core-lib, frontend-core | `RELATED_ITEM_LOCK_AUTO_CREATE_ENABLED`; thêm cột `autoCreate` | STT 50 |
| 4 | Logo HTML tùy biến | frontend-rfa | `LOGO_APP_CUSTOM_HTML_ENABLED` | STT 66 |
| 5 | Kế thừa chuỗi phiếu liên quan khi tạo phiếu từ phiếu (`idsRelatedItems`) | backend-rfa | `RFA_CREATE_FROM_RFA_INHERIT_RELATED_ITEMS_ENABLED`; related-item trả thêm `status` | Ticket 92935, Bug 92430 |
| 6 | Cảnh báo preview file không hỗ trợ | frontend-core | `PREVIEW_UNSUPPORTED_WARNING_ENABLED` (Doji tự bật nếu muốn; danh sách Doji chặn nhầm video) | Bug 117564/118214 |
| 7 | Prop `setLoading` cho Comment, `toolbarRightShrinkable` cho PageContainer | frontend-core | Prop tùy chọn, không đổi hành vi mặc định | Ticket 91985 |
| 8 | `formatDate` cho cột tùy biến ở trang tìm kiếm | frontend-rfa | Mặc định không đổi | Task 113900 |
| 9 | Home admin Option2: lưới 2 cột + badge số lượng | frontend-admin | `HOME_OPTION2_GRID_ENABLED` (Doji cần seed = true) | Task 103336 |

## 2. File đã sửa

- backend-core: `principal.controller.ts`, `validations.ts`
- backend-core-lib: `principal.dal.ts`, `principal.service.ts`, `related-item.service.ts`
- backend-core-entity: `related-item.entity.ts`
- backend-rfa: `consts/index.ts`, `request.entity.ts`, `related-item.service.ts`, `request.service.ts`
- frontend-core: `PageContainer.tsx`, `Preview.tsx`, `Comment.tsx`, `Input.tsx`, `context.tsx`, `PeoplePicker.tsx`, `PeoplePickerOrgChartRender.tsx`, `Group.tsx`, `prepare-settings.ts`, `principal-service.ts`, `related-item-service.ts`, mới `utils/preview-support.ts`
- frontend-rfa: `ClientLogo.tsx`, `07.search/01.SearchList.tsx`
- frontend-admin: `04.home/.../const.ts`, `ContentOption2.tsx`, mới `ContentOption2Grid.tsx`

## 3. Không port (có lý do)

- **v3.0.1 đã có sẵn:** nhóm Department (cập nhật khóa, xóa mềm, kiêm nhiệm), thu hồi (nằm trong `WorkflowRevokeService`), tạo phiếu từ phiếu (92281), hạn xử lý (117452), chọn cả nhóm trong PeoplePicker, thêm nhanh user ở org-chart (92488), phân trang tham chiếu (101552).
- **v3.0.1 thắng (Excel ghi "v4"/"v3"):** toàn bộ vùng Cài đặt/Admin (STT 89–101), ký số (STT 58, 77), in chữ ký theo bước (STT 87), `disableSendEmail`/`syncStatus` (STT 40), TinyMCE, Number/Calculator, job nhắc việc T2–T6 (STT 37), `postcheck-delay`, add-in log.
- **Ngoài phạm vi:** xe, phòng họp, AM, DMS, TVTL, SharePoint, env/build Doji.

## 4. Chưa làm

**Chờ PM:** STT 22, 36 (`[region]`), 57 (thu hồi: ActionBar, `RFARecallModal`, mobile), 74, 76 (kể cả commit `7b4e2bed95` ở WorkflowStage).

**Cần bạn quyết định:**
1. **Task 118030** (commit `098050283b`, `c4ed6fc208`): gộp API quy trình về một API. Đổi chữ ký nhiều hàm workflow, v3.0.1 đã khác (STT 67 ghi "v4"), FE phải gọi API gộp, và là thay đổi mới nhất của Doji. Chưa port.
2. **STT 19 (Redis):** ghi chú "thêm redis" còn mơ hồ. `resetAll()` của v3.0.1 xóa toàn bộ khóa Redis nên nguy hiểm nếu dùng chung. Chưa làm.
3. **Cột export `allowManageSignature`/Job level ở UserList v3.0.1:** chưa kiểm tra.

## 5. Việc cấu hình khi lên Doji

Seed AppSetting `true` cho các cờ muốn bật: `HOME_OPTION2_GRID_ENABLED`, `RFA_CREATE_FROM_RFA_INHERIT_RELATED_ITEMS_ENABLED`, `RELATED_ITEM_LOCK_AUTO_CREATE_ENABLED`, `PEOPLEPICKER_SORT_JOB_LEVEL_ENABLED`, `PEOPLEPICKER_LIMIT_BY_PNL_ENABLED`, `LOGO_APP_CUSTOM_HTML_ENABLED`, và `PREVIEW_UNSUPPORTED_WARNING_ENABLED` nếu cần. Mọi AppSetting mới bắt buộc có `dataType`. Migrate data và env/build: xem `MIGRATE-DATA-DOJI.md`.

## 6. Rủi ro

- Chưa build/type-check: cần cài dependency rồi build 7 repo trước khi tin kết quả.
- `idsRelatedItems` thêm field vào entity request: cần kiểm tra index và dữ liệu cũ khi chạy thật.

---

## 7. Cập nhật lượt 2: kiểm từng commit (312/312)

9 agent kiểm từng commit Doji (BE 142, FE 170), mỗi commit một dòng. Sổ chi tiết: `report/merge-doji/ledger/*-result.md`.

| Trạng thái | Số commit |
|---|---|
| Ngoài phạm vi (AM, env/build/docker, plan, test) | 193 |
| Xung đột, Excel chốt (đa số lấy v3.0.1) | 43 |
| v3.0.1 đã có sẵn (có file:dòng chứng minh) | 26 |
| Bị commit sau ghi đè | 23 |
| Đã port | 20 |
| Cần port (đã làm ở lượt 2) | 7 |
| Tổng | 312 |

Việc port thêm ở lượt 2 (chưa commit, chưa build):
- **backend-rfa:** `completedDate: null` khi mở lại task thu hồi; `RequestService.updateReferrersAndNotify` (5 service approve/reject/return/keep-decision/request-to-change gọi, `/update-referrers` gọi lại); Joi và truyền `shareOutside` cho apply-change, skip, reject, return, keep-decision.
- **frontend-core:** điều kiện toolbar TinyMCE trên mobile + media query scss (STT 53); try/catch preview (sau cờ `PREVIEW_UNSUPPORTED_WARNING_ENABLED`).
- **frontend-rfa:** `setLoading` cho `RFANewComment`; `formatDate ?? format` cho cột. Khối `EXPORT_EFORM_MERGE_FIELD_CONFIG` (STT 87) đã port rồi **gỡ lại** theo ghi chú "v4" của Excel (không tìm thấy khóa này trong code Doji).
- **frontend-admin:** `onClick` thay `getElementById` ở Home Option2 Legacy.

Cố ý không làm: Bug 97311 (xóa action cũ khi thu hồi; v3.0.1 giữ cố ý, quyết cùng STT 76); phần "bỏ lời gọi break/send thủ công" của Task 118030 ở FE (STT 67, 84 lấy v3.0.1; restart ở BE chưa tự phân quyền); `allowManageSignature` khi import user (không dùng ký số); `clear-cache-by-login-name` (không có caller, thiếu `@Permissions`, phòng họp); `log-add-in` (STT 4: Excel mâu thuẫn, đề xuất bỏ).

Cần quyết định thêm: STT 4 (`log-add-in`, bỏ hay làm); STT 53 (Excel ghi GOP nhưng ghi chú "v4", đã port theo cột "Cách làm"); nút thu hồi trên mobile RFA (v3.0.1 không có, Doji có; thêm vào nhóm chờ PM STT 57).

## 8. Config bổ sung khi lên Doji (từ lượt 2)

- Env cron chỉ chạy T2–T6: `CRON_SEND_MAIL`, `CRON_SEND_MAIL_SECOND`, `CRON_NOTIFICATION_NEED_TO_HANDLE_MAIL` (job v3.0.1 còn tự bỏ qua ngày không có ca làm việc).
- AppSetting: `TYPE_UPLOAD` = `{"RFA":"BackendSharepointBE"}`, `NON_AWAIT_BREAK_PMS_REQUEST` = true, `DEFAULT_ACTION_TRIGGER_POPOVER_PEOPLE_PICKER` theo giá trị Doji.
- List-config `/admin/users`: thêm cột export `jobTitle`, `code`, `directManager.fullName` (kiểm BE `getDataUsers` có populate `directManager`).
- Hai lệch nhỏ chấp nhận: v3 không còn cờ `SHOW_BTN_IN_SUGGESTION_GROUP_PEOPLE_PICKER`; wrapper home dùng `px-10 py-5` thay `p-5`.
