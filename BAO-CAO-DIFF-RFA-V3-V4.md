# Báo cáo diff chức năng v3 vs v4 — lát backend RFA

> Phạm vi: `ngo-backend/libs/rfa` (v3, branch deploy/doji) so với `backend-rfa/libs/rfa` + `backend-core-entity/libs/02.rfa` (v4, branch v3.0.1). Chỉ backend RFA, chưa gồm frontend và các lib khác.
> Cách làm: tree-sitter tách từng hàm, so thân hàm sau khi bỏ comment và khoảng trắng, rồi AI phân loại 311 hàm đã đổi. **Phân loại do AI làm, chưa có người duyệt.**

## 1. Tổng quan

- Hàm v3 có: 1.678. Giống hệt ở v4: 1.361. Đổi nội dung: 311. Không còn ở v4: 6.
- Hàm chỉ có ở v4 (mới): 607.
- Trong 311 hàm đổi: đổi logic 106, thêm hành vi 75, **bớt hành vi 13**, refactor giữ hành vi 20, chỉ hình thức 94, chưa rõ 3.
- Khoảng một phần ba số thay đổi chỉ là định dạng lại code (v4 chạy prettier).

## 2. Bảng theo tính năng (xếp theo mức cần chú ý)

| Tính năng | Hàm mới ở v4 | Hàm bớt | Bớt hành vi | Đổi logic | Thêm hành vi | Refactor/hình thức | Rủi ro cao |
|---|---|---|---|---|---|---|---|
| services/request | 139 | 1 | 1 | 27 | 8 | 32 | 10 |
| services/workflow | 67 | 5 | 8 | 16 | 18 | 19 | 28 |
| services/report | 76 | 0 | 0 | 11 | 3 | 12 | 3 |
| controllers/workflow-actions | 3 | 0 | 2 | 6 | 4 | 0 | 8 |
| services/workflow-task | 10 | 0 | 0 | 7 | 6 | 3 | 3 |
| controllers/request | 20 | 0 | 0 | 5 | 5 | 4 | 1 |
| services/email | 2 | 0 | 0 | 7 | 3 | 0 | 0 |
| services/workflow-permission | 23 | 0 | 0 | 3 | 5 | 0 | 4 |
| services/hand-over | 35 | 0 | 0 | 2 | 0 | 1 | 2 |
| controllers/hand-over | 11 | 0 | 1 | 2 | 1 | 0 | 1 |
| controllers/report | 20 | 0 | 0 | 1 | 2 | 9 | 0 |
| services/integration | 0 | 0 | 0 | 4 | 0 | 1 | 0 |
| services/notification | 1 | 0 | 0 | 2 | 3 | 1 | 0 |
| services/workflow-rule | 0 | 0 | 0 | 2 | 2 | 3 | 0 |
| controllers/request-type | 5 | 0 | 0 | 1 | 2 | 0 | 0 |
| entities/workflow-permission | 23 | 0 | 0 | 0 | 0 | 0 | 0 |
| services/count-sidebar | 2 | 0 | 0 | 1 | 2 | 1 | 0 |
| services/workflow-delegation-setting | 1 | 0 | 0 | 2 | 0 | 6 | 1 |
| services/related-item | 0 | 0 | 1 | 0 | 1 | 0 | 1 |
| services/request-type | 5 | 0 | 0 | 1 | 1 | 1 | 0 |
| controllers/workflow-task | 3 | 0 | 0 | 1 | 1 | 0 | 0 |
| controllers/notification | 0 | 0 | 0 | 1 | 1 | 0 | 0 |
| services/workflow-setting | 5 | 0 | 0 | 1 | 0 | 1 | 0 |
| services/service-base | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| utils | 4 | 0 | 0 | 1 | 0 | 2 | 0 |
| controllers/workflow-setting | 7 | 0 | 0 | 0 | 1 | 1 | 0 |
| controllers/misc | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| controllers/comment | 2 | 0 | 0 | 1 | 0 | 0 | 0 |
| controllers/workflow | 2 | 0 | 0 | 0 | 2 | 0 | 1 |
| controllers/form-template | 6 | 0 | 0 | 0 | 1 | 0 | 0 |
| controllers/request-category | 6 | 0 | 0 | 0 | 1 | 1 | 0 |
| controllers/proposal-document-template | 5 | 0 | 0 | 0 | 1 | 0 | 0 |
| services/meeting-room | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| controllers/on-leave | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| controllers/driver | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| controllers/request-sign-vnpay | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| services/on-leave | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| services/request-users-viewed | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| services/car | 0 | 0 | 0 | 0 | 1 | 1 | 0 |
| services/request-category | 5 | 0 | 0 | 0 | 0 | 1 | 0 |
| controllers/request-users-viewed | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| services/export-setting | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| services/form-template | 4 | 0 | 0 | 0 | 0 | 1 | 0 |
| services/proposal-document-template | 4 | 0 | 0 | 0 | 0 | 1 | 0 |
| controllers/export-setting | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| controllers/hand-over-history | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| services/driver | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| services/user | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| controllers/workflow-send-email | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| services/hand-over-history | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| controllers/integration-request | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| services/integration-request | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| services/dal | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| services/department | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| services/principal | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| services/roles | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| controllers/car | 1 | 0 | 0 | 0 | 0 | 1 | 0 |
| controllers/e-form | 1 | 0 | 0 | 0 | 0 | 1 | 0 |
| controllers/workflow-rule | 1 | 0 | 0 | 0 | 0 | 6 | 0 |
| controllers/count-sidebar | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| controllers/car-report | 0 | 0 | 0 | 0 | 0 | 1 | 0 |
| controllers/document | 0 | 0 | 0 | 0 | 0 | 1 | 0 |
| controllers/office-support | 0 | 0 | 0 | 0 | 0 | 4 | 0 |
| services/e-form | 0 | 0 | 0 | 0 | 0 | 1 | 0 |

## 3. Hàm không còn ở v4

- `RequestService.updateReferrersAndNotify` — `src/services/request/request.service.ts`
- `WorkflowRecallService.constructor` — `src/services/workflow/workflow-recall.service.ts`
- `WorkflowRecallService.recallWorkflow` — `src/services/workflow/workflow-recall.service.ts`
- `WorkflowSendEmailService.runAfterWfAction` — `src/services/workflow/workflow-sendemail.service.ts`
- `WorkflowSendEmailService.runExtrasAfterWfAction` — `src/services/workflow/workflow-sendemail.service.ts`
- `WorkflowStartService.runAfterStartWorkflow` — `src/services/workflow/workflow-start.service.ts`

## 4. Hàm bớt hành vi ở v4 (v3 có, v4 không còn) — xem trước

