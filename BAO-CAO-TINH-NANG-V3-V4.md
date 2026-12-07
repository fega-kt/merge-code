# Báo cáo tính năng: khác biệt v3 và v4

> Gộp từ 3 báo cáo: hàm backend RFA, hàm frontend (RFA và core), entity. Mỗi dòng là một nhóm tính năng.
> Phạm vi: backend `libs/rfa` + `00.core-service` của v3 so với `backend-rfa` + `backend-core-entity` của v4; frontend `01.rfa` và `01.core`. **Chưa gồm** các module `am`, `dms`, `tvtl`, `tvtl-tt`, `intranet`, `dataroom` của v3 và `frontend-admin` của v4.
> Phân loại do AI làm từ diff code, chưa chạy thật, chưa có người duyệt. Nhóm tính năng do tôi xếp theo tên thư mục và file, có thể xếp nhầm vài chỗ.

## 1. Cách đọc
- **Đổi logic / Thêm / Bớt hành vi:** số hàm (backend + frontend) mà AI xếp vào từng loại. 'Bớt hành vi' nghĩa là v3 có mà v4 không còn.
- **Hàm bớt / mới:** hàm có ở một bên mà bên kia không có.
- **Entity:** số trường thêm / bớt / đổi kiểu trong các entity thuộc nhóm.
- **Mức chú ý:** điểm gộp, tính nặng cho: hành vi bớt, hàm và trường bị bỏ, đổi kiểu, rủi ro cao. Chỉ để xếp thứ tự đọc, không phải kết luận.

## 2. Bảng tổng theo tính năng

| Tính năng | Mức chú ý | Đổi logic (BE/FE) | Thêm hành vi (BE/FE) | Bớt hành vi (BE/FE) | Hàm bớt (BE/FE) | Hàm mới (BE/FE) | Entity +/−/kiểu | Rủi ro cao |
|---|---|---|---|---|---|---|---|---|
| Luồng duyệt (workflow) | **Cao** | 36/12 | 39/24 | 10/2 | 5/0 | 147/98 | +6/−0/0 | 70 |
| Cài đặt nghiệp vụ & quản trị | **Cao** | 0/79 | 0/36 | 0/6 | 0/147 | 9/117 | +1/−0/1 | 17 |
| Phiếu RFA (chi tiết, danh sách, tìm kiếm, việc cần xử lý) | **Cao** | 34/26 | 15/19 | 1/0 | 1/4 | 175/47 | +5/−1/1 | 21 |
| Báo cáo & dashboard | **Trung bình** | 12/9 | 5/4 | 0/2 | 0/1 | 96/52 | +0/−0/0 | 4 |
| Người dùng, tổ chức & quyền | **Trung bình** | 0/14 | 0/9 | 0/1 | 0/3 | 10/72 | +29/−2/0 | 5 |
| Giao diện & tiện ích dùng chung | **Trung bình** | 1/17 | 0/32 | 0/1 | 0/2 | 4/106 | +0/−0/0 | 3 |
| Loại yêu cầu, biểu mẫu & danh mục | **Trung bình** | 2/19 | 5/15 | 0/0 | 0/1 | 32/29 | +27/−0/2 | 0 |
| Thông báo & email | **Trung bình** | 10/2 | 7/0 | 0/2 | 0/0 | 3/1 | +18/−1/0 | 0 |
| Bàn giao | **Trung bình** | 4/0 | 1/0 | 1/0 | 0/0 | 53/13 | +1/−2/1 | 3 |
| Tệp đính kèm & tài liệu | **Trung bình** | 0/14 | 1/25 | 0/1 | 0/0 | 9/159 | +2/−0/0 | 1 |
| Ký số & chữ ký | **Thấp** | 0/8 | 0/1 | 0/0 | 0/0 | 7/11 | +17/−0/0 | 6 |
| Đặt xe | **Trung bình** | 0/4 | 1/3 | 0/0 | 0/0 | 13/5 | +0/−2/1 | 0 |
| Liên kết hồ sơ | **Trung bình** | 0/4 | 1/0 | 1/0 | 0/1 | 0/2 | +10/−1/0 | 2 |
| Ủy quyền duyệt | **Thấp** | 2/3 | 0/1 | 0/0 | 0/0 | 1/0 | +0/−0/0 | 2 |
| Phòng họp | **Trung bình** | 1/5 | 0/2 | 0/0 | 0/3 | 0/5 | +0/−0/0 | 0 |
| Đa ngôn ngữ, dữ liệu tham chiếu & nhật ký | **Trung bình** | 0/3 | 0/1 | 0/0 | 0/0 | 0/14 | +14/−0/1 | 0 |
| Tích hợp hệ thống | **Thấp** | 4/0 | 0/0 | 0/0 | 0/0 | 4/0 | +0/−0/0 | 0 |
| Khác / chưa xếp nhóm | **Trung bình** | 0/3 | 0/7 | 0/0 | 0/1 | 44/89 | +0/−0/0 | 0 |
| Hỗ trợ văn phòng | **Trung bình** | 0/0 | 0/0 | 0/1 | 0/0 | 0/0 | +0/−0/0 | 0 |
| DMS | **Thấp** | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | +0/−0/0 | 0 |

## 3. Chi tiết từng tính năng (xếp theo mức chú ý)

### Luồng duyệt (workflow) — mức chú ý: Cao

- Đổi logic 48, thêm hành vi 63, bớt hành vi 12; hàm bớt 5; hàm mới 245; rủi ro cao 70.
- **Entity:**
  - `WorkflowActionType`: thêm 2 trường (vd `COPY_STEP`, `REVOKE_TASK`)
  - `WorkflowEmailEntity`: thêm 3 trường (vd `message`, `notificationType`, `title`)
  - `WorkflowTaskEntity`: thêm 1 trường (vd `jobAction`)
