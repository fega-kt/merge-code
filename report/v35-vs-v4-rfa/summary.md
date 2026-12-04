# So sánh v35 (deploy/doji) với v4 (v2.0.16)

- v35: 1304 file, v4: 1978 file
- `diff`: cùng file, nội dung khác | `ws-only`: chỉ khác khoảng trắng/xuống dòng | `moved`: ghép theo tên vì khác đường dẫn | `only-v35`: v4 không có | `only-v4`: v35 không có

## Theo module

| module | same | ws-only | diff | moved | only-v35 | only-v4 |
|---|---|---|---|---|---|---|
| be/core-service | 0 | 0 | 0 | 0 | 0 | 3 |
| be/core-shared | 0 | 0 | 0 | 0 | 0 | 2 |
| be/modules | 0 | 0 | 0 | 0 | 0 | 1 |
| be/rfa | 321 | 0 | 165 | 0 | 3 | 378 |
| be/rfa-jobs | 9 | 0 | 16 | 0 | 0 | 12 |
| fe/admin | 0 | 0 | 0 | 0 | 0 | 14 |
| fe/core | 0 | 0 | 0 | 1 | 1 | 0 |
| fe/dms | 0 | 0 | 0 | 0 | 1 | 0 |
| fe/rfa | 390 | 0 | 268 | 70 | 59 | 257 |
| **tổng** | **720** | **0** | **449** | **71** | **64** | **667** |

## 40 file lệch nhiều nhất

