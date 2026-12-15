# Báo cáo merge Doji -> v3.0.1: backend-rfa (agent be-rfa)

Repo sửa: `D:/temp7/v4/backend-rfa`, nhánh `merge/doji` tạo từ `v3.0.1`. Theo chỉ thị mới của người dùng: **không commit**; mọi thay đổi để ở working tree (uncommitted) để xem. Chưa chạy build/test (không có node_modules).
Nguồn: `D:/temp7/ngo-backend` `git log --no-merges v3/main..deploy/doji -- libs/rfa jobs/rfa-jobs apps/api` = 15 commit (không có commit nào chạm `libs/rfa-jobs`). Đã đọc diff thật từng commit và đối chiếu code v3.0.1.

## File đã sửa (working tree, chưa commit)

- `libs/rfa/src/entities/request/request.entity.ts`: thêm trường `idsRelatedItems` (nullable array).
- `libs/rfa/src/consts/index.ts`: thêm AppSetting `RFA_CREATE_FROM_RFA_INHERIT_RELATED_ITEMS_ENABLED` (mặc định tắt).
- `libs/rfa/src/services/request/request.service.ts` (`createdNewRequestFromRequest`): khi cờ bật và điều kiện cấu hình có `relatedItem` (và không `urlCreateAPI`), lưu `idsRelatedItems` = chuỗi cũ + phiếu nguồn, và tạo related item (autoCreate) cho cả chuỗi thay vì chỉ phiếu nguồn. Cờ tắt thì giữ nguyên hành vi v3.0.1.
- `libs/rfa/src/services/related-item/related-item.service.ts`: trả thêm `status: req?.status` trong dữ liệu phiếu liên quan.

## Bảng commit Doji

