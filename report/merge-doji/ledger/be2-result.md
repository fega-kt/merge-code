# Ledger be2: kiểm 36 commit Doji (ngo-backend) so với v3.0.1

Nền v3.0.1 = `git show refs/remotes/origin/v3.0.1:<path>` của `D:/temp7/v4/<repo>`. Working tree = nhánh `merge/doji` có sửa chưa commit. Đường dẫn dưới đây là của repo v4 (`core`=backend-core, `lib`=backend-core-lib, `entity`=backend-core-entity, `rfa`=backend-rfa).
Quy ước: "Recall" của Doji = "Revoke" ở v3.0.1 (đổi tên route, service, enum). Xem thêm `d:/project_ai/merge-code/SO-SANH-THU-HOI-DOJI-V3.0.1.md`.

| SHA | Ticket/tiêu đề | Trạng thái | Chứng cứ / STT / việc cần làm |
|---|---|---|---|
| b75f79907e | Revert merge deploy/dojisit (nginx.conf) | NGOAI-PHAM-VI | Chỉ sửa `nginx.conf` (deploy/env). |
| dc7e5e035f | comment mobile (nginx.conf) | NGOAI-PHAM-VI | Chỉ sửa `nginx.conf` (deploy/env). |
| e54f13d4eb | 86857 thêm cột báo cáo | NGOAI-PHAM-VI | AM (`libs/am/.../assignment-list-v3.service.ts`): lookup `assignedTo.department` cho báo cáo giao việc. |
| 4aa7b0d710 | 88467 job nhắc việc không gửi T7/CN | NGOAI-PHAM-VI | AM job (`jobs/am-jobs/.../cron-mail-plan-task.ts`). |
| 6ffa3be428 | update sort user | CO-SAN | (1) Sort user trong nhóm: lib `libs/00.core-service/src/services/principal/principal.dal.ts:611-627` (`showUsersInGroupOfPrincipal` đã có `jobLevelSort` + `$sort {jobLevelSort, loginName}`, ghi chú "đặt là a" giống Doji). (2) `parsePrincipalIdsToUsers`: lib `principal.service.ts:108` `orderBy(uniqBy(users,'id'),'jobLevel')` (Doji bỏ `uniqBy workEmail`, tự sort số; v3.0.1 sort chuỗi theo jobLevel, đủ tương đương). (3) Phần `search`/`group.users` thuộc STT 9, xem 39fa57aee6. |
| 54b935843c | update package.json (script `dojisit`) | NGOAI-PHAM-VI | Chỉ thêm npm script `dojisit` (build/deploy). Bị a51bdb1baf gỡ rồi 8d38c20284 thêm lại. |
| 062b23e048 | 90728 checkbox Chủ trì đổi người phối hợp (blockAssignTo) | NGOAI-PHAM-VI | AM (`assignment.entity/validation/service`). |
| f8b47ee9bb | 90732 tắt nhận email (disableSendEmail) | XUNG-DOT | Thêm `UserEntity.disableSendEmail` + `updateUserValidation.disableSendEmail`. Doji chỉ khai báo, không nơi nào đọc (grep `deploy/doji` chỉ 2 chỗ khai báo). v3.0.1 không có (grep rỗng ở core/lib/entity). Excel STT 22 (BE Core U30, GOP, K="check với pm", L trống): chờ PM, field optional nullable nếu thêm (`entity/libs/00.core/src/entities/user/user.entity.ts`). Excel STT 40 (FE NotificationLimitsModal): bỏ checkbox, lấy v3.0.1. Mặc định theo Excel: không port. |
| e77e374830 | update (format `public` cho UserEntity) | NHIEU-COMMIT | Chỉ thêm `public`, kèm lỗi gõ `isNonAD`→`sNonAD`; commit sau b0ac6d9a2a sửa lại thành `isNonAD`. Không có thay đổi logic. `disableSendEmail` xét ở f8b47ee9bb. v3.0.1 đã có `isNonAD` (`entity/.../user.entity.ts:149`). |
| 8d38c20284 | 90736 tính năng recall phê duyệt | CO-SAN | v3.0.1 có bản tương đương đổi tên: route `POST /workflow-actions/revoke-workflow` (rfa `workflow-actions.controller.ts:509`), `WorkflowRevokeService.revokeWorkflow` (`workflow-revoke.service.ts:40`, đăng ký `services/index.ts:71,203`), `sendMailRecallTask` (`workflow-sendemail.service.ts:1508`, dùng `TASK_REVOKE`), `NotifAction.HAS_REVOKE_TASK` (`notification.entity.ts:42,105`), `TaskStatus.DELETED` (`consts/index.ts:790`), `workflow-task.service.ts:167` (`deleted?`), `workflow-expanded.service.ts:57` (`deleted:{$ne:true}`), enum `REVOKE_TASK` (`workflow-task.entity.ts:379`). Việc kèm theo (dữ liệu, không phải code): STT 96 (đổi mẫu mail `TASK_RECALL`→`TASK_REVOKE`, đã chốt), STT 22 (`HAS_RECALL_TASK`, K="check với pm"), STT 57 FE (revoke của v3.0.1, check với pm). Script `dojisit` trong package.json: bỏ qua. |
| 3412ec78cf | 90103 báo cáo hoàn thành (attitude marks) | NGOAI-PHAM-VI | AM (`report-complete.entity.ts`). |
| 9b9bd633fc | lỗi xóa chữ ký số (bỏ `@Permissions(ManageUser)` ở removeSignature) | XUNG-DOT | Excel STT 12 (BE Core U16): K="đã chốt", L="v4" nghĩa là lấy v3.0.1 cho phần xung đột. v3.0.1 giữ `@Permissions(ManageUser)` (core `digi-sign-account.controller.ts:117-118`). Kèm quyết định dev "Doji không dùng ký số". Không port. |
| 520a0770a1 | update count trang chủ (countToDoHome) | NGOAI-PHAM-VI | AM (`count-sidebar.service.ts`). |
| 6633a8e817 | 90728 updateRoles (blockAssignTo) | NGOAI-PHAM-VI | AM (`assignment.controller/service`). |
| f88c107e9f | update đếm count home | NGOAI-PHAM-VI | AM (`count-sidebar.service.ts`). |
| 37138b2177 | 90729 hoàn thành công việc nhanh | NGOAI-PHAM-VI | AM (`am/consts`, `assignment.service.ts`). |
| 39fa57aee6 | update (sort jobLevel trong `PrincipalDAL.search`) | DA-PORT | Excel STT 9 (GOP, đã chốt, "gốp"). Đã port ở working tree: lib `principal.dal.ts:34-35` (tham số `sortByJobLevel`), `:459-488` (`$addFields jobLevelSort` + `$sort` trước `$limit`, dùng `$convert`), `:577-594` (sort trong `group.users`), `principal.service.ts:57`; core `principal.controller.ts:56`, `validations.ts:13`. Cờ FE `PEOPLEPICKER_SORT_JOB_LEVEL_ENABLED` bật gửi tham số (việc phía FE). Nhánh `postgres` chưa làm (Excel: chỉ cần nếu Doji dùng Postgres). |
| f9a3b9a2a3 | modal xác nhận phê duyệt lại (tham số `comment`) | CO-SAN | rfa `workflow-actions.controller.ts:509-518` nhận `comment`, `workflow-actions.validation.ts:133-137` (`comment: Joi.string().optional().allow(null)`), `workflow-revoke.service.ts:40,92` ghi `description: comment`. FE modal thuộc STT 57. |
| b38d111f45 | Merged PR 18342: pick code v35 (gantt) | NGOAI-PHAM-VI | AM (`gantt.controller/validator`, `plan-task-cud.service`). |
| ab388d61e6 | Merged PR 18348 (trùng b38d111f45) | NGOAI-PHAM-VI | AM, cùng nội dung với b38d111f45. |
| ce5f5dcac7 | 91366 import user: thêm `allowManageSignature` (add) | XUNG-DOT | Excel STT 16 (BE Core U20, K="đã chốt", L="tạm bỏ"). v3.0.1 `UserService.importDataUsers` (lib `user.service.ts:572`; add ở `:455`) thiếu `allowManageSignature`; validation/entity đã có (`user.validation.ts:18,119`, `entity/.../user.entity.ts:146`). Quyết định Excel: tạm bỏ (Doji không dùng ký số). Nếu sau này PM cần: thêm `allowManageSignature: item.allowManageSignature` ở nhánh add, không cần cờ. |
| e737236c43 | 92281 nút tạo phiếu từ phiếu đã phê duyệt | CO-SAN | v3.0.1 có đủ và nhiều hơn: rfa `request.controller.ts:1339` (`POST /create-request-from-request`, có `FileInterceptor`), `:1373` (`/deleted-request-follow-config`), `request.service.ts:941` (`createdNewRequestFromRequest`), `evaluateConfig:413`, `mergeCommonKeys:449`, `mapFieldsFromSourceToDestination:487`, `handleLogicFollowConfig:850`, `ConfigType:232`, `fieldUpdateTypeMergeFollowNewRequest:196`, `fieldCloneRequest:192`; entity `request.entity.ts:158-170` (`usersCreatedRequest1..5`), `:200` (`item10`, đủ item1..10); `consts/index.ts:110` (`POPULATE_FIELD_RFA`), `:522-536` (các AppSetting còn lại), `:1304` (`CanAccessHandOver`); validation `getSelectFieldByIdValidation` (`request.validation.ts:650`); `saveUsersViewedRequest` (controller `:437`). Chỉ khác: v3.0.1 không còn `createBterFromBtaValidation` (đổi sang `@Body()` + file). |
| 180c076ca1 | 91366 import user: `allowManageSignature` (update) | XUNG-DOT | Như ce5f5dcac7 (Excel STT 16, tạm bỏ). Nhánh update ở lib `user.service.ts:561`. Bị f27b024a39 và 7605a64f93 sửa tiếp. |
| f27b024a39 | 91366 sửa `item.`→`userUpdate.allowManageSignature` | XUNG-DOT | Như ce5f5dcac7 (Excel STT 16, tạm bỏ). Kết quả cuối ở 7605a64f93. |
| 569fc834cb | Bug 92430 related item: cờ `autoCreate`, trạng thái phiếu | DA-PORT | Đã port ở working tree: `entity/libs/00.core/src/entities/related-item/related-item.entity.ts` (`autoCreate`), lib `related-item.service.ts:24,174` (`autoCreate` trong kết quả), rfa `related-item.service.ts:174` (`status: req?.status`). Hunk xóa nhánh `TMS_PLAN` của Doji: bỏ qua (TMS ngoài phạm vi; v3.0.1 giữ nhánh ở `related-item.service.ts:63`). FE khóa xóa theo `autoCreate`: Excel STT 52 (FE RelatedItem, PM, "giữ cả 2"), việc FE. |
| 647bf1c696 | update lỗi khi hủy phiếu (CONFIG_DELETED_REQUEST) | CO-SAN | rfa `workflow-cancel.service.ts:126,159-165` đọc `CONFIG_DELETED_REQUEST` và gọi `requestService.handleLogicFollowConfig(config, request)` (có thêm `.catch` log). Phần xung đột khác của cancel là Excel STT 27 (bỏ). |
| a51bdb1baf | xóa lệnh thừa (gỡ script `dojisit`) | NGOAI-PHAM-VI | Chỉ sửa `package.json` (build/deploy). |
| 7605a64f93 | 91366 `allowManageSignature` chỉ ghi khi `isBoolean` | XUNG-DOT | Như ce5f5dcac7 (Excel STT 16, tạm bỏ). Bản cuối của chuỗi 91366 (4 commit). |
| c99d175a36 | update tạo related Items (`idsRelatedItems`) | DA-PORT | Đã port có cờ: rfa `request.entity.ts` (`idsRelatedItems`), `request.service.ts` (~dòng 1066-1075, 1222-1231 trong `createdNewRequestFromRequest`), cờ AppSetting `RFA_CREATE_FROM_RFA_INHERIT_RELATED_ITEMS_ENABLED` (`consts/index.ts:518`, mặc định tắt). Bản cuối xét ở 1256282e05. |
| e47518e60a | update (bỏ `newItem`, chỉ dùng chuỗi `idsRelatedItems`) | DA-PORT | Cùng khối code đã port ở c99d175a36: nhánh bật cờ dùng `idsRelatedItems.map(...)`, nhánh tắt giữ `[newItem]` của v3.0.1. |
| 1256282e05 | 92935 liên kết phiếu (chỉ kế thừa khi `condition.relatedItem`) | DA-PORT | Đã port: biến `inheritRelatedItems` = `condition.relatedItem && !condition.urlCreateAPI && cờ` (`request.service.ts` ~1066-1075). |
| b0ac6d9a2a | 92488 thêm nhanh user ở cơ cấu tổ chức: `syncStatus`, sửa `isNonAD` | XUNG-DOT | Excel STT 16 (L="tạm bỏ": `syncStatus` bỏ theo R7, nếu Doji còn dùng thì thêm field + cờ `USER_SYNC_STATUS_ENABLED`) và STT 22 (K="check với pm": `syncStatus` chưa có ở `entity`). v3.0.1 không có `syncStatus` trên User (chỉ có ở `logs-sync-dms-to-ecm`). Phần `isNonAD` chỉ sửa lại lỗi gõ của e77e374830, v3.0.1 đã có (`entity/.../user.entity.ts:149`). Màn org-chart: Excel STT 89 (đã chốt, lấy v3.0.1). |
| 7cd3dce5b7 | 92488 import user: `syncStatus:'active'`, `manualCreated:true` khi update | XUNG-DOT | Excel STT 16 (tạm bỏ). v3.0.1 giữ `manualCreated: userUpdate.manualCreated` (`user.service.ts:561`) và thêm mới `manualCreated:true` (`:455`); không có `syncStatus`. Không port. |
| 43c781b0f0 | Bug 96943 recall: action không trùng, xóa `completedDate`, `customStatus` | CAN-PORT | Đã có ở v3.0.1: lọc action `APPROVE_TASK` cũ (rfa `workflow-approve.service.ts:373`), `uniqBy` action (`workflow-revoke.service.ts:88-107`), `completedBy:null` (`:112`), `customStatus` theo `stepJumpSetting.status_approved` (`:119-135`). CÒN THIẾU: `completedDate: null` (v3.0.1 `:109-114` chỉ xóa `completedBy`). Xem mục CAN-PORT số 1. |
| 3b6facc8f3 | Bug 96942 thiết lập chuyển bước (return): clone file theo vòng | CO-SAN | rfa `workflow-return.service.ts:236-238` (nhánh dừng hết) và `:447-453` (nhánh chuyển bước, chỉ clone khi `nextData.nextRound !== task.round`, chặt hơn Doji). Phần còn lại của commit chỉ format. |
| 3562825944 | Bug 97311 tab tổng quan sau recall: action chỉ còn đúng 1 phần tử, `revokeNote` | CAN-PORT | `revokeNote` đã có (`workflow-revoke.service.ts:150`). KHONG-CHAC phần action: Doji ghi đè `action = [RECALL_TASK]` (bỏ các action cũ); v3.0.1 `workflow-revoke.service.ts:88-107` giữ action cũ và đặt `REVOKE_TASK` ở đầu. Cần quyết cùng Excel STT 76 (FE, "thêm check code", K="check với pm"). Xem mục CAN-PORT số 2. |