- `HandOverController.changeApprover` (src/controllers/hand-over/hand-over.controller.ts): Bỏ JoiValidationPipe (changeApproverValidation) khi đổi người duyệt, không còn validate body. [rủi ro high]
- `WorkflowActionsController.applyChange` (src/controllers/workflow-actions/workflow-actions.controller.ts): applyChange bỏ tham số shareOutside truyền vào applyChange. [rủi ro medium]
- `WorkflowActionsController.workflowSkip` (src/controllers/workflow-actions/workflow-actions.controller.ts): workflowSkip bỏ shareOutside và cờ true, không trả kết quả mà gửi mail sendMailAfterWfAction("approve") sau khi skip. [rủi ro high]
- `RfaRelatedItemService.getMeta` (src/services/related-item/related-item.service.ts): getMeta không còn trả về trường status của request. [rủi ro medium]
- `RequestMeetingService.buildQueryDataBooking` (src/services/request/request-meeting.service.ts): buildQueryDataBooking bỏ điều kiện $elemMatch approved=true. [rủi ro medium]
- `WorkflowAddApproverAndStepService.changeApprover` (src/services/workflow/workflow-approver-and-step.service.ts): changeApprover bỏ lời gọi breakPermissionAfterAddTask, thêm skipSendMail và fields populate [rủi ro high]
- `WorkflowAddApproverAndStepService.changeChecker` (src/services/workflow/workflow-approver-and-step.service.ts): changeChecker bỏ lời gọi breakPermissionAfterAddTask cho checker mới [rủi ro high]
- `WorkflowRequestSupportService.requestSupportTask` (src/services/workflow/workflow-request-support.service.ts): requestSupportTask bỏ tham số/xử lý requestTaskAttachments, thêm requestId và kiểm tra quyền theo groupAdmin [rủi ro high]
- `WorkflowRequestToChangeService.applyChange` (src/services/workflow/workflow-request-to-change.service.ts): applyChange bỏ tham số shareOutside, đổi populate và kiểm tra quyền, thêm rfaPopulate [rủi ro high]
- `WorkflowRequestToChangeService.requestToChange` (src/services/workflow/workflow-request-to-change.service.ts): requestToChange bỏ requestTaskAttachments, thêm requestToChangeDuedate, populate groupAdmin và đổi quyền [rủi ro high]
- `WorkflowSendEmailService.sendEmailWorkflowWithNotificationSetting` (src/services/workflow/workflow-sendemail.service.ts): v4 bỏ withoutSteps và nhánh withoutUsersInPendingStep khi lấy approver nhận thông báo, thêm cờ chặn fallback loginName. [rủi ro high]
- `WorkflowSkipService.skipWorkflow` (src/services/workflow/workflow-skip.service.ts): skipWorkflow bỏ tham số sendMail và shareOutside, đổi populate/fields và dùng count thay paginate. [rủi ro high]
- `WorkflowStartService.restartWorkflow` (src/services/workflow/workflow-start.service.ts): restartWorkflow bỏ tham số runPostActions, thêm bỏ step trùng/skipWhenNoHandler/skipWhenDuplicateRequester, ghi lại workflow config và gọi handleSendMailShare. [rủi ro high]

## 5. Hàm đổi logic hoặc thêm hành vi, rủi ro cao