- **Bớt hành vi ở v4:**
  - [BE|removed_behavior|medium] `WorkflowActionsController.applyChange` (src/controllers/workflow-actions/workflow-actions.controller.ts): applyChange bỏ tham số shareOutside truyền vào applyChange.
  - [BE|removed_behavior|high] `WorkflowActionsController.workflowSkip` (src/controllers/workflow-actions/workflow-actions.controller.ts): workflowSkip bỏ shareOutside và cờ true, không trả kết quả mà gửi mail sendMailAfterWfAction("approve") sau khi skip.
  - [BE|removed_behavior|high] `WorkflowAddApproverAndStepService.changeApprover` (src/services/workflow/workflow-approver-and-step.service.ts): changeApprover bỏ lời gọi breakPermissionAfterAddTask, thêm skipSendMail và fields populate
  - [BE|removed_behavior|high] `WorkflowAddApproverAndStepService.changeChecker` (src/services/workflow/workflow-approver-and-step.service.ts): changeChecker bỏ lời gọi breakPermissionAfterAddTask cho checker mới
  - [BE|removed_behavior|high] `WorkflowRequestSupportService.requestSupportTask` (src/services/workflow/workflow-request-support.service.ts): requestSupportTask bỏ tham số/xử lý requestTaskAttachments, thêm requestId và kiểm tra quyền theo groupAdmin
  - [BE|removed_behavior|high] `WorkflowRequestToChangeService.applyChange` (src/services/workflow/workflow-request-to-change.service.ts): applyChange bỏ tham số shareOutside, đổi populate và kiểm tra quyền, thêm rfaPopulate
  - [BE|removed_behavior|high] `WorkflowRequestToChangeService.requestToChange` (src/services/workflow/workflow-request-to-change.service.ts): requestToChange bỏ requestTaskAttachments, thêm requestToChangeDuedate, populate groupAdmin và đổi quyền
  - [BE|removed_behavior|high] `WorkflowSendEmailService.sendEmailWorkflowWithNotificationSetting` (src/services/workflow/workflow-sendemail.service.ts): v4 bỏ withoutSteps và nhánh withoutUsersInPendingStep khi lấy approver nhận thông báo, thêm cờ chặn fallback loginName.
  - [BE|removed_behavior|high] `WorkflowSkipService.skipWorkflow` (src/services/workflow/workflow-skip.service.ts): skipWorkflow bỏ tham số sendMail và shareOutside, đổi populate/fields và dùng count thay paginate.
  - [BE|removed_behavior|high] `WorkflowStartService.restartWorkflow` (src/services/workflow/workflow-start.service.ts): restartWorkflow bỏ tham số runPostActions, thêm bỏ step trùng/skipWhenNoHandler/skipWhenDuplicateRequester, ghi lại workflow config và gọi handleSendMailShare.
  - [FE|removed_behavior|medium] `WorkflowActionsService.applyChange` (commons/services/workflow-actions/workflow-actions-service.ts): applyChange không còn nhận và gửi shareOutside.
  - [FE|removed_behavior|high] `WorkflowActionsService.skipWorkflow` (commons/services/workflow-actions/workflow-actions-service.ts): skipWorkflow không còn nhận và gửi shareOutside.
- **Hàm/component không còn ở v4 (5):** `WorkflowRecallService.constructor`, `WorkflowRecallService.recallWorkflow`, `WorkflowSendEmailService.runAfterWfAction`, `WorkflowSendEmailService.runExtrasAfterWfAction`, `WorkflowStartService.runAfterStartWorkflow`
- **Rủi ro cao (đổi logic hoặc thêm hành vi, 58 hàm; hiện 10):**
  - [BE|new_behavior|high] `WorkflowController.breakWhenOpenRequest` (src/controllers/workflow/workflow.controller.ts): breakWhenOpenRequest thêm kiểm tra handleCheckCanBreakPermission, không có quyền thì ném C403.
  - [BE|logic_changed|high] `WorkflowActionsController.recallWorkflow` (src/controllers/workflow-actions/workflow-actions.controller.ts): recallWorkflow nay gọi workflowRevokeService.revokeWorkflow thay cho workflowRecallService.recallWorkflow.
  - [BE|new_behavior|high] `WorkflowActionsController.workflowApprove` (src/controllers/workflow-actions/workflow-actions.controller.ts): workflowApprove truyền thêm approvers, createDms, stepApproved, dataEformRequest, disableSendMail.
  - [BE|new_behavior|high] `WorkflowActionsController.workflowReject` (src/controllers/workflow-actions/workflow-actions.controller.ts): workflowReject thêm disableSendMail và chèn thêm một tham số undefined vào lời gọi.
  - [BE|logic_changed|high] `WorkflowActionsController.workflowRequestToChange` (src/controllers/workflow-actions/workflow-actions.controller.ts): workflowRequestToChange đổi requestTaskAttachments thành requestToChangeDuedate.
  - [BE|logic_changed|high] `WorkflowActionsController.workflowRestart` (src/controllers/workflow-actions/workflow-actions.controller.ts): workflowRestart nhận listUuidStepJump và restartWfReqAutoCancel từ client thay vì cố định true/undefined.
  - [BE|new_behavior|high] `WorkflowActionsController.workflowReturn` (src/controllers/workflow-actions/workflow-actions.controller.ts): workflowReturn nhận và truyền thêm stepReturn, chèn thêm tham số undefined.
  - [BE|logic_changed|high] `WorkflowActionsController.workflowStart` (src/controllers/workflow-actions/workflow-actions.controller.ts): workflowStart bỏ JoiValidationPipe, lấy user từ this.request, trả (không ném) C403 và bỏ cờ true khi startWorkflow.
  - [BE|new_behavior|high] `WorkflowApproveService.approveWorkflow` (src/services/workflow/workflow-approve.service.ts): approveWorkflow thêm tham số approvers/createDms/stepApproved, kiểm tra needRepickApprover, validateCarPicker đổi cách lấy eform; viết lại nhiều bước
  - [BE|new_behavior|high] `WorkflowAddApproverAndStepService.addApprovers` (src/services/workflow/workflow-approver-and-step.service.ts): addApprovers thêm kiểm tra stepActive qua wfTaskService và nhiều xử lý mới, đổi lodash import, findAll
  - … còn 48 hàm, xem báo cáo chi tiết.
