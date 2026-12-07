# Báo cáo diff chức năng v3 vs v4 — Frontend

> Phạm vi: `ngo-frontend/01.libs/01.rfa` so với `frontend-rfa/01.libs/01.rfa` (nhãn `rfa`), và `ngo-frontend/01.libs/01.core` so với `frontend-core/src` (nhãn `core`). Chưa gồm các lib `dms`, `am`, `tvtl`, `tvtl-tt`, `home` của v3, và `frontend-admin` của v4.
> Cách làm: tree-sitter tách hàm/component có tên, so thân hàm sau khi bỏ comment, khoảng trắng và khác biệt kiểu prettier (dấu chấm phẩy, dấu phẩy cuối, dấu ngoặc đơn của tham số, kiểu nháy), rồi AI phân loại 598 hàm đã đổi. **Phân loại do AI làm, chưa có người duyệt.**

## 1. Tổng quan

- `rfa`: hàm giống hệt 1274, hàm đổi (đã đưa vào phân loại) 421, hàm bớt ở v4 156, hàm mới ở v4 387.
- `core`: hàm giống hệt 227, hàm đổi (đã đưa vào phân loại) 177, hàm bớt ở v4 7, hàm mới ở v4 433.

Trong 598 hàm đã đổi: đổi logic 222, thêm hành vi 179, **bớt hành vi 16**, refactor giữ hành vi 43, chỉ hình thức 125, chưa rõ 13.

## 2. Bảng theo nhóm (xếp theo mức cần chú ý)

| Nhóm | Hàm mới ở v4 | Hàm bớt | Bớt hành vi | Đổi logic | Thêm hành vi | Hình thức/refactor/chưa rõ | Rủi ro cao |
|---|---|---|---|---|---|---|---|
| rfa:pages/06.setting | 109 | 147 | 6 | 76 | 36 | 35 | 16 |
| core:services | 225 | 3 | 0 | 36 | 16 | 4 | 9 |
| rfa:commons/services | 168 | 1 | 2 | 18 | 23 | 8 | 22 |
| core:components/attachment | 81 | 0 | 1 | 10 | 21 | 1 | 1 |
| core:components/form-generator | 9 | 1 | 0 | 17 | 15 | 3 | 0 |
| rfa:pages/01.rfa | 26 | 3 | 0 | 14 | 9 | 50 | 3 |
| rfa:commons/components | 14 | 4 | 0 | 5 | 11 | 19 | 1 |
| rfa:pages/03.report | 28 | 1 | 1 | 7 | 4 | 23 | 1 |
| core:contexts | 19 | 0 | 1 | 4 | 4 | 0 | 0 |
| rfa:pages/08.workflow-config | 21 | 0 | 0 | 5 | 4 | 0 | 9 |
| rfa:pages/14.carbooking | 1 | 0 | 0 | 4 | 3 | 6 | 0 |
| core:components/notification | 0 | 0 | 2 | 1 | 0 | 0 | 0 |
| rfa:pages/00.layouts | 5 | 0 | 0 | 0 | 7 | 5 | 0 |
| core:utils | 22 | 2 | 0 | 1 | 2 | 0 | 0 |
| rfa:pages/15.meeting-room | 1 | 0 | 0 | 3 | 1 | 4 | 0 |
| rfa:pages/04.workflow-delegation | 0 | 0 | 0 | 3 | 1 | 3 | 1 |
| rfa:pages/09.workflow-stage | 0 | 0 | 0 | 1 | 4 | 0 | 1 |
| core:components/customize-filter | 8 | 0 | 0 | 2 | 1 | 1 | 0 |
| core:components/(root) | 5 | 0 | 0 | 0 | 5 | 0 | 0 |
| core:components/sidebar | 3 | 0 | 0 | 2 | 1 | 0 | 0 |
| core:components/related-item | 0 | 1 | 0 | 2 | 0 | 0 | 1 |
| core:components/msal | 1 | 0 | 0 | 1 | 2 | 0 | 2 |
| rfa:commons/constants | 1 | 0 | 0 | 2 | 0 | 0 | 0 |
| core:components/comment | 0 | 0 | 0 | 2 | 0 | 3 | 0 |
| core:components/people-picker | 7 | 0 | 1 | 0 | 0 | 0 | 0 |
| rfa:pages/05.dashboard | 6 | 0 | 1 | 0 | 0 | 0 | 0 |
| core:components/document-sign | 0 | 0 | 0 | 1 | 1 | 1 | 1 |
| rfa:(root) | 0 | 0 | 0 | 1 | 1 | 0 | 0 |
| rfa:pages/17.office-support | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| core:components/table | 17 | 0 | 0 | 0 | 1 | 1 | 0 |
| rfa:pages/12.signature | 1 | 0 | 0 | 1 | 0 | 0 | 1 |
| core:components/data-grid | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| rfa:commons/func-config | 0 | 0 | 0 | 1 | 0 | 1 | 1 |
| rfa:pages/11.ipad-version | 0 | 0 | 0 | 1 | 0 | 5 | 0 |
| core:components/department-picker | 2 | 0 | 0 | 0 | 1 | 1 | 0 |
| core:components/dropdown-select-field | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| core:components/focusable-link | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| core:components/spinner | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| rfa:pages/02.todo | 0 | 0 | 0 | 0 | 1 | 1 | 1 |
| rfa:pages/07.search | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| core:components/import-excel-template | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| core:components/chatbot | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| core:components/form-login | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| core:components/login-keycloak | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| core:components/notice | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| core:hooks | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| rfa:commons/contexts | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| core:components/json-edit-react | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| core:components/loading | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| core:components/modal | 1 | 0 | 0 | 0 | 0 | 1 | 0 |
| rfa:commons/helper | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| rfa:pages/02.todoForPm | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| rfa:pages/18.search-for-pm | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| rfa:pages/19.StationaryList | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| core:components/button | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| core:components/guide-modal | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| core:components/iframe | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| core:components/images | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| core:components/session | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| core:components/tooltip | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| core:components/language | 0 | 0 | 0 | 0 | 0 | 1 | 0 |
| core:components/list-btns | 0 | 0 | 0 | 0 | 0 | 1 | 0 |
| core:constants | 0 | 0 | 0 | 0 | 0 | 1 | 0 |
| rfa:pages/50.dms | 0 | 0 | 0 | 0 | 0 | 2 | 0 |