- [logic_changed] `RequestController.changeRequester` (src/controllers/request/request.controller.ts): changeRequester không còn await/log lỗi break permission, bỏ trả về result và gọi breakPermissionAfterChangeRequester không bắt lỗi.
- [new_behavior] `WorkflowController.breakWhenOpenRequest` (src/controllers/workflow/workflow.controller.ts): breakWhenOpenRequest thêm kiểm tra handleCheckCanBreakPermission, không có quyền thì ném C403.
- [logic_changed] `WorkflowActionsController.recallWorkflow` (src/controllers/workflow-actions/workflow-actions.controller.ts): recallWorkflow nay gọi workflowRevokeService.revokeWorkflow thay cho workflowRecallService.recallWorkflow.
- [new_behavior] `WorkflowActionsController.workflowApprove` (src/controllers/workflow-actions/workflow-actions.controller.ts): workflowApprove truyền thêm approvers, createDms, stepApproved, dataEformRequest, disableSendMail.
- [new_behavior] `WorkflowActionsController.workflowReject` (src/controllers/workflow-actions/workflow-actions.controller.ts): workflowReject thêm disableSendMail và chèn thêm một tham số undefined vào lời gọi.
- [logic_changed] `WorkflowActionsController.workflowRequestToChange` (src/controllers/workflow-actions/workflow-actions.controller.ts): workflowRequestToChange đổi requestTaskAttachments thành requestToChangeDuedate.
- [logic_changed] `WorkflowActionsController.workflowRestart` (src/controllers/workflow-actions/workflow-actions.controller.ts): workflowRestart nhận listUuidStepJump và restartWfReqAutoCancel từ client thay vì cố định true/undefined.
- [new_behavior] `WorkflowActionsController.workflowReturn` (src/controllers/workflow-actions/workflow-actions.controller.ts): workflowReturn nhận và truyền thêm stepReturn, chèn thêm tham số undefined.
- [logic_changed] `WorkflowActionsController.workflowStart` (src/controllers/workflow-actions/workflow-actions.controller.ts): workflowStart bỏ JoiValidationPipe, lấy user từ this.request, trả (không ném) C403 và bỏ cờ true khi startWorkflow.
- [logic_changed] `HandOverService.changeApprover` (src/services/hand-over/hand-over.service.ts): Handover changeApprover chỉ lấy task IN_PROGRESS, bỏ task REQUEST_TO_UPDATE dạng DRAFT.
- [logic_changed] `HandOverService.changeFutureTasks` (src/services/hand-over/hand-over.service.ts): changeFutureTasks bỏ qua request đã Approved và các bước đã có task không IN_PROGRESS khi thay approver/viewers/upcomingApprovers.
- [new_behavior] `RfaRelatedItemService.search` (src/services/related-item/related-item.service.ts): Tìm related item thêm tìm theo keyword (code/title/counter) và cho phép referrers khi enableSearchCondition; thêm optional chaining.
- [logic_changed] `ReportService.buildQueryPermissionForRequest` (src/services/report/report.service.ts): Quyền xem request theo báo cáo: thêm điều kiện pnl theo dpmCodes và trả permissonQuery thay vì return undefined khi không có dpmCodesCanFilter.
- [logic_changed] `ReportService.buildQueryPermissionForTask` (src/services/report/report.service.ts): Quyền xem task theo báo cáo: thêm điều kiện request.pnl theo dpmCodes, trả permissonQuery khi không có dpmCodesCanFilter.
- [logic_changed] `ReportService.checkPermissionViewReport` (src/services/report/report.service.ts): checkPermissionViewReport đổi quyền của report FA sang ViewAllFAReport/ViewFAReport và thêm quyền cho WORK_DAY_APPROVAL, KPI_EVALUATION, BUSINESS_TRIP, IT_TICKET.
- [logic_changed] `RequestCarService.validateCarPicker` (src/services/request/request-car.service.ts): Kiểm tra trùng lịch xe đổi isSameOrBefore sang isBefore theo phút và thêm trường hợp trùng đúng thời điểm.
- [logic_changed] `RequestMeetingService.searchMeetingRoom` (src/services/request/request-meeting.service.ts): searchMeetingRoom đổi cách so sánh trùng giờ phòng họp theo phút, ghép ngày query với giờ và thêm trường hợp isSame.
- [logic_changed] `RequestMeetingService.validateRoomPicker` (src/services/request/request-meeting.service.ts): validateRoomPicker loại chính request, dùng CUSTOM_STATUS_VALIDATE_ROOM và đổi logic kiểm tra trùng giờ phòng theo ngày/phút.
- [new_behavior] `RequestPermissionService.breakPermissionRFAFolder` (src/services/request/request-permission.service.ts): breakPermissionRFAFolder thêm quyền cho nhóm admin/sysadmins, thư mục comments và dùng getSpRest.
- [new_behavior] `RequestPermissionService.performPermissionToRFAFolder` (src/services/request/request-permission.service.ts): Thêm action 'sign' (thư mục pdfFiles), đổi paginate sang findAll có chọn fields, dùng getSpRest thay bootstrapPnp
- [logic_changed] `RequestDAL.mongo` (src/services/request/request.dal.ts): Viết lại getMyRequests: bỏ logic quyền/delegation theo type trong v3, thêm đo thời gian, ensureHstlIndexes và xử lý khác
- [logic_changed] `RequestService.checkPermissionView` (src/services/request/request.service.ts): Populate/fields thêm groupAdmin của requestType/category và thêm điều kiện c15 kiểm tra quyền xem
- [logic_changed] `RequestService.clone` (src/services/request/request.service.ts): clone nhận options (newTitle, cloneFiles, cloneWorkflow), thêm isAdmin (AdminRFA/groupAdmin) được phép clone, không await activity log
- [logic_changed] `RequestService.generateCode` (src/services/request/request.service.ts): generateCode: region dùng otherCode thay regionCode, query bỏ code của request đã xóa (deleted), findAll
- [logic_changed] `RequestService.getAllApproverOfRequest` (src/services/request/request.service.ts): getAllApproverOfRequest không còn populate requester/department/directManager, chỉ lấy fields workflow
- [new_behavior] `WorkflowApproveService.approveWorkflow` (src/services/workflow/workflow-approve.service.ts): approveWorkflow thêm tham số approvers/createDms/stepApproved, kiểm tra needRepickApprover, validateCarPicker đổi cách lấy eform; viết lại nhiều bước
- [new_behavior] `WorkflowAddApproverAndStepService.addApprovers` (src/services/workflow/workflow-approver-and-step.service.ts): addApprovers thêm kiểm tra stepActive qua wfTaskService và nhiều xử lý mới, đổi lodash import, findAll
- [new_behavior] `WorkflowAddApproverAndStepService.addSteps` (src/services/workflow/workflow-approver-and-step.service.ts): addSteps khi action 'above' và workflow đang IN_PROGRESS thì xóa mềm task hiện tại của step và xử lý lại step mới
- [logic_changed] `WorkflowAddApproverAndStepService.removeApprover` (src/services/workflow/workflow-approver-and-step.service.ts): removeApprover lấy thêm wfTasks và đổi cách tính newViewers
- [logic_changed] `WorkflowAddApproverAndStepService.removeSteps` (src/services/workflow/workflow-approver-and-step.service.ts): removeSteps lấy thêm wfTasks và newViewers dùng concat thêm approver của task khác
- [logic_changed] `WorkflowCancelService.cancelWorkflow` (src/services/workflow/workflow-cancel.service.ts): cancelWorkflow thêm kiểm tra ca làm việc (workShift) khi chạy job, populate groupAdmin, đổi cách kiểm tra quyền hủy và query tasks/eforms
- [new_behavior] `WorkflowCancelService.requestToCancel` (src/services/workflow/workflow-cancel.service.ts): requestToCancel thêm autoApproveRequestToCancel (thêm người hiện tại vào approver), đổi populate principal và logic gửi mail
- [logic_changed] `WorkflowExpandedService.buildWorkflowExpanded` (src/services/workflow/workflow-expanded.service.ts): buildWorkflowExpanded bỏ cài đặt hiddenPrivate/privateSupportTask và cách lấy requester principal, đổi populate request và tasks
- [logic_changed] `WorkflowKeepDecisionService.keepDecisionWorkflow` (src/services/workflow/workflow-keep-decision.service.ts): keepDecisionWorkflow đổi populate sang fields và đổi cách lấy tasks hỗ trợ, tính bước kế tiếp
- [new_behavior] `WorkflowRejectService.rejectWorkflow` (src/services/workflow/workflow-reject.service.ts): rejectWorkflow thêm isJobAuto, disableSendMail, lấy request riêng, đổi xử lý isApprover/listTask và tasks hỗ trợ
- [new_behavior] `WorkflowRequestSupportService.submitSupportTask` (src/services/workflow/workflow-request-support.service.ts): submitSupportTask thêm requestId, kiểm tra quyền qua groupAdmin và đổi cách chạy breakPermission/gửi mail
- [logic_changed] `WorkflowRequestToChangeService.breakPermissionAfterApplyChange` (src/services/workflow/workflow-request-to-change.service.ts): breakPermissionAfterApplyChange gỡ quyền Edit theo principal của currentUser thay vì requester, chạy song song nhiều action
- [new_behavior] `WorkflowReturnService.returnWorkflow` (src/services/workflow/workflow-return.service.ts): returnWorkflow thêm isJobAuto, stepReturn, lấy request riêng, đổi xử lý tasks hỗ trợ và auto return
- [new_behavior] `WorkflowStartService.setAttachmentsPermissionWhenSubmitWorkflow` (src/services/workflow/workflow-start.service.ts): Thêm bước gỡ quyền Edit trên folder RFA (main và attach) cho người dùng hiện tại khi submit.
- [logic_changed] `WorkflowStartService.startWorkflow` (src/services/workflow/workflow-start.service.ts): startWorkflow bỏ runPostActions, thêm tham số user và disableSendMail, đổi populate sang fields giới hạn; diff bị cắt.
- [new_behavior] `WorkflowService.breakWhenOpenRequest` (src/services/workflow/workflow.service.ts): Thêm gọi breakWhenOpenRequestByAction cho action mới sign với quyền sửa false.
- [logic_changed] `WorkflowService.checkApprover` (src/services/workflow/workflow.service.ts): checkApprover thêm điều kiện c4: user có quyền AdminRFA cũng được coi là approver.
- [logic_changed] `WorkflowService.checkAuthor` (src/services/workflow/workflow.service.ts): checkAuthor cho phép thêm isSystemAdmin là tác giả.
- [logic_changed] `WorkflowService.getDuedate` (src/services/workflow/workflow.service.ts): getDuedate thêm customStartTime và listTimeRangeUsed, sắp xếp kết quả theo thứ tự listPrincipalId và populate user.groups.principal.
- [new_behavior] `WorkflowService.updateStepJump` (src/services/workflow/workflow.service.ts): updateStepJump thêm action request_to_update, stepUuid và logic jump mới (stepJumpRules); khối lớn thêm vào.
- [logic_changed] `WorkflowDelegationSettingService.getValidSettings` (src/services/workflow-delegation-setting/workflow-delegation-setting.service.ts): getValidSettings đổi điều kiện từ checkForType || checkForSetting sang &&, thu hẹp ủy quyền hợp lệ.
- [logic_changed] `CancelMandatoryCondition.execute` (src/services/workflow-permission/11.condition/03.class-object/05.mandatory/16.CancelMandatoryCondition.ts): Điều kiện cancel thêm trường hợp workflow outcome RETURNED ngoài IN_PROGRESS.
- [new_behavior] `ConditionFactory.createConditionFromConfig` (src/services/workflow-permission/11.condition/04.factory/01.ConditionFactory.ts): Thêm case BLOCK_CANCEL_IN_STEP tạo BlockCancelInStepCondition từ config.
- [new_behavior] `ConditionFactory.createNewEmptyCondition` (src/services/workflow-permission/11.condition/04.factory/01.ConditionFactory.ts): Thêm case BLOCK_CANCEL_IN_STEP tạo condition rỗng.
- [logic_changed] `WorkflowPermissionService.getCurrUserPermissionDataForWorkflow` (src/services/workflow-permission/workflow-permission.service.ts): Nếu user là admin RFA hoặc admin nhóm của loại yêu cầu/danh mục thì lấy quyền theo approver của task đang IN_PROGRESS.
- [logic_changed] `WorkflowTaskService.buildQueryMatchFirst` (src/services/workflow-task/workflow-task.service.ts): buildQueryMatchFirst thêm userId, onlyFromPrincipalApprover và nhánh canNarrowTodo thu hẹp todo theo outcome; diff bị cắt.
- [new_behavior] `WorkflowTaskService.callWebhooks` (src/services/workflow-task/workflow-task.service.ts): callWebhooks thêm header x-internal-key lấy từ environment.internalAPIKeyJob.
- [logic_changed] `WorkflowTaskService.checkStatusDigitalSign` (src/services/workflow-task/workflow-task.service.ts): checkStatusDigitalSign được viết lại cách tính trạng thái ký số cho từng người ký; diff bị cắt.