- **Hàm mới nổi bật ở v4 (mẫu):** `WorkflowController.copyStep`, `WorkflowController.loadWorkflow`, `WorkflowActionsController.workflowApproveAutomateAuth`, `WorkflowActionsController.workflowRejectAutomateAuth`, `WorkflowActionsController.workflowCancelByEcm`, `WorkflowRuleController.findAll`, `WorkflowService.loadWorkflowTask`, `WorkflowService.copyStep`, `PermissionNameMapValue.getJumpStepUuid`, `PermissionNameMapValue.setJumpStepUuid`

### Cài đặt nghiệp vụ & quản trị — mức chú ý: Cao

- Đổi logic 79, thêm hành vi 36, bớt hành vi 6; hàm bớt 147; hàm mới 126; rủi ro cao 17.
- **Entity:**
  - `AppSettingEntity`: đổi kiểu `value` (:string → :any); thêm 1 trường (vd `dataType`)
- **Bớt hành vi ở v4:**
  - [FE|removed_behavior|medium] `DocumentTemplateListComp.getCols` (pages/06.setting/07.document-template/01.DocumentTemplateList.tsx): Cột bảng mẫu tài liệu thêm cột STT, bỏ cột Tổ chức (pnl), đổi sorter sang sort phía server.
  - [FE|removed_behavior|medium] `DocumentTemplateDetailComp.render` (pages/06.setting/07.document-template/02.DocumentTemplateDetail.tsx): Form mẫu tài liệu bỏ ô trạng thái xuất bản và các trường cũ (pnl...), thêm className form mới.
  - [FE|removed_behavior|high] `WorkShiftComp.search` (pages/06.setting/10.workshift/01.WorkShiftList.tsx): search không còn truy vấn departments/listPnls theo quyền admin mà chỉ gọi fetchData với loading.
  - [FE|removed_behavior|medium] `WorkShiftDetailComp.saveUpdate` (pages/06.setting/10.workshift/02.WorkShiftDetail.tsx): saveUpdate thêm kiểm tra đối tượng áp dụng (department/principals) và bỏ checkExist kiểm tra ca trùng.
  - [FE|removed_behavior|medium] `ReoderRequestTypeListModalComp.render` (pages/06.setting/12.request-type/01.ReoderRequestTypeListModal.tsx): Modal đổi thứ tự loại yêu cầu bỏ ô chọn Tổ chức (Select pnl) và bodyStyle, thêm className.
  - [FE|removed_behavior|high] `EFormListComp.updateEFormList` (pages/06.setting/12.request-type/02.e-forms/EFormList.tsx): updateEFormList không còn gọi requestTypeService.update mà chỉ cập nhật cha/state cục bộ bằng updatedItem.
- **Hàm/component không còn ở v4 (147):** `OrgChartComp.constructor`, `OrgChartComp.buildObjectQuery`, `OrgChartComp.search`, `OrgChartComp.onSearch`, `OrgChartComp.addSearchedToTree`, `OrgChartComp.updateTreeData`, `OrgChartComp.onLoadData`, `OrgChartComp.openModalImportExcel`, `OrgChartComp.onNodeSelect`, `OrgChartComp.getUserOfDpm`, `OrgChartComp.handleChangeCheckbox`, `OrgChartComp.fetchUser`, `OrgChartComp.getDataSourceGroups`, `OrgChartComp.markAsHOD` … (+133)
- **Rủi ro cao (đổi logic hoặc thêm hành vi, 15 hàm; hiện 10):**
  - [FE|logic_changed|high] `FuncConfig.evaluateCondition` (commons/func-config/config.ts): Đánh giá điều kiện cấu hình lấy giá trị mảng từ currentUser/source theo đường dẫn lồng nhau, tìm tiền tố là mảng thay vì chỉ phần tử cuối.
  - [FE|new_behavior|high] `DocumentTemplateListComp.deleteItems` (pages/06.setting/07.document-template/01.DocumentTemplateList.tsx): Xóa mẫu tài liệu nay có modal xác nhận và gọi deleteDocumentTemplate (xóa vĩnh viễn) thay vì đánh dấu deleted:true qua update.
  - [FE|logic_changed|high] `DocumentTemplateDetailComp.constructor` (pages/06.setting/07.document-template/02.DocumentTemplateDetail.tsx): Danh sách PnL lấy từ currentUser.dbUser.pnl thay vì query department/adminOfPnLs theo quyền system admin.
  - [FE|new_behavior|high] `WorkflowRuleWrapperComp.deleteItems` (pages/06.setting/08.business-rules/01.WorkflowRuleList.tsx): Xóa quy tắc quy trình thêm modal xác nhận xóa vĩnh viễn và thông báo thành công, trả về true/false.
  - [FE|logic_changed|high] `WorkflowRuleDetailComp.saveResult` (pages/06.setting/08.business-rules/02.WorkflowRuleDetail.tsx): Điều kiện people nay xử lý thêm department và giá trị mảng khi sinh x_condition cho quy tắc quy trình.
  - [FE|logic_changed|high] `WorkflowRuleDetailComp.show` (pages/06.setting/08.business-rules/02.WorkflowRuleDetail.tsx): show nhận thêm requestType/pnl để khóa và điền sẵn, và defaultSettings chỉ giữ nếu thuộc workflowDefaultSettings.
  - [FE|new_behavior|high] `WorkShiftComp.deleteManyItem` (pages/06.setting/10.workshift/01.WorkShiftList.tsx): Xóa nhiều ca làm việc đổi sang modal xác nhận xóa vĩnh viễn (confirmModalRef) và thông báo mô tả mới.
  - [FE|new_behavior|high] `RequestTypeComp.deleteItems` (pages/06.setting/12.request-type/00.RequestTypeList.tsx): Xóa loại yêu cầu chặn nếu đã có tờ trình (requestService.getCount) và thêm modal xác nhận xóa vĩnh viễn.
  - [FE|logic_changed|high] `RequestTypeDetailComp.save` (pages/06.setting/12.request-type/01.RequestTypeDetail.tsx): save trim code/prefix, gán pnl từ item/currentUser, bỏ isActive, thêm kiểm tra step hợp lệ và thông báo mới (diff bị cắt).
  - [FE|new_behavior|high] `RequestTypeDetailComp.setValuesToControl` (pages/06.setting/12.request-type/01.RequestTypeDetail.tsx): setValuesToControl thêm các trường mới (permissionChangeRequester, presentationCode, groupAdmin, folderSyncDTR...) và kiểm tra step hợp lệ.
  - … còn 5 hàm, xem báo cáo chi tiết.