## Danh sách CAN-PORT gom theo repo đích

### backend-rfa

1. **(43c781b0f0, Bug 96943)** File `libs/rfa/src/services/workflow/workflow-revoke.service.ts`, lệnh `this.wflTaskService.updateOne(workflowTaskIdOfUser, {...})` (v3.0.1 dòng 109-114): thêm `completedDate: null` ngay sau `completedBy: null`. Mục đích: task mở lại không giữ ngày hoàn thành cũ (SLA, hiển thị). Không cần cờ AppSetting (sửa lỗi dữ liệu, ảnh hưởng nhỏ). Doji dùng đúng `completedDate: null` (kiểu `EntityData` cho phép null). Phụ thuộc: không.
2. **(3562825944, Bug 97311, KHONG-CHAC)** Cùng file, mảng `action` (v3.0.1 dòng 88-107): Doji cuối cùng chỉ còn `[ {actionType: RECALL_TASK, description: comment, completedDate, completedById, selectedDepartment} ]` (không nối action cũ). Tương đương ở v3.0.1: chỉ đặt `[ {actionType: REVOKE_TASK, ...} ]`, bỏ phần `...(workflowTaskToActive.action || []).filter(...)` và `uniqBy`. Mục đích: sửa hiển thị tab tổng quan khi trả lại / yêu cầu bổ sung / từ chối sau thu hồi (action cũ `APPROVE_TASK` còn tồn tại làm sai lastAction). Rủi ro: mất lịch sử action cũ của task đó (v3.0.1 cố ý giữ, xem `SO-SANH-THU-HOI-DOJI-V3.0.1.md` mục 2 dòng 3). Chưa chạy thử; nên chỉ làm khi test thấy lỗi hiển thị còn ở v3.0.1, và quyết cùng STT 76 (FE `99.WorkflowStage.tsx` phải đọc `REVOKE_TASK` bằng `find`/`first`, không `last`). Cờ: nếu muốn an toàn, bọc bằng AppSetting mới (đề xuất `WORKFLOW_REVOKE_KEEP_ONLY_LAST_ACTION_ENABLED`, mặc định tắt). Phụ thuộc: STT 76 (FE), STT 57 (FE revoke).

(Không có mục CAN-PORT cho repo core, lib, entity.)

## Tổng hợp

36 commit, số liệu theo bảng dưới (đếm tự động từ cột Trạng thái).

| Trạng thái | Số commit |
|---|---|
| CO-SAN | 6 |
| DA-PORT | 5 |
| XUNG-DOT | 8 |
| NGOAI-PHAM-VI | 14 |
| CAN-PORT | 2 |
| NHIEU-COMMIT | 1 |
| Tổng | 36 |
