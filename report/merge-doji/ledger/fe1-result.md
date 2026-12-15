# Ledger fe1 (FE Doji, 34 commit) - nền v3.0.1

Đường dẫn v3.0.1 viết tắt: CORE = `D:/temp7/v4/frontend-core/src`, RFA = `D:/temp7/v4/frontend-rfa/01.libs/01.rfa/src`, ADM = `D:/temp7/v4/frontend-admin/01.libs`. Excel = BANG-101-DIEM-CONFLICT-DOJI.xlsx.

| SHA | Ticket/tiêu đề | Trạng thái | Chứng cứ / STT / việc cần làm |
|---|---|---|---|
| 11ac191004 | Update upload file (RFADetail breakPermissions bỏ await; AttachmentCard/MainDocCard `useBackendService` luôn true; xóa comment) | XUNG-DOT | STT 44 (Attachment, quyết định: lấy v3, L=v4). v3 không có prop boolean `useBackendService` ở card, kho upload theo AppSetting `TYPE_UPLOAD` ({"RFA":...}) ở CORE/components/attachment/Attachment.tsx:391-397. Cần đặt `TYPE_UPLOAD` RFA = `BackendSharepointBE` khi migrate để giữ hành vi Doji (upload qua BE cho mọi thiết bị ở tab Đính kèm). Lưu ý: ở HEAD Doji MainDocCard đã đổi tiếp thành `!curRFA?.id \|\| isMobile` (commit sau, ngoài chunk này), chỉ AttachmentCard còn `useBackendService` luôn true. Phần breakPermissions không await: CO-SAN, v3 có cờ `NON_AWAIT_BREAK_PMS_REQUEST` ở RFA/pages/01.rfa/01.rfa-detail/00.RFADetail.tsx:3689-3696, cần bật cờ này cho Doji. |
| 2ec624edce | thêm lại parser input number core | NGOAI-PHAM-VI | Commit rỗng (1 parent bb9d6d94b5, `git show --stat` không có file, diff trống) nên không có gì để port. Liên quan chức năng NumberField = STT 42 (lấy v3). |
| a483b5a8aa | fix: reponsive module home | CO-SAN | ADM/04.home/src/pages/protected/01.HomeContent/00.Content.tsx:69 (`flex flex-col md:flex-row md:gap-x-8 app-list flex-wrap max-w-[697px] px-4 justify-center`) và :85 (`... md:w-[19rem] md:h-32 app-list-item`, đã bỏ `mx-4`) giống hệt Doji. Chỉ khác vặt: wrapper dòng 65 v3 là `px-10 py-5` (Doji `p-5` + class `app-list-wrap`); chỉ ảnh hưởng thẩm mỹ. |
| 2322bd1d7f | Merged PR 14283: lệch yarn lock v3/main | NGOAI-PHAM-VI | Chỉ `yarn.lock` (build/dependency). |
| 85b66487d2 | Thêm build dojisit | NGOAI-PHAM-VI | `02.apps/01.main/package.json` script build:dojisit (env/build/deploy). |
| 4e1446a194 | Update setting chữ ký số (CreateSignatureModal luôn hiện Select đơn vị) | XUNG-DOT | STT 77 (Chữ ký cá nhân; đã chốt dev: Doji không dùng ký số, lấy v3, không cần cờ). v3 giữ nhánh `if (historySignRegistrationForm)` ở RFA/pages/12.signature/03.CreateSignatureModal.tsx:195, và modal tạo chữ ký không còn được gọi (STT 77). |
| 7aaac005ea | Thêm folder dojisit | NGOAI-PHAM-VI | `02.apps/01.main/env/dojisit/.env.*` (env). |
| 9bf9e04da9 | Update api sit | NGOAI-PHAM-VI | `.env.production` dojisit (env). |
| fc183781ce | Fix lỗi merge code | NGOAI-PHAM-VI | `package.json` chỉ gỡ marker conflict, thêm script `serve:phulongsit` (khách khác, build). |
| d326efdf70 | Fix lỗi merge code | NGOAI-PHAM-VI | Giống fc183781ce (script serve phulongsit/shbsit, build). |
| f30d9ce5cb | Fix lỗi merge code | NGOAI-PHAM-VI | Gỡ enum `SHOW_TAB_MEMBER_PLAN`, `SHOW_COLUMN_WBS_PLAN` khỏi prepare-settings.ts: cờ của Plan/TVTL. v3.0.1 vẫn có hai enum này (CORE/contexts/prepare/prepare-settings.ts:1156,1159), vô hại. |
| eb04091ca0 | PR 15760: Thêm cột export excel user (RFA) (Job Title, Code, Direct Manager) | XUNG-DOT | STT 93 (Người dùng, dev chốt: dùng v3). Màn Users nay ở ADM/07.admin/src/pages/public/06.setting/05.users/01.UserList.tsx:495-575: export theo `config.columnConfigs` (cấu hình DB, `dataIndexExcel`, `disableExcel`), không còn mảng headers cứng. Việc cấu hình khi migrate: thêm cột jobTitle, code, directManager.fullName vào list-config của trang `/admin/users` nếu Doji vẫn cần (chưa kiểm BE `getDataUsers` có populate directManager). |
| 1d55347ed2 | PR 15782: ẩn filter loại công việc và trạng thái list PGV admin | NGOAI-PHAM-VI | AM (`01.libs/03.am`, phiếu giao việc). |
| 9d79c5aa9b | no message (thêm sửa/xóa/export phòng ban; service + const + OrgChart + DepartmentInfoModal) | XUNG-DOT | STT 89 và 90 (Cơ cấu tổ chức; quyết định: lấy v3, L=v4). Màn nay ở ADM/07.admin/src/pages/public/06.setting/01.org-chart/ (01.OrgChart.tsx, 02.DepartmentInfoModal.tsx). Phần core service CO-SAN: CORE/services/department/department-service.ts:191-247 (searchDepartmentInfo, updateKeyFieldsOfDepartment, checkDepartmentHaveUsers, softDeleteDepartment, getAllHigherCode, getDataOrgExportExcel). Quyền `ManageDepartmentInformation` có ở RFA/commons/misc/const.ts:214,545 (v3 không có UI dùng, đúng như STT 90). Commit này còn chứa marker conflict `<<<<<<<` trong code Doji (không port). |
| 376fa4c11e | no message (department-service format + gỡ marker conflict) | CO-SAN | Chỉ format lại và để lại các hàm department; v3 đã có đầy đủ: CORE/services/department/department-service.ts:191-247. |
| f74e8c2710 | update phòng ban (cho update phòng ban cha) | XUNG-DOT | STT 90 (lấy v3). Form v3 đã hỗ trợ đổi cha: ADM/.../01.org-chart/02.DepartmentInfoModal.tsx:555-576 (`updateData.parentCode`, `updateDepartmentDetail`). Phần core CO-SAN: `DepartmentPicker` props `alwaysExpandRoot`/`excludeCode` ở CORE/components/department-picker/01.DepartmentPicker.tsx:116-118,330,1187; service `updateKeyFieldsOfDepartment(id,{newName,newCode,newParentCode})` ở department-service.ts:197. |
| d7123ad5a4 | update PR (DepartmentInfoModal RFA) | XUNG-DOT | STT 90 (lấy v3); file RFA cũ `06.setting/01.org-chart/03.DepartmentInfoModal.tsx` không còn route (v3 dùng bản ADM). |
| 7ef75c32f1 | update PR (DepartmentInfoModal RFA) | XUNG-DOT | STT 90 (lấy v3), như trên. |
| 5990a43d79 | fix lỗi load cây phòng ban khi cập nhật phòng ban | XUNG-DOT | STT 89 (lấy v3). Phần service (type `getAllHigherCode`) CO-SAN ở CORE department-service.ts:237-241; OrgChart RFA thay bằng ADM/.../01.org-chart/01.OrgChart.tsx. |
| bfa23567fb | fix lấy sai user trong phòng ban tại cây CCTC (RFA) | XUNG-DOT | STT 89 (lấy v3). `getAllUserInDepartmentsRecursion` CO-SAN ở CORE department-service.ts:83-90. |
| 19134fa843 | [#84891] Cấu hình click/hover People Picker | CO-SAN | Cờ `DEFAULT_ACTION_TRIGGER_POPOVER_PEOPLE_PICKER`: CORE/contexts/prepare/prepare-settings.ts:1178; dùng ở CORE/components/Avatar.tsx:389,1592 (`trigger={trigger \|\| defaultTrigerAction \|\| "hover"}`), :571 (cursor-pointer), PeoplePicker.tsx:700,1327,1385 (`noShowPopover={defaultTrigerAction==="click"}`); DepartmentPicker `mouseEnterDelay={timeOpenPopover \|\| 1}` ở :1062,1120,1142. Cần đặt giá trị cờ cho Doji khi migrate. |
| d0fffbf1fe | fix: type action avatar | CO-SAN | Cùng chứng cứ 19134fa843 (Avatar.tsx:383-392 đọc bằng `getSetting`). |
| 05f0a95967 | chọn toàn bộ user trong group thay vì chọn group phê duyệt (RFA) | CO-SAN | Prop `canSelectAllUsersInGroup`: CORE/components/people-picker/PeoplePicker.tsx:201,321,391-392; truyền ở RFA/pages/08.workflow-config/03.1.WorkflowConfigStepPO.tsx:340. Enum `SHOW_BTN_IN_SUGGESTION_GROUP_PEOPLE_PICKER` có ở prepare-settings.ts:235 nhưng v3 không đọc nữa (nút luôn hiện khi prop bật, không gate bằng cờ); khác biệt nhỏ chấp nhận được. |
| 791b4677f1 | thêm icon ở label vai trò PGV (Doji) | NGOAI-PHAM-VI | AM (`03.am` assignment). |
| ff57944cf9 | pick code v3 task 85834 | NGOAI-PHAM-VI | 16/17 file là AM. Phần core duy nhất (prepare-settings enum) CO-SAN: `ARRAY_REQUEST_TYPE_SAVE_WITH_SUBMIT` :1181 (dùng ở RFA/pages/01.rfa/01.rfa-detail/00.RFADetail.tsx:729), `SHOW_COLUMN_WARNING_DEADLINE_PLAN` :1186, `ENABLE_EXPORT_RFA_JOB_TITLE` :1189 (dùng ở RFA/commons/services/request/request-service.ts:1365), `HIDDEN_COLUMN_DESCRIPTION_IN_EXPORT_EXCEL` :1384, `REFUSE_ASSIGNMENT` :1387. |
| 5868b145c4 | PR 16278: [#85930] chuyển xử lý khi not started | NGOAI-PHAM-VI | AM (assignment). |
| 643f574b36 | PR 16305: fix bugs 86240, 86237 | NGOAI-PHAM-VI | AM (assignment). |
| 1e4b759988 | fix icon close doji | NGOAI-PHAM-VI | AM `commons/components/icons/Icon.tsx`. |
| f38d9397c9 | fix icon close doji | NGOAI-PHAM-VI | AM, như trên. |
| a277a0427f | Ticket 86857: thêm cột các báo cáo (Office) | NGOAI-PHAM-VI | AM `04.report/01.assignments`. |
| a7c0838ee1 | Ticket 88466: setting thay nền đồng hồ | NGOAI-PHAM-VI | AM (am-icons, DueDateRender). |
| 1cbc134faa | Ticket 88466 (setting đồng hồ) | NGOAI-PHAM-VI | AM; enum `TMS_ICON_CLOCK_NOT_LATE` thêm vào core prepare-settings.ts chỉ dùng cho AM (v3.0.1 chưa có enum này, không cần vì AM ngoài phạm vi). |
| a641cf575b | Ticket 88466 (DueDateRender) | NGOAI-PHAM-VI | AM. |
| 2fb5c4b691 | Ticket 88759: chặn gửi báo cáo khi upload lỗi | NGOAI-PHAM-VI | AM (ProgressReportModal, ReportComplete*). |

## Danh sách CAN-PORT gom theo repo đích

Không có commit nào CAN-PORT trong chunk fe1.

Việc cấu hình/migrate rút ra (không phải port code):
- AppSetting `TYPE_UPLOAD` = {"RFA":"BackendSharepointBE"} để giữ upload qua BE (11ac191004, STT 44).
- AppSetting `NON_AWAIT_BREAK_PMS_REQUEST` = true (11ac191004).
- AppSetting `DEFAULT_ACTION_TRIGGER_POPOVER_PEOPLE_PICKER` (click/hover) theo giá trị Doji (19134fa843).
- List-config trang `/admin/users`: thêm cột export jobTitle, code, directManager.fullName (eb04091ca0, STT 93); kiểm BE `getDataUsers` có populate `directManager`.