- **Hàm mới nổi bật ở v4 (mẫu):** `ExportSettingController.constructor`, `ExportSettingController.handleInsertSetting`, `ExportSettingController.handleUpdateSetting`, `ExportSettingController.getDetailByUuidAndRequestType`, `ExportSettingService.constructor`, `ExportSettingService.dbDAL`, `ExportSettingService.constructor`, `ExportSettingService.handleInsertSetting`, `ExportSettingService.handleUpdateSetting`, `ExportSettingService.getDetail`

### Phiếu RFA (chi tiết, danh sách, tìm kiếm, việc cần xử lý) — mức chú ý: Cao

- Đổi logic 60, thêm hành vi 34, bớt hành vi 1; hàm bớt 5; hàm mới 222; rủi ro cao 21.
- **Entity:**
  - `RequestEntity`: bớt `idsRelatedItems`; đổi kiểu `pdfFiles` (:AttachmentEntity[] → :RFAAttachmentEntity[]); thêm 5 trường (vd `currentHandler`, `documentBorrowStatus`, `processedBy`, `urlDTR`)
- **Bớt hành vi ở v4:**
  - [BE|removed_behavior|medium] `RequestMeetingService.buildQueryDataBooking` (src/services/request/request-meeting.service.ts): buildQueryDataBooking bỏ điều kiện $elemMatch approved=true.
- **Hàm/component không còn ở v4 (5):** `RequestService.updateReferrersAndNotify`, `RequestService.getSettingAsObject`, `embeddedSignBtn`, `recallBtn`, `creatBTER`
- **Rủi ro cao (đổi logic hoặc thêm hành vi, 21 hàm; hiện 10):**
  - [BE|logic_changed|high] `RequestController.changeRequester` (src/controllers/request/request.controller.ts): changeRequester không còn await/log lỗi break permission, bỏ trả về result và gọi breakPermissionAfterChangeRequester không bắt lỗi.
  - [BE|logic_changed|high] `RequestCarService.validateCarPicker` (src/services/request/request-car.service.ts): Kiểm tra trùng lịch xe đổi isSameOrBefore sang isBefore theo phút và thêm trường hợp trùng đúng thời điểm.
  - [BE|logic_changed|high] `RequestMeetingService.searchMeetingRoom` (src/services/request/request-meeting.service.ts): searchMeetingRoom đổi cách so sánh trùng giờ phòng họp theo phút, ghép ngày query với giờ và thêm trường hợp isSame.
  - [BE|logic_changed|high] `RequestMeetingService.validateRoomPicker` (src/services/request/request-meeting.service.ts): validateRoomPicker loại chính request, dùng CUSTOM_STATUS_VALIDATE_ROOM và đổi logic kiểm tra trùng giờ phòng theo ngày/phút.
  - [BE|new_behavior|high] `RequestPermissionService.breakPermissionRFAFolder` (src/services/request/request-permission.service.ts): breakPermissionRFAFolder thêm quyền cho nhóm admin/sysadmins, thư mục comments và dùng getSpRest.
  - [BE|new_behavior|high] `RequestPermissionService.performPermissionToRFAFolder` (src/services/request/request-permission.service.ts): Thêm action 'sign' (thư mục pdfFiles), đổi paginate sang findAll có chọn fields, dùng getSpRest thay bootstrapPnp
  - [BE|logic_changed|high] `RequestDAL.mongo` (src/services/request/request.dal.ts): Viết lại getMyRequests: bỏ logic quyền/delegation theo type trong v3, thêm đo thời gian, ensureHstlIndexes và xử lý khác
  - [BE|logic_changed|high] `RequestService.checkPermissionView` (src/services/request/request.service.ts): Populate/fields thêm groupAdmin của requestType/category và thêm điều kiện c15 kiểm tra quyền xem
  - [BE|logic_changed|high] `RequestService.clone` (src/services/request/request.service.ts): clone nhận options (newTitle, cloneFiles, cloneWorkflow), thêm isAdmin (AdminRFA/groupAdmin) được phép clone, không await activity log
  - [BE|logic_changed|high] `RequestService.generateCode` (src/services/request/request.service.ts): generateCode: region dùng otherCode thay regionCode, query bỏ code của request đã xóa (deleted), findAll
  - … còn 11 hàm, xem báo cáo chi tiết.
- **Hàm mới nổi bật ở v4 (mẫu):** `CommentController.findAll`, `CommentController.count`, `CountSidebarController.getDocumentBorrowDashboard`, `RequestController.checkStatus`, `RequestController.createRFARelatedFromOtherSite`, `RequestController.syncFileOtherSite`, `guard`, `RfaInfoModal`, `CountSidebarService.getDocumentBorrowDashboard`, `RequestService.updateUsersViewedRequest`

### Báo cáo & dashboard — mức chú ý: Trung bình

- Đổi logic 21, thêm hành vi 9, bớt hành vi 2; hàm bớt 1; hàm mới 148; rủi ro cao 4.
- **Bớt hành vi ở v4:**
  - [FE|removed_behavior|high] `SLAViolatedFilterFormComp.constructor` (pages/03.report/02.sla-violated/02.SLAViolatedListFilterForm.tsx): Bỏ giới hạn danh sách PnL theo quyền (isSystemAdmin/adminOfPnLs), nay luôn dùng toàn bộ allPnls.docs.
  - [FE|removed_behavior|medium] `Dashboard` (pages/05.dashboard/Dashboard.tsx): Dashboard bỏ avatar/banner theo sp.webUrl và setting OLD_DASHBOARD_RFA, thay bằng HIDE_DASHBOARD_UPCOMING_BOX.