## 3. Hàm/component không còn ở v4

- [core] `components/form-generator/fields/json/Json.tsx`: `calcScrollHeight`
- [core] `components/related-item/RFAStatusRender.tsx`: `RFAStatusRender`
- [core] `services/user/user-service.ts`: `UserService.getDocsManual`, `UserService.removeDocsManual`
- [core] `services/workshift/workshift-service.ts`: `WorkShiftService.checkExist`
- [core] `utils/format-utils.ts`: `formatDecimalNumber`
- [core] `utils/preview-support.ts`: `isPreviewSupportedExtension`
- [rfa] `commons/components/car-booking/FilterCar.tsx`: `FilterCar`
- [rfa] `commons/components/meeting-custom/MeetingRepeatModal.tsx`: `MeetingRepeatModalComp.getTextDayOfWeek`, `MeetingRepeatModalComp.getTextWeekOfMonth`, `MeetingRepeatModalComp.getWeekOfMonth`
- [rfa] `commons/services/request/request-service.ts`: `RequestService.getSettingAsObject`
- [rfa] `pages/01.rfa/01.rfa-detail-new/rfa-action-bar/RFADetailButtons.tsx`: `embeddedSignBtn`, `recallBtn`, `creatBTER`
- [rfa] `pages/03.report/ReportWrapper.tsx`: `ReportWrapperComp.checkPermissionViewReport`
- [rfa] `pages/06.setting/01.org-chart/01.OrgChart.tsx`: `OrgChartComp.constructor`, `OrgChartComp.buildObjectQuery`, `OrgChartComp.search`, `OrgChartComp.onSearch`, `OrgChartComp.addSearchedToTree`, `OrgChartComp.updateTreeData`, `OrgChartComp.onLoadData`, `OrgChartComp.openModalImportExcel` …
- [rfa] `pages/06.setting/01.org-chart/02.OrgChartImportExcel.tsx`: `OrgChartDataExcelComp.constructor`, `OrgChartDataExcelComp.show`, `OrgChartDataExcelComp.readExcel`, `OrgChartDataExcelComp.closeModal`, `OrgChartDataExcelComp.exExportExcelD`, `OrgChartDataExcelComp.exExportExcelUsers`, `OrgChartDataExcelComp.importExcel`, `OrgChartDataExcelComp.render`
- [rfa] `pages/06.setting/01.org-chart/03.DepartmentInfoModal.tsx`: `DepartmentInfoModalComp.constructor`, `DepartmentInfoModalComp.show`, `DepartmentInfoModalComp.closeModal`, `DepartmentInfoModalComp.save`, `DepartmentInfoModalComp.render`
- [rfa] `pages/06.setting/04.groups/01.GroupList.tsx`: `GroupListComp.constructor`, `GroupListComp.componentDidUpdate`, `GroupListComp.getCols`, `GroupListComp.openModal`, `GroupListComp.openImportExcelDelUserModal`, `GroupListComp.search`, `GroupListComp.deleteItems`, `GroupListComp.itemRender` …
- [rfa] `pages/06.setting/04.groups/01.GroupListFilterForm.tsx`: `GroupListFilterFormComp.constructor`, `GroupListFilterFormComp.componentDidUpdate`, `GroupListFilterFormComp.clearFilter`, `GroupListFilterFormComp.render`
- [rfa] `pages/06.setting/04.groups/02.GroupDetail.tsx`: `GroupDetailComp.constructor`, `GroupDetailComp.show`, `GroupDetailComp.closeModal`, `GroupDetailComp.save`, `GroupDetailComp.reIndex`, `GroupDetailComp.getUserCols`, `GroupDetailComp.updateOrder`, `GroupDetailComp.onChangePage` …
- [rfa] `pages/06.setting/04.groups/03.ImportExcelDelUserOfGrModal.tsx`: `ImportExcelDelUserOfGrComp.constructor`, `ImportExcelDelUserOfGrComp.show`, `ImportExcelDelUserOfGrComp.readExcel`, `ImportExcelDelUserOfGrComp.closeModal`, `ImportExcelDelUserOfGrComp.exportExcelGrTemp`, `ImportExcelDelUserOfGrComp.importExcelToDelUserOfGr`, `ImportExcelDelUserOfGrComp.render`
- [rfa] `pages/06.setting/05.users/01.UserList.tsx`: `UserListComp.constructor`, `UserListComp.componentDidUpdate`, `UserListComp.getCols`, `UserListComp.openModal`, `UserListComp.openImportExcelModal`, `UserListComp.search`, `UserListComp.deleteItems`, `UserListComp.converGroupExcel` …
- [rfa] `pages/06.setting/05.users/01.UserListFilterForm.tsx`: `UserListFilterFormComp.constructor`, `UserListFilterFormComp.componentDidUpdate`, `UserListFilterFormComp.clearFilter`, `UserListFilterFormComp.render`
- [rfa] `pages/06.setting/05.users/02.UserDetail.tsx`: `UserDetailComp.constructor`, `UserDetailComp.getDigiSignAccounts`, `UserDetailComp.setupUserData`, `UserDetailComp.show`, `UserDetailComp.closeModal`, `UserDetailComp.save`, `UserDetailComp.removeSignature`, `UserDetailComp.loadSignature` …
- [rfa] `pages/06.setting/05.users/03.ImportExcelModal.tsx`: `ImportExcelDetailComp.constructor`, `ImportExcelDetailComp.show`, `ImportExcelDetailComp.readExcel`, `ImportExcelDetailComp.closeModal`, `ImportExcelDetailComp.exExportExcelUsers`, `ImportExcelDetailComp.importExcel`, `ImportExcelDetailComp.render`
- [rfa] `pages/06.setting/06.roles/01.RoleList.tsx`: `RoleListComp.constructor`, `RoleListComp.openModalImportExcel`, `RoleListComp.loadFullData`, `RoleListComp.componentDidUpdate`, `RoleListComp.getRightDesc`, `RoleListComp.getCols`, `RoleListComp.openModal`, `RoleListComp.deleteItems` …
- [rfa] `pages/06.setting/06.roles/01.RoleListFilterForm.tsx`: `RoleListFilterFormComp.constructor`, `RoleListFilterFormComp.componentDidUpdate`, `RoleListFilterFormComp.clearFilter`, `RoleListFilterFormComp.render`
- [rfa] `pages/06.setting/06.roles/02.RoleDetail.tsx`: `RoleDetailComp.constructor`, `RoleDetailComp.show`, `RoleDetailComp.closeModal`, `RoleDetailComp.save`, `RoleDetailComp.onSelectRights`, `RoleDetailComp.render`
- [rfa] `pages/06.setting/06.roles/03.ImportExcelRoles.tsx`: `ExcelRolesComp.constructor`, `ExcelRolesComp.show`, `ExcelRolesComp.readExcel`, `ExcelRolesComp.closeModal`, `ExcelRolesComp.exExportExcelTemplate`, `ExcelRolesComp.importExcel`, `ExcelRolesComp.render`
- [rfa] `pages/06.setting/06.roles/RoleHistory.tsx`: `Changes`
- [rfa] `pages/06.setting/07.document-template/01.DocumentTemplateList.tsx`: `DocumentTemplateListComp.loadFullData`, `DocumentTemplateListComp.publishItems`, `DocumentTemplateListComp.archiveItems`, `DocumentTemplateListComp.unPublishItems`
- [rfa] `pages/06.setting/08.business-rules/01.WorkflowRuleList.tsx`: `WorkflowRuleWrapperComp.itemRender`
- [rfa] `pages/06.setting/10.workshift/01.WorkShiftList.tsx`: `WorkShiftComp.itemRender`
- [rfa] `pages/06.setting/12.request-type/00.RequestTypeList.tsx`: `RequestTypeComp.loadData`, `RequestTypeComp.loadFullData`
- [rfa] `pages/06.setting/13.request-category/01.RequestCategoriesList.tsx`: `RequestCategoriesComp.search`
- [rfa] `pages/06.setting/14.e-form/01.RFAFormTemplateList.tsx`: `RFAFormTemplateComp.loadFullData`
- [rfa] `pages/06.setting/17.handover/01.HandoverList.tsx`: `HandoverSettingComp.constructor`, `HandoverSettingComp.componentDidUpdate`, `HandoverSettingComp.search`, `HandoverSettingComp.getColumns`, `HandoverSettingComp.openModal`, `HandoverSettingComp.deleteItem`, `HandoverSettingComp.render`
- [rfa] `pages/06.setting/20.reference-data/RefenrenceExportExcel.tsx`: `ReferenceDataExportExcelComp.getAllTypeItem`

