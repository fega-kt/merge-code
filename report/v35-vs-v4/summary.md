# So sánh v35 (deploy/doji) với v4 (v2.0.16)

- v35: 5246 file, v4: 3535 file
- `diff`: cùng file, nội dung khác | `ws-only`: chỉ khác khoảng trắng/xuống dòng | `moved`: ghép theo tên vì khác đường dẫn | `only-v35`: v4 không có | `only-v4`: v35 không có

## Theo module

| module | same | ws-only | diff | moved | only-v35 | only-v4 |
|---|---|---|---|---|---|---|
| be/.eslintrc.json | 1 | 0 | 0 | 0 | 0 | 0 |
| be/.yarnrc.yml | 1 | 0 | 0 | 0 | 0 | 0 |
| be/am | 0 | 0 | 0 | 0 | 236 | 0 |
| be/am-jobs | 0 | 0 | 0 | 0 | 27 | 0 |
| be/amv-api | 0 | 0 | 0 | 1 | 45 | 0 |
| be/api | 4 | 0 | 5 | 0 | 0 | 1 |
| be/build.js | 0 | 0 | 0 | 0 | 0 | 2 |
| be/claude.md | 0 | 0 | 0 | 0 | 0 | 3 |
| be/core | 17 | 0 | 61 | 0 | 0 | 124 |
| be/core-jobs | 7 | 0 | 5 | 0 | 0 | 2 |
| be/core-service | 29 | 0 | 44 | 44 | 4 | 150 |
| be/core-shared | 12 | 0 | 11 | 0 | 0 | 8 |
| be/dataroom | 0 | 0 | 0 | 0 | 17 | 0 |
| be/dms | 0 | 0 | 0 | 1 | 134 | 0 |
| be/dms-jobs | 0 | 0 | 0 | 0 | 18 | 0 |
| be/ecm | 0 | 0 | 0 | 0 | 0 | 94 |
| be/ecosystem.config.js | 1 | 0 | 0 | 0 | 0 | 0 |
| be/ecosystem.job.config.js | 0 | 0 | 0 | 0 | 0 | 1 |
| be/intranet | 0 | 0 | 0 | 0 | 85 | 0 |
| be/migrations.json | 1 | 0 | 0 | 0 | 0 | 0 |
| be/modules | 0 | 0 | 0 | 0 | 0 | 20 |
| be/namlong-api | 0 | 0 | 0 | 0 | 15 | 0 |
| be/nx.json | 1 | 0 | 0 | 0 | 0 | 0 |
| be/package.json | 0 | 0 | 1 | 0 | 0 | 0 |
| be/project.json | 0 | 0 | 0 | 0 | 0 | 2 |
| be/readme.md | 0 | 0 | 1 | 0 | 0 | 0 |
| be/rfa | 321 | 0 | 165 | 0 | 3 | 376 |
| be/rfa-jobs | 9 | 0 | 16 | 0 | 0 | 12 |
| be/scripts | 1 | 0 | 0 | 0 | 0 | 0 |
| be/shb-api | 0 | 0 | 0 | 1 | 162 | 0 |
| be/src | 0 | 0 | 0 | 0 | 0 | 2 |
| be/startup.sh | 1 | 0 | 0 | 0 | 0 | 0 |
| be/thadico-api | 0 | 0 | 0 | 0 | 0 | 21 |
| be/tnt-api | 4 | 0 | 6 | 0 | 2 | 10 |
| be/tsconfig.app.json | 0 | 0 | 0 | 0 | 0 | 2 |
| be/tsconfig.base.json | 0 | 0 | 1 | 0 | 0 | 0 |
| be/tsconfig.json | 0 | 0 | 0 | 0 | 0 | 2 |
| be/tvtl | 0 | 0 | 0 | 0 | 193 | 0 |
| be/tvtl-jobs | 0 | 0 | 0 | 0 | 12 | 0 |
| be/tvtl-tt | 0 | 0 | 0 | 22 | 256 | 0 |
| be/vin-api | 0 | 0 | 0 | 0 | 18 | 0 |
| be/webpack.config.js | 0 | 0 | 0 | 0 | 0 | 2 |
| fe/.eslintrc.json | 1 | 0 | 0 | 0 | 0 | 0 |
| fe/.yarnrc.yml | 1 | 0 | 0 | 0 | 0 | 0 |
| fe/admin | 0 | 0 | 0 | 0 | 0 | 91 |
| fe/am | 0 | 0 | 0 | 3 | 808 | 0 |
| fe/claude.md | 0 | 0 | 0 | 0 | 0 | 3 |
| fe/core | 0 | 0 | 0 | 332 | 30 | 0 |
| fe/dms | 0 | 0 | 0 | 0 | 301 | 0 |
| fe/documentation_chunk5_summary.md | 0 | 0 | 0 | 0 | 0 | 1 |
| fe/home | 17 | 0 | 11 | 0 | 0 | 2 |
| fe/index.ts | 0 | 0 | 0 | 0 | 0 | 1 |
| fe/lerna.json | 1 | 0 | 0 | 0 | 0 | 0 |
| fe/logout.html | 0 | 0 | 0 | 0 | 0 | 1 |
| fe/main | 23 | 0 | 10 | 0 | 1 | 2 |
| fe/package.json | 0 | 0 | 1 | 0 | 0 | 0 |
| fe/plan-110555.md | 0 | 0 | 0 | 0 | 0 | 1 |
| fe/readme.md | 0 | 0 | 1 | 0 | 0 | 0 |
| fe/rfa | 390 | 0 | 268 | 60 | 69 | 264 |
| fe/scripts | 4 | 0 | 0 | 0 | 0 | 2 |
| fe/src | 0 | 0 | 0 | 0 | 0 | 245 |
| fe/tsconfig.json | 1 | 0 | 0 | 0 | 0 | 0 |
| fe/tvtl | 0 | 0 | 0 | 0 | 379 | 0 |
| fe/tvtl-tt | 0 | 0 | 0 | 0 | 510 | 0 |
| fe/typings | 1 | 0 | 0 | 0 | 0 | 0 |
| **tổng** | **849** | **0** | **607** | **464** | **3325** | **1447** |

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
| 704 | 1047 | ngo-frontend/01.libs/01.core/src/contexts/prepare/prepare-settings.ts | frontend-core/src/contexts/prepare/prepare-settings.ts | diffs/fe_core_src_contexts_prepare_prepare-settings.ts.diff |
| 864 | 855 | ngo-frontend/01.libs/03.am/src/pages/protected/01.assignment/01.assignment-detail/02.brief-tab/01.BriefAndTabs.tsx | frontend-rfa/01.libs/01.rfa/src/pages/01.rfa/01.rfa-detail/03.rfa-detail-parts/01.BriefAndTabs.tsx | diffs/fe_am_src_pages_protected_01.assignment_01.assignment-detail_02.brief-tab_01.briefandtabs.tsx.diff |
| 0 | 1661 | ngo-backend/libs/00.core-service/README.md | backend-core-lib/libs/00.core-service/README.md | diffs/be_core-service_readme.md.diff |
| 615 | 1033 | ngo-frontend/01.libs/01.core/src/components/people-picker/PeoplePickerOrgChartRender.tsx | frontend-core/src/components/people-picker/PeoplePickerOrgChartRender.tsx | diffs/fe_core_src_components_people-picker_peoplepickerorgchartrender.tsx.diff |
| 261 | 1367 | ngo-backend/libs/00.core-service/src/services/department/department.service.ts | backend-core-lib/libs/00.core-service/src/services/department/department.service.ts | diffs/be_core-service_src_services_department_department.service.ts.diff |
| 382 | 1222 | ngo-frontend/01.libs/01.rfa/src/pages/08.workflow-config/02.WorkflowConfigStep.tsx | frontend-rfa/01.libs/01.rfa/src/pages/08.workflow-config/02.WorkflowConfigStep.tsx | diffs/fe_rfa_src_pages_08.workflow-config_02.workflowconfigstep.tsx.diff |
| 356 | 1234 | ngo-frontend/01.libs/01.rfa/src/pages/01.rfa/02.rfa-listing/01.RFAList.tsx | frontend-rfa/01.libs/01.rfa/src/pages/01.rfa/02.rfa-listing/01.RFAList.tsx | diffs/fe_rfa_src_pages_01.rfa_02.rfa-listing_01.rfalist.tsx.diff |
| 801 | 787 | ngo-backend/libs/rfa/src/services/request/request-meeting.service.ts | backend-rfa/libs/rfa/src/services/request/request-meeting.service.ts | diffs/be_rfa_src_services_request_request-meeting.service.ts.diff |
| 213 | 1346 | ngo-frontend/01.libs/01.core/src/components/people-picker/PeoplePicker.tsx | frontend-core/src/components/people-picker/PeoplePicker.tsx | diffs/fe_core_src_components_people-picker_peoplepicker.tsx.diff |
| 423 | 1115 | ngo-frontend/01.libs/01.rfa/src/pages/06.setting/02.workflow/02.WorkflowTemplateDetail.tsx | frontend-rfa/01.libs/01.rfa/src/pages/06.setting/02.workflow/02.WorkflowTemplateDetail.tsx | diffs/fe_rfa_src_pages_06.setting_02.workflow_02.workflowtemplatedetail.tsx.diff |
| 747 | 781 | ngo-frontend/01.libs/01.rfa/src/pages/06.setting/04.groups/02.GroupDetail.tsx | frontend-rfa/01.libs/01.rfa/src/pages/06.setting/04.groups/02.GroupDetail.tsx | diffs/fe_rfa_src_pages_06.setting_04.groups_02.groupdetail.tsx.diff |
| 276 | 1191 | ngo-backend/libs/00.core-service/src/services/user/user.service.ts | backend-core-lib/libs/00.core-service/src/services/user/user.service.ts | diffs/be_core-service_src_services_user_user.service.ts.diff |
| 369 | 1093 | ngo-frontend/01.libs/01.rfa/src/commons/services/workflow-rule/workflow-rule-service.ts | frontend-rfa/01.libs/01.rfa/src/commons/services/workflow-rule/workflow-rule-service.ts | diffs/fe_rfa_src_commons_services_workflow-rule_workflow-rule-service.ts.diff |
| 507 | 938 | ngo-frontend/01.libs/01.rfa/src/pages/06.setting/05.users/01.UserList.tsx | frontend-rfa/01.libs/01.rfa/src/pages/06.setting/05.users/01.UserList.tsx | diffs/fe_rfa_src_pages_06.setting_05.users_01.userlist.tsx.diff |
| 246 | 1176 | ngo-frontend/01.libs/01.core/src/components/Avatar.tsx | frontend-core/src/components/Avatar.tsx | diffs/fe_core_src_components_avatar.tsx.diff |
| 779 | 625 | ngo-frontend/01.libs/01.rfa/src/pages/01.rfa/01.rfa-detail-new/05.modals/UploadDataroom.tsx | frontend-rfa/01.libs/01.rfa/src/pages/01.rfa/01.rfa-detail/98.other-modals/UploadDataroom.tsx | diffs/fe_rfa_src_pages_01.rfa_01.rfa-detail-new_05.modals_uploaddataroom.tsx.diff |
| 264 | 1075 | ngo-frontend/01.libs/01.rfa/src/pages/09.workflow-stage/99.WorkflowStage.tsx | frontend-rfa/01.libs/01.rfa/src/pages/09.workflow-stage/99.WorkflowStage.tsx | diffs/fe_rfa_src_pages_09.workflow-stage_99.workflowstage.tsx.diff |
| 446 | 861 | ngo-frontend/01.libs/01.rfa/src/pages/06.setting/04.groups/01.GroupList.tsx | frontend-rfa/01.libs/01.rfa/src/pages/06.setting/04.groups/01.GroupList.tsx | diffs/fe_rfa_src_pages_06.setting_04.groups_01.grouplist.tsx.diff |
| 21 | 1281 | ngo-backend/libs/rfa/src/services/hand-over/hand-over.service.ts | backend-rfa/libs/rfa/src/services/hand-over/hand-over.service.ts | diffs/be_rfa_src_services_hand-over_hand-over.service.ts.diff |
| 554 | 735 | ngo-frontend/01.libs/01.rfa/src/pages/08.workflow-config/03.2.WorkflowConfigStepSetting.tsx | frontend-rfa/01.libs/01.rfa/src/pages/08.workflow-config/03.2.WorkflowConfigStepSetting.tsx | diffs/fe_rfa_src_pages_08.workflow-config_03.2.workflowconfigstepsetting.tsx.diff |
| 434 | 840 | ngo-backend/libs/rfa/src/services/workflow/workflow-sendemail.service.ts | backend-rfa/libs/rfa/src/services/workflow/workflow-sendemail.service.ts | diffs/be_rfa_src_services_workflow_workflow-sendemail.service.ts.diff |
| 82 | 1160 | ngo-frontend/01.libs/01.rfa/src/commons/components/svgicons/svg-icons.tsx | frontend-rfa/01.libs/01.rfa/src/commons/components/svgicons/svg-icons.tsx | diffs/fe_rfa_src_commons_components_svgicons_svg-icons.tsx.diff |
| 37 | 1167 | ngo-backend/libs/00.core-service/src/services/attachment/attachment.service.ts | backend-core-lib/libs/00.core-service/src/services/attachment/attachment.service.ts | diffs/be_core-service_src_services_attachment_attachment.service.ts.diff |
| 676 | 521 | ngo-frontend/01.libs/01.rfa/src/pages/14.carbooking/01.settings/01.list/CarDetail.tsx | frontend-rfa/01.libs/01.rfa/src/pages/14.carbooking/01.settings/01.list/CarDetail.tsx | diffs/fe_rfa_src_pages_14.carbooking_01.settings_01.list_cardetail.tsx.diff |
| 113 | 1078 | ngo-frontend/01.libs/01.rfa/src/pages/08.workflow-config/03.1.WorkflowConfigStepPO.tsx | frontend-rfa/01.libs/01.rfa/src/pages/08.workflow-config/03.1.WorkflowConfigStepPO.tsx | diffs/fe_rfa_src_pages_08.workflow-config_03.1.workflowconfigsteppo.tsx.diff |
| 400 | 789 | ngo-frontend/01.libs/01.core/src/constants/index.tsx | frontend-core/src/constants/index.tsx | diffs/fe_core_src_constants_index.tsx.diff |
| 482 | 705 | ngo-backend/libs/rfa/src/services/workflow-task/workflow-task.service.ts | backend-rfa/libs/rfa/src/services/workflow-task/workflow-task.service.ts | diffs/be_rfa_src_services_workflow-task_workflow-task.service.ts.diff |
| 150 | 1018 | ngo-frontend/01.libs/01.core/src/components/attachment/Attachment.tsx | frontend-core/src/components/attachment/Attachment.tsx | diffs/fe_core_src_components_attachment_attachment.tsx.diff |
| 647 | 493 | ngo-frontend/01.libs/01.rfa/src/pages/03.report/ReportWrapper.tsx | frontend-rfa/01.libs/01.rfa/src/pages/03.report/ReportWrapper.tsx | diffs/fe_rfa_src_pages_03.report_reportwrapper.tsx.diff |
| 166 | 932 | ngo-backend/jobs/rfa-jobs/src/app/services/digi-sign/digi-sign.service.ts | backend-rfa/jobs/rfa-jobs/src/app/services/digi-sign/digi-sign.service.ts | diffs/be_rfa-jobs_src_app_services_digi-sign_digi-sign.service.ts.diff |