- **Hàm/component không còn ở v4 (1):** `ReportWrapperComp.checkPermissionViewReport`
- **Rủi ro cao (đổi logic hoặc thêm hành vi, 3 hàm; hiện 3):**
  - [BE|logic_changed|high] `ReportService.buildQueryPermissionForRequest` (src/services/report/report.service.ts): Quyền xem request theo báo cáo: thêm điều kiện pnl theo dpmCodes và trả permissonQuery thay vì return undefined khi không có dpmCodesCanFilter.
  - [BE|logic_changed|high] `ReportService.buildQueryPermissionForTask` (src/services/report/report.service.ts): Quyền xem task theo báo cáo: thêm điều kiện request.pnl theo dpmCodes, trả permissonQuery khi không có dpmCodesCanFilter.
  - [BE|logic_changed|high] `ReportService.checkPermissionViewReport` (src/services/report/report.service.ts): checkPermissionViewReport đổi quyền của report FA sang ViewAllFAReport/ViewFAReport và thêm quyền cho WORK_DAY_APPROVAL, KPI_EVALUATION, BUSINESS_TRIP, IT_TICKET.
- **Hàm mới nổi bật ở v4 (mẫu):** `ReportController.getDataWorkDayApprovalReport`, `ReportController.exportDataWorkDayApprovalReport`, `ReportController.getWorkDayApprovalReportSyncStatus`, `ReportController.syncWorkDayApprovalReport`, `ReportController.getDataWorkDayApprovalReportSynced`, `ReportController.getDataKPIEvaluationReport`, `ReportService.getDataWorkDayApprovalReport`, `ReportService.exportDataWorkDayApprovalReport`, `ReportService.syncWorkDayApprovalReport`, `ReportService.getWorkDayApprovalReportSyncStatus`

### Người dùng, tổ chức & quyền — mức chú ý: Trung bình

- Đổi logic 14, thêm hành vi 9, bớt hành vi 1; hàm bớt 3; hàm mới 82; rủi ro cao 5.
- **Entity:**
  - `CurrentUser`: thêm 1 trường (vd `idsCurrentAndParentDepartment`)
  - `DepartmentEntity`: thêm 6 trường (vd `codeHrm`, `deactive`, `departmentIdHrm`, `documentManagementPrincipal`)
  - `DepartmentInfo`: thêm 2 trường (vd `branch`, `employeeId`)
  - `GroupEntity`: thêm 4 trường (vd `app`, `description`, `exceptation`, `unsignedName`)
  - `IUser`: thêm 2 trường (vd `isTwoFactorEnabled`, `twoFactorSecret`)
  - `UserEntity`: bớt `disableSendEmail`, `syncStatus`; thêm 12 trường (vd `azureObjectId`, `branch`, `employeeId`, `exceptation`)
  - `WorkShiftEntity`: thêm 2 trường (vd `department`, `principals`)
- **Bớt hành vi ở v4:**
  - [FE|removed_behavior|medium] `PeoplePicker` (components/people-picker/PeoplePicker.tsx): v4 PeoplePicker bỏ prop showAllOrgchart và setting SHOW_BTN_IN_SUGGESTION_GROUP_PEOPLE_PICKER, thêm nhiều prop mới (departmentCodes, principalIds, blackListUsers, maxCount, includeDeleted)
- **Hàm/component không còn ở v4 (3):** `UserService.getDocsManual`, `UserService.removeDocsManual`, `WorkShiftService.checkExist`
- **Rủi ro cao (đổi logic hoặc thêm hành vi, 5 hàm; hiện 5):**
  - [FE|new_behavior|high] `AuthContainer` (components/msal/msal.tsx): v4 AuthContainer thêm sao lưu/khôi phục khóa MSAL trong localStorage (msalBackup, msal.account.keys) và jsonRef
  - [FE|new_behavior|high] `MsalProvider` (components/msal/msal.tsx): v4 MsalProvider dùng PCA toàn cục, authority common theo IS_COMMON, memoryStorage theo cấu hình, xử lý SSO_SILENT_SUCCESS và lưu/xóa USER_LOGIN_NAME
  - [FE|logic_changed|high] `DepartmentService.getDeptSameLvlByDeptNlevel` (services/department/department-service.ts): v4 getAllParentCode truyền thêm [curDept.code] và dùng findAll với code mảng thay vì paginate $in.
  - [FE|logic_changed|high] `UserService.isExistLoginName` (services/user/user-service.ts): v4 isExistLoginName dùng findOne với loginName lowercase và không lọc deleted.
  - [FE|new_behavior|high] `UserService.updateSignatures` (services/user/user-service.ts): v4 updateSignatures gửi thêm appName.
- **Hàm mới nổi bật ở v4 (mẫu):** `DepartmentService.constructor`, `DepartmentService.dbDAL`, `PrincipalService.constructor`, `PrincipalService.dbDAL`, `RoleService.constructor`, `RoleService.dbDAL`, `NameAvatar`, `iconClose`, `MsalTeamsProvider`, `iconEmail`

### Giao diện & tiện ích dùng chung — mức chú ý: Trung bình

- Đổi logic 18, thêm hành vi 32, bớt hành vi 1; hàm bớt 2; hàm mới 110; rủi ro cao 3.
- **Bớt hành vi ở v4:**
  - [FE|removed_behavior|medium] `HeaderProvider` (contexts/header-context.tsx): v4 bỏ kết nối websocket/reloadNoti khỏi HeaderProvider, thêm filterValues/setFilterValues.
- **Hàm/component không còn ở v4 (2):** `formatDecimalNumber`, `isPreviewSupportedExtension`
- **Rủi ro cao (đổi logic hoặc thêm hành vi, 3 hàm; hiện 3):**
  - [FE|new_behavior|high] `ServiceBase.catchError` (services/servicebase.ts): v4 catchError xử lý mã lỗi 60001/60002 (xóa session, gọi sessionInvalidHandler) và reload khi NOT_ACCEPTABLE với keycloak.
  - [FE|new_behavior|high] `ServiceBase.getOptions` (services/servicebase.ts): v4 getOptions thêm header x-session-id, fx-authorization-type và dùng uuid cho fx-request-id.
  - [FE|new_behavior|high] `ReferenceData` (commons/components/custom-choice/ReferenceData.tsx): v4 ReferenceData lọc danh sách theo permission của principal user/nhóm hiện tại.