## 6. Hàm đổi logic hoặc thêm hành vi, rủi ro thường/trung bình

- [logic_changed|low] `CommentController.create` (src/controllers/comment/comment.controller.ts): findById request nay populate thêm requestType, category, requester, requestedDepartment, referrers.
- [new_behavior|low] `FormTemplateController.constructor` (src/controllers/form-template/form-template.controller.ts): Constructor thêm inject RecycleBinService và RequestTypeService.
- [new_behavior|low] `HandOverController.constructor` (src/controllers/hand-over/hand-over.controller.ts): Constructor thêm inject PrincipalService.
- [logic_changed|low] `HandOverController.create` (src/controllers/hand-over/hand-over.controller.ts): Đổi Joi sang ZodValidationPipe và addOne nay populate quan hệ from.
- [logic_changed|low] `HandOverController.update` (src/controllers/hand-over/hand-over.controller.ts): Đổi sang ZodValidationPipe và updateOne tự gán modified = new Date().
- [logic_changed|medium] `NotificationController.getNotificationAccessRequest` (src/controllers/notification/notification.controller.ts): Truyền thêm currentUser (CurrUser) vào getNotificationAccessRequest.
- [new_behavior|medium] `NotificationController.getNotifiesByUser` (src/controllers/notification/notification.controller.ts): Thêm phân trang skip/limit, gọi getNotifiesForApp khi có skip hoặc limit, trả về dạng {items, hasMore}.
- [new_behavior|low] `ProposalDocumentTemplateController.getById` (src/controllers/proposal-document-template/proposal-document-template.controller.ts): getById nhận thêm query $populate và $fields truyền vào findById.
- [new_behavior|low] `ReportController.constructor` (src/controllers/report/report.controller.ts): Constructor thêm inject 3 service báo cáo (WorkConfirmation, KPIEvaluation, BusinessTrip).
- [logic_changed|medium] `ReportController.exportDataStatusReport` (src/controllers/report/report.controller.ts): Xuất báo cáo trạng thái: đổi quyền sang ReportType.REQUEST_STATUS, thêm xuất bất đồng bộ qua email khi vượt maxLimit, sửa header Content-Disposition.
- [new_behavior|medium] `ReportController.exportDataTaskStatusReport` (src/controllers/report/report.controller.ts): Xuất báo cáo task: thêm đếm bản ghi, vượt maxLimit thì xuất async gửi email, đổi trả buffer bằng res.end.
- [logic_changed|medium] `RequestController.breakPermission` (src/controllers/request/request.controller.ts): findById request nay populate createdBy, requestType, category cùng groupAdmin và users; phần còn lại giữ nguyên.
- [logic_changed|medium] `RequestController.clone` (src/controllers/request/request.controller.ts): clone nhận thêm options (newTitle, cloneFiles, cloneWorkflow) và truyền vào requestService.clone.
- [new_behavior|low] `RequestController.constructor` (src/controllers/request/request.controller.ts): Constructor thêm inject WorkflowTaskService, RequestIntegrationService, HandOverService.
- [new_behavior|medium] `RequestController.createPDF` (src/controllers/request/request.controller.ts): createPDF nhận và truyền thêm enableFooter, enableSignExport, enableSignApproved.
- [logic_changed|medium] `RequestController.createRequestFromRequest` (src/controllers/request/request.controller.ts): createRequestFromRequest nhận file upload, currentStep, task (JSON.parse), bỏ ZodValidationPipe và thêm console.log lỗi.
- [new_behavior|medium] `RequestController.exportEForm` (src/controllers/request/request.controller.ts): exportEForm thêm tham số exportedType (pdf/image/docx) thay cho undefined.
- [new_behavior|low] `RequestController.getById` (src/controllers/request/request.controller.ts): getById thêm query $fields truyền vào findById.
- [new_behavior|low] `RequestController.update` (src/controllers/request/request.controller.ts): update thêm query $fields truyền vào updateRFA.
- [logic_changed|medium] `RequestController.updateReferrers` (src/controllers/request/request.controller.ts): updateReferrers đổi từ updateReferrersAndNotify sang updateReferrers cộng xử lý attachment task và gửi email sendMailUpdateReferrers ngay trong controller.
- [new_behavior|low] `RequestCategoryController.create` (src/controllers/request-category/request-category.controller.ts): create tự gán itemOrder = max itemOrder + 1 khi data.itemOrder trống.
- [new_behavior|low] `RequestTypeController.constructor` (src/controllers/request-type/request-type.controller.ts): Constructor thêm inject RequestService.
- [new_behavior|low] `RequestTypeController.getActiveRequestTypes` (src/controllers/request-type/request-type.controller.ts): getActiveRequestTypes truyền thêm data.rqTypeQuery, đổi kiểu trả về.
- [logic_changed|medium] `RequestTypeController.getData` (src/controllers/request-type/request-type.controller.ts): getData bỏ tham số listPnls khi gọi service và đổi kiểu filterValues/options.
- [new_behavior|low] `WorkflowController.constructor` (src/controllers/workflow/workflow.controller.ts): Constructor thêm inject WorkflowPermissionService, WorkflowLoaderService, RequestPermissionService.
- [logic_changed|low] `WorkflowActionsController.constructor` (src/controllers/workflow-actions/workflow-actions.controller.ts): Constructor thêm inject request (NJRS_REQUEST), WorkflowSendEmailService, WorkflowRevokeService và bỏ WorkflowRecallService.
- [logic_changed|medium] `WorkflowActionsController.requestToSupport` (src/controllers/workflow-actions/workflow-actions.controller.ts): requestToSupport đổi requestTaskAttachments thành requestId truyền vào service.
- [new_behavior|low] `WorkflowActionsController.submitSupport` (src/controllers/workflow-actions/workflow-actions.controller.ts): submitSupport nhận và truyền thêm requestId.
- [new_behavior|low] `WorkflowSettingController.constructor` (src/controllers/workflow-setting/workflow-setting.controller.ts): Constructor thêm inject RecycleBinService và WorkflowRuleService.
- [logic_changed|medium] `WorkflowTaskController.exportExcelTodo` (src/controllers/workflow-task/workflow-task.controller.ts): exportExcelTodo thêm nhánh generateFileExcel gọi generateExcelFile và bỏ đo thời gian set vào result.time.
- [new_behavior|low] `WorkflowTaskController.getById` (src/controllers/workflow-task/workflow-task.controller.ts): getById thêm query $populate và $fields truyền vào findById.
- [new_behavior|low] `CarService.fetchListCar` (src/services/car/car.service.ts): fetchListCar thêm lọc theo query.type; phần còn lại chỉ đổi dấu nháy.
- [logic_changed|medium] `CountSidebarDal.mongo` (src/services/count-sidebar/count-sidebar.dal.ts): getCountSidebar: lọc countable types, khử trùng lặp theo signature, giới hạn concurrency, thêm requester cho TAILIEU_MUON và chỉ lấy một số fields (diff bị cắt).
- [new_behavior|low] `CountSidebarService.constructor` (src/services/count-sidebar/count-sidebar.service.ts): Constructor thêm inject cacheManager (optional).
- [new_behavior|medium] `CountSidebarService.getCountSidebar` (src/services/count-sidebar/count-sidebar.service.ts): getCountSidebar thêm cache 30 giây theo userId và gộp request đang chạy (in-flight).
- [logic_changed|medium] `EmailService.dmsParseBody` (src/services/email/email.service.ts): Các biến dms_* khi rỗng được thay bằng chuỗi "Không có" thay vì chuỗi rỗng trong email.
- [logic_changed|low] `EmailService.mergeTableMeetingRoom` (src/services/email/email.service.ts): Bảng phòng họp trong email đổi tiêu đề sang tiếng Anh và đổi độ rộng cột STT từ 50% còn 10%.
- [new_behavior|medium] `EmailService.parseBody` (src/services/email/email.service.ts): parseBody thêm tham số oldTask/newStep/customUser, lấy tên bước và approver mới, thêm cờ SHOW_NOT_AVAILABLE và truy vấn principal.
- [logic_changed|medium] `EmailService.parseBodyMeeting` (src/services/email/email.service.ts): Các trường email họp (note, phòng, dịch vụ, địa điểm) rỗng giờ hiển thị "Không có".
- [new_behavior|medium] `EmailService.sendEmail` (src/services/email/email.service.ts): sendEmail thêm configAttachment để bật/tắt đính kèm, customUser, danh sách LIST_MAIL_ONLY_SEND_NOTIF và notifAction mặc định NO_ACTION.
- [logic_changed|medium] `EmailService.sendEmailDelegation` (src/services/email/email.service.ts): Người nhận không có workEmail chỉ dùng loginName khi DISABLE_SEND_MAIL_BY_LOGIN_NAME không bật.
- [logic_changed|medium] `EmailService.sendEmailTagInChat` (src/services/email/email.service.ts): Email tag trong chat không fallback sang loginName khi DISABLE_SEND_MAIL_BY_LOGIN_NAME bật.
- [logic_changed|medium] `EmailService.sendEmailWorkflow` (src/services/email/email.service.ts): sendEmailWorkflow chỉ báo lỗi thiếu template khi code không nằm trong LIST_MAIL_ONLY_SEND_NOTIF, thêm customUser/oldTask và cho phép template rỗng.
- [logic_changed|medium] `EmailService.sendMailDataroom` (src/services/email/email.service.ts): Thay giá trị biến trong email dataroom thêm "Không có" theo SHOW_NOT_AVAILABLE (biểu thức có thể sai ưu tiên toán tử).
- [new_behavior|medium] `EmailService.sendMailUpdateReferrers` (src/services/email/email.service.ts): sendMailUpdateReferrers đổi sang tham số object, gửi mail cả khi remove (sendWhenRemove) và thêm createNotifEcmFromRfa.
- [logic_changed|medium] `IntegrationService.callAPICreateDMS` (src/services/integration/integration.service.ts): callAPICreateDMS nhận user tùy chọn, chọn http/https agent theo URL thay vì cờ ENABLE_HTTPS_AGENT.
- [logic_changed|medium] `IntegrationService.createDMSFromRFA` (src/services/integration/integration.service.ts): createDMSFromRFA nhận user, dùng findAll với fields, thêm enableSignExport và nhiều xử lý mới (diff cắt).
- [logic_changed|medium] `IntegrationService.getActionType` (src/services/integration/integration.service.ts): getActionType lấy nhãn từ i18n theo key và thêm các actionType mới (UPDATE_SUPPORT_TASK, CHANGE_APPROVER...).
- [logic_changed|medium] `IntegrationService.getWorkflowHistoryTemplate` (src/services/integration/integration.service.ts): Lịch sử workflow lọc bỏ REQUEST_TO_CHANGE, Auto-Return, AUTO_CANCEL_TASK và dùng nhãn i18n.
- [logic_changed|low] `MeetingRoomService.fetchListMeetingRoom` (src/services/meeting-room/meeting-room.service.ts): fetchListMeetingRoom giới hạn các field trả về bằng fields.
- [new_behavior|medium] `NotificationRFAService.actionNotify` (src/services/notification/notification.service.ts): actionNotify dùng hideNotif thay seen và thêm dualWriteToOptimized sau khi cập nhật.
- [new_behavior|medium] `NotificationRFAService.getNotificationAccessRequest` (src/services/notification/notification.service.ts): getNotificationAccessRequest nhận currentUser, ném lỗi khi không có user id, chỉ lấy field id/notifies và thêm log.
- [new_behavior|low] `NotificationRFAService.seenManyNotify` (src/services/notification/notification.service.ts): seenManyNotify thêm dualWriteToOptimized sau updateOne.
- [logic_changed|medium] `NotificationRFAService.updateNotifMobile` (src/services/notification/notification.service.ts): updateNotifMobile đổi key i18n, dùng options.title làm heading và bỏ qua gửi khi app nằm trong DISABLE_NOTIFICATION_WITH_APP.
- [logic_changed|medium] `NotificationRFAService.updateNotification` (src/services/notification/notification.service.ts): updateNotification không return khi thiếu notifAction mà dùng NO_ACTION, thêm customUser, dualWrite và đổi websocket sang AMQP publish.
- [logic_changed|medium] `CategoryReportService.getCategoryByYearChart` (src/services/report/category-report.service.ts): getCategoryByYearChart bọc try/catch và loại category không tìm thấy (findById lỗi) khỏi kết quả.
- [logic_changed|medium] `ReportService.buildDataStatusReport` (src/services/report/report.service.ts): buildDataStatusReport thêm isExport, đổi sort sang request, tách match thành taskStage/requestStage và trả countStages.
- [logic_changed|medium] `ReportService.buildQueryForSLASummary` (src/services/report/report.service.ts): Lọc request.pnl SLA match cả id dạng string lẫn ObjectId.
- [logic_changed|medium] `ReportService.buildQueryForTaskStatusReport` (src/services/report/report.service.ts): Query task status: request != null, chỉ thêm điều kiện loại requestType/category khi danh sách có giá trị.
- [new_behavior|medium] `ReportService.exportDataTaskStatusReport` (src/services/report/report.service.ts): Export task status thêm cột category và requestType, dùng optional chaining và countStages.
- [logic_changed|medium] `ReportService.getDataArisingTypeReport` (src/services/report/report.service.ts): Báo cáo arising type dùng aggregate group đếm theo requestType và bỏ populate/fields mở rộng khi phân trang.
- [new_behavior|low] `ReportService.getDataForArrsing` (src/services/report/report.service.ts): getDataForArrsing thêm field counter.
- [logic_changed|medium] `ReportService.getDataForSLA` (src/services/report/report.service.ts): getDataForSLA tách $match thành taskStage trước sort/lookup và requestStage sau lookup.
- [logic_changed|medium] `ReportService.getDataSLAViolateReports` (src/services/report/report.service.ts): SLA violate: điều kiện giới hạn tháng đổi thành body.pageSize, pnl match cả string/ObjectId, dueDate merge filter cũ, project thêm field.
- [logic_changed|medium] `RequestStatusReportService.buildQuery` (src/services/report/request-status-report.service.ts): Lọc pnl báo cáo trạng thái request parse linh hoạt id/_id/JSON thay vì new ObjectId(item).
- [new_behavior|medium] `RequestStatusReportService.exportDataStatusReport` (src/services/report/request-status-report.service.ts): Export trạng thái request thêm lookup/cột category, sort theo created, xử lý count rỗng và log.
- [logic_changed|medium] `RequestCarService.getDataBookingCar` (src/services/request/request-car.service.ts): getDataBookingCar đổi lookup e-forms sang pipeline có $project giới hạn field và bỏ $unwind/lookup trùng.
- [logic_changed|medium] `RequestCarService.getReportCar` (src/services/request/request-car.service.ts): Báo cáo xe lọc status/customStatus theo app setting STATUS_IN_REPORT_CAR thay vì cứng Approved/Waiting_For_Evaluate.
- [logic_changed|low] `RequestCarService.getReportCarProcessingStatus` (src/services/request/request-car.service.ts): Báo cáo xử lý xe dùng lookup departments dạng pipeline và thêm $project giới hạn field.
- [logic_changed|medium] `RequestMeetingService.buildQueryReportEvaluation` (src/services/request/request-meeting.service.ts): Lọc ngày họp bỏ slice(0,10), dùng ISO string đầy đủ.
- [logic_changed|medium] `RequestMeetingService.buildQueryReportMeeting` (src/services/request/request-meeting.service.ts): Lọc ngày họp bỏ slice(0,10), dùng ISO string đầy đủ.
- [logic_changed|medium] `RequestMeetingService.buildQueryReportProcessingStatus` (src/services/request/request-meeting.service.ts): Báo cáo trạng thái họp: bỏ slice ngày, ép ObjectId cho phòng ban, đổi filter locations sang supportOffices.
- [logic_changed|medium] `RequestMeetingService.getBookingMeeting` (src/services/request/request-meeting.service.ts): getBookingMeeting bỏ aggregate đếm riêng, chạy song song và lookup e-forms dạng pipeline với $project giới hạn field.
- [logic_changed|medium] `RequestMeetingService.getDateBookingRoom` (src/services/request/request-meeting.service.ts): getDateBookingRoom gọi getBookingMeeting với tham số thứ ba true và chạy song song các truy vấn.
- [logic_changed|medium] `RequestMeetingService.getReportEvaluationMeeting` (src/services/request/request-meeting.service.ts): Báo cáo đánh giá họp lọc status theo setting STATUS_IN_REPORT_EVALUATION_ROOM thay vì cứng Approved và đổi cấu trúc pipeline.
- [logic_changed|medium] `RequestMeetingService.getReportMeeting` (src/services/request/request-meeting.service.ts): Báo cáo họp lọc status/customStatus theo setting STATUS_IN_REPORT_ROOM thay vì cứng Approved/Waiting_For_Evaluate.
- [logic_changed|medium] `RequestService.changeRequester` (src/services/request/request.service.ts): Thêm app setting DISABLE_SEND_MAIL_BY_LOGIN_NAME chặn fallback loginName làm email, đổi fields và findAll
- [logic_changed|medium] `RequestService.copyFileRFA` (src/services/request/request.service.ts): copyFileRFA thêm tham số eformsOrigin/fromUrlSetting, bỏ kiểm tra ENABLE_CLONE_RFA_WITH_FILE
- [new_behavior|medium] `RequestService.createFilePDF` (src/services/request/request.service.ts): createFilePDF thêm footer/sign export, xlsx xử lý ExcelJS, các app setting mới và formData 'data' mặc định '{}'
- [new_behavior|medium] `RequestService.createRFA` (src/services/request/request.service.ts): createRFA thêm ghi activity log requester, log thời gian; omit 'additional' thay vì 'dataGencode'
- [new_behavior|medium] `RequestService.createdNewRequestFromRequest` (src/services/request/request.service.ts): createdNewRequestFromRequest thêm currentStep/task/file, nhánh createDMS và populate referrers
- [logic_changed|low] `RequestService.deletedRequest` (src/services/request/request.service.ts): deletedRequest bọc xử lý config trong try/catch nuốt lỗi
- [logic_changed|medium] `RequestService.evaluateCondition` (src/services/request/request.service.ts): evaluateCondition xử lý đường dẫn mảng lồng nhau cho currentUser và source (getItems/toArray) khác v3
- [new_behavior|medium] `RequestService.exportEForm` (src/services/request/request.service.ts): exportEForm hỗ trợ docx, thêm config export watermark/QR, EXPORT_EFORM_BY_FIELD, currentTask, populate referrers
- [logic_changed|low] `RequestService.getWorkflowHistoryTemplate` (src/services/request/request.service.ts): Tiêu đề lịch sử workflow không còn bọc trong thẻ <b>
- [new_behavior|medium] `RequestService.handleLogicFollowConfig` (src/services/request/request.service.ts): handleLogicFollowConfig thêm tham số stepUuid lọc theo triggerAtStepUuids và nhiều log, mở rộng xử lý listDataUpdate
- [logic_changed|medium] `RequestService.parseDataEform` (src/services/request/request.service.ts): parseDataEform: bootstrapPnp bọc try/catch, bỏ style img cho key description, trả text thuần nếu HTML đơn giản
- [logic_changed|medium] `RequestService.parseFooterTemplate` (src/services/request/request.service.ts): parseFooterTemplate: jobTitle_last_approver lấy từ wfFinal.completedBy thay vì approver cuối, fields populate mới
- [logic_changed|medium] `RequestService.saveAdditionalInfo` (src/services/request/request.service.ts): saveAdditionalInfo gộp additional theo nested object, thêm cấu hình TEMPLATE_CODE_BY_TYPE_CONFIG
- [new_behavior|medium] `RequestService.updateRFA` (src/services/request/request.service.ts): updateRFA thêm createActivitylogRequester khi đổi requester, đổi sang fields thay populate
- [logic_changed|medium] `RequestService.updateReferrers` (src/services/request/request.service.ts): updateReferrers viết lại: uniq/difference referrers, thêm setting DISABLE_REMOVE_SHARE_LOG, đổi cách ghi activity log chia sẻ
- [new_behavior|medium] `RequestTypeService.getActiveRequestTypes` (src/services/request-type/request-type.service.ts): getActiveRequestTypes thêm tham số rqTypeQuery lọc theo id/category/prefix, đổi query pnl
- [logic_changed|medium] `RequestTypeService.getData` (src/services/request-type/request-type.service.ts): getData bỏ tham số listPnls và lọc pnl, đổi query lọc cats/deleted và thêm lookup modifiedBy
- [new_behavior|medium] `WorkflowApproveService.callWebhooksAfterCompletedApprove` (src/services/workflow/workflow-approve.service.ts): Webhook thêm header x-internal-key khi internal và bỏ qua nếu webHooks không phải mảng chuỗi
- [logic_changed|medium] `WorkflowAddApproverAndStepService.addCheckerSupervisor` (src/services/workflow/workflow-approver-and-step.service.ts): addCheckerSupervisor không còn await khi gửi mail (fire-and-forget), đổi paginate sang findAll
- [logic_changed|medium] `WorkflowCancelService.rejectCancellation` (src/services/workflow/workflow-cancel.service.ts): rejectCancellation đổi paginate sang findAll (count thành length), thêm fields populate, đổi cách gửi mail/log
- [logic_changed|medium] `WorkflowSendEmailService.getUserApprovableEmails` (src/services/workflow/workflow-sendemail.service.ts): Thêm cờ DISABLE_SEND_MAIL_BY_LOGIN_NAME: khi bật thì không dùng loginName làm email dự phòng; đổi paginate sang findAll.
- [new_behavior|medium] `WorkflowSendEmailService.sendMailAfterWfAction` (src/services/workflow/workflow-sendemail.service.ts): Thêm tham số uuid, log START, tải song song setting/task; diff bị cắt nên chưa thấy hết thay đổi.
- [new_behavior|medium] `WorkflowSendEmailService.sendMailAfterWfAction2` (src/services/workflow/workflow-sendemail.service.ts): Thêm stepConfig với emailSetting_resume để đổi template mail khi trả về sửa, thêm cờ chặn loginName fallback.
- [logic_changed|medium] `WorkflowSendEmailService.sendMailCategoryCar` (src/services/workflow/workflow-sendemail.service.ts): Bỏ kiểm tra typeSupport "Xe công ty", đổi email tài xế sang car.driver.email, bỏ Loaded type và đổi paginate sang findAll.
- [logic_changed|medium] `WorkflowSendEmailService.sendMailRecallTask` (src/services/workflow/workflow-sendemail.service.ts): Template email khi thu hồi task đổi từ TASK_RECALL sang TASK_REVOKE.
- [new_behavior|medium] `WorkflowSendEmailService.sendMailToApproves` (src/services/workflow/workflow-sendemail.service.ts): sendMailToApproves thêm disableSendMail, chặn khi có URL ECM, nhánh PowerAutomate theo template từng step và trả về danh sách uuid đã gửi.
- [new_behavior|low] `WorkflowStartService.constructor` (src/services/workflow/workflow-start.service.ts): Thêm dependency DigiSignService vào constructor.
- [logic_changed|medium] `WorkflowStartService.parseEDToActivityED` (src/services/workflow/workflow-start.service.ts): parseEDToActivityED bỏ qua field hidden và giá trị rỗng, chỉ tạo dataResult khi có giá trị.
- [new_behavior|medium] `WorkflowStartService.sendEmailAfterStartWorkflow` (src/services/workflow/workflow-start.service.ts): Thêm tham số disableSendMail để chặn gửi mail duyệt, và gom danh sách uuid task đã gửi.
- [new_behavior|medium] `WorkflowService.cloneFileForNewRound` (src/services/workflow/workflow.service.ts): cloneFileForNewRound thêm nextRoundParam, bỏ qua khi thiếu siteContentUrl, tách autoCreated docs và thao tác SharePoint folder; diff bị cắt.
- [new_behavior|medium] `WorkflowService.convertPdfBeforeSigning` (src/services/workflow/workflow.service.ts): convertPdfBeforeSigning thêm taskId, uuid cho từng file và tên file xuất; diff bị cắt.
- [logic_changed|medium] `WorkflowDelegationSettingService.addAndUpdateDelegation` (src/services/workflow-delegation-setting/workflow-delegation-setting.service.ts): Gửi mail ủy quyền không còn await, cấp quyền SharePoint gom theo site và chạy song song bằng batch thay vì tuần tự.
- [new_behavior|low] `WorkflowConfig.constructor` (src/services/workflow-permission/01.core/02.class-object/01.WorkflowConfig.ts): Thêm hai thuộc tính apiIntegration và customStatus vào cấu hình workflow.
- [new_behavior|medium] `WorkflowStepConfig.constructor` (src/services/workflow-permission/01.core/02.class-object/02.WorkflowStepConfig.ts): Thêm nhiều thuộc tính cấu hình step (approvalDepartments, stepJumpRules, skipWhenNoHandler, skipWhenDuplicateRequester, v.v.).
- [new_behavior|medium] `WorkflowStepConfig.toJson` (src/services/workflow-permission/01.core/02.class-object/02.WorkflowStepConfig.ts): toJson xuất thêm stepJumpRules, hodLevel, typeSignDigital, copyApproverOfStep, limitApproverByRole và các trường mới.
- [logic_changed|low] `CancelMandatoryCondition.getHelpText` (src/services/workflow-permission/11.condition/03.class-object/05.mandatory/16.CancelMandatoryCondition.ts): Help text cancel thêm trạng thái returned.
- [new_behavior|low] `WorkflowRuleService.applyRule` (src/services/workflow-rule/workflow-rule.service.ts): applyRule thêm tham số idWfSetting và đổi kiểu trả về.
- [new_behavior|low] `WorkflowRuleService.applyRuleImpl` (src/services/workflow-rule/workflow-rule.service.ts): applyRuleImpl truyền thêm idWfSetting cho getMatchedRules.
- [logic_changed|medium] `WorkflowRuleService.getData` (src/services/workflow-rule/workflow-rule.service.ts): getData lọc keyword theo regex không dấu, bỏ lọc requestTypes/organization theo cách cũ; diff bị cắt.
- [logic_changed|medium] `WorkflowRuleService.getMatchedRules` (src/services/workflow-rule/workflow-rule.service.ts): getMatchedRules lấy rule theo requestType của payload thay vì mọi request type của pnl, thêm lọc idWfSetting.
- [logic_changed|medium] `WorkflowSettingService.getData` (src/services/workflow-setting/workflow-setting.service.ts): getData viết lại: thêm lọc theo category bằng pipeline lookup request-types và thay đổi query; diff bị cắt.
- [logic_changed|medium] `WorkflowTaskDAL.buildQuery` (src/services/workflow-task/workflow-task.dal.ts): buildQuery đổi currentUser theo handoverFromUserId, thêm config listing và đổi cách lấy app setting; diff bị cắt.
- [new_behavior|medium] `WorkflowTaskDAL.buildQueryIpad` (src/services/workflow-task/workflow-task.dal.ts): buildQueryIpad thêm lookup Additional, queryFirst, tìm theo tên file main attachment (RFA_SEARCH_NAME_FILE_MAIN_ATT).
- [logic_changed|medium] `WorkflowTaskDAL.buildUpcomingQuery` (src/services/workflow-task/workflow-task.dal.ts): Query upcoming đổi đường dẫn field từ request.* sang trường gốc (requestType, status, upcomingApprovers).
- [logic_changed|medium] `WorkflowTaskDAL.fillCurrentStep` (src/services/workflow-task/workflow-task.dal.ts): fillCurrentStep lấy thêm task REQUEST_TO_SUPPORT, loại task đã xóa và thêm các field status/parentId/outcome.
- [new_behavior|medium] `WorkflowTaskDAL.getDataExcel` (src/services/workflow-task/workflow-task.dal.ts): getDataExcel thêm payload, lookupRelatedItemsAssignments, lọc approvers và chọn collection RequestEntity cho Upcoming.
- [new_behavior|medium] `WorkflowTaskDAL.mongo` (src/services/workflow-task/workflow-task.dal.ts): Thêm hàm getQuery, thêm tham số enableCurrentStep/config/userId cho getTodo.
- [logic_changed|medium] `WorkflowTaskService.buildBaseRequestQuery` (src/services/workflow-task/workflow-task.service.ts): Keyword search được escape ký tự regex đặc biệt trước khi dùng $regex.
- [new_behavior|medium] `WorkflowTaskService.getAllTaskActive` (src/services/workflow-task/workflow-task.service.ts): getAllTaskActive thêm lấy listing config theo pathName và truyền config xuống DAL.
- [logic_changed|medium] `WorkflowTaskService.getParamMatchFirst` (src/services/workflow-task/workflow-task.service.ts): getParamMatchFirst bỏ requestTypeId từ delegation, thêm điều kiện request của requester ở trạng thái Returned và chỉ lấy field id.
- [new_behavior|medium] `WorkflowTaskService.getTodo` (src/services/workflow-task/workflow-task.service.ts): getTodo thêm handoverFromUserId, onlyFromPrincipalApprover và listing config; diff bị cắt.
- [logic_changed|medium] `parseQueryStatus` (src/utils/parseQuery.ts): parseQueryStatus loại các custom status Cancelled* khỏi danh sách loại trừ khi lọc status Cancelled.