## Entity lệch (289 file)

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
| moved-name:diff | be/shb-api/src/app/entities/log-jobs.entity.ts | 2 | 2 |
| moved-path:diff | be/core-service/src/entities/activity-log/activity-log.entity.ts | 3 | 3 |
| moved-path:diff | be/core-service/src/entities/app-setting/app-setting.entity.ts | 1 | 32 |
| moved-path:diff | be/core-service/src/entities/department/department.entity.ts | 0 | 25 |
| moved-path:diff | be/core-service/src/entities/digi-sign-account/digi-sign-account.entity.ts | 2 | 96 |
| moved-path:diff | be/core-service/src/entities/digi-sign-queue/digi-sign-queue.entity.ts | 7 | 50 |
| moved-path:diff | be/core-service/src/entities/group/group.entity.ts | 9 | 21 |
| moved-path:diff | be/core-service/src/entities/i18n/i18n.entity.ts | 1 | 54 |
| moved-path:diff | be/core-service/src/entities/principal/principal.entity.ts | 0 | 7 |
| moved-path:diff | be/core-service/src/entities/reference-data/reference-data.entity.ts | 6 | 49 |
| moved-path:diff | be/core-service/src/entities/related-item-setting/related-item-setting.entity.ts | 0 | 32 |
| moved-path:diff | be/core-service/src/entities/related-item/related-item.entity.ts | 3 | 0 |
| moved-path:diff | be/core-service/src/entities/user/user.entity.ts | 8 | 66 |
| moved-path:diff | be/core-service/src/entities/workflow-email/workflow-email.entity.ts | 0 | 16 |
| moved-path:diff | be/core-service/src/entities/workshift/workshift.entity.ts | 6 | 8 |
| moved-path:diff | be/tvtl-tt/src/entities/cau-truc-ho-so/cau-truc-ho-so.entity.ts | 8 | 115 |
| moved-path:diff | be/tvtl-tt/src/entities/gia/gia.entity.ts | 1 | 4 |
| moved-path:diff | be/tvtl-tt/src/entities/linh-vuc/linh-vuc.entity.ts | 4 | 4 |
| moved-path:diff | be/tvtl-tt/src/entities/loai-bo-ho-so/loai-bo-ho-so.entity.ts | 2 | 10 |
| moved-path:diff | be/tvtl-tt/src/entities/muc-luu-tru/muc-luu-tru.entity.ts | 32 | 15 |
| moved-path:diff | be/tvtl-tt/src/entities/phien-ban-tai-lieu/phien-ban-tai-lieu.entity.ts | 1 | 1 |
| moved-path:diff | be/tvtl-tt/src/entities/phieu-chuyen-kho/phieu-chuyen-kho-tai-lieu.entity.ts | 1 | 1 |
| moved-path:diff | be/tvtl-tt/src/entities/phieu-chuyen-luu-tru/phieu-chuyen-luu-tru-tai-lieu.entity.ts | 1 | 4 |
| moved-path:diff | be/tvtl-tt/src/entities/tai-lieu-chuyen-kho/tai-lieu-chuyen-kho.entity.ts | 5 | 9 |
| moved-path:diff | be/tvtl-tt/src/entities/tai-lieu-chuyen-luu-tru/tai-lieu-chuyen-luu-tru.entity.ts | 4 | 4 |
| moved-path:diff | be/tvtl-tt/src/entities/tinh/tinh.entity.ts | 2 | 6 |
| moved-path:same | be/core-service/src/entities/audit/audit.entity.ts | 0 | 0 |
| moved-path:same | be/core-service/src/entities/counters/counter.entity.ts | 0 | 0 |
| moved-path:same | be/core-service/src/entities/job-title/job-title.entity.ts | 0 | 0 |
| moved-path:same | be/core-service/src/entities/notification-limits/notification-limits.entity.ts | 0 | 0 |
| moved-path:same | be/core-service/src/entities/roles/roles.entity.ts | 0 | 0 |
| moved-path:same | be/core-service/src/entities/user-favourite/user-favourite.entity.ts | 0 | 0 |
| moved-path:same | be/core-service/src/entities/user-permission/user-permission.entity.ts | 0 | 0 |
| only-v35 | be/am/src/entities/assignment-work-item/assignment-work-item.entity.ts |  |  |
| only-v35 | be/am/src/entities/assignment/assignment.entity.ts |  |  |
| only-v35 | be/am/src/entities/attachment/attachment.entity.ts |  |  |
| only-v35 | be/am/src/entities/bucket/bucket.entity.ts |  |  |
| only-v35 | be/am/src/entities/category/category.entity.ts |  |  |
| only-v35 | be/am/src/entities/change-date-request/change-date-request.entity.ts |  |  |
| only-v35 | be/am/src/entities/comment/comment.entity.ts |  |  |
| only-v35 | be/am/src/entities/delegate/delegate.entity.ts |  |  |
| only-v35 | be/am/src/entities/form-template/form-template.entity.ts |  |  |
| only-v35 | be/am/src/entities/implementation-plan/implementation-plan.entity.ts |  |  |
| only-v35 | be/am/src/entities/lesson-learned/lesson-learned.entity.ts |  |  |
| only-v35 | be/am/src/entities/notification/notification.entity.ts |  |  |
| only-v35 | be/am/src/entities/order/order.entity.ts |  |  |
| only-v35 | be/am/src/entities/plan-progress-report/plan-progress-report.entity.ts |  |  |
| only-v35 | be/am/src/entities/plan-status-report/plan-status-report.entity.ts |  |  |
| only-v35 | be/am/src/entities/plan-task/plan-task.entity.ts |  |  |
| only-v35 | be/am/src/entities/plan-template/plan-template.entity.ts |  |  |
| only-v35 | be/am/src/entities/plan/plan.entity.ts |  |  |
| only-v35 | be/am/src/entities/re-assignment/re-assignment.entity.ts |  |  |
| only-v35 | be/am/src/entities/report-complete/report-complete.entity.ts |  |  |
| only-v35 | be/am/src/entities/reward-info/reward-info.entity.ts |  |  |
| only-v35 | be/am/src/entities/risk/risk.entity.ts |  |  |
| only-v35 | be/am/src/entities/state-change-log/state-change-log.entity.ts |  |  |
| only-v35 | be/am/src/entities/status-report/status-report.entity.ts |  |  |
| only-v35 | be/amv-api/src/app/entities/d365-customer/d365-customer.entity.ts |  |  |
| only-v35 | be/amv-api/src/app/entities/d365-vendor-ledger-entry/d365-vendor-ledger-entry.entity.ts |  |  |
| only-v35 | be/amv-api/src/app/entities/d365-vendor/d365-vendor.entity.ts |  |  |
| only-v35 | be/amv-api/src/app/entities/intranet-access/intranet-access.entity.ts |  |  |
| only-v35 | be/core-service/src/entities/notification/notification.entity.ts |  |  |
| only-v35 | be/dataroom/src/entities/control-request/control-request.entity.ts |  |  |
| only-v35 | be/dms-jobs/src/app/entities/document-task/document-task.entity.ts |  |  |
| only-v35 | be/dms/src/entities/attachment/attachment.entity.ts |  |  |
| only-v35 | be/dms/src/entities/comment/comment.entity.ts |  |  |
| only-v35 | be/dms/src/entities/doc-log/doc-log.entity.ts |  |  |
| only-v35 | be/dms/src/entities/doc-must-seen/doc-must-seen.entity.ts |  |  |
| only-v35 | be/dms/src/entities/document-category/document-category.entity.ts |  |  |
| only-v35 | be/dms/src/entities/document-lib/document-lib.entity.ts |  |  |
| only-v35 | be/dms/src/entities/document-task/document-task.entity.ts |  |  |
| only-v35 | be/dms/src/entities/document-type/document-type.entity.ts |  |  |
| only-v35 | be/dms/src/entities/document/document.entity.ts |  |  |
| only-v35 | be/dms/src/entities/form-template/form-template.entity.ts |  |  |
| only-v35 | be/dms/src/entities/issuing-unit/issuing-unit.entity.ts |  |  |
| only-v35 | be/dms/src/entities/menu-database/menu-database.entity.ts |  |  |
| only-v35 | be/dms/src/entities/notification/notification.entity.ts |  |  |
| only-v35 | be/dms/src/entities/related-document-type/related-document-type.entity.ts |  |  |
| only-v35 | be/intranet/src/entities/admin/admin.entity.ts |  |  |
| only-v35 | be/intranet/src/entities/comment/comment.entity.ts |  |  |
| only-v35 | be/intranet/src/entities/control-request/control-request.entity.ts |  |  |
| only-v35 | be/intranet/src/entities/intranet-common.entity.ts |  |  |
| only-v35 | be/intranet/src/entities/my-favorite/my-favorite.entity.ts |  |  |
| only-v35 | be/intranet/src/entities/reaction/reaction.entity.ts |  |  |
| only-v35 | be/intranet/src/entities/tracking-view/tracking-view.entity.ts |  |  |
| only-v35 | be/intranet/src/entities/user-attendee/user-attendee.entity.ts |  |  |
| only-v35 | be/rfa/src/entities/listing-config/listing-config.entity.ts |  |  |
| only-v35 | be/shb-api/src/app/entities/album-gallery/album-gallery.entity.ts |  |  |
| only-v35 | be/shb-api/src/app/entities/banner-home/banner-home.entity.ts |  |  |
| only-v35 | be/shb-api/src/app/entities/categories/categories.entity.ts |  |  |
| only-v35 | be/shb-api/src/app/entities/ceo-message/ceo-message.entity.ts |  |  |
| only-v35 | be/shb-api/src/app/entities/comment/comment.entity.ts |  |  |
| only-v35 | be/shb-api/src/app/entities/emp-common-settings/emp-common-settings.entity.ts |  |  |
| only-v35 | be/shb-api/src/app/entities/employee-settings/employee-settings.entity.ts |  |  |
| only-v35 | be/shb-api/src/app/entities/event-attendee/event-attendee.entity.ts |  |  |
| only-v35 | be/shb-api/src/app/entities/event/event.entity.ts |  |  |
| only-v35 | be/shb-api/src/app/entities/favorite-link/favorite-link.entity.ts |  |  |
| only-v35 | be/shb-api/src/app/entities/gallery/gallery.entity.ts |  |  |
| only-v35 | be/shb-api/src/app/entities/intranet-access/intranet-access.entity.ts |  |  |
| only-v35 | be/shb-api/src/app/entities/intranet-notification/intranet-notification.entity.ts |  |  |
| only-v35 | be/shb-api/src/app/entities/listapp/listapp.entity.ts |  |  |
| only-v35 | be/shb-api/src/app/entities/navigation-settings/navigation-settings.entity.ts |  |  |
| only-v35 | be/shb-api/src/app/entities/navigationmenu/navigationmenu.entity.ts |  |  |
| only-v35 | be/shb-api/src/app/entities/news/news.entity.ts |  |  |
| only-v35 | be/shb-api/src/app/entities/newsmedia/newsmedia.entity.ts |  |  |
| only-v35 | be/shb-api/src/app/entities/notification-user/notification-user.entity.ts |  |  |
| only-v35 | be/shb-api/src/app/entities/notification/notification.entity.ts |  |  |
| only-v35 | be/shb-api/src/app/entities/popup-item/popup-item.entity.ts |  |  |
| only-v35 | be/shb-api/src/app/entities/quick-poll-answer/quick-poll-answer.entity.ts |  |  |
| only-v35 | be/shb-api/src/app/entities/quick-poll-question/quick-poll-question.entity.ts |  |  |
| only-v35 | be/shb-api/src/app/entities/quick-poll-result/quick-poll-result.entity.ts |  |  |
| only-v35 | be/shb-api/src/app/entities/reaction/reaction.entity.ts |  |  |
| only-v35 | be/shb-api/src/app/entities/s-video/s-video.entity.ts |  |  |
| only-v35 | be/tvtl-tt/src/entities/attachment/attachment.entity.ts |  |  |
| only-v35 | be/tvtl-tt/src/entities/cap-ho-so/cap-ho-so.entity.ts |  |  |
| only-v35 | be/tvtl-tt/src/entities/comment/comment.entity.ts |  |  |
| only-v35 | be/tvtl-tt/src/entities/don-vi/don-vi.entity.ts |  |  |
| only-v35 | be/tvtl-tt/src/entities/du-an/du-an.entity.ts |  |  |
| only-v35 | be/tvtl-tt/src/entities/eform/eform.entity.ts |  |  |
| only-v35 | be/tvtl-tt/src/entities/form-templates/form-templates.entity.ts |  |  |
| only-v35 | be/tvtl-tt/src/entities/gia-han-muon/gia-han-muon.entity.ts |  |  |
| only-v35 | be/tvtl-tt/src/entities/goi-thau/goi-thau.entity.ts |  |  |
| only-v35 | be/tvtl-tt/src/entities/hang-muc/hang-muc.entity.ts |  |  |
| only-v35 | be/tvtl-tt/src/entities/ho-so-muon/ho-so-muon.entity.ts |  |  |
| only-v35 | be/tvtl-tt/src/entities/ho-so-tai-lieu/ho-so-tai-lieu.entity.ts |  |  |
| only-v35 | be/tvtl-tt/src/entities/hop-ho-so/hop-ho-so.entity.ts |  |  |
| only-v35 | be/tvtl-tt/src/entities/ke/ke.entity.ts |  |  |
| only-v35 | be/tvtl-tt/src/entities/kho-tai-lieu/kho-tai-lieu.entity.ts |  |  |
| only-v35 | be/tvtl-tt/src/entities/listing-config/listing-config.entity.ts |  |  |
| only-v35 | be/tvtl-tt/src/entities/loai-ho-so/loai-ho-so.entity.ts |  |  |
| only-v35 | be/tvtl-tt/src/entities/loai-tai-lieu/loai-tai-lieu.entity.ts |  |  |
| only-v35 | be/tvtl-tt/src/entities/logs-sync-dms-to-tvtl/logs-sync-dms-to-tvtl.entity.ts |  |  |
| only-v35 | be/tvtl-tt/src/entities/notification/notification.entity.ts |  |  |
| only-v35 | be/tvtl-tt/src/entities/phieu-muon-tai-lieu/phieu-muon-tai-lieu.entity.ts |  |  |
| only-v35 | be/tvtl-tt/src/entities/tai-lieu-muon/tai-lieu-muon.entity.ts |  |  |
| only-v35 | be/tvtl-tt/src/entities/tang/tang.entity.ts |  |  |
| only-v35 | be/tvtl-tt/src/entities/thanh-toan/thanh-toan.entity.ts |  |  |
| only-v35 | be/tvtl-tt/src/entities/thoi-gian-muon-tra/thoi-gian-muon-tra.entity.ts |  |  |
| only-v35 | be/tvtl-tt/src/entities/vung/vung.entity.ts |  |  |
| only-v35 | be/tvtl/src/entities/attachment/attachment.entity.ts |  |  |
| only-v35 | be/tvtl/src/entities/cap-ho-so/cap-ho-so.entity.ts |  |  |
| only-v35 | be/tvtl/src/entities/comment/comment.entity.ts |  |  |
| only-v35 | be/tvtl/src/entities/don-vi/don-vi.entity.ts |  |  |
| only-v35 | be/tvtl/src/entities/du-an/du-an.entity.ts |  |  |
| only-v35 | be/tvtl/src/entities/eform/eform.entity.ts |  |  |
| only-v35 | be/tvtl/src/entities/form-templates/form-templates.entity.ts |  |  |
| only-v35 | be/tvtl/src/entities/gia-han-muon/gia-han-muon.entity.ts |  |  |
| only-v35 | be/tvtl/src/entities/goi-thau/goi-thau.entity.ts |  |  |
| only-v35 | be/tvtl/src/entities/hang-muc/hang-muc.entity.ts |  |  |
| only-v35 | be/tvtl/src/entities/ho-so-muon/ho-so-muon.entity.ts |  |  |
| only-v35 | be/tvtl/src/entities/ho-so-tai-lieu/ho-so-tai-lieu.entity.ts |  |  |
| only-v35 | be/tvtl/src/entities/hop-ho-so/hop-ho-so.entity.ts |  |  |
| only-v35 | be/tvtl/src/entities/ke/ke.entity.ts |  |  |
| only-v35 | be/tvtl/src/entities/kho-tai-lieu/kho-tai-lieu.entity.ts |  |  |
| only-v35 | be/tvtl/src/entities/listing-config/listing-config.entity.ts |  |  |
| only-v35 | be/tvtl/src/entities/loai-ho-so/loai-ho-so.entity.ts |  |  |
| only-v35 | be/tvtl/src/entities/loai-tai-lieu/loai-tai-lieu.entity.ts |  |  |
| only-v35 | be/tvtl/src/entities/phieu-muon-tai-lieu/phieu-muon-tai-lieu.entity.ts |  |  |
| only-v35 | be/tvtl/src/entities/tai-lieu-muon/tai-lieu-muon.entity.ts |  |  |
| only-v35 | be/tvtl/src/entities/tang/tang.entity.ts |  |  |
| only-v35 | be/tvtl/src/entities/thanh-toan/thanh-toan.entity.ts |  |  |
| only-v35 | be/tvtl/src/entities/thoi-gian-muon-tra/thoi-gian-muon-tra.entity.ts |  |  |
| only-v35 | be/tvtl/src/entities/tu-rack/tu-rack.entity.ts |  |  |
| only-v35 | be/tvtl/src/entities/vung/vung.entity.ts |  |  |
| only-v35 | be/vin-api/src/app/entities/stamped-document/stamped-document.entity.ts |  |  |
| only-v35 | fe/am/src/commons/services/bucket/bucket.entity.ts |  |  |
| only-v35 | fe/am/src/commons/services/category/category.entity.ts |  |  |
| only-v35 | fe/am/src/commons/services/delegate/delegate.entity.ts |  |  |
| only-v35 | fe/am/src/commons/services/form-template/form-template.entity.ts |  |  |
| only-v35 | fe/am/src/commons/services/implementation-plan/implementation-plan.entity.ts |  |  |
| only-v35 | fe/am/src/commons/services/lesson-learned/lesson-learned.entity.ts |  |  |
| only-v35 | fe/am/src/commons/services/plan-progress-report/plan-progress-report.entity.ts |  |  |
| only-v35 | fe/am/src/commons/services/plan-status-report/plan-status-report.entity.ts |  |  |
| only-v35 | fe/am/src/commons/services/plan-task/plan-task.entity.ts |  |  |
| only-v35 | fe/am/src/commons/services/plan-template/plan-template.entity.ts |  |  |
| only-v35 | fe/am/src/commons/services/plan/plan.entity.ts |  |  |
| only-v35 | fe/am/src/commons/services/report-complete/report-complete.entity.ts |  |  |
| only-v35 | fe/am/src/commons/services/reward-info/reward-info.entity.ts |  |  |
| only-v35 | fe/am/src/commons/services/risk/risk.entity.ts |  |  |
| only-v35 | fe/am/src/commons/services/shbnotification/shbnotification.entity.ts |  |  |
| only-v4 | be/core/src/entities/activity-log-queue/activity-log-queue.entity.ts |  |  |
| only-v4 | be/core/src/entities/applications-integration/applications-integration.entity.ts |  |  |
| only-v4 | be/core/src/entities/deactive-account/deactive-account.entity.ts |  |  |
| only-v4 | be/core/src/entities/elastic-search-logs/elastic-search-logs.entity.ts |  |  |
| only-v4 | be/core/src/entities/email-notification-log/email-notification-log.entity.ts |  |  |
| only-v4 | be/core/src/entities/excel-template/excel-template.entity.ts |  |  |
| only-v4 | be/core/src/entities/export-data/export-data.entity.ts |  |  |
| only-v4 | be/core/src/entities/file-cache/file-cache.entity.ts |  |  |
| only-v4 | be/core/src/entities/group-job-level/group-job-level.entity.ts |  |  |
| only-v4 | be/core/src/entities/listing-config/listing-config.entity.ts |  |  |
| only-v4 | be/core/src/entities/log-performent/log-performent.entity.ts |  |  |
| only-v4 | be/core/src/entities/master-data-version/master-data-version.entity.ts |  |  |
| only-v4 | be/core/src/entities/minio-server-mappings/minio-server-mappings.entity.ts |  |  |
| only-v4 | be/core/src/entities/notification-mobile/notification-mobile.entity.ts |  |  |
| only-v4 | be/core/src/entities/notification-status/notification-status.entity.ts |  |  |
| only-v4 | be/core/src/entities/notification/notification-user-state.entity.ts |  |  |
| only-v4 | be/core/src/entities/notification/notification.entity.ts |  |  |
| only-v4 | be/core/src/entities/recent-search/recent-search.entity.ts |  |  |
| only-v4 | be/core/src/entities/recycle-bin/recycle-bin.entity.ts |  |  |
| only-v4 | be/core/src/entities/sidebar-configs/sidebar-configs.entity.ts |  |  |
| only-v4 | be/core/src/entities/user-manual-doc/user-manual-doc.entity.ts |  |  |
| only-v4 | be/core/src/entities/user-session/user-session.entity.ts |  |  |
| only-v4 | be/core/src/entities/users-device/users-device.entity.ts |  |  |
| only-v4 | be/core/src/entities/view-configs/view-configs.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/attachment/attachment.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/cap-ho-so/cap-ho-so.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/comment/comment.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/company-investor/company-investor.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/destruction-document/destruction-document.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/document-behavior-log/document-behavior-log.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/du-an-con/du-an-con.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/du-an/du-an.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/ecm-upload-file-log/ecm-upload-file-log.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/eform/eform.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/folder-path-configs/folder-path-configs.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/form-templates/form-templates.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/gia-han-muon/gia-han-muon.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/ho-so-muon/ho-so-muon.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/ho-so-tai-lieu/ho-so-tai-lieu.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/hop-ho-so/hop-ho-so.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/integration-access-log/integration-access-log.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/invest-method/invest-method.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/ke/ke.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/kho-tai-lieu/kho-tai-lieu.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/loai-ho-so/loai-ho-so.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/loai-tai-lieu-tracking-settings/loai-tai-lieu-tracking-settings.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/loai-tai-lieu/loai-tai-lieu.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/logs-sync-dms-to-ecm/logs-sync-dms-to-ecm.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/notification/notification.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/ocr-field-mapping/ocr-field-mapping.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/permission-ace-application/permission-ace-application.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/permission-ace-template/permission-ace-template.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/permission-ace/permission-ace.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/permission-acl-application/permissions-acl-application.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/permission-acl-template/permission-acl-template.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/permission-acl/permissions-acl.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/phieu-muon-tai-lieu/phieu-muon-tai-lieu.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/project-type/project-type.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/report-kho-luu-tru/report-kho-luu-tru.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/security-alert-log/security-alert-log.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/sensitive-keyword-search-log/sensitive-keyword-search-log.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/shared-document/shared-document.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/tai-lieu-muon/tai-lieu-muon.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/tang/tang.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/thoi-gian-muon-tra/thoi-gian-muon-tra.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/user-favorite-document/user-favorite-document.entity.ts |  |  |
| only-v4 | be/ecm/src/entities/vung/vung.entity.ts |  |  |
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