| dòng chỉ v35 | dòng chỉ v4 | file v35 | file v4 | diff |
|---|---|---|---|---|
| 385 | 3721 | ngo-backend/libs/rfa/src/services/request/request.service.ts | backend-rfa/libs/rfa/src/services/request/request.service.ts | diffs/be_rfa_src_services_request_request.service.ts.diff |
| 1117 | 2732 | ngo-frontend/01.libs/01.rfa/src/pages/01.rfa/01.rfa-detail-new/00.RFADetail.tsx | frontend-rfa/01.libs/01.rfa/src/pages/01.rfa/01.rfa-detail/00.RFADetail.tsx | diffs/fe_rfa_src_pages_01.rfa_01.rfa-detail-new_00.rfadetail.tsx.diff |
| 856 | 2042 | ngo-backend/libs/rfa/src/services/request/request.dal.ts | backend-rfa/libs/rfa/src/services/request/request.dal.ts | diffs/be_rfa_src_services_request_request.dal.ts.diff |
| 862 | 1876 | ngo-frontend/01.libs/01.rfa/src/commons/components/WorkflowAction/WorkflowActionModal.tsx | frontend-rfa/01.libs/01.rfa/src/commons/components/WorkflowAction/WorkflowActionModal.tsx | diffs/fe_rfa_src_commons_components_workflowaction_workflowactionmodal.tsx.diff |
| 433 | 2102 | ngo-backend/libs/rfa/src/services/workflow-task/workflow-task.dal.ts | backend-rfa/libs/rfa/src/services/workflow-task/workflow-task.dal.ts | diffs/be_rfa_src_services_workflow-task_workflow-task.dal.ts.diff |
| 999 | 1429 | ngo-frontend/01.libs/01.rfa/src/pages/06.setting/01.org-chart/01.OrgChart.tsx | frontend-rfa/01.libs/01.rfa/src/pages/06.setting/01.org-chart/01.OrgChart.tsx | diffs/fe_rfa_src_pages_06.setting_01.org-chart_01.orgchart.tsx.diff |
| 1163 | 1095 | ngo-frontend/01.libs/01.rfa/src/pages/06.setting/12.request-type/01.RequestTypeDetail.tsx | frontend-rfa/01.libs/01.rfa/src/pages/06.setting/12.request-type/06.RequestTypeDetail/01.RequestTypeDetail.tsx | diffs/fe_rfa_src_pages_06.setting_12.request-type_01.requesttypedetail.tsx.diff |
| 116 | 2071 | ngo-backend/libs/rfa/src/services/report/report.service.ts | backend-rfa/libs/rfa/src/services/report/report.service.ts | diffs/be_rfa_src_services_report_report.service.ts.diff |
| 1005 | 1164 | ngo-frontend/01.libs/01.rfa/src/pages/02.todo/01.RFATodoList.tsx | frontend-rfa/01.libs/01.rfa/src/pages/02.todo/01.RFATodoList.tsx | diffs/fe_rfa_src_pages_02.todo_01.rfatodolist.tsx.diff |
| 600 | 1193 | ngo-frontend/01.libs/01.rfa/src/pages/06.setting/10.workshift/02.WorkShiftDetail.tsx | frontend-rfa/01.libs/01.rfa/src/pages/06.setting/10.workshift/02.WorkShiftDetail.tsx | diffs/fe_rfa_src_pages_06.setting_10.workshift_02.workshiftdetail.tsx.diff |
| 382 | 1222 | ngo-frontend/01.libs/01.rfa/src/pages/08.workflow-config/02.WorkflowConfigStep.tsx | frontend-rfa/01.libs/01.rfa/src/pages/08.workflow-config/02.WorkflowConfigStep.tsx | diffs/fe_rfa_src_pages_08.workflow-config_02.workflowconfigstep.tsx.diff |
| 356 | 1234 | ngo-frontend/01.libs/01.rfa/src/pages/01.rfa/02.rfa-listing/01.RFAList.tsx | frontend-rfa/01.libs/01.rfa/src/pages/01.rfa/02.rfa-listing/01.RFAList.tsx | diffs/fe_rfa_src_pages_01.rfa_02.rfa-listing_01.rfalist.tsx.diff |
| 801 | 787 | ngo-backend/libs/rfa/src/services/request/request-meeting.service.ts | backend-rfa/libs/rfa/src/services/request/request-meeting.service.ts | diffs/be_rfa_src_services_request_request-meeting.service.ts.diff |
| 423 | 1115 | ngo-frontend/01.libs/01.rfa/src/pages/06.setting/02.workflow/02.WorkflowTemplateDetail.tsx | frontend-rfa/01.libs/01.rfa/src/pages/06.setting/02.workflow/02.WorkflowTemplateDetail.tsx | diffs/fe_rfa_src_pages_06.setting_02.workflow_02.workflowtemplatedetail.tsx.diff |
| 747 | 781 | ngo-frontend/01.libs/01.rfa/src/pages/06.setting/04.groups/02.GroupDetail.tsx | frontend-rfa/01.libs/01.rfa/src/pages/06.setting/04.groups/02.GroupDetail.tsx | diffs/fe_rfa_src_pages_06.setting_04.groups_02.groupdetail.tsx.diff |
| 474 | 1041 | ngo-frontend/01.libs/01.rfa/src/pages/01.rfa/01.rfa-detail-new/rfa-action-bar/ActionBar.tsx | frontend-rfa/01.libs/01.rfa/src/pages/01.rfa/01.rfa-detail/04.rfa-action-bar/ActionBar.tsx | diffs/fe_rfa_src_pages_01.rfa_01.rfa-detail-new_rfa-action-bar_actionbar.tsx.diff |
| 369 | 1093 | ngo-frontend/01.libs/01.rfa/src/commons/services/workflow-rule/workflow-rule-service.ts | frontend-rfa/01.libs/01.rfa/src/commons/services/workflow-rule/workflow-rule-service.ts | diffs/fe_rfa_src_commons_services_workflow-rule_workflow-rule-service.ts.diff |
| 507 | 938 | ngo-frontend/01.libs/01.rfa/src/pages/06.setting/05.users/01.UserList.tsx | frontend-rfa/01.libs/01.rfa/src/pages/06.setting/05.users/01.UserList.tsx | diffs/fe_rfa_src_pages_06.setting_05.users_01.userlist.tsx.diff |
| 779 | 625 | ngo-frontend/01.libs/01.rfa/src/pages/01.rfa/01.rfa-detail-new/05.modals/UploadDataroom.tsx | frontend-rfa/01.libs/01.rfa/src/pages/01.rfa/01.rfa-detail/98.other-modals/UploadDataroom.tsx | diffs/fe_rfa_src_pages_01.rfa_01.rfa-detail-new_05.modals_uploaddataroom.tsx.diff |
| 264 | 1075 | ngo-frontend/01.libs/01.rfa/src/pages/09.workflow-stage/99.WorkflowStage.tsx | frontend-rfa/01.libs/01.rfa/src/pages/09.workflow-stage/99.WorkflowStage.tsx | diffs/fe_rfa_src_pages_09.workflow-stage_99.workflowstage.tsx.diff |
| 446 | 861 | ngo-frontend/01.libs/01.rfa/src/pages/06.setting/04.groups/01.GroupList.tsx | frontend-rfa/01.libs/01.rfa/src/pages/06.setting/04.groups/01.GroupList.tsx | diffs/fe_rfa_src_pages_06.setting_04.groups_01.grouplist.tsx.diff |
| 21 | 1281 | ngo-backend/libs/rfa/src/services/hand-over/hand-over.service.ts | backend-rfa/libs/rfa/src/services/hand-over/hand-over.service.ts | diffs/be_rfa_src_services_hand-over_hand-over.service.ts.diff |
| 554 | 735 | ngo-frontend/01.libs/01.rfa/src/pages/08.workflow-config/03.2.WorkflowConfigStepSetting.tsx | frontend-rfa/01.libs/01.rfa/src/pages/08.workflow-config/03.2.WorkflowConfigStepSetting.tsx | diffs/fe_rfa_src_pages_08.workflow-config_03.2.workflowconfigstepsetting.tsx.diff |
| 434 | 840 | ngo-backend/libs/rfa/src/services/workflow/workflow-sendemail.service.ts | backend-rfa/libs/rfa/src/services/workflow/workflow-sendemail.service.ts | diffs/be_rfa_src_services_workflow_workflow-sendemail.service.ts.diff |
| 82 | 1160 | ngo-frontend/01.libs/01.rfa/src/commons/components/svgicons/svg-icons.tsx | frontend-rfa/01.libs/01.rfa/src/commons/components/svgicons/svg-icons.tsx | diffs/fe_rfa_src_commons_components_svgicons_svg-icons.tsx.diff |
| 676 | 521 | ngo-frontend/01.libs/01.rfa/src/pages/14.carbooking/01.settings/01.list/CarDetail.tsx | frontend-rfa/01.libs/01.rfa/src/pages/14.carbooking/01.settings/01.list/CarDetail.tsx | diffs/fe_rfa_src_pages_14.carbooking_01.settings_01.list_cardetail.tsx.diff |
| 113 | 1078 | ngo-frontend/01.libs/01.rfa/src/pages/08.workflow-config/03.1.WorkflowConfigStepPO.tsx | frontend-rfa/01.libs/01.rfa/src/pages/08.workflow-config/03.1.WorkflowConfigStepPO.tsx | diffs/fe_rfa_src_pages_08.workflow-config_03.1.workflowconfigsteppo.tsx.diff |
| 482 | 705 | ngo-backend/libs/rfa/src/services/workflow-task/workflow-task.service.ts | backend-rfa/libs/rfa/src/services/workflow-task/workflow-task.service.ts | diffs/be_rfa_src_services_workflow-task_workflow-task.service.ts.diff |
| 647 | 493 | ngo-frontend/01.libs/01.rfa/src/pages/03.report/ReportWrapper.tsx | frontend-rfa/01.libs/01.rfa/src/pages/03.report/ReportWrapper.tsx | diffs/fe_rfa_src_pages_03.report_reportwrapper.tsx.diff |
| 166 | 932 | ngo-backend/jobs/rfa-jobs/src/app/services/digi-sign/digi-sign.service.ts | backend-rfa/jobs/rfa-jobs/src/app/services/digi-sign/digi-sign.service.ts | diffs/be_rfa-jobs_src_app_services_digi-sign_digi-sign.service.ts.diff |
| 483 | 535 | ngo-frontend/01.libs/01.rfa/src/pages/06.setting/06.roles/01.RoleList.tsx | frontend-rfa/01.libs/01.rfa/src/pages/06.setting/06.roles/01.RoleList.tsx | diffs/fe_rfa_src_pages_06.setting_06.roles_01.rolelist.tsx.diff |
| 39 | 968 | ngo-backend/libs/rfa/src/controllers/report/report.controller.ts | backend-rfa/libs/rfa/src/controllers/report/report.controller.ts | diffs/be_rfa_src_controllers_report_report.controller.ts.diff |
| 701 | 284 | ngo-frontend/01.libs/01.rfa/src/pages/50.dms/01.document-detail/01.DocumentDetail.tsx | frontend-rfa/01.libs/01.rfa/src/pages/50.dms/01.document-detail/01.DocumentDetail.tsx | diffs/fe_rfa_src_pages_50.dms_01.document-detail_01.documentdetail.tsx.diff |
| 138 | 812 | ngo-backend/libs/rfa/src/services/workflow/workflow-approve.service.ts | backend-rfa/libs/rfa/src/services/workflow/workflow-approve.service.ts | diffs/be_rfa_src_services_workflow_workflow-approve.service.ts.diff |
| 904 | 9 | ngo-backend/libs/rfa/src/services/workflow/workflow.service.ts | backend-core-entity/libs/02.rfa/src/services/workflow/workflow.service.ts | diffs/be_rfa_src_services_workflow_workflow.service.ts.diff |
| 458 | 435 | ngo-frontend/01.libs/01.rfa/src/commons/components/file-preview/FilePreview.tsx | frontend-rfa/01.libs/01.rfa/src/commons/components/file-preview/FilePreview.tsx | diffs/fe_rfa_src_commons_components_file-preview_filepreview.tsx.diff |
| 488 | 405 | ngo-frontend/01.libs/01.rfa/src/pages/06.setting/14.e-form/04.FieldDetail.tsx | frontend-rfa/01.libs/01.rfa/src/pages/06.setting/14.e-form/04.FieldDetail.tsx | diffs/fe_rfa_src_pages_06.setting_14.e-form_04.fielddetail.tsx.diff |
| 275 | 614 | ngo-frontend/01.libs/01.rfa/src/pages/08.workflow-config/01.WorkflowConfig.tsx | frontend-rfa/01.libs/01.rfa/src/pages/08.workflow-config/01.WorkflowConfig.tsx | diffs/fe_rfa_src_pages_08.workflow-config_01.workflowconfig.tsx.diff |
| 313 | 574 | ngo-frontend/01.libs/01.rfa/src/pages/00.layouts/Sidebar.tsx | frontend-rfa/01.libs/01.rfa/src/pages/00.layouts/Sidebar.tsx | diffs/fe_rfa_src_pages_00.layouts_sidebar.tsx.diff |
| 120 | 766 | ngo-backend/libs/rfa/src/services/workflow/workflow-request-to-change.service.ts | backend-rfa/libs/rfa/src/services/workflow/workflow-request-to-change.service.ts | diffs/be_rfa_src_services_workflow_workflow-request-to-change.service.ts.diff |

