# be1 result (36 commit, repo Doji D:/temp7/ngo-backend, nền v3.0.1)

Ký hiệu v3.0.1 = `git show refs/remotes/origin/v3.0.1:<path>` trong repo tương ứng. CORE = `D:/temp7/v4/backend-core`, LIB = `D:/temp7/v4/backend-core-lib`, RFA = `D:/temp7/v4/backend-rfa`.

| SHA | Ticket/tiêu đề | Trạng thái | Chứng cứ / STT / việc cần làm |
|---|---|---|---|
| a0491baab4 | Thêm post check delay | NHIEU-COMMIT | Thêm `POST misc/postcheck-delay` (@Public, delay 30s). Sửa tiếp bởi 870182bf4d và 40ae6675c5; xét ở 40ae6675c5. |
| 870182bf4d | Fix lỗi type | NHIEU-COMMIT | Chỉ thêm kiểu `ms: number` cho commit a0491baab4; xét ở 40ae6675c5. |
| 40ae6675c5 | Fix lỗi type | NGOAI-PHAM-VI | Endpoint chẩn đoán timeout nginx/healthcheck (env/deploy), không phải nghiệp vụ. v3.0.1 không có `postcheck-delay` (CORE `libs/00.core/src/controllers/misc/misc.controller.ts:70` chỉ có `postcheck`). Là endpoint public treo 30s (rủi ro DoS); nếu user muốn giữ nguyên thì thêm 7 dòng vào CORE misc.controller.ts, không cần cờ. Không có dòng Excel. |
| 335b4625f5 | update giờ chạy job rfa | CO-SAN | Doji đổi cron `notificationNeedToHandleMail` thành 15h và bỏ `runSecond` 17h. v3.0.1 RFA `jobs/rfa-jobs/src/app/jobs/notificationNeedToHandleMail.ts:40` đọc cron từ env `CRON_NOTIFICATION_NEED_TO_HANDLE_MAIL` (`jobs/rfa-jobs/src/app/environments/index.ts:8`), mặc định 7h, không có `runSecond`. Việc cấu hình: Doji đặt env `CRON_NOTIFICATION_NEED_TO_HANDLE_MAIL="0 15 * * 1-5"`; không port code. |
| 4da97b69dd | sửa config job | NGOAI-PHAM-VI | `ecosystem.config.js`: `isAm` đọc nhầm `DMS_APP_ENABLED`, sửa thành `AM_APP_ENABLED`. Là cấu hình AM/deploy; `ecosystem.config.js` v3.0.1 không có biến isAm/AM_APP_ENABLED. |
| 47a4a616dd | Xóa api mobile | NGOAI-PHAM-VI | Chỉ `nginx.conf` (deploy). |
| 692e0e9d12 | Thêm API mobile + addin | NGOAI-PHAM-VI | Chỉ `nginx.conf` (deploy). |
| eae6c85134 | update add-in | NHIEU-COMMIT | `auth.guard.ts` đổi `tenant = process.env.TENANT \|\| "common"`; bị 166f066cfb hoàn lại. Xét ở 166f066cfb. |
| 3e10f6640b | update API cho add-in | NGOAI-PHAM-VI | Sửa `libs/am/.../assignment.service.ts` (AM). |
| ec0c3fb973 | thêm log | NHIEU-COMMIT | Thêm `POST activity-logs/log-add-in` @Public; sửa tiếp bởi af6f3960d7, 6e4e7f8508; xét ở 6e4e7f8508. |
| af6f3960d7 | update lưu log | NHIEU-COMMIT | `log-add-in` ghi bằng `SYSTEM_USER_ID` (`parentId`, `{user: userSys}`); xét ở 6e4e7f8508. |
| bd8ec408d7 | fix lỗi không gửi thông báo đến hạn PGV | NGOAI-PHAM-VI | `jobs/am-jobs` (AM). |
| 20fb4fb3bb | Comment mobile + addin | NGOAI-PHAM-VI | Chỉ `nginx.conf`. |
| 6e4e7f8508 | Fix lỗi merge code | XUNG-DOT | STT 4 (BE Core U6, Nhật ký hoạt động): Doji có `POST /activity-logs/log-add-in` (`activity-log.controller.ts:53-66`, @Public, `type:'system'`, user `SYSTEM_USER_ID`); v3.0.1 không có (CORE `libs/00.core/src/controllers/activity-log/activity-log.controller.ts`, grep rỗng). Excel STT 4: G=GOP (thêm lại sau cờ mới `ACTIVITY_LOG_ADDIN_ENABLED`, cân nhắc kiểm tra vì public), K="đã chốt", L="bỏ qua". G và L mâu thuẫn nhau (GOP có cờ vs "bỏ qua"): KHONG-CHAC, cần caller xác nhận; nếu port thì thêm vào CORE controller kèm UserService inject. |
| ccd787bf8b | comment tạm mobile + addin | NGOAI-PHAM-VI | Chỉ `nginx.conf`. |
| d8168d5c80 | (no message) department: searchDeparmentInfo, getAllHigherCode, getAllSubDepartment, updateKeyFieldsOfDepartment, checkDepartmentHaveUsers, softDeleteDepartment, getDataOrgExportExcel, quyền ManageDepartmentInformation, lọc deleted ở searchDepartmentInChart | CO-SAN | v3.0.1 có đủ: LIB `libs/00.core-service/src/services/department/department.service.ts` `searchDeparmentInfo` :1152, `getAllHigherCode` :1182, `getAllSubDepartment` :1215, `updateKeyFieldsOfDepartment` :1303, `checkDepartmentHaveUsers` :1385, `softDeleteDepartment` :1401, `getDataOrgExportExcel` :1414, filter `deleted:{$ne:true}` trong `searchDepartmentInChart` :991; CORE `libs/00.core/src/controllers/department/department.controller.ts` route `search-department-info/:id` :272, `update-key-fields-of-department/:id` :281, `check-department-have-users/:id` :308, `soft-delete-department/:id` :314, `get-all-sub-department` :319, `get-all-higher-code` :347, `get-data-org-export-excel` :353; `PermissionType.ManageDepartmentInformation` LIB `libs/00.core-shared/src/consts/index.ts:22`; validation CORE `department.validation.ts:125`. Lưu ý v3.0.1 bọc thêm `assertCanView` ở vài route (khác phân quyền, có thể là mục Excel khác; STT 10 chỉ nói limit 20 và `$elemMatch`). |
| 655778515a | cập nhật phòng ban (cho update phòng ban cha), fix check users kiêm nhiệm | CO-SAN | `newParentCode` ở LIB department.service.ts:1303-1327, controller :281-305, validation :125-129 (`newCode` optional, `newParentCode`); `checkDepartmentHaveUsers` có nhánh `departmentInfo` kiêm nhiệm LIB :1385-1399; route `get-all-sub-department` CORE controller :319. Khác nhỏ: v3.0.1 viết `departmentInfo:{departmentId:{$in}}` thay vì `$elemMatch as any` (Excel STT 10 L="v4": giữ v3.0.1). |
| 8cc3126e63 | fix lỗi lấy sai user trong phòng ban tại cây CCTC (RFA) | XUNG-DOT | STT 10 (BE Core U14, Cây phòng ban và nhóm), quyết định L="v4" (K "đã chốt"): giữ v3.0.1. v3.0.1 đã có `getAllUserInDepartmentsRecursion` LIB department.service.ts:910 và route CORE department.controller.ts:209, chỉ khác `$elemMatch` (v3.0.1 dùng `departmentInfo:{departmentId:{$in}}`). Excel dặn viết test user kiêm nhiệm, chỉ đổi sang `$elemMatch` nếu test hỏng. |
| 32124cd436 | cập nhật thông tin kiêm nhiệm của user khi cập nhật phòng ban (RFA) | CO-SAN | LIB department.service.ts:1330-1383 cập nhật `departmentName`/`departmentCode` trong `departmentInfo` của user sau `updateKeyFieldsOfDepartment` (có try/catch log, giống Doji), chỉ khác không dùng `$elemMatch` (STT 10 L="v4"). |
| 2adba43b36 | [#85462] Lỗi không chọn được phòng ban kiêm nhiệm ở quy trình | CO-SAN | Doji thêm `departmentInfo: 1` vào `$project` của `PrincipalDAL`. v3.0.1 LIB `libs/00.core-service/src/services/principal/principal.dal.ts:72` (cũng :387, :640). Lưu ý working tree LIB đang có sửa chưa commit ở file này (STT 9), không ảnh hưởng. |
| 5afe4716e4 | Mowr comment code | NGOAI-PHAM-VI | Chỉ `nginx.conf`. |
| 7d42950900 | merge code task v3 | NGOAI-PHAM-VI | `libs/am/.../assignment.service.ts` (AM). |
| 2c37d40fb6 | [#85930] fix mất người viewer khi chuyển xử lý | NGOAI-PHAM-VI | AM assignment. |
| 0e112eb234 | fix: duplicate people | NGOAI-PHAM-VI | AM assignment. |
| 922c05e1eb | fix: duplicate nguoi chu tri | NGOAI-PHAM-VI | AM assignment. |
| e9918be96d | [#85834] Thêm chức năng từ chối tiếp nhận | NGOAI-PHAM-VI | Toàn bộ `libs/am` (AM). |
| da78a4c0b4 | limit fields | NGOAI-PHAM-VI | AM assignment. |
| 36160f4e1e | fix bugs 86236, 86240 | NGOAI-PHAM-VI | AM assignment. |
| c43c9ced32 | Thêm log loginNameQuery | NHIEU-COMMIT | `auth.guard.ts` thêm `console.logs`/log `loginNameQuery`; sửa tiếp bởi 1eb7a81006, 8a72974d7d (đã gỡ log), 166f066cfb. Xét ở 166f066cfb. |
| 1eb7a81006 | Fix lỗi code | NHIEU-COMMIT | `console.logs` thành `console.log`; bị 8a72974d7d gỡ. Xét ở 166f066cfb. |
| b024856ea9 | fix bug truong nghiepVu eform | NGOAI-PHAM-VI | `libs/am/.../assignment-mail-support.service.ts` (AM). |
| 8a72974d7d | Fix lỗi type | NHIEU-COMMIT | Gỡ log và đưa `cacheKey` ra ngoài `try`; xét ở 166f066cfb. |
| 166f066cfb | Back lai code cu | NGOAI-PHAM-VI | Hoàn lại `tenant = 'common'` (bỏ `process.env.TENANT`), chỉ thêm dòng trống. Net effect của chuỗi eae6c85134, c43c9ced32, 1eb7a81006, 8a72974d7d, 166f066cfb so với trước là rỗng: không có gì cần port. `AuthGuard` đã nằm ở Excel STT 2 (GOP) riêng. |
| 2190d858b2 | Ticket 88467: DOJI Office - job nhắc việc không gửi mail T7/CN | XUNG-DOT | Phần RFA: `notificationNeedToHandleMail` đổi sang `MONDAY_TO_FRIDAY_3PM`; `overdue-mail` đổi sang `MONDAY_TO_FRIDAY_7AM`/`4PM`. STT 37 (BE RFA U27, Job overdue-mail), quyết định L="v4" (K "đã chốt"): lấy job v3.0.1 (RFA `jobs/rfa-jobs/src/app/jobs/overdue-mail.ts:54-60`: mail 1 mỗi giờ, mail 2 7h, cron từ env `CRON_SEND_MAIL`, `CRON_SEND_MAIL_SECOND`; chỉ chạy ngày có `WorkShift`, nên T7/CN không có WorkShift thì job tự bỏ qua). Việc cho Doji (cấu hình, không code): đặt `CRON_SEND_MAIL`, `CRON_SEND_MAIL_SECOND`, `CRON_NOTIFICATION_NEED_TO_HANDLE_MAIL` dạng `* * * * 1-5`, và tạo WorkShift ngày làm việc. Phần AM (`jobs/am-jobs/*`, `libs/am/.../assignment-report.*`) NGOAI-PHAM-VI. |
| 008ccc0923 | Ticket 85864: lỗi import excel phòng ban sơ đồ tổ chức | CO-SAN | Doji thêm `level: item.level` vào `dataAdd` khi import phòng ban. v3.0.1 LIB `libs/00.core-service/src/services/department/department.service.ts:155` (cũng :499). |
| c669248580 | sửa lỗi báo cáo | NGOAI-PHAM-VI | `libs/am/.../assignment-report.dal.ts` và `.service.ts` (AM). |

## Danh sách CAN-PORT gom theo repo đích

Không có commit nào ở trạng thái CAN-PORT trong chunk be1.

Việc treo cần caller quyết định (không phải CAN-PORT):
- Repo `backend-core`, file `libs/00.core/src/controllers/activity-log/activity-log.controller.ts`: `POST /activity-logs/log-add-in` (STT 4). Excel mâu thuẫn (G=GOP có cờ `ACTIVITY_LOG_ADDIN_ENABLED`, L="bỏ qua"). Nếu cần port: thêm endpoint @Public, inject `UserService`, ghi `type:'system'`, `parentId` và `{user}` = user `SYSTEM_USER_ID`, bọc cờ AppSetting, nên kiểm tra thêm vì public.
- Repo `backend-core`, `libs/00.core/src/controllers/misc/misc.controller.ts`: `POST misc/postcheck-delay` (tùy chọn, hiện xếp NGOAI-PHAM-VI).
- Cấu hình Doji (env, không code): `CRON_SEND_MAIL`, `CRON_SEND_MAIL_SECOND`, `CRON_NOTIFICATION_NEED_TO_HANDLE_MAIL` chỉ T2-T6 (xem 335b4625f5, 2190d858b2).