## 4. Hàm bớt hành vi ở v4

- [core] `TinyHeader` (components/attachment/header/TinyHeader.tsx): v4 bỏ prop onCapture/captureDisabled (nút chụp ảnh) khỏi TinyHeader, luôn chỉ hiện nút upload [rủi ro medium]
- [core] `iconActionNotifyAMAssignment` (components/notification/notification-icon.tsx): v4 bỏ icon cho AM_RISK_ISSUE_CREATED và AM_RISK_ISSUE_UPDATED trong iconActionNotifyAMAssignment [rủi ro low]
- [core] `iconActionNotifyAMPlan` (components/notification/notification-icon.tsx): v4 bỏ icon cho AM_PLAN_CREATED_FROM_ASSIGNMENT trong iconActionNotifyAMPlan [rủi ro low]
- [core] `PeoplePicker` (components/people-picker/PeoplePicker.tsx): v4 PeoplePicker bỏ prop showAllOrgchart và setting SHOW_BTN_IN_SUGGESTION_GROUP_PEOPLE_PICKER, thêm nhiều prop mới (departmentCodes, principalIds, blackListUsers, maxCount, includeDeleted) [rủi ro medium]
- [core] `HeaderProvider` (contexts/header-context.tsx): v4 bỏ kết nối websocket/reloadNoti khỏi HeaderProvider, thêm filterValues/setFilterValues. [rủi ro medium]
- [rfa] `WorkflowActionsService.applyChange` (commons/services/workflow-actions/workflow-actions-service.ts): applyChange không còn nhận và gửi shareOutside. [rủi ro medium]
- [rfa] `WorkflowActionsService.skipWorkflow` (commons/services/workflow-actions/workflow-actions-service.ts): skipWorkflow không còn nhận và gửi shareOutside. [rủi ro high]
- [rfa] `SLAViolatedFilterFormComp.constructor` (pages/03.report/02.sla-violated/02.SLAViolatedListFilterForm.tsx): Bỏ giới hạn danh sách PnL theo quyền (isSystemAdmin/adminOfPnLs), nay luôn dùng toàn bộ allPnls.docs. [rủi ro high]
- [rfa] `Dashboard` (pages/05.dashboard/Dashboard.tsx): Dashboard bỏ avatar/banner theo sp.webUrl và setting OLD_DASHBOARD_RFA, thay bằng HIDE_DASHBOARD_UPCOMING_BOX. [rủi ro medium]
- [rfa] `DocumentTemplateListComp.getCols` (pages/06.setting/07.document-template/01.DocumentTemplateList.tsx): Cột bảng mẫu tài liệu thêm cột STT, bỏ cột Tổ chức (pnl), đổi sorter sang sort phía server. [rủi ro medium]
- [rfa] `DocumentTemplateDetailComp.render` (pages/06.setting/07.document-template/02.DocumentTemplateDetail.tsx): Form mẫu tài liệu bỏ ô trạng thái xuất bản và các trường cũ (pnl...), thêm className form mới. [rủi ro medium]
- [rfa] `WorkShiftComp.search` (pages/06.setting/10.workshift/01.WorkShiftList.tsx): search không còn truy vấn departments/listPnls theo quyền admin mà chỉ gọi fetchData với loading. [rủi ro high]
- [rfa] `WorkShiftDetailComp.saveUpdate` (pages/06.setting/10.workshift/02.WorkShiftDetail.tsx): saveUpdate thêm kiểm tra đối tượng áp dụng (department/principals) và bỏ checkExist kiểm tra ca trùng. [rủi ro medium]
- [rfa] `ReoderRequestTypeListModalComp.render` (pages/06.setting/12.request-type/01.ReoderRequestTypeListModal.tsx): Modal đổi thứ tự loại yêu cầu bỏ ô chọn Tổ chức (Select pnl) và bodyStyle, thêm className. [rủi ro medium]
- [rfa] `EFormListComp.updateEFormList` (pages/06.setting/12.request-type/02.e-forms/EFormList.tsx): updateEFormList không còn gọi requestTypeService.update mà chỉ cập nhật cha/state cục bộ bằng updatedItem. [rủi ro high]
- [rfa] `SupportOfficeList` (pages/17.office-support/SupportOfficeList.tsx): Bỏ nhánh itemRender cho type next của Pagination; còn lại chỉ định dạng. [rủi ro low]