## 7. Chưa rõ (cần xem tay)

- `ReportService.getParameterForChartSLASummary` (src/services/report/report.service.ts): Bỏ lookup category/pnl khỏi pipeline chart SLA và dùng splitMatchByStage; chưa rõ $project/$group còn dùng không.
- `RequestMeetingService.getReportMeetingProcessingStatus` (src/services/request/request-meeting.service.ts): getReportMeetingProcessingStatus viết lại pipeline (bỏ count riêng, đổi lookup); diff cắt nên chưa chắc kết quả.
- `WorkflowTaskDAL.buildTodoQuery` (src/services/workflow-task/workflow-task.dal.ts): Danh sách status todo đổi sang hằng TODO_APPROVER_STATUSES và TODO_CHECKER_STATUSES, không thấy giá trị hằng trong diff.

## 8. Hạn chế
- Phân loại do AI, chỉ dựa trên diff. Với hàm lớn, các agent chỉ đọc phần đầu diff, nên loại của hàm lớn kém chắc.
- Đã kiểm chéo: không có hàm nào AI xếp 'đổi hành vi' mà văn bản lại giống hệt sau khi chuẩn hóa định dạng. Chiều ngược lại (AI xếp 'hình thức' nhưng thực ra đổi logic) mới chỉ soát tay 4 hàm lớn nhất và đều đúng là định dạng.
- Hàm chuyển sang file khác bị tính là 'mới' hoặc 'bớt'. Trong lát này không phát hiện hàm nào chuyển chỗ.
- Chỉ so được hàm, class method và arrow function có tên. Thay đổi ở hằng số, cấu hình, decorator hoặc kiểu dữ liệu ngoài hàm không nằm trong báo cáo này.
- Chưa chạy code thật, chưa kiểm tra hành vi.