## Entity lệch (43 file)

| status | key | dòng chỉ v35 | dòng chỉ v4 |
|---|---|---|---|
| diff | be/rfa/src/entities/attachment/attachment.entity.ts | 2 | 3 |
| diff | be/rfa/src/entities/car-report/car-report.entity.ts | 2 | 2 |
| diff | be/rfa/src/entities/car/car.entity.ts | 11 | 10 |
| diff | be/rfa/src/entities/comment/comment.entity.ts | 2 | 2 |
| diff | be/rfa/src/entities/compilation-todo-view/compilation-todo-view.entity.ts | 1 | 1 |
| diff | be/rfa/src/entities/dataroom/dataroom.entity.ts | 3 | 2 |
| diff | be/rfa/src/entities/document-task/document-task.entity.ts | 5 | 2 |
| diff | be/rfa/src/entities/document/document.entity.ts | 6 | 2 |
| diff | be/rfa/src/entities/e-form/e-form.entity.ts | 2 | 2 |
| diff | be/rfa/src/entities/eform-comment/eform-comment.entity.ts | 1 | 1 |
| diff | be/rfa/src/entities/eform-setting/eform-setting.entity.ts | 1 | 14 |
| diff | be/rfa/src/entities/form-template/form-template.entity.ts | 2 | 12 |
| diff | be/rfa/src/entities/hand-over/hand-over.entity.ts | 11 | 9 |
| diff | be/rfa/src/entities/meeting-request/meeting-request.entity.ts | 3 | 1 |
| diff | be/rfa/src/entities/meeting-room/meeting-room.entity.ts | 1 | 1 |
| diff | be/rfa/src/entities/notification/notification.entity.ts | 4 | 16 |
| diff | be/rfa/src/entities/office-support/office-support.entity.ts | 4 | 4 |
| diff | be/rfa/src/entities/proposal-document-template/proposal-document-template.entity.ts | 3 | 13 |
| diff | be/rfa/src/entities/request-category/request-category.entity.ts | 2 | 4 |
| diff | be/rfa/src/entities/request-old/request-old.entity.ts | 1 | 1 |
| diff | be/rfa/src/entities/request-type/request-type.entity.ts | 9 | 27 |
| diff | be/rfa/src/entities/request/request.entity.ts | 6 | 33 |
| diff | be/rfa/src/entities/workflow-delegation-setting/workflow-delegation-setting.entity.ts | 2 | 1 |
| diff | be/rfa/src/entities/workflow-permission/workflow-permission.entity.ts | 1 | 1 |
| diff | be/rfa/src/entities/workflow-rule/workflow-rule.entity.ts | 2 | 1 |
| diff | be/rfa/src/entities/workflow-setting/workflow-setting.entity.ts | 2 | 13 |
| diff | be/rfa/src/entities/workflow-task/workflow-task.entity.ts | 3 | 23 |
| diff | be/rfa/src/entities/workflow/workflow.entity.ts | 1 | 1 |
| only-v35 | be/rfa/src/entities/listing-config/listing-config.entity.ts |  |  |
| only-v4 | be/rfa/src/entities/driver/driver.entity.ts |  |  |
| only-v4 | be/rfa/src/entities/driver/driver.entity.ts |  |  |
| only-v4 | be/rfa/src/entities/export-setting/export-setting.entity.ts |  |  |
| only-v4 | be/rfa/src/entities/hand-over-history/hand-over-history.entity.ts |  |  |
| only-v4 | be/rfa/src/entities/hand-over-history/hand-over-history.entity.ts |  |  |
| only-v4 | be/rfa/src/entities/integration-request/integration-request.entity.ts |  |  |
| only-v4 | be/rfa/src/entities/integration-request/integration-request.entity.ts |  |  |
| only-v4 | be/rfa/src/entities/on-leave/on-leave.entity.ts |  |  |
| only-v4 | be/rfa/src/entities/on-leave/on-leave.entity.ts |  |  |
| only-v4 | be/rfa/src/entities/report-business-trip-data/report-business-trip-data.entity.ts |  |  |
| only-v4 | be/rfa/src/entities/report-kpi-evaluation-data/report-kpi-evaluation-data.entity.ts |  |  |
| only-v4 | be/rfa/src/entities/report-sync-history/report-sync-history.entity.ts |  |  |
| only-v4 | be/rfa/src/entities/report-work-confirmation-data/report-work-confirmation-data.entity.ts |  |  |
| only-v4 | be/rfa/src/entities/request-users-viewed/request-users-viewed.entity.ts |  |  |