## 5. Đổi logic hoặc thêm hành vi, rủi ro cao

- [core|new_behavior] `PreviewToolbar` (components/attachment/modals/preview/PreviewToolbar.tsx): v4 thêm nút sửa trên tab mới, kiểm tra quyền sửa qua getFullPermissions (editListItems/fullMask) với SharePoint và setting PREVIEW_ON_NEW_TAB_DISABLED_ATM/DISABLED_EDIT_DOCUMENT_ATM
- [core|logic_changed] `SignPicker` (components/document-sign/SignPicker.tsx): v4 SignPicker truyền typeSignDigital vào validSigns và với VNPAY chỉ chọn chữ ký theo pickSignatureVnPay.username
- [core|new_behavior] `AuthContainer` (components/msal/msal.tsx): v4 AuthContainer thêm sao lưu/khôi phục khóa MSAL trong localStorage (msalBackup, msal.account.keys) và jsonRef
- [core|new_behavior] `MsalProvider` (components/msal/msal.tsx): v4 MsalProvider dùng PCA toàn cục, authority common theo IS_COMMON, memoryStorage theo cấu hình, xử lý SSO_SILENT_SUCCESS và lưu/xóa USER_LOGIN_NAME
- [core|logic_changed] `Item` (components/related-item/Item.tsx): v4 thêm kiểm tra quyền xem/tải qua relatedItemService.checkPermission(Download), đổi cách hiển thị tiêu đề/trạng thái và thêm appName, downloadAllEnabled (diff bị cắt).
- [core|logic_changed] `DepartmentService.getDeptSameLvlByDeptNlevel` (services/department/department-service.ts): v4 getAllParentCode truyền thêm [curDept.code] và dùng findAll với code mảng thay vì paginate $in.
- [core|logic_changed] `DigiSignAccountService.getSignAccount` (services/digi-sign-account/digi-sign-account-service.ts): v4 getSignAccount thêm tham số type (TypeSign) gửi lên API.
- [core|logic_changed] `DigiSignAccountService.updateSignAccount` (services/digi-sign-account/digi-sign-account-service.ts): v4 updateSignAccount đổi chữ ký: nhận mảng digiSignAccount, bỏ accountId.
- [core|logic_changed] `DigiSignAccountService.validSigns` (services/digi-sign-account/digi-sign-account-service.ts): v4 validSigns nhận type (một hoặc mảng) và userIds, gửi lên API.
- [core|logic_changed] `DigiSignService.sign` (services/digi-sign/digi-sign-service.ts): v4 sign thêm tham số type và gọi endpoint sign/{type}.
- [core|new_behavior] `ServiceBase.catchError` (services/servicebase.ts): v4 catchError xử lý mã lỗi 60001/60002 (xóa session, gọi sessionInvalidHandler) và reload khi NOT_ACCEPTABLE với keycloak.
- [core|new_behavior] `ServiceBase.getOptions` (services/servicebase.ts): v4 getOptions thêm header x-session-id, fx-authorization-type và dùng uuid cho fx-request-id.
- [core|logic_changed] `UserService.isExistLoginName` (services/user/user-service.ts): v4 isExistLoginName dùng findOne với loginName lowercase và không lọc deleted.
- [core|new_behavior] `UserService.updateSignatures` (services/user/user-service.ts): v4 updateSignatures gửi thêm appName.
- [rfa|new_behavior] `ReferenceData` (commons/components/custom-choice/ReferenceData.tsx): v4 ReferenceData lọc danh sách theo permission của principal user/nhóm hiện tại.
- [rfa|logic_changed] `FuncConfig.evaluateCondition` (commons/func-config/config.ts): Đánh giá điều kiện cấu hình lấy giá trị mảng từ currentUser/source theo đường dẫn lồng nhau, tìm tiền tố là mảng thay vì chỉ phần tử cuối.
- [rfa|logic_changed] `RequestService.checkUserHasPermShareRequest` (commons/services/request/request-service.ts): Quyền chia sẻ RFA: trả true nếu typeSetting chưa cấu hình; bỏ nhánh "danh sách rỗng thì cho phép" ở c1.
- [rfa|logic_changed] `RequestService.createBTERFromBTA` (commons/services/request/request-service.ts): createBTERFromBTA gửi FormData kèm file PDF, currentStep, task thay vì JSON chỉ idBTA và title.
- [rfa|logic_changed] `RequestService.getBase64Signature` (commons/services/request/request-service.ts): Lấy ảnh chữ ký qua fileService.getBuffer rồi đổi base64 thay vì pnp SharePoint getBlob; bỏ tham số pnp.
- [rfa|new_behavior] `RequestService.getExportDigitalSignedPage` (commons/services/request/request-service.ts): Trang ký số xuất thêm kiểu mới theo ENABLE_EXPORT_RFA_JOB_TITLE và padding đáy theo loại yêu cầu; bỏ pnp SharePoint khi lấy chữ ký.
- [rfa|logic_changed] `RequestService.getInfoStepWithSign` (commons/services/request/request-service.ts): getInfoStepWithSign gộp task theo UUID bước (mergeUUIDStepAndTasks), nhận preparedDataSt, lấy chữ ký không qua pnp.
- [rfa|logic_changed] `RFACrudServiceBase.constructor` (commons/services/rfa-servicebase.ts): Service RFA đặt baseUrl là config.BACKEND_API_RFA (backend tách riêng).
- [rfa|new_behavior] `WorkflowActionsService.approveWorkflow` (commons/services/workflow-actions/workflow-actions-service.ts): approveWorkflow gửi thêm approvers (chọn người duyệt), createDms, stepApproved.
- [rfa|logic_changed] `WorkflowActionsService.recallWorkflow` (commons/services/workflow-actions/workflow-actions-service.ts): recallWorkflow đổi endpoint từ recall-workflow sang revoke-workflow.
- [rfa|logic_changed] `WorkflowActionsService.requestToChange` (commons/services/workflow-actions/workflow-actions-service.ts): requestToChange bỏ requestTaskAttachments, thêm requestToChangeDuedate.
- [rfa|logic_changed] `WorkflowActionsService.requestToSupport` (commons/services/workflow-actions/workflow-actions-service.ts): requestToSupport bỏ requestTaskAttachments, thêm requestId.
- [rfa|new_behavior] `WorkflowActionsService.restartWorkflow` (commons/services/workflow-actions/workflow-actions-service.ts): restartWorkflow gửi thêm listUuidStepJump và restartWfReqAutoCancel.
- [rfa|new_behavior] `WorkflowActionsService.returnWorkflow` (commons/services/workflow-actions/workflow-actions-service.ts): returnWorkflow gửi thêm stepReturn.
- [rfa|new_behavior] `WorkflowStepConfig.constructor` (commons/services/workflow-permission/01.core/02.class-object/02.WorkflowStepConfig.ts): Cấu hình bước thêm approvalDepartments, updateMode, approverType, rulesSelectApprover, requestToChangeDuedate, processingTimeCalculationMethod...
- [rfa|new_behavior] `WorkflowStepConfig.toJson` (commons/services/workflow-permission/01.core/02.class-object/02.WorkflowStepConfig.ts): toJson bước workflow xuất thêm updateMode, approvalDepartments, stepJumpRules, các cấu hình hạn xử lý.
- [rfa|new_behavior] `PermissionNameMapValue.constructor` (commons/services/workflow-permission/02.config/02.class-object/04.2.PermissionNameMapValue.ts): PermissionNameMapValue thêm trường jumpStepUuid.
- [rfa|new_behavior] `PermissionNameMapValue.toJson` (commons/services/workflow-permission/02.config/02.class-object/04.2.PermissionNameMapValue.ts): toJson xuất thêm jumpStepUuid.
- [rfa|logic_changed] `PermissionData.getPermissionMapForUid` (commons/services/workflow-permission/03.permissions/03.PermissionData.ts): Không tìm thấy description map cho uid thì cảnh báo và trả PermissionDescriptionMap rỗng thay vì ném lỗi assert.
- [rfa|new_behavior] `ConditionFactory.createNewEmptyCondition` (commons/services/workflow-permission/11.condition/04.factory/01.ConditionFactory.ts): createNewEmptyCondition thêm loại điều kiện BLOCK_CANCEL_IN_STEP.
- [rfa|logic_changed] `WorkflowRuleService.getWfSettingByWfRuleBase` (commons/services/workflow-rule/workflow-rule-service.ts): getWfSettingByWfRuleBase nhận preparedSettings, eformData, dùng PRINCIPAL_ID_N/A và đổi điều kiện nhánh DefaultSetting (thêm !nonSetting); logic chọn người duyệt viết lại.
- [rfa|new_behavior] `QuickSign` (pages/01.rfa/01.rfa-detail-new/digital-sign/QuickSign.tsx): QuickSign thêm i18n cho nhãn, truyền typeSignDigital và pickSignatureVnPay vào SignPicker (ký số VnPay).
- [rfa|logic_changed] `DigitalSigningCard` (pages/01.rfa/01.rfa-detail-new/rfa-detail-parts/DigitalSigningCard.tsx): Ký số: gom lọc bước ký, thêm truy vấn eForm chính vào Promise.all, thêm cấu hình RFA_DOWN_LOAD_PDF_FILE_STATUS và bỏ state selectedFiles.
- [rfa|new_behavior] `TitleAndTopbar` (pages/01.rfa/01.rfa-detail-new/rfa-detail-parts/TitleAndTopbar.tsx): TitleAndTopbar thêm tải danh sách phòng ban được phép đổi người đề nghị theo permissionChangeRequester của loại yêu cầu và thêm validateDataForm/inputRef.
- [rfa|new_behavior] `RFATodoList` (pages/02.todo/01.RFATodoList.tsx): Danh sách việc cần làm thêm duyệt nhiều (ENABLE_TODO_APPROVE_MULTIPLE), checkbox theo đường dẫn, socketIO và đổi state chọn dòng/phân trang.
- [rfa|new_behavior] `WorkflowDelegationDetailComp.saveResult` (pages/04.workflow-delegation/WorkflowDelegationDetail.tsx): Lưu ủy quyền thêm kiểm tra bắt buộc (người gốc, người được ủy quyền, từ ngày), xử lý timeout Promise.race và thông báo qua messageCtx.
- [rfa|new_behavior] `DocumentTemplateListComp.deleteItems` (pages/06.setting/07.document-template/01.DocumentTemplateList.tsx): Xóa mẫu tài liệu nay có modal xác nhận và gọi deleteDocumentTemplate (xóa vĩnh viễn) thay vì đánh dấu deleted:true qua update.
- [rfa|logic_changed] `DocumentTemplateDetailComp.constructor` (pages/06.setting/07.document-template/02.DocumentTemplateDetail.tsx): Danh sách PnL lấy từ currentUser.dbUser.pnl thay vì query department/adminOfPnLs theo quyền system admin.
- [rfa|new_behavior] `WorkflowRuleWrapperComp.deleteItems` (pages/06.setting/08.business-rules/01.WorkflowRuleList.tsx): Xóa quy tắc quy trình thêm modal xác nhận xóa vĩnh viễn và thông báo thành công, trả về true/false.
- [rfa|logic_changed] `WorkflowRuleDetailComp.saveResult` (pages/06.setting/08.business-rules/02.WorkflowRuleDetail.tsx): Điều kiện people nay xử lý thêm department và giá trị mảng khi sinh x_condition cho quy tắc quy trình.
- [rfa|logic_changed] `WorkflowRuleDetailComp.show` (pages/06.setting/08.business-rules/02.WorkflowRuleDetail.tsx): show nhận thêm requestType/pnl để khóa và điền sẵn, và defaultSettings chỉ giữ nếu thuộc workflowDefaultSettings.
- [rfa|new_behavior] `WorkShiftComp.deleteManyItem` (pages/06.setting/10.workshift/01.WorkShiftList.tsx): Xóa nhiều ca làm việc đổi sang modal xác nhận xóa vĩnh viễn (confirmModalRef) và thông báo mô tả mới.
- [rfa|new_behavior] `RequestTypeComp.deleteItems` (pages/06.setting/12.request-type/00.RequestTypeList.tsx): Xóa loại yêu cầu chặn nếu đã có tờ trình (requestService.getCount) và thêm modal xác nhận xóa vĩnh viễn.
- [rfa|logic_changed] `RequestTypeDetailComp.save` (pages/06.setting/12.request-type/01.RequestTypeDetail.tsx): save trim code/prefix, gán pnl từ item/currentUser, bỏ isActive, thêm kiểm tra step hợp lệ và thông báo mới (diff bị cắt).
- [rfa|new_behavior] `RequestTypeDetailComp.setValuesToControl` (pages/06.setting/12.request-type/01.RequestTypeDetail.tsx): setValuesToControl thêm các trường mới (permissionChangeRequester, presentationCode, groupAdmin, folderSyncDTR...) và kiểm tra step hợp lệ.
- [rfa|logic_changed] `RequestCategoriesComp.deleteItems` (pages/06.setting/13.request-category/01.RequestCategoriesList.tsx): Xóa nhóm yêu cầu nay nhận 1 item hoặc nhiều dòng chọn, gọi checkCanDeleteRequestCategories trước khi xóa và dùng ConfirmModal.
- [rfa|logic_changed] `RFAFormTemplateComp.deleteItems` (pages/06.setting/14.e-form/01.RFAFormTemplateList.tsx): Xóa mẫu Eform nay dùng ConfirmModal và messageCtx thay cho lọc allData cục bộ và message.error.
- [rfa|new_behavior] `AppSettingsListComp.deleteItems` (pages/06.setting/16.app-settings/01.AppSettingsList.tsx): Xóa thiết lập nay hiện ConfirmModal 'Xóa vĩnh viễn' trước khi xóa thay cho message.loading.
- [rfa|new_behavior] `ReferenceDataListComp.deleteItems` (pages/06.setting/20.reference-data/01.ReferenceDataList.tsx): Xóa dữ liệu tham chiếu nay hiện ConfirmModal 'Xóa vĩnh viễn' trước khi xóa.
- [rfa|new_behavior] `ReferenceDataDetailComp.save` (pages/06.setting/20.reference-data/02.ReferenceDataDetail.tsx): Lưu dữ liệu tham chiếu gửi thêm additional (valueJSON) và permission (id principal).
- [rfa|logic_changed] `WorkflowConfigComp` (pages/08.workflow-config/01.WorkflowConfig.tsx): WorkflowConfig thêm isRunningAddStep, expand toàn bộ, đổi paginate thành findAll và bỏ lọc uuid bước theo res.
- [rfa|new_behavior] `WorkflowConfigStep` (pages/08.workflow-config/02.WorkflowConfigStep.tsx): WorkflowConfigStep thêm cloneStep/copyStep, expanded, fullScreenKeys và messageCtx.
- [rfa|new_behavior] `WorkflowConfigStepPO` (pages/08.workflow-config/03.1.WorkflowConfigStepPO.tsx): WorkflowConfigStepPO thêm approverType, principalIdNa (N/A), ApproverRule và StepJumpRule modal.
- [rfa|logic_changed] `WorkflowConfigStepSetting` (pages/08.workflow-config/03.2.WorkflowConfigStepSetting.tsx): Cấu hình bước thay modal button/eform action bằng SettingInterfaceApproval và StepJumpRuleList modal.
- [rfa|new_behavior] `WorkflowPermissionFormComp.constructor` (pages/08.workflow-config/04.WorkflowConfigPermission.tsx): Constructor thêm state blockCancelInStep.
- [rfa|logic_changed] `WorkflowPermissionFormComp.loadPermissionconfig` (pages/08.workflow-config/04.WorkflowConfigPermission.tsx): loadPermissionconfig bọc workflowSetting.config thành WorkflowConfig nếu chưa phải instance.
- [rfa|new_behavior] `WorkflowPermissionFormComp.renderConditionInPermission` (pages/08.workflow-config/04.WorkflowConfigPermission.tsx): Thêm điều kiện quyền BlockCancelInStepCondition (chặn hủy ở bước) trong renderConditionInPermission.
- [rfa|logic_changed] `WorkflowPermissionFormComp.renderListPermission` (pages/08.workflow-config/04.WorkflowConfigPermission.tsx): renderListPermission đổi điều kiện hiển thị, bỏ kiểm tra type/selectedAction/dataconfig và thêm size small.
- [rfa|logic_changed] `WorkflowPermissionFormComp.save` (pages/08.workflow-config/04.WorkflowConfigPermission.tsx): Lưu quyền workflow bọc config thành WorkflowConfig trước khi setPermissonNameMap.
- [rfa|new_behavior] `WorkflowStage` (pages/09.workflow-stage/99.WorkflowStage.tsx): WorkflowStage thêm draft round (draftRoundRender, isDraftRound), approvers và principalIdNa.
- [rfa|logic_changed] `SignatureMenuItem` (pages/12.signature/02.SignatureMenuItem.tsx): SignatureMenuItem đổi props (signature, setFileList), thêm previewImage, handleGetBuffer và messageCtx thay cho URL sp.webUrl.