## File có nhiều bản trong v4 (138) - so với bản gần v35 nhất

Nghĩa là cùng một file đang nằm ở nhiều repo v4; nên kiểm tra các bản này có giống nhau không.

- be/api/project.json (2 bản)
- be/api/src/app/app.module.ts (2 bản)
- be/api/src/app/environments/index.ts (2 bản)
- be/api/src/main.ts (2 bản)
- be/api/webpack.config.js (2 bản)
- be/core-shared/.eslintrc.json (2 bản)
- be/core-shared/src/consts/index.ts (2 bản)
- be/core-shared/src/environments/index.ts (2 bản)
- be/core-shared/src/index.ts (2 bản)
- be/core/readme.md (3 bản)
- be/core/src/index.ts (3 bản)
- be/core/src/module.ts (2 bản)
- be/package.json (4 bản)
- be/readme.md (4 bản)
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
- be/tsconfig.base.json (4 bản)
- fe/main/package.json (2 bản)
- fe/main/src/app/app.tsx (2 bản)
- fe/main/src/index.tsx (2 bản)
- fe/main/tailwind.config.js (2 bản)
- fe/main/vite.config.ts (2 bản)
- fe/package.json (3 bản)
- fe/readme.md (3 bản)
- be/.eslintrc.json (7 bản)
- be/.yarnrc.yml (4 bản)
- be/api/.eslintrc.json (2 bản)
- be/api/tsconfig.app.json (2 bản)
- be/api/tsconfig.json (2 bản)