## File có nhiều bản trong v4 (71) - so với bản gần v35 nhất

Nghĩa là cùng một file đang nằm ở nhiều repo v4; nên kiểm tra các bản này có giống nhau không.

- be/rfa/src/entities/attachment/attachment.entity.ts (2 bản)
- be/rfa/src/entities/car-report/car-report.entity.ts (2 bản)
- be/rfa/src/entities/car/car.entity.ts (2 bản)
- be/rfa/src/entities/comment/comment.entity.ts (2 bản)
- be/rfa/src/entities/compilation-todo-view/compilation-todo-view.entity.ts (2 bản)
- be/rfa/src/entities/dataroom/dataroom.entity.ts (2 bản)
- be/rfa/src/entities/document-task/document-task.entity.ts (2 bản)
- be/rfa/src/entities/document/document.entity.ts (2 bản)
- be/rfa/src/entities/e-form/e-form.entity.ts (2 bản)
- be/rfa/src/entities/eform-comment/eform-comment.entity.ts (2 bản)
- be/rfa/src/entities/eform-setting/eform-setting.entity.ts (2 bản)
- be/rfa/src/entities/form-template/form-template.entity.ts (2 bản)
- be/rfa/src/entities/hand-over/hand-over.entity.ts (2 bản)
- be/rfa/src/entities/index.ts (2 bản)
- be/rfa/src/entities/meeting-request/meeting-request.entity.ts (2 bản)
- be/rfa/src/entities/meeting-room/meeting-room.entity.ts (2 bản)
- be/rfa/src/entities/notification/notification.entity.ts (2 bản)
- be/rfa/src/entities/office-support/office-support.entity.ts (2 bản)
- be/rfa/src/entities/proposal-document-template/proposal-document-template.entity.ts (2 bản)
- be/rfa/src/entities/request-category/request-category.entity.ts (2 bản)
- be/rfa/src/entities/request-old/request-old.entity.ts (2 bản)
- be/rfa/src/entities/request-type/request-type.entity.ts (2 bản)
- be/rfa/src/entities/request/request.entity.ts (2 bản)
- be/rfa/src/entities/workflow-delegation-setting/workflow-delegation-setting.entity.ts (2 bản)
- be/rfa/src/entities/workflow-permission/workflow-permission.entity.ts (2 bản)
- be/rfa/src/entities/workflow-rule/workflow-rule.entity.ts (2 bản)
- be/rfa/src/entities/workflow-setting/workflow-setting.entity.ts (2 bản)
- be/rfa/src/entities/workflow-task/workflow-task.entity.ts (2 bản)
- be/rfa/src/entities/workflow/workflow.entity.ts (2 bản)
- be/rfa/src/services/index.ts (2 bản)
- be/rfa/src/services/workflow-delegation-setting/workflow-delegation-setting.service.ts (2 bản)
- be/rfa/src/services/workflow/index.ts (2 bản)
- be/rfa/src/services/workflow/workflow.service.ts (2 bản)
- be/rfa/.eslintrc.json (2 bản)
- be/rfa/project.json (2 bản)
- be/rfa/readme.md (2 bản)
- be/rfa/src/entities/attachment/index.ts (2 bản)
- be/rfa/src/entities/car-report/index.ts (2 bản)
- be/rfa/src/entities/car/index.ts (2 bản)
- be/rfa/src/entities/comment/index.ts (2 bản)
- be/rfa/src/entities/compilation-todo-view/index.ts (2 bản)
- be/rfa/src/entities/dataroom/index.ts (2 bản)
- be/rfa/src/entities/document-task/index.ts (2 bản)
- be/rfa/src/entities/document/index.ts (2 bản)
- be/rfa/src/entities/e-form/index.ts (2 bản)
- be/rfa/src/entities/eform-comment/index.ts (2 bản)
- be/rfa/src/entities/eform-setting/index.ts (2 bản)
- be/rfa/src/entities/form-template/index.ts (2 bản)
- be/rfa/src/entities/hand-over/index.ts (2 bản)
- be/rfa/src/entities/meeting-request/index.ts (2 bản)
- be/rfa/src/entities/meeting-room/index.ts (2 bản)
- be/rfa/src/entities/notification/index.ts (2 bản)
- be/rfa/src/entities/office-support/index.ts (2 bản)
- be/rfa/src/entities/proposal-document-template/index.ts (2 bản)
- be/rfa/src/entities/request-category/index.ts (2 bản)
- be/rfa/src/entities/request-old/index.ts (2 bản)
- be/rfa/src/entities/request-type/index.ts (2 bản)
- be/rfa/src/entities/request-type/sub-type.ts (2 bản)
- be/rfa/src/entities/request/index.ts (2 bản)
- be/rfa/src/entities/workflow-delegation-setting/index.ts (2 bản)