## 6. Chưa rõ (cần xem tay)

- [core] `DESelect` (components/customize-filter/data-entry/Select.tsx): v4 bọc load dữ liệu DESelect trong try, thêm testId và useTranslation; diff bị cắt nên không rõ logic truy vấn
- [core] `ChoiceField` (components/form-generator/fields/choice/Choice.tsx): v4 ChoiceField thêm disabled, eformId, thêm mục mới (titleItemAdd), lọc dataSource hiện tại; diff bị cắt nên không đủ rõ
- [core] `Header` (components/form-generator/fields/json/layouts/Header.tsx): v4 Header thêm useTranslation và đổi dấu nháy; phần cuối diff bị cắt nên không rõ nhãn nào được dịch
- [rfa] `IconCarBooking` (commons/components/car-booking/IconCarBooking.tsx): Phần thấy được chỉ là đổi định dạng nhưng diff bị cắt nên chưa kết luận hết.
- [rfa] `DeleteLinkButton12` (commons/components/common-actions/delete-link-button12/delete-link-button12.tsx): v4 viết lại nút xóa 12 (diff bị cắt) nên chưa xác định có đổi hộp xác nhận hay không.
- [rfa] `MeetingRepeatModalComp.getTextInfoRepeat` (commons/components/meeting-custom/MeetingRepeatModal.tsx): Phần nhìn thấy chủ yếu là format template string, diff bị cắt nên chưa rõ có đổi nội dung văn bản lặp.
- [rfa] `ConditionFactory.createConditionFromConfig` (commons/services/workflow-permission/11.condition/04.factory/01.ConditionFactory.ts): Phần nhìn thấy chỉ là format lại, diff dài bị cắt nên chưa loại trừ thêm loại điều kiện mới.
- [rfa] `WorkflowRuleService.getWFRuleSettingByReq` (commons/services/workflow-rule/workflow-rule-service.ts): Phần nhìn thấy chủ yếu format và đổi kiểu currentUser sang UserEntity; diff dài bị cắt nên chưa rõ logic chọn workflow.
- [rfa] `Header` (pages/00.layouts/Header.tsx): Header viết lại lớn (tìm kiếm qua query params, thông báo, tài liệu hướng dẫn); diff bị cắt, nhiều khả năng thêm hành vi mới.
- [rfa] `RFASidebarComp.getDataSettingSidebar` (pages/00.layouts/Sidebar.tsx): Phần nhìn thấy chủ yếu đổi style class menu; diff dài bị cắt nên chưa rõ có đổi mục menu cài đặt.
- [rfa] `RFATodoActiveList` (pages/02.todo/05.RFATodoActiveList.tsx): Phần thấy được chỉ là text mặc định và định dạng nhưng diff 487 dòng bị cắt nên chưa kết luận hết.
- [rfa] `SLAViolatedFilterFormComp.render` (pages/03.report/02.sla-violated/02.SLAViolatedListFilterForm.tsx): Form lọc báo cáo SLA vi phạm được dựng lại bố cục (header, class, label); diff 593 dòng bị cắt nên không rõ có đổi logic lọc.
- [rfa] `RfaControlSheet` (pages/03.report/10.rfa-control-sheet/01.RfaControlSheet.tsx): Tiêu đề cột xuất Excel viết lại, có thể bỏ cột Contractor/Supplier và Note nhưng diff bị cắt.

## 7. Hạn chế
- Phân loại do AI, chỉ dựa trên diff. 126 hàm có diff bị cắt ở 5.000 ký tự, và các agent thường chỉ đọc 600 đến 2.200 ký tự đầu của diff dài, nên loại của hàm lớn (render, workflow, WorkflowStage, FilePreview, DepartmentPicker...) kém chắc, có thể còn thay đổi ở phần không đọc.
- Chưa kiểm chéo chiều 'AI xếp hình thức nhưng thực ra đổi logic' cho frontend.
- Nhiều hàm đổi chỉ là thêm test id hoặc đổi `endpoint` sang `urlJoin(config.BACKEND_API_CORE, ...)`; các nhóm này đã được tính vào hình thức hoặc đổi logic mức thấp.
- Hàm chuyển file: chỉ nhận là 'chuyển' khi tên hàm duy nhất ở cả hai bên. Có khoảng 48 hàm có tên trùng nhiều nơi (ví dụ `importXlsx`) nên không đối chiếu được, đã bị tính là bớt hoặc mới.
- Chỉ nhận hàm, component và class method có tên. Thay đổi ở hằng số, cấu hình, route, kiểu dữ liệu, CSS không nằm trong báo cáo.
- Chưa chạy giao diện thật.