- **Hàm mới nổi bật ở v4 (mẫu):** `convertFromScreenVietnamese`, `removeVietnameseTones`, `escapeRegex`, `buildAccentInsensitiveRegex`, `AddDataButton`, `CustomButton`, `RestartWorkingButton`, `StepActionButton`, `StopWorkingButton`, `DropdownSelectDateTimeField`

### Loại yêu cầu, biểu mẫu & danh mục — mức chú ý: Trung bình

- Đổi logic 21, thêm hành vi 20, bớt hành vi 0; hàm bớt 1; hàm mới 61; rủi ro cao 0.
- **Entity:**
  - `ColumnConfig`: thêm 3 trường (vd `allowEditWithSteps`, `allowShowWithSteps`, `dataIndexExcel`)
  - `EformSettingEntity`: thêm 1 trường (vd `mappingRules`)
  - `ListingConfigEntity`: thêm 14 trường (vd `app`, `classify`, `dataScopeSettings`, `exportExcelType`)
  - `ListingType`: thêm 1 trường (vd `TODO_REQUEST`)
  - `RequestCategoryEntity`: thêm 1 trường (vd `groupAdmin`)
  - `RequestTypeEntity`: đổi kiểu `exportTemplates` (:AttachmentEntity[] → :RFAAttachmentEntity[]), `icon` (:AttachmentEntity[] → :RFAAttachmentEntity[]); thêm 7 trường (vd `autoApproveRequestToCancel`, `disableWith`, `disableWithDepartments`, `folderSyncDTR`)
- **Hàm/component không còn ở v4 (1):** `calcScrollHeight`
- **Hàm mới nổi bật ở v4 (mẫu):** `EFormController.findAll`, `FormTemplateController.findAll`, `FormTemplateController.deletedInTableMongoDB`, `FormTemplateController.getData`, `FormTemplateController.deactiveFormTemplate`, `FormTemplateController.activeFormTemplate`, `FormTemplateService.getData`, `FormTemplateService.deactiveFormTemplate`, `FormTemplateService.activeFormTemplate`, `FormTemplateService.deleteFormTemplate`

### Thông báo & email — mức chú ý: Trung bình

- Đổi logic 12, thêm hành vi 7, bớt hành vi 2; hàm bớt 0; hàm mới 4; rủi ro cao 0.
- **Entity:**
  - `NotifAction`: bớt `HAS_RECALL_TASK`; thêm 5 trường (vd `EXPORT_DATA_EXCEL_FILE`, `HAS_REVOKE_TASK`, `NO_ACTION`, `REMOVE_SHARE`)
  - `NotificationEntity`: thêm 8 trường (vd `ExpiryDate`, `IdItemSp`, `PublishDate`, `iconUrl`)
  - `NotifyApp`: thêm 5 trường (vd `CONTRACT`, `ECM`, `INTRANET`, `PM`)
- **Bớt hành vi ở v4:**
  - [FE|removed_behavior|low] `iconActionNotifyAMAssignment` (components/notification/notification-icon.tsx): v4 bỏ icon cho AM_RISK_ISSUE_CREATED và AM_RISK_ISSUE_UPDATED trong iconActionNotifyAMAssignment
  - [FE|removed_behavior|low] `iconActionNotifyAMPlan` (components/notification/notification-icon.tsx): v4 bỏ icon cho AM_PLAN_CREATED_FROM_ASSIGNMENT trong iconActionNotifyAMPlan
- **Hàm mới nổi bật ở v4 (mẫu):** `EmailService.createNotifEcmFromRfa`, `EmailService.sendMailShareReviewInformation`, `NotificationRFAService.getNotifiesForApp`, `NotificationService.getNotifiesByUserPaged`

### Bàn giao — mức chú ý: Trung bình

- Đổi logic 4, thêm hành vi 1, bớt hành vi 1; hàm bớt 0; hàm mới 66; rủi ro cao 3.
- **Entity:**
  - `HandOverEntity`: bớt `title`, `to`; đổi kiểu `from` (:PrincipalEntity → :UserEntity); thêm 1 trường (vd `history`)
- **Bớt hành vi ở v4:**
  - [BE|removed_behavior|high] `HandOverController.changeApprover` (src/controllers/hand-over/hand-over.controller.ts): Bỏ JoiValidationPipe (changeApproverValidation) khi đổi người duyệt, không còn validate body.
- **Rủi ro cao (đổi logic hoặc thêm hành vi, 2 hàm; hiện 2):**
  - [BE|logic_changed|high] `HandOverService.changeApprover` (src/services/hand-over/hand-over.service.ts): Handover changeApprover chỉ lấy task IN_PROGRESS, bỏ task REQUEST_TO_UPDATE dạng DRAFT.
  - [BE|logic_changed|high] `HandOverService.changeFutureTasks` (src/services/hand-over/hand-over.service.ts): changeFutureTasks bỏ qua request đã Approved và các bước đã có task không IN_PROGRESS khi thay approver/viewers/upcomingApprovers.
- **Hàm mới nổi bật ở v4 (mẫu):** `HandOverController.getList`, `HandOverController.getFromUsers`, `HandOverController.getRequests`, `HandOverController.getWorkflows`, `HandOverController.previewChangeWorkflow`, `HandOverController.changeWorkflow`, `HandoverService.getList`, `HandoverService.getFromUsers`, `HandoverService.touch`, `HandoverService.getRequests`

### Tệp đính kèm & tài liệu — mức chú ý: Trung bình

- Đổi logic 14, thêm hành vi 26, bớt hành vi 1; hàm bớt 0; hàm mới 168; rủi ro cao 1.
- **Entity:**
  - `AttachmentEntity`: thêm 2 trường (vd `exportConfigs`, `pos`)
- **Bớt hành vi ở v4:**
  - [FE|removed_behavior|medium] `TinyHeader` (components/attachment/header/TinyHeader.tsx): v4 bỏ prop onCapture/captureDisabled (nút chụp ảnh) khỏi TinyHeader, luôn chỉ hiện nút upload