| SHA Doji | Mô tả | Quyết định |
|---|---|---|
| 335b4625f5 | Đổi giờ chạy job notificationNeedToHandleMail (bỏ lần 2, 15h) | Bỏ vì v3.0.1 thắng (STT 37, ghi chú "v4"): v3.0.1 dùng cron theo env, kiểm WorkShift. Doji đặt lại env `CRON_*` nếu cần |
| 2190d858b2 | Job nhắc việc không gửi mail T7, CN (MONDAY_TO_FRIDAY) | Bỏ vì v3.0.1 thắng (STT 37): v3.0.1 chỉ gửi khi hôm nay có WorkShift; cron mặc định env/EVERY_HOUR. Nếu Doji cần T2-T6 thì đặt env `CRON_SEND_MAIL`, `CRON_SEND_MAIL_SECOND`, `CRON_NOTIFICATION_NEED_TO_HANDLE_MAIL` (hoặc tên env tương ứng trong `jobs/rfa-jobs/src/app/environments`) và kiểm WorkShift ngày T7, CN |
| 8d38c20284 | Tính năng recall phê duyệt (route `recall-workflow`, `WorkflowRecallService`, mail `TASK_RECALL`, `HAS_RECALL_TASK`) | Bỏ vì v3.0.1 đã có bản tương đương là revoke (`WorkflowRevokeService`, route `revoke-workflow`, `TASK_REVOKE`, `HAS_REVOKE_TASK`); xem `SO-SANH-THU-HOI-DOJI-V3.0.1.md`. Phần FE là STT 57: chờ PM |
| f9a3b9a2a3 | Modal xác nhận phê duyệt lại (thêm `comment` vào recall) | Đã có sẵn trong v3.0.1 (`comment` ở revoke, validation, service). Không làm gì |
| 43c781b0f0 | Bug 96943: lỗi recall (uniqBy action, clear completedBy/completedDate, customStatus bước trước, filter APPROVE_TASK ở approve) | Đã có sẵn trong v3.0.1 (revoke service có uniqBy action, customStatus; approve service có filter APPROVE_TASK). Khác biệt còn lại: v3.0.1 không xóa `completedDate` khi revoke. Giữ v3.0.1 (v3.0.1 thắng; STT 57 chờ PM) |
| 3562825944 | Bug 97311: giữ action cũ, `revokeNote` trong log | Đã có sẵn trong v3.0.1 (revoke service dùng `revokeNote`, đặt action mới lên đầu) |
| 3b6facc8f3 | Bug 96942: `cloneFileForNewRound` trong return | Đã có sẵn trong v3.0.1 (`workflow-return.service.ts` dòng 238). Phần còn lại chỉ là format |
| 647bf1c696 | Hủy phiếu: chạy `handleLogicFollowConfig` theo `CONFIG_DELETED_REQUEST` | Đã có sẵn trong v3.0.1 (`workflow-cancel.service.ts` dòng 159 đến 165) |
| e737236c43 | Ticket 92281: tạo phiếu từ phiếu đã duyệt (`create-request-from-request`, `deleted-request-follow-config`, `createdNewRequestFromRequest`, `handleLogicFollowConfig`, entity `item1..10`, `usersCreatedRequest1..5`, các AppSetting) | Đã có sẵn trong v3.0.1 (route, service, entity và enum đều có). Không làm gì |
| c99d175a36 | Lưu `idsRelatedItems` trên phiếu mới, tạo related item cho cả chuỗi | Đã port (đã sửa file `request.entity.ts`, `request.service.ts`, `consts/index.ts`), bọc cờ `RFA_CREATE_FROM_RFA_INHERIT_RELATED_ITEMS_ENABLED` mặc định tắt vì đổi hành vi chung của v3.0.1 |
| e47518e60a | Bỏ `newItem` riêng vì chuỗi đã gồm phiếu nguồn | Đã port cùng nhóm trên (`request.service.ts`): nhánh cờ bật không tạo thêm `newItem`; nhánh cờ tắt giữ `newItem` như v3.0.1 |
| 1256282e05 | Ticket 92935: chỉ kế thừa `idsRelatedItems` khi `condition.relatedItem` | Đã port cùng nhóm trên (điều kiện `relatedItem` và `!urlCreateAPI` của v3.0.1) |
| 569fc834cb | Bug 92430: thêm `status` vào dữ liệu related item | Đã port (đã sửa file `related-item.service.ts`). An toàn, chỉ thêm field trả về; FE dùng cho STT 50 đã port ở FE |
| c4ed6fc208 | `forwardRef` cho `WorkflowSendEmailService`/`RequestService` ở 5 service workflow | Chưa làm, đi kèm 098050283b (Doji cần vì vòng phụ thuộc mới do gộp API). Không có nhu cầu ở v3.0.1 khi chưa gộp API |
| 098050283b | Task 118030: gộp các API xử lý quy trình về 1 API (approve/reject/return/skip/request-to-change/apply-change/keep-decision/request-support/start nhận thêm `requestId`, `sendMailByTemplate`, `updateReferrers`, `shareOutside`, `requestTaskAttachments`; `update-referrers` chuyển sang `updateReferrersAndNotify`; `change-requester` gọi `breakPermissionAfterChangeRequester`; `start/:id` kiểm người tạo/người trình; thêm `type.ts`; `addCheckerSupervisor` thêm `userCanSee`; `changeApprover` thêm `newApproversId`) | **Cần quyết định**, chưa port. Lý do: (1) thay đổi chữ ký hàng chục hàm workflow của v3.0.1, trong khi v3.0.1 đã sửa các chữ ký này (U7, STT 26, "v4": v3.0.1 thắng; ví dụ `requestSupportTask` tham số 8 là `requestId`, `startWorkflow` tham số 5 là `user`, `requestTaskAttachments` đã bỏ); (2) phụ thuộc FE gọi API gộp, trong khi FE v3.0.1 gọi lẻ `breakPermissionAfterStartWorkflow` và `sendEmailAfterStartWorkflow` (STT 67, "v4"); (3) là thay đổi mới nhất của Doji (11/2026), chưa rõ đã qua test. Nếu Doji bắt buộc: nên làm thành lượt riêng, tương thích ngược (tham số mới đều tùy chọn), sau khi chốt FE |

## Dòng conflict (STT 22, 36, 57, 74, 76) liên quan BE rfa: KHÔNG làm, chờ PM

- STT 36 (BE RFA U24, sinh mã phiếu `[region]` dùng `regionCode` hay `otherCode`): check với PM. Không có commit Doji nào trong 15 commit trên đụng tới; chỉ là khác biệt có sẵn ở `generateCode`.
- STT 57 (FE, recall sang "Phê duyệt lại"): check với PM; phía BE đã có revoke trong v3.0.1.
- STT 22 (BE Core), 74 (FE Dashboard), 76: ngoài repo này hoặc không có commit BE rfa.

## Cần repo khác

- frontend-rfa/core: bật cờ `RFA_CREATE_FROM_RFA_INHERIT_RELATED_ITEMS_ENABLED` không cần FE thay đổi. FE hiển thị trạng thái phiếu liên quan có thể đọc field `status` mới trả về (đi cùng STT 50, đã port).
- 098050283b: nếu quyết định port thì FE (frontend-rfa) phải đổi sang gọi API gộp (gửi `requestId`, `sendMailByTemplate`, `updateReferrers`, `shareOutside`), và `backend-core` không cần sửa.
- AppSetting mới cần tạo dữ liệu ở Doji để bật chuỗi liên kết: `RFA_CREATE_FROM_RFA_INHERIT_RELATED_ITEMS_ENABLED = true`. Cột `idsRelatedItems` là trường mới của entity request (MongoDB, không cần migrate; phiếu cũ không có giá trị thì chuỗi bắt đầu từ phiếu nguồn).