- **Rủi ro cao (đổi logic hoặc thêm hành vi, 1 hàm; hiện 1):**
  - [FE|new_behavior|high] `PreviewToolbar` (components/attachment/modals/preview/PreviewToolbar.tsx): v4 thêm nút sửa trên tab mới, kiểm tra quyền sửa qua getFullPermissions (editListItems/fullMask) với SharePoint và setting PREVIEW_ON_NEW_TAB_DISABLED_ATM/DISABLED_EDIT_DOCUMENT_ATM
- **Hàm mới nổi bật ở v4 (mẫu):** `ProposalDocumentTemplateController.findAll`, `ProposalDocumentTemplateController.getData`, `ProposalDocumentTemplateController.deactiveDocumentTemplate`, `ProposalDocumentTemplateController.activeDocumentTemplate`, `ProposalDocumentTemplateController.deleteDocumentTemplate`, `ProposalDocumentTemplateService.deactiveDocumentTemplate`, `ProposalDocumentTemplateService.deactiveDocumentTemplate`, `ProposalDocumentTemplateService.activeDocumentTemplate`, `ProposalDocumentTemplateService.deleteDocumentTemplate`, `ProposalDocumentTemplateService.getData`

### Ký số & chữ ký — mức chú ý: Thấp

- Đổi logic 8, thêm hành vi 1, bớt hành vi 0; hàm bớt 0; hàm mới 18; rủi ro cao 6.
- **Entity:**
  - `DigiSignAccountEntity`: thêm 13 trường (vd `active`, `autoCreated`, `cert`, `department`)
  - `DigiSignQueueEntity`: thêm 2 trường (vd `countSign`, `type`)
  - `Signature`: thêm 2 trường (vd `department`, `type`)
- **Rủi ro cao (đổi logic hoặc thêm hành vi, 6 hàm; hiện 6):**
  - [FE|logic_changed|high] `SignPicker` (components/document-sign/SignPicker.tsx): v4 SignPicker truyền typeSignDigital vào validSigns và với VNPAY chỉ chọn chữ ký theo pickSignatureVnPay.username
  - [FE|logic_changed|high] `DigiSignAccountService.getSignAccount` (services/digi-sign-account/digi-sign-account-service.ts): v4 getSignAccount thêm tham số type (TypeSign) gửi lên API.
  - [FE|logic_changed|high] `DigiSignAccountService.updateSignAccount` (services/digi-sign-account/digi-sign-account-service.ts): v4 updateSignAccount đổi chữ ký: nhận mảng digiSignAccount, bỏ accountId.
  - [FE|logic_changed|high] `DigiSignAccountService.validSigns` (services/digi-sign-account/digi-sign-account-service.ts): v4 validSigns nhận type (một hoặc mảng) và userIds, gửi lên API.
  - [FE|logic_changed|high] `DigiSignService.sign` (services/digi-sign/digi-sign-service.ts): v4 sign thêm tham số type và gọi endpoint sign/{type}.
  - [FE|logic_changed|high] `SignatureMenuItem` (pages/12.signature/02.SignatureMenuItem.tsx): SignatureMenuItem đổi props (signature, setFileList), thêm previewImage, handleGetBuffer và messageCtx thay cho URL sp.webUrl.
- **Hàm mới nổi bật ở v4 (mẫu):** `RequestSignVnpayController.constructor`, `RequestSignVnpayController.handleGetListCertificates`, `RequestSignVnpayController.sign`, `RequestSignVnpayController.getSigningUserInfo`, `RequestSignVnpayController.Signing`, `RequestSignVnpayController.challenge`, `DigiSignAccountImageService.constructor`, `DigiSignAccountImageService.updateSignAccountImage`, `RequestSignVnpayService.constructor`, `RequestSignVnpayService.getListCredentials`

### Đặt xe — mức chú ý: Trung bình

- Đổi logic 4, thêm hành vi 4, bớt hành vi 0; hàm bớt 0; hàm mới 18; rủi ro cao 0.
- **Entity:**
  - `CarEntity`: bớt `email`, `tel`; đổi kiểu `driver` (:string → :DriverEntity)
- **Hàm mới nổi bật ở v4 (mẫu):** `CarController.findAll`, `DriverController.constructor`, `DriverController.create`, `DriverController.update`, `DriverController.getById`, `DriverController.delete`, `getCarTypeFromLoaixe`, `DriverService.constructor`, `DriverService.driverCanChange`, `DriverService.checkExistsDriver`

### Liên kết hồ sơ — mức chú ý: Trung bình

- Đổi logic 4, thêm hành vi 1, bớt hành vi 1; hàm bớt 1; hàm mới 2; rủi ro cao 2.
- **Entity:**
  - `RelatedItemEntity`: bớt `autoCreate`
  - `RelatedItemSettingEntity`: thêm 3 trường (vd `configColumns`, `keyTranslate`, `permissionDownloadApiUrl`)
  - `RelatedItemSettingType`: thêm 7 trường (vd `ECM`, `ECM_BOR`, `ECM_CHILD`, `ECM_TL`)
- **Bớt hành vi ở v4:**
  - [BE|removed_behavior|medium] `RfaRelatedItemService.getMeta` (src/services/related-item/related-item.service.ts): getMeta không còn trả về trường status của request.
- **Hàm/component không còn ở v4 (1):** `RFAStatusRender`
- **Rủi ro cao (đổi logic hoặc thêm hành vi, 2 hàm; hiện 2):**
  - [BE|new_behavior|high] `RfaRelatedItemService.search` (src/services/related-item/related-item.service.ts): Tìm related item thêm tìm theo keyword (code/title/counter) và cho phép referrers khi enableSearchCondition; thêm optional chaining.
  - [FE|logic_changed|high] `Item` (components/related-item/Item.tsx): v4 thêm kiểm tra quyền xem/tải qua relatedItemService.checkPermission(Download), đổi cách hiển thị tiêu đề/trạng thái và thêm appName, downloadAllEnabled (diff bị cắt).
- **Hàm mới nổi bật ở v4 (mẫu):** `RelatedItemService.checkPermission`, `RelatedItemService.checkPermissionDownload`

### Ủy quyền duyệt — mức chú ý: Thấp

- Đổi logic 5, thêm hành vi 1, bớt hành vi 0; hàm bớt 0; hàm mới 1; rủi ro cao 2.
- **Rủi ro cao (đổi logic hoặc thêm hành vi, 2 hàm; hiện 2):**
  - [BE|logic_changed|high] `WorkflowDelegationSettingService.getValidSettings` (src/services/workflow-delegation-setting/workflow-delegation-setting.service.ts): getValidSettings đổi điều kiện từ checkForType || checkForSetting sang &&, thu hẹp ủy quyền hợp lệ.
  - [FE|new_behavior|high] `WorkflowDelegationDetailComp.saveResult` (pages/04.workflow-delegation/WorkflowDelegationDetail.tsx): Lưu ủy quyền thêm kiểm tra bắt buộc (người gốc, người được ủy quyền, từ ngày), xử lý timeout Promise.race và thông báo qua messageCtx.
- **Hàm mới nổi bật ở v4 (mẫu):** `WorkflowDelegationSettingService.getSpClient`

### Phòng họp — mức chú ý: Trung bình

- Đổi logic 6, thêm hành vi 2, bớt hành vi 0; hàm bớt 3; hàm mới 5; rủi ro cao 0.
- **Hàm/component không còn ở v4 (3):** `MeetingRepeatModalComp.getTextDayOfWeek`, `MeetingRepeatModalComp.getTextWeekOfMonth`, `MeetingRepeatModalComp.getWeekOfMonth`
- **Hàm mới nổi bật ở v4 (mẫu):** `MeetingRequestService.getTextDayOfWeek`, `MeetingRequestService.getTextWeekOfMonth`, `MeetingRequestService.getTextInfoRepeat`, `MeetingRequestService.getWeekOfMonth`, `cleanObject`

### Đa ngôn ngữ, dữ liệu tham chiếu & nhật ký — mức chú ý: Trung bình

- Đổi logic 3, thêm hành vi 1, bớt hành vi 0; hàm bớt 0; hàm mới 14; rủi ro cao 0.
- **Entity:**
  - `ActivityLogEntity`: đổi kiểu `type` (:'system'|'user' → :'system'|'user'|'ecm')
  - `I18N_NS`: thêm 4 trường (vd `NOTIFICATION_CONTRACT`, `NOTIFICATION_INTRANET`, `NOTIFICATION_PM`, `NOTIFICATION_STORE`)
  - `I18nDataExcel`: thêm 3 trường (vd `composition`, `division`, `reference`)
  - `I18nEntity`: thêm 5 trường (vd `composition`, `division`, `enMobile`, `reference`)
  - `I18nFilterValue`: thêm 1 trường (vd `reference`)
  - `ReferenceDataEntity`: thêm 1 trường (vd `permission`)
- **Hàm mới nổi bật ở v4 (mẫu):** `removeUndefinedOrNullFromObject`, `normalizeHtml`, `PermissionFilteredReferenceService.constructor`, `PermissionFilteredReferenceService.paginate`, `PermissionFilteredReferenceService.add`, `AuditService.searchRoleAudits`

### Tích hợp hệ thống — mức chú ý: Thấp

- Đổi logic 4, thêm hành vi 0, bớt hành vi 0; hàm bớt 0; hàm mới 4; rủi ro cao 0.
- **Hàm mới nổi bật ở v4 (mẫu):** `IntegrationRequestController.constructor`, `IntegrationRequestController.syncIntegrationRequests`, `IntegrationRequestService.constructor`, `IntegrationRequestService.dbDAL`

### Khác / chưa xếp nhóm — mức chú ý: Trung bình

- Đổi logic 3, thêm hành vi 7, bớt hành vi 0; hàm bớt 1; hàm mới 133; rủi ro cao 0.
- **Hàm/component không còn ở v4 (1):** `FilterCar`
- **Hàm mới nổi bật ở v4 (mẫu):** `DBController.constructor`, `DBController.restore`, `DBController.backup`, `MiscController.constructor`, `MiscController.getTime`, `MiscController.getIp`, `useCarPicker`, `SelectCard`, `StepArrowDown2`, `iconOtherStatusRfa`

### Hỗ trợ văn phòng — mức chú ý: Trung bình

- Đổi logic 0, thêm hành vi 0, bớt hành vi 1; hàm bớt 0; hàm mới 0; rủi ro cao 0.
- **Bớt hành vi ở v4:**
  - [FE|removed_behavior|low] `SupportOfficeList` (pages/17.office-support/SupportOfficeList.tsx): Bỏ nhánh itemRender cho type next của Pagination; còn lại chỉ định dạng.

### DMS — mức chú ý: Thấp

- Đổi logic 0, thêm hành vi 0, bớt hành vi 0; hàm bớt 0; hàm mới 0; rủi ro cao 0.

## 4. Hạn chế
- Phân loại do AI chỉ dựa trên diff. Với hàm lớn, các agent thường chỉ đọc phần đầu diff, nên loại của hàm lớn kém chắc. FE có 126 hàm diff bị cắt, BE có một số hàm lớn.
- Hàm chuyển file được nhận khi tên hàm duy nhất; một số tên trùng (ví dụ `importXlsx`) không đối chiếu được và bị tính là bớt hoặc mới.
- Entity ghép theo tên, chỉ so khai báo, chưa so ràng buộc DB, index, tên collection hay dữ liệu thật.
- Cách xếp nhóm tính năng là suy từ tên thư mục và file, nên một số hàm có thể nằm sai nhóm; đặc biệt nhóm 'Giao diện & tiện ích dùng chung' và 'Khác' chứa phần chưa xếp rõ.
- Chưa so các module `am`, `dms`, `tvtl`, `tvtl-tt`, `intranet`, `dataroom` của v3 và `frontend-admin` của v4.
- Chưa chạy code thật.

## 5. Báo cáo chi tiết nguồn
- `BAO-CAO-DIFF-RFA-V3-V4.md` (hàm backend)
- `BAO-CAO-DIFF-FE-V3-V4.md` (hàm frontend)
- `BAO-CAO-DIFF-ENTITY-V3-V4.md` (entity)
