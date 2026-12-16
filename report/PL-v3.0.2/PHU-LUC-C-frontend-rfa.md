# Phân tích frontend-rfa: origin/V4.PL.0 (V4.PL.0) so với origin/v3.0.2 (bản chuẩn khóa)

Repo: `D:/temp7/v4/frontend-rfa` (chỉ đọc). merge-base `a7f903a`. V4.PL.0: 130 commit riêng, 98 file (+3276/-1474). v3.0.2: 765 commit riêng, 165 file code đổi (không tính `.plans`).
Phương pháp: (A) `git log --no-merges origin/v3.0.2..origin/V4.PL.0` + đọc diff từng commit; (B) `git diff origin/v3.0.2...origin/V4.PL.0` + `git diff a7f903a origin/v3.0.2 -- <file>` + `git merge-tree --write-tree` (cây merge có marker ở `8a01d097...`, chỉ ghi object, không đổi ref/working tree) để soi 19 file conflict và so kết quả merge sạch với v3.0.2.
File diff V4.PL.0 đã dump: `.../scratchpad/fe/fe-pl.diff`.

> Lưu ý: working tree `D:/temp7/v4/frontend-rfa` đang có 3 file sửa dở của người khác (request-service.ts, workflow-actions-service.ts, 03.ButtonAction.tsx). Tôi không đụng vào.
> Lưu ý 2: `@ngo/core` là package riêng. V4.PL.0 dùng `@ngo/core 2.4.20` (nhánh `frontend-core/V4.PL.0`), v3.0.2 dùng `2.4.19`. Nhiều tính năng FE của V4.PL.0 phụ thuộc code ở core 2.4.20 (xem mục 4.1).

---------------------------------------------------------------------------

## 0. Tóm tắt nhanh

| Hạng mục | Kết luận |
|---|---|
| File conflict thật | 19 file (thực chất ~11 file có xung đột logic, còn lại là import/format/version/lock) |
| V4.PL.0 đã có sẵn trong v3.0.2 (merge không đổi gì) | 111187, 112993(export template trùng tên), 113635, 114791(i18n dashboard), phần lớn 110362/112629 (condition), 111620 (search race), pipeline claude |
| Vênh logic thật (cần quyết định) | (1) dedupe bước "Bỏ qua nếu trùng" (114517 vs 111257); (2) bỏ/giữ khối `wfStageEdit` trong RFADetail; (3) toán tử CONTAIN `and` vs `or`; (4) hai cách thông báo khi Từ chối (bổ sung, không loại trừ); (5) report export Excel client (V4.PL.0) vs server async (v3.0.2) |
| Logic ngầm (git merge sạch nhưng sai) | `customStatusEn` bị sót ở vài chỗ mới của v3.0.2 (RFAList requestStatus, ExportExcelButton requestStatus, ITTicketReport, TabHandoverInformation); `workflow-rule-service.ts` giữ `acc.flatMap` (v3.0.2) trong khi `misc/workflow-step.ts` (V4.PL.0) đã sửa; `removeDuplicateSteps` bị khai báo trùng trong RFADetail |
| Phụ thuộc chéo | FE V4.PL.0 cần `@ngo/core` bản có `setDefaultValueIfEmpty`, `curStepApprover`, `MobileAppPromotion` (V4.PL.0 core) + BE V4.PL.0 (customStatusEn, hideStepWhenPrintApprovalHistory, isWatermarkApproverStep, exportTemplates theo bước, alertApprovedInAllStepsRejected, reset-eform-field, APP_LINK_BASE_URL) |

---------------------------------------------------------------------------

## A. THEO COMMIT (nhóm theo tính năng/bug)

Hash là rút gọn 8 ký tự trong `frontend-rfa`. "BE" = commit tương ứng bên `backend-rfa` V4.PL.0 (chỉ để đối chiếu hợp đồng, không phân tích sâu).

| # | Nhóm | Số bug/task | Commit (tác giả, ngày) | Làm gì (đọc diff) | Tình trạng so v3.0.2 |
|---|---|---|---|---|---|
| G1 | Trạng thái tùy chỉnh song ngữ VI/EN | Task 116217, Bug 116469 | `9a206231` sonni 2026-10-15; `6de580f5` longh 2026-10-20 | Thêm `customStatusEn` vào `RequestEntity`, `WorkflowConfig`, `StepJumpRule`, `stepJumpSetting.statusEn_*`, `ExtraItem`. Thêm helper `getCustomStatusText()` (`commons/constants/index.tsx:701`) chọn EN theo `i18next.language`, thay `x.customStatus \|\| x.status` ở ~25 màn (list, todo, search, report, mobile, export Excel, car/meeting). Thêm ô nhập EN ở GeneralTab, StepJumpSetting, StepJumpRuleDetail. 116469 sửa RFATodoList cột trạng thái. BE `c23673b` | Chưa có ở v3.0.2 (chỉ BE v3.0.2 có 1 chỗ projection `hand-over.service.ts:433`). Merge sạch phần lớn, vướng conflict ở ArisingTypeReport, RFAAraisingReport, FaControlSheet, ModalTitle, StepJumpRuleDetail, constants |
| G2 | Tự động thêm file export eForm khi duyệt, chọn mẫu xuất | Task 116210 | `940fda99`, `44cec652` (bỏ "chọn tất cả template") sonni 2026-10-16 | Step config thêm `exportTemplates: ATMItem[]`; UI Select đa chọn trong `03.2.WorkflowConfigStepSetting.tsx` (lấy mẫu từ `requestTypeService.findAll(fields:['id','exportTemplates'])`), bỏ tích thì xóa mẫu đã chọn. BE `0c49317`, `e560400` | Mới, merge sạch |
| G3 | Watermark xuất tờ trình lấy người duyệt theo bước cấu hình | (task 116209, theo `.plans/PLAN-116209...`) | `cded9fe9` FX\thetv 2026-10-15 | Step config thêm `isWatermarkApproverStep`; checkbox "Bước lấy thông tin vào watermark"; `02.WorkflowConfigStep.tsx` đảm bảo mỗi quy trình chỉ 1 bước tích (tự bỏ tích bước khác). BE `d4286f1` | Mới, merge sạch |
| G4 | In lịch sử phê duyệt: ẩn bước chuyên viên | (không có số; commit "PL_Update chức năng in lịch sử phê duyệt") | `b3e74f6c` FX\thetv 2026-09-22 | Step config thêm `hideStepWhenPrintApprovalHistory` (checkbox trong nhóm "privacy"); `request-service.ts` lọc task theo cờ này khi in lịch sử + `activeStep` khi in trang ký số; `RFATabHistoryDetail` ẩn log của bước đó. BE `d7efb2f` | Mới. `request-service.ts` v3.0.2 cũng sửa 26 dòng khác nhưng merge sạch |
| G5 | eForm: giá trị mặc định theo bước + reset khi quay lại | Task 115118 (+ "fix cmt", "thêm curStepApprover") | `e1d6c4f7`, `8f77bf43`, `ee4fd0e3`, `7409ebfa` tienpt 2026-09-23/24 | `FormGenerators` thêm `curStepApprover`, ref `setMainFormDefaultValueIfEmpty()` gọi khi mở phiếu có sẵn dữ liệu (điền "Ngày nhận" ở bước hành chính); `RFAMobileDetail` thêm state `curStep`. Cần core 2.4.20 (`FormGeneratorRef.setDefaultValueIfEmpty`, `FieldConfig.defaultValueInstep/toStepUuid`). BE `2725e31`..`fcd5127`, `1ec460c`(reset Ngày nhận khi YCBSTT) | Mới. Phụ thuộc core |
| G6 | Lịch sử hoạt động: log kỹ thuật, nhãn, i18n | Bug 115414, "Lỗi hiển thị 1 số trường tab lịch sử", "lỗi history", key song ngữ | `8b199949` sonni 09-28; `185ac329` FX\thetv 08-26; `397fccf2` hadh 05-15; `3125cc53` FX\thetv 09-03 | Thêm `RFAActivityType.RESET_EFORM_FIELD` + loại khỏi query; ẩn field kỹ thuật `dept`; field PEOPLE trong mainForm dùng type user/multi-user; `activity-log.service` chịu `mainDocuments` là string; nhãn nút theo `*_en`; cờ app-setting `ENABLE_ACTIVITY_REQUEST_TEXT` quyết định có nối thêm "tờ trình" sau nhãn; `getEformCurrentData` dùng `getFieldConfig` để duyệt field lồng nhóm | Một phần mới. Xung đột với "bảo mật trường thông tin lịch sử" (field-security) của v3.0.2 |
| G7 | Bỏ qua bước khi trùng người phê duyệt | Bug 111257 (`3f84ff74`,`2ca1f144` hadh 06-08), AFT "Mất bước khi trình phê duyệt" `d1018240` thetv 09-07, Task 116189 `bbdfd933` sonni 10-14, Bug 114517 `eb5d46cc` sonni 10-19 | xem mục B.2.2 | 111257 đổi `seen` thành mọi bước sau; sau đó AFT 114517 đảo lại: chỉ tính bước sau có tích `skipWhenDuplicate`; 116189 tách hàm ra `commons/misc/workflow-step.ts`; 114517 (commit Oct 19) còn xóa khối `wfStageEdit` + auto `setWfStageEdit(true)` trong RFADetail | **Vênh** (B.2.2). Duy nhất V4.PL.0 có bản fix 114517 |
| G8 | Ký số | Task 114305 (`ce97f9fd`,`51537d8b` longh 09-03/04), Bug 114257 (`bf4926ba` longh 09-08), "Keep division ở bước ký số" (`8634bdd1` thetv 09-05), Bug 119082 (`10b73787` tienpt 12-03) | | 114305: loại bước `needRepickApprover && needToReselectApprover` khỏi "tình trạng ký số" (DigitalSigningCard, StampCard, DigiSignStatusModal). 114257: `handleDigitalSignDone` reload danh sách theo màn hiện tại rồi đóng modal. 8634bdd1: nút Giữ nguyên quyết định không còn bị ẩn khi bước có ký nhúng (`showEmbeddedSignButton`) ở ActionBar + mobile ButtonAction. 119082: viết lại `show()` của `UpdatePositionDigitalSignModal` (session id chống race, đợi PDF tải xong, `isDocLoaded`, nút Ký bị disable tới khi tải xong, toast `load-pdf-sign-fail`) | Mới. `UpdatePositionDigitalSignModal` v3.0.2 đã đổi khác (LoadingSignVnpay, UpdatePositionDocumentSign local, sửa ảnh ký 117428). Git merge sạch nhưng cần test (B.3) |
| G9 | Thông báo khi Từ chối cho người đã/đang xử lý | (không số) | `2bb80913` FX\thetv 2026-10-06 | `notification.alertApprovedInAllStepsRejected` + checkbox "Gửi cho người phê duyệt đã xử lý" (dưới nhóm Rejected). BE `6f6eae3` (`getRejectPreviousApprovers`, `EmailTemplate.TASK_REJECT_PREVIOUS_APPROVERS`) | Bổ sung, không loại trừ với tính năng thông báo-từ-chối riêng của v3.0.2 (B.2.4) |
| G10 | Ẩn người duyệt/bước nếu không có task | Task 115777 | `12c9fbed` tienpt 2026-10-06 | `99.WorkflowStage.tsx`: tính `hiddenFlags` trước, thêm nhánh `hiddenApproved` (phiếu Approved ở round hiện tại), mũi tên chỉ vẽ nếu còn bước sau không bị ẩn | Mới, v3.0.2 không đụng file |
| G11 | Thiết lập quy trình: ẩn tab Thiết lập chung | Task 111625 | `7e7846be` hadh 2026-06-17 | App-setting `HIDE_WORKFLOW_GENERAL_TAB`, ẩn tab + bỏ load categories; tab mặc định "Flow" | Mới. Conflict logic với v3.0.2 (B.2.5) |
| G12 | Điều kiện/quy tắc workflow | Bug 110362 (`74bc76b4`), Bug 112629 (`0dca219d`) | hadh 05-16; sonni 07-20 | Phẳng hóa field lồng nhóm (`flattenFormFields`), dedupe field theo internal+displayName, `extractIds`, `NOT_CONTAIN` đổi sang `== false` + `and`, `evaluateRule` mặc định `false` | Phần lớn v3.0.2 đã có y hệt (cùng cherry-pick). Còn vênh `CONTAIN` and/or |
| G13 | Loại yêu cầu | Bug 111665 (`99bdf2fb`), 111667 (`f31d9248`), Bug 112993 (`6b9b09bb`) | Hoang Long 06-18; Phạm Trọng Tiến 07-30 | 111665: `onlySharedWith/disableWith/userGroupRequester/...` giữ giá trị cũ thay vì reset `[]` khi form không gửi; 111667: `PeoplePicker dataInit={[]}`; 112993: chặn trùng tên mẫu xuất (endpoint `check-exist-export-template-name`) | 112993 đã có y hệt v3.0.2. 111665/111667 mới (merge sạch) |
| G14 | Vặt: search, import, tài liệu mẫu, báo cáo, dashboard, i18n, Excel | 111620 (`fa90858f`), 113635 (`b35f828c`), 111036 (`88dbe627`), 111187 (`ca7eca7d`), KPI title (`c848b4af`), 114791 (`cf5b3cf7`), 116229 (`9c9a57d0`), 115392 (`6fd855fc`) | hadh, Hà, tienpt, thetv, longh, sonni | Chống race ở SearchList, giữ `keyword` khi reset filter, import tham chiếu nhận header "Loại/Tiêu đề", bắt buộc tên file tài liệu mẫu, sửa tiêu đề báo cáo KPI, dịch nhãn donut dashboard, `{ns}` cho nhãn "Tìm kiếm" ở filter todo, thêm cột ngày (from_date/to_date/from_time/to_time) + format đúng khi xuất Excel danh sách | 111620, 113635, 111187, 114791 đã có ở v3.0.2; 111036 v3.0.2 sửa theo cách khác (mapping `headerKeys`); còn lại mới |
| G15 | Mobile app promotion | Task 119011 | `cfcf000b`, `90e790ca`, `b88227ff` longh 2026-12-14 | `App.tsx`: mount `<MobileAppPromotion isMobileBuild isOfficeAddin fallbackLogoUrl>`; bump core 2.4.20. BE `faeb80b` (APP_LINK_BASE_URL) | Mới, phụ thuộc core 2.4.20 và app-setting `MOBILE_APP_PROMOTION` |
| G16 | Hạ tầng/pipeline/env V4.PL.0 | | `71ad621c` MinhHieu 07-08; `9ffe2be8` hadh 07-20; TanDN `c5cfb6c3`,`dbb4b082`,`d74b927d` | Pipeline phulongsit đổi template sang `80.template`, thêm `docker-compose.phulongsit.yml`, đổi env phulongsit/phulonguat, `build:phulong*` đổi `build:rfa` -> `buildonprem`; pipeline claude đổi sang clone script từ repo `ngo-claude-review`, xóa `scripts/claude_pr_review.py` | pipeline claude đã giống y v3.0.2 |
| G17 | Chỉ bump version / plan | | 23149d74, ef4b7eeb, ce70dcc5, d3e7af7f, 725c87c7, f867895f, c008e523, 4640fbce, daef32cb, 72972fed, 3ec40436, f876eb18, 2822c214 (119058); `54a06ad4` (116901 chỉ thêm `.plans`) | `@ngo/core` 2.1.92 -> 2.4.20; `01.libs/01.rfa` 0.0.84 -> 0.0.85 | Cần quyết định version (D.1) |
| G18 | Bot | `[DOCS-SYNC]` ~20 commit | AI Docs-Sync Bot | Cập nhật README/CLAUDE.md. Không ảnh hưởng chạy | Bỏ qua |

---------------------------------------------------------------------------

## B. THEO CODE

### B.1 TÍNH NĂNG V4.PL.0 THÊM, merge sạch (nên lấy)

| Tính năng | File chính | Ghi chú / hợp đồng BE |
|---|---|---|
| Trạng thái VI/EN (phần merge sạch) | `commons/constants/index.tsx:701 getCustomStatusText`; request.ts, WorkflowConfig.ts, IJsonWorkflowConfig.ts, WorkflowStepConfig.ts, các list/report/export | BE V4.PL.0 đã lưu `customStatusEn` (24 file). BE v3.0.2 chưa -> cần merge BE |
| Export eForm khi duyệt chọn mẫu | `03.2.WorkflowConfigStepSetting.tsx` (+140 dòng), `01.WorkflowConfig.tsx`, WorkflowStepConfig | BE `workflow-approve.service.ts` dùng `step.exportTemplates` (V4.PL.0). BE v3.0.2 chưa có `exportTemplates` ở step |
| Watermark approver step | `02.WorkflowConfigStep.tsx`, `03.2...StepSetting.tsx` | BE V4.PL.0 (3 file). v3.0.2 chưa |
| Ẩn bước khi in lịch sử duyệt | `request-service.ts` (`isStepHiddenFromApprovalHistory`), step setting, `RFATabHistoryDetail` | BE V4.PL.0 (4 file) |
| Default value theo bước | `FormGenerators.tsx`, `RFADetail`, `RFAMobileDetail` | Cần core 2.4.20 + BE reset (`reset-eform-field`) |
| 115777 ẩn bước hiện/ẩn khi Approved | `99.WorkflowStage.tsx` | FE thuần |
| Ký số: 114305, 114257, keep-decision, 119082 | DigitalSigningCard, StampCard, DigiSignStatusModal, ActionBar, ButtonAction, UpdatePositionDigitalSignModal | FE thuần; xem B.3 để test |
| Request type 111665/111667 | `01.RequestTypeDetail.tsx`, `04.PermissionTab.tsx` | FE thuần |
| Import tham chiếu header tiếng Việt | `04.ReferenceImportExcelModal.tsx` | v3.0.2 đã sửa bằng `headerKeys` nên nhánh V4.PL.0 gần như dư, vô hại |
| Export Excel list: cột ngày + định dạng (115392) | `02.rfa-listing/04.ExportExcelButton.tsx` | FE thuần |
| MobileAppPromotion | `App.tsx:63-67` | Cần core 2.4.20 + app-setting `MOBILE_APP_PROMOTION` |
| Mẫu xuất trùng tên | đã có ở v3.0.2 (không đổi) | BE endpoint có ở cả hai |

### B.2 TÍNH NĂNG BỊ VÊNH (conflict + logic ngầm)

#### B.2.1 Bảng 19 file conflict (git merge-tree)

| # | File | Vùng conflict | V4.PL.0 làm gì | v3.0.2 làm gì | Loại trừ? | Đề xuất giải | Rủi ro |
|---|---|---|---|---|---|---|---|
| 1 | `01.libs/01.rfa/package.json` | `version` | 0.0.85 | 0.0.99 | Có (số) | Lấy v3.0.2 (0.0.99), nên bump lên 0.0.100 để đánh dấu có V4.PL.0 | Thấp |
| 2 | `package.json` (root) | `@ngo/core` | 2.4.20 | 2.4.19 | Có (số) | Lấy phiên bản core sau khi merge core V4.PL.0 vào core v3.0.2 (số mới, vd 2.4.21). KHÔNG hạ về 2.4.19 vì mất `setDefaultValueIfEmpty/MobileAppPromotion` | Cao nếu quên: build vẫn qua nhưng runtime lỗi `eFormRef.current?.setDefaultValueIfEmpty is not a function` hoặc không có popup mobile |
| 3 | `yarn.lock` | entry `@ngo/core` | npm:2.4.20 | npm:2.4.19 | Có | Lấy yarn.lock v3.0.2, sửa entry core theo số mới, chạy `yarn install` để sinh checksum. Không tự tay ghép | Thấp |
| 4 | `02.apps/01.main/package.json` | script build | `build:phulongsit/uat` dùng `buildonprem` | giữ `build:rfa`, thêm `build:picouat` | Một phần | Gộp: giữ `build:picouat` của v3.0.2 + dòng `buildonprem` của V4.PL.0 cho phulongsit/phulonguat (khớp docker/pipeline V4.PL.0) | Thấp. Pipeline V4.PL.0 phụ thuộc `buildonprem` (đổi tên index.html -> rfa.aspx khác nhau, xem D.4) |
| 5 | `commons/constants/index.tsx` | enum `AppSettingCodeRFA` cuối file | thêm `HIDE_WORKFLOW_GENERAL_TAB`, `ENABLE_ACTIVITY_REQUEST_TEXT` | thêm `VNPAY_SIGN_COUNTDOWN`, `HIDDEN_DETAIL_ERROR_MESSAGE`, `HIDDEN_CONFIG_POSITION_REQUESTER`, `HIDE_DASHBOARD_UPCOMING_BOX`, `IT_TICKET_CATEGORY_IDS`, `WARN_UNSAVED_WORKFLOW_CHANGES` | Không | Gộp cả hai (giữ nguyên `}` đóng enum và `TYPE_REFDATA` của v3.0.2) | Thấp |
| 6 | `commons/services/activity-log/activity-log.service.ts` | `mainDocuments/attachments` | `isArray(x)?x:[]` rồi map name | `resolveList` xử lý cả plain array và `{displayName,value:[...]}` | Cùng ý, v3.0.2 là tập cha | Lấy v3.0.2 | Thấp |
| 7 | `pages/.../00.RFADetail.tsx` | 4 vùng | (a) deps `[dataStore,getExpr,getFieldConfig,selectedEformConfig]`; (b) xóa hàm `removeDuplicateSteps` nội bộ, import từ `@rfa/misc/workflow-step`; (c) `wfSettingResult` luôn chạy `filterWorkflowSteps` kể cả khi lấy từ `wfDetailRef`; (d) xóa khối `else if (wfStageEdit)` | (a) deps `[selectedEformConfig, viewerDataStore]` (dùng `viewerDataStore` thay `dataStore`); (b) sửa hàm nội bộ (`approvers.length>0`); (c) giữ cũ; (d) khối `else if (wfStageEdit)` thêm prop `isRequesterChanged`, `onUserWfChange` | (a) không; (b) có (cùng hàm, khác công thức `seen`); (c) không; (d) có | (a) `[getFieldConfig, selectedEformConfig, viewerDataStore]` (v3.0.2 đã có `getFieldConfig` ở dòng ~1451); (b) xem B.2.2: xóa bản nội bộ, dùng module chung, sửa công thức thống nhất; (c) lấy V4.PL.0 (an toàn hơn, vì luôn lọc bước); (d) quyết định D.2; đề xuất giữ khối v3.0.2 NHƯNG phải hoàn nguyên TAY 3 hunk sạch (H1 điều kiện ~4492, H2 `canEditStage`/`setWfStageEdit(true)` ~4480 và ~350, H3 prop `isDraftRound` ~4575), xem B.2.3, nếu không khối sẽ thành code chết | (b)(d) CAO. Nếu giải sai sẽ khai báo trùng `removeDuplicateSteps` (lỗi compile) hoặc hỏng luồng sửa quy trình sau Trả lại |
| 8 | `03.ModalTitle.tsx` | import | thêm `getCustomStatusText` | thêm `AppSettingCodeRFA` | Không | Gộp import cả hai | Thấp |
| 9 | `07.rfa-history-tab/RFATabHistoryDetail.tsx` | import, signature component, 2 chỗ render nhãn | `useTranslation` lấy `i18n`, `enableActivityRequestText`, `getActivityLabel()` (nhãn EN, ẩn bước theo `hideStepWhenPrintApprovalHistory`, `RESET_EFORM_FIELD`) | thêm prop `eformFieldConfigs`, `viewerDataStore`, `fieldSecurityMap`, `ACTIVITY_DEFAULT_LABEL` (`'handover-request'`) | Không (chức năng khác nhau) | Gộp: giữ prop + `fieldSecurityMap` của v3.0.2, dùng `getActivityLabel` của V4.PL.0 nhưng sửa fallback thành `t(key, ACTIVITY_DEFAULT_LABEL[a.action] \|\| a.action)`; truyền `fieldSecurityMap`, `viewerDataStore` xuống `ActivityUpdateDetail` | Trung bình. Nếu dùng nguyên `getActivityLabel` của V4.PL.0 thì log `handover-request` hiện sai nhãn |
| 10 | `01.ActivityRFADetail.tsx` | trong `.map(property)` | `if (technicalFields.includes(property)) return <Fragment/>` | `if (isMainForm && !isFieldVisibleForViewer(...)) return <Fragment/>` | Không | Giữ cả hai `if` liên tiếp | Thấp. Phần V4.PL.0 khác (user type) merge sạch |
| 11 | `06.report/06.../ArisingTypeReport.tsx` | import + khối export | V4.PL.0 dựng Excel ở client với `getCustomStatusText` | v3.0.2 gọi `reportService.exportRequestTypeReport(...)` (BE async, có `listI18n`) | Có | Lấy v3.0.2 (xóa khối client của V4.PL.0 và import thừa). Muốn có trạng thái EN trong file Excel thì phải xử lý ở BE (BE V4.PL.0 đã thêm `customStatusEn` vào report service) | Trung bình: đảm bảo BE v3.0.2 + V4.PL.0 gộp hỗ trợ EN trong report |
| 12 | `RFAAraisingReport.tsx` | import + khối export | như trên | `reportService.exportArisingReport(...)` | Có | Lấy v3.0.2, giữ `getCustomStatusText` cho phần render lưới (đã merge sạch), bỏ import `renderStatusRFA` nếu không còn dùng | Thấp |
| 13 | `13.rfa-control/01.FaControlSheet.tsx` | import + khối export | client export | `reportService.exportFaControlSheet(...)` | Có | Lấy v3.0.2, giữ `getCustomStatusText` ở lưới | Thấp |
| 14 | `03.report/ReportWrapper.tsx` | import icon | sắp lại import + sửa chính tả tiêu đề KPI ("công công" -> "công") | thêm `IconITTicketReport` | Không | Gộp: có `IconITTicketReport`, giữ thứ tự import V4.PL.0 | Thấp |
| 15 | `02.WorkflowTemplateDetail.tsx` | 4 vùng | `hideGeneralTab` (ẩn tab + bỏ load categories), `customStatusEn`, `alertApprovedInAllStepsRejected` | viết lại `handleOk` (danh sách lỗi `listErrorFields`, `showDetailFieldError`), thêm thông báo từ chối theo bước (`allowNotifyApproverWhenStepRejected`, `stepsRejectedForNotifyApprover`, `stepsReceiveNotifyWhenRejected`) và banner lỗi trong tab General | Không (cùng file, khác chức năng) nhưng banner lỗi nằm trong tab General | Lấy khung v3.0.2 rồi gắn lại 3 thứ của V4.PL.0: `customStatusEn` (load + save), `alertApprovedInAllStepsRejected` (state, load, save, deps), `hideGeneralTab` (ẩn tab, bỏ load categories). Gắn `setAllowNotifyApproverWhenStepRejected(...)` + `setAllCats` song song, không bỏ cái nào. Đặt banner `showDetailFieldError` ra ngoài tab General (hoặc trong cả hai tab) khi `hideGeneralTab` | Cao nếu gộp tay sai: cả hai khối `jsonSetting.notification` phải cùng có cả 2 nhóm field; thiếu một nhóm là mất cấu hình khi lưu |
| 16 | `01.RequestTypeDetail.tsx` | import, format | prettier | `RfaOtherStep` import, cùng nội dung `validateExportTemplateNames` | Không | Lấy v3.0.2 | Thấp |
| 17 | `00.condition/ConditionCard.tsx` | reduce field | chỉ format (cùng logic dedupeKey) | cùng logic, khác thụt lề | Không | Lấy v3.0.2 | Thấp |
| 18 | `00.condition/condition-func.ts` | import, helper, `CONTAIN` | `flattenFormFields` (v3.0.2 cũng có), `CONTAIN` multi people dùng `and` (tất cả) | thêm `resolveClauseFieldConfig`, `CALCULATOR_TYPES`, `validateClauses`; `CONTAIN` đổi sang `or` (bất kỳ) ở mọi nơi | Có ở `CONTAIN` | Lấy v3.0.2 hoàn toàn (import có `I18N_NS`, `StatusMessage`; `CONTAIN` = `or`). Quyết định nghiệp vụ D.3 | Trung bình: quy tắc đã cấu hình theo "chứa tất cả" ở Phú Long sẽ đổi nghĩa |
| 19 | `13.StepJumpRule/StepJumpRuleDetail.tsx` | `onSave` | `customStatus: formValues.customStatus`, `customStatusEn` | `customStatus: formValues.customStatus?.trim() \|\| undefined` | Không | Gộp: `customStatus: ...?.trim() \|\| undefined`, `customStatusEn: formValues.customStatusEn?.trim() \|\| undefined` | Thấp |

#### B.2.2 Dedupe "Bỏ qua nếu trùng người phê duyệt bước sau" (HIGH)

| | `seen` (tập approver đã thấy ở các bước SAU) | Điều kiện `approvers.length>0` |
|---|---|---|
| merge-base `a7f903a` (`workflow-rule-service.ts:856`, RFADetail) | chỉ bước sau có tích `skipWhenDuplicate` | không |
| v3.0.2 (`RFADetail.tsx`, `workflow-rule-service.ts:1282`) | MỌI bước sau (111257) | có ở RFADetail (112612 `85a686aa`) |
| V4.PL.0 (`commons/misc/workflow-step.ts`, mới) | chỉ bước sau có tích `skipWhenDuplicate` (114517, đọc `.plans/114517-...md`) | có |
| Kết quả merge nếu không can thiệp | `misc/workflow-step.ts` = công thức V4.PL.0; `workflow-rule-service.ts` = công thức v3.0.2 (V4.PL.0 net không đổi file này, vì 111257 rồi `d1018240` đảo lại, nên git coi như không đổi) | |

Hậu quả logic ngầm: hai bản (FE lúc Submit trong RFADetail, và `getWfSettingByWfRuleBase` trong service) cho kết quả khác nhau. Case lỗi của 114517: B1..B3 tích, B4 không tích, cùng người. Bản v3.0.2 xóa luôn B3. Plan 114517 của V4.PL.0 nói rõ phải sửa CẢ HAI nơi, nhưng trong V4.PL.0 nơi thứ hai chỉ "sửa về như base", nên khi merge vào v3.0.2 sẽ lọt.
Đề xuất: dùng một hàm duy nhất `misc/workflow-step.ts` (công thức V4.PL.0), và sửa `workflow-rule-service.ts` về `acc.filter((s) => s.skipWhenDuplicate)` (hoặc cho service gọi hàm chung). Xóa bản nội bộ trong RFADetail. Nhớ giữ `approvers.length > 0`. Cần BA/QA xác nhận công thức nào đúng nghiệp vụ (D.1).

#### B.2.3 Khối `wfStageEdit` trong `RFADetail` (HIGH, chưa xác minh động cơ)

Commit `eb5d46cc` (114517) ngoài việc dùng hàm dedupe còn: (1) xóa `useMemo canEditStage` cấp component; (2) xóa `if (canEditStage) setWfStageEdit(true)` ở render `renderWFTab`; (3) gộp điều kiện `!wfData?.workflow || !!wfStageEdit` để render thẳng `WorkflowDetail` (bỏ `WorkflowStage` + `draftRoundRender`); (4) xóa prop `isDraftRound={curRFA?.status === RfaStatus.Returned}` ở `WorkflowStage` nhánh thường. Nội dung plan 114517 chỉ nói về dedupe, không giải thích 4 thay đổi này nên không xác minh được ý đồ (có thể AFT dọn cùng lúc).
v3.0.2 vẫn duy trì khối này (thêm `isRequesterChanged`, `onUserWfChange`).
Tác động nếu giữ bản V4.PL.0: phiếu bị Trả lại mà người dùng có quyền `runningEditWfAfterReturn` sẽ không còn thấy lịch sử các round kèm vòng nháp (mất `draftRoundRender`), `WorkflowStage` không còn biết `isDraftRound`.
Đề xuất: giữ nguyên bản v3.0.2 cho cả 4 điểm (hoàn nguyên phần V4.PL.0 ở những chỗ này), chỉ lấy dedupe. Hỏi lại tác giả sonni/AFT nếu muốn giữ. (D.2)

CẢNH BÁO KỸ THUẬT (đã soi cây merge-tree `8a01d097`): chỉ 1 trong 4 thay đổi nằm trong vùng conflict (khối `else if (wfStageEdit)`). 3 thay đổi còn lại MERGE IM LẶNG, nên nếu chỉ "giữ khối v3.0.2" khi giải conflict thì khối đó thành CODE CHẾT (dòng 4492 `if (!wfData?.workflow || !!wfStageEdit)` đã bắt hết trường hợp `wfStageEdit` trước dòng 4516 `else if (wfStageEdit)`). Phải hoàn nguyên TAY cả 3 hunk sạch sau (số dòng theo file `00.RFADetail.tsx` trong cây merge):
- H1: điều kiện dòng ~4492 phải về `if (!wfData?.workflow)` (bỏ `|| !!wfStageEdit`).
- H2: khôi phục `if (canEditStage) setWfStageEdit(true)` quanh dòng ~4480 (cạnh khai báo `canEditStage` ở 4480) và khôi phục `useMemo canEditStage` cấp component (vùng ~350, hiện không còn; xác nhận lại bằng diff của `eb5d46cc`).
- H3: khôi phục prop `isDraftRound={curRFA?.status === RfaStatus.Returned}` ở `WorkflowStage` nhánh thường (~4575; hiện chỉ còn `isDraftRound` ở dòng 4542 trong khối `else if`).
Cách an toàn nhất: `git checkout`-tương đương lấy nguyên đoạn `renderWFTab` của v3.0.2 rồi chỉ chèn lại thay đổi V4.PL.0 không liên quan (dedupe import).

#### B.2.4 Thông báo khi Từ chối: hai tính năng song song, không loại trừ

V4.PL.0: `alertApprovedInAllStepsRejected` (gửi cho người đã/đang xử lý; BE `getRejectPreviousApprovers`, template `TASK_REJECT_PREVIOUS_APPROVERS`).
v3.0.2: `allowNotifyApproverWhenStepRejected` + `stepsRejectedForNotifyApprover` + `stepsReceiveNotifyWhenRejected` (chọn bước từ chối và bước nhận).
Hai key khác nhau, có thể bật cùng lúc, có thể người nhận bị gửi trùng 2 email. Đề xuất: gộp cả hai (FE hiển thị cả hai, BE gộp cả hai nhánh trong `workflow-sendemail.service.ts`). Cần đảm bảo template mail mới `TASK_REJECT_PREVIOUS_APPROVERS` được seed (xem mục C).

#### B.2.5 Ẩn tab "Thiết lập chung" (111625) với banner lỗi của v3.0.2

v3.0.2 đưa danh sách lỗi (`listErrorFields`, ví dụ "Tiêu đề: Bắt buộc nhập") vào tab General. Khi `HIDE_WORKFLOW_GENERAL_TAB=true` banner không thấy được, `handleOk` vẫn chặn lưu mà người dùng không biết lý do. Cần đặt banner ở nơi luôn hiển thị.

#### B.2.6 Report export Excel (client vs server)

v3.0.2 chuyển 3 báo cáo (ArisingType, RFAArising, FaControl) sang export async phía BE; V4.PL.0 vẫn client-side và chỉ thay `customStatus` bằng `getCustomStatusText`. Đề xuất theo v3.0.2. Mọi báo cáo mà v3.0.2 đã chuyển sang BE cần BE lấy `customStatusEn` (BE V4.PL.0 đã có ở `fa-control-sheet`, `request-status-report`, `rfa-control-sheet`, `rfc-control-sheet`; chưa xác minh với 2 báo cáo Arising mới của v3.0.2).

#### B.2.7 Logic ngầm: file merge sạch nhưng cùng chức năng (đã soi cây merge)

| Vấn đề | Vị trí (cây merge) | Chi tiết | Đề xuất |
|---|---|---|---|
| `customStatusEn` sót | `02.rfa-listing/01.RFAList.tsx:2051` (cột `requestStatus` mới của v3.0.2) | còn `customStatus={record.customStatus}` | đổi `getCustomStatusText(record)` |
| | `02.rfa-listing/04.ExportExcelButton.tsx:329` (cột `requestStatus` xuất Excel) | còn `item.customStatus \|\| item.status` | đổi `getCustomStatusText(item) \|\| item.status` |
| | `03.report/15.it-ticket/01.ITTicketReport.tsx:240,309` (v3.0.2) | còn raw `customStatus` | đổi |
| | `06.setting/17.handover/04.TabHandoverInformation.tsx:121` (v3.0.2) | còn raw | đổi |
| Quét rộng hơn (cây merge, `01.libs/01.rfa/src/commons` + `02.apps/01.main/src`) | `RFAStatus.Render.tsx:52-54` (`title = customStatus`, nhận prop `customStatus` từ nơi gọi), `WorkflowActionModal.tsx:1368` và `ModalCarPicker.tsx:145` (so sánh với trạng thái đặt xe, là logic nghiệp vụ nên KHÔNG đổi sang EN), `RequestCustomStatusCondition.ts:38` (điều kiện quy trình so khớp giá trị VI, KHÔNG đổi). Phần còn lại là định nghĩa kiểu/DTO. `RFA.tsx` và `02.apps/01.main/src`: không có chỗ dùng raw | Chỉ `RFAStatus.Render` phụ thuộc nơi gọi truyền `getCustomStatusText(...)` (đã có ở RFAList sau khi sửa dòng 2051) |
| Quy trình `removeDuplicateSteps` | RFADetail import `@rfa/misc/workflow-step` (V4.PL.0) + khai báo nội bộ (v3.0.2) | cùng tên, trùng khai báo nếu không xóa một | xóa bản nội bộ (B.2.2) |
| Ký số | `UpdatePositionDigitalSignModal.tsx` (sạch) | V4.PL.0 rewrite `show()` (đợi tải PDF, `getSignedPdfs/getNotSignedPdfs/loadData` của ref). v3.0.2 thay `UpdatePositionDocumentSign` của core bằng bản local `08.digital-sign/UpdatePositionDocumentSign.tsx` (ref có cùng 4 hàm, đã xác minh bằng grep) và thay UI VNPAY bằng `LoadingSignVnpay` | Rủi ro CAO, phải test chạy thật (D.13). Kết quả đọc tĩnh: V4.PL.0 `show()` (`UpdatePositionDigitalSignModal.tsx:242-340`) coi `firstDownloadStarted=false` là thất bại, hiện toast `load-pdf-sign-fail` và return. Trong bản local của v3.0.2 `pdf.download()` chỉ nằm ở `loadDoc` (`UpdatePositionDocumentSign.tsx:416-418`), `loadDoc` chỉ được gọi từ (1) `loadPos` dòng 960 và (2) onClick chọn tài liệu dòng 1163. `loadData` = `fetchData` (dòng 1070-1071) gọi `await loadPos(...)` nhưng `loadPos` (dòng 894-) là hàm KHÔNG async, chạy IIFE không được await, và đọc `docs` là PROP (dòng 76, 898, 959) lấy từ closure của lần render trước. `show()` gọi `setPdfs(docs)` rồi gọi ngay `documentSignRef.current.loadData()` nên ref có thể vẫn giữ closure cũ với `docs=[]`: khi đó `docs.length` = 0, `loadDoc` không chạy, `firstDownloadStarted` = false, toast lỗi và CHẶN KÝ ở mọi lần mở. Bản v3.0.2 gốc cũng gọi `loadData()` ngay sau `setPdfs` (dòng 285-291) nhưng không có guard nên lỗi stale không lộ ra. Kết luận: khả năng cao V4.PL.0 119082 + `UpdatePositionDocumentSign` local của v3.0.2 gây chặn ký; chưa chạy thật nên ghi "chưa kiểm chứng động". Cách xử lý đề xuất: bỏ điều kiện `firstDownloadStarted` (chỉ dựa vào vòng chờ `getSignedPdfs+getNotSignedPdfs >= pdfFiles.length` đã có) hoặc chờ 1 tick render trước `loadData()` |
| History tab | `ActivityUpdateDetail` | filter `hideStepWhenPrintApprovalHistory` (V4.PL.0) áp trước khi áp bảo mật trường (v3.0.2), độc lập | OK |
| `workflow-rule-service.ts` | v3.0.2 rewrite 1126 dòng, V4.PL.0 net không đổi | xem B.2.2 | sửa công thức `seen` |

### B.3 V4.PL.0 "BỚT"/LỆCH so với v3.0.2

- `git diff --diff-filter=D origin/v3.0.2...origin/V4.PL.0` chỉ có 1 file V4.PL.0 cố ý xóa: `scripts/claude_pr_review.py` (V4.PL.0 chuyển script review sang repo `ngo-claude-review`, pipeline clone về). v3.0.2 vẫn còn file này nhưng pipeline claude v3.0.2 đã giống hệt V4.PL.0 (không còn gọi file đó). Đề xuất: xóa file như V4.PL.0 (dọn rác).
- Mọi thứ khác "thiếu" ở V4.PL.0 đều do V4.PL.0 tách nhánh cũ hơn (không phải xóa cố ý). Không có file bị đổi tên (`-M` không phát hiện). Các thứ v3.0.2 có mà V4.PL.0 không có (merge sẽ tự thêm, không phải làm gì, chỉ cần biết):
  - `pages/01.rfa/01.rfa-detail/07.rfa-history-tab/field-security.ts` (bảo mật trường trong lịch sử), `commons/services/workflow-permission/03.permissions/06.SysAdminPermissionOverride.ts`.
  - Báo cáo IT Ticket (`pages/03.report/15.it-ticket/*`), tab bàn giao (`17.handover/07,08,09`), `UpdatePositionDocumentSign.tsx` (1477 dòng) + `09.LoadingSignVnpay.tsx`, `digi-sign-account-image-service.ts`, `12.signature/signature-save.ts`, `share-log-utils.ts`, `99.rfa-title-helpers.ts`.
  - `02.apps/01.main/src/app/mount.tsx` + `index.tsx` viết lại (+173), `vite.config.ts` (+54), `RFA.tsx` (+361, route/menu), `Dashboard.tsx` (+264).
  - env `dojisit`, `picouat`, `demov4-en`; pipeline `54/55.template`, `pico-uat`, `demov4-en`, `azurek8s-onprem.55`; docker `sunsit`, `demov4-en`.
  - `workflow-rule-service.ts` rewrite lớn.
- Chỗ V4.PL.0 còn thiếu so với v3.0.2 ở cùng chức năng (cần áp thêm khi merge): xem B.2.7 (`customStatusEn` sót).

### B.4 Đối chiếu API/hợp đồng với backend-rfa (V4.PL.0 và v3.0.2)

| FE (V4.PL.0) gọi/đọc | BE V4.PL.0 | BE v3.0.2 | Kết luận |
|---|---|---|---|
| `POST request-type/check-exist-export-template-name` | có | có | khớp |
| `RequestEntity.customStatusEn`, `workflow.config.customStatusEn`, `stepJumpSetting.statusEn_*`, `StepJumpRule.customStatusEn` | có (24 file, README #116217) | chỉ projection ở `hand-over.service.ts:433` | cần merge BE V4.PL.0 |
| `step.hideStepWhenPrintApprovalHistory` | có (4 file) | không | cần merge BE |
| `step.isWatermarkApproverStep` | có (3 file) | không | cần merge BE |
| `step.exportTemplates` (+ `autoAddFileExportEformWhenApproval`) | có | `exportTemplates` chỉ ở request-type (6 file), không ở step | cần merge BE |
| `notification.alertApprovedInAllStepsRejected` | có (`WorkflowConfig.ts:42`, `workflow-sendemail.service.ts:489`) | không (v3.0.2 có bộ 3 field khác) | cần gộp BE |
| Activity `reset-eform-field` | có | không | FE chỉ để ẩn; cần nếu merge BE |
| `FieldConfig.defaultValueInstep`, `toStepUuid` (eForm) | BE dùng `toStepUuid` (1 file) | không | cần core + BE |
| App-setting `MOBILE_APP_PROMOTION`, `APP_LINK_BASE_URL` | có (BE+core) | không | cần seed |
| `HIDE_WORKFLOW_GENERAL_TAB`, `ENABLE_ACTIVITY_REQUEST_TEXT` | không có trong BE cả hai nhánh (FE đọc qua `settings.getSettingAsBoolean`) | không | chỉ cần tạo bản ghi AppSetting; không cần code BE (chưa xác minh danh sách "public settings" trả về FE) |
| Task 116901 (auto approve nếu trùng người trình) | BE `f48eaf0` | không | FE không đổi (chỉ `.plans`) |

---------------------------------------------------------------------------

## C. SETTING/CONFIG CẦN CÓ

| Loại | Mục | Nguồn (file:dòng, nhánh V4.PL.0) | Ghi chú |
|---|---|---|---|
| App-setting (đọc từ API) | `HIDE_WORKFLOW_GENERAL_TAB` | `commons/constants/index.tsx:1216`; dùng `06.setting/02.workflow/02.WorkflowTemplateDetail.tsx:105` | mặc định rỗng = hiện tab. Bật cho V4.PL.0 nếu muốn ẩn |
| | `ENABLE_ACTIVITY_REQUEST_TEXT` | `constants/index.tsx:1217`; dùng `07.rfa-history-tab/RFATabHistoryDetail.tsx:30` | mặc định tắt = nhãn hoạt động KHÔNG nối "tờ trình" (HÀNH VI ĐỔI so với v3.0.2 vốn luôn nối). V4.PL.0 cần bật nếu muốn giữ chữ "tờ trình" |
| | `MOBILE_APP_PROMOTION` (JSON cấu hình popup/banner) | core `src/contexts/prepare/prepare-settings.ts`, `src/constants/index.tsx` ("mobileAppPromotion" namespace i18n) | cần seed; BE `MOBILE_APP_PROMOTION` ở `consts` |
| | `APP_LINK_BASE_URL` | core prepare-settings; BE `APPSETTINGS_CODE.APP_LINK_BASE_URL`, `buildRfaEmailLink` | link trong email |
| | `VNPAY_SIGN_COUNTDOWN` (v3.0.2) | `constants/index.tsx` v3.0.2 | liên quan UI VNPAY khi gộp với 119082 |
| Biến môi trường FE (Vite) | phulongsit prod: `VITE_BACKEND_API_CORE/_API/_RFA/_DMS/_AM/_PM/_TVTL/_TVTLTT=https://phulong.sharepoint.net.vn/api`, `VITE_REDIRECT_URL=.../web/rfa/rfa.aspx`, `VITE_NO_PREPARE_SP=YES`, `VITE_SITE_URL=https://1work.sharepoint.com/sites/phulongsit`, `VITE_URL_PDF_WORKER_FILE = https://phulong.sharepoint.net.vn/web/rfa`, `VITE_IS_COMMON=YES` | `02.apps/01.main/env/phulongsit/.env.production:1-17` | `vite.config.ts` v3.0.2 có Joi schema chấp nhận các biến này (`VITE_NO_PREPARE_SP`, `VITE_IS_COMMON`, `VITE_BACKEND_API_PM`). V4.PL.0 ĐÃ BỎ `VITE_USE_CUSTOM_PDF_VIEWER="YES"` (cả phulongsit và phulonguat); cần xác nhận cố ý, vì sẽ đổi trình xem PDF mặc định |
| | phulonguat prod: host `https://eoffice-uat.phulong.com/api`, `/web/rfa`, tenant `diaocphulong`; thêm PM, IS_COMMON; bỏ `VITE_USE_CUSTOM_PDF_VIEWER` | `env/phulonguat/.env.production:1-17` | |
| | phulongsit dev: `VITE_BACKEND_API_CORE` trỏ `https://phulong.sharepoint.net.vn/api` còn các API khác localhost | `env/phulongsit/.env.development:2` | chỉ dev, nên rà |
| | `VITE_FX_MOBILE`, `VITE_FX_OFFICE_ADDIN` (cho MobileAppPromotion) | `02.apps/01.main/src/app/misc/config.ts:21-22`, `App.tsx:64-65` | `vite.config.ts` Joi chỉ liệt kê `VITE_FX_OFFICE_ADDIN` (chưa xác minh `VITE_FX_MOBILE` có bị Joi chặn khi đặt trong env) |
| package.json | `@ngo/core` 2.4.20 (V4.PL.0) vs 2.4.19 (v3.0.2) | `package.json:161` (V4.PL.0), root devDependencies | cần số phiên bản core đã merge |
| | `@ngo/rfa` lib version | `01.libs/01.rfa/package.json:4` | 0.0.85 (V4.PL.0) vs 0.0.99 (v3.0.2) |
| | script build | `02.apps/01.main/package.json:26-27` | V4.PL.0 đổi sang `buildonprem` |
| | v3.0.2 thêm `virtualizedtableforantd4`, `vite-plugin-compression`, script `dojisit` | `package.json` v3.0.2 | merge sạch (V4.PL.0 không đụng) |
| Pipeline/Docker | `azure-pipelines.phulongsit.yml`: `pool: Eoffice56`, `template: azure-pipelines.80.template.yml`, `buildCommand: build:phulongsit`, `deploy_sit: true`, `tag: phulongsit` (v3.0.2 dùng `template.v4`, `secretPath`) | `.azure-pipelines/azure-pipelines.phulongsit.yml` | template 80 có ở v3.0.2 (đã xác minh tham số `client, buildCommand, deploy_sit, tag`) |
| | `docker-compose.phulongsit.yml` mới: image `registry.fanxipan.net/eofficev4/fe-rfa-web:phulongsit`, router `phulong.sharepoint.net.vn` + `PathPrefix(/web/rfa)`, port 26292 | `.docker/docker-compose.phulongsit.yml` | các compose khác của v3.0.2 (sunsit, thadicosit) còn có router cache `Cache-Control`; V4.PL.0 thì không |
| | `azure-pipelines.claude.yml`: đang chứa `ANTHROPIC_API_KEY` dạng chuỗi trần (dòng 52; có cả ở v3.0.2) và biến group `AI-Implement` | `.azure-pipelines/azure-pipelines.claude.yml:52` | KHUYẾN NGHỊ: chuyển sang variable group, thu hồi key (không ghi key vào báo cáo) |
| i18n | Key mới (lưu trong DB, không có file locale trong repo): `rfa-setting-custom-status-en`, `-custom-status-en-placeholder`, `-request-status-en`, `-alert-all-approver-step`, `-export-templates`, `-export-templates-placeholder`, `-export-template-type-portrait/landscape`, `-export-template-duplicate-name-title/-content`, `-export-template-check-duplicate-name-error`, `-hide-step-print-approval-history`, `-watermark-approver-step`, `-close`; `rfa-detail-file-name-required`, `-load-pdf-sign-fail`, `-activity-request`; `rfa-sidebar-dashboard-chart-label-*` (đã có ở v3.0.2); namespace `mobileAppPromotion` (core) | các file đã nêu trong mục A | các key đều có default tiếng Việt trong code; cần seed bản EN để hiển thị đúng |
| Route/menu/permission | V4.PL.0 không đổi route, menu, permission FE. Permission step mới là cờ trong cấu hình bước (`hideStepWhenPrintApprovalHistory`, `isWatermarkApproverStep`) | `RFA.tsx` chỉ v3.0.2 đổi | không phải làm gì |
| Email template | `EmailTemplate.TASK_REJECT_PREVIOUS_APPROVERS` (BE) | BE `consts/index.ts:902` (README V4.PL.0) | cần seed template khi bật `alertApprovedInAllStepsRejected` |

### C.1 Phụ thuộc `@ngo/core` 2.4.20 (V4.PL.0)

Core V4.PL.0 so với core v3.0.2 (26 file, +1620/-146) có các thứ FE V4.PL.0 cần: `FormGenerator.tsx` (`setDefaultValueIfEmpty`, race fix đồng bộ attachment), `field-config/01.field-base.ts` (`defaultValueInstep`, `toStepUuid`), `mobile-app-promotion/*` (component mới + utils), `PeoplePicker.tsx` (lọc recent theo type, đổi `{...user, principal}`), `Json.tsx`/`NativeCell.tsx` (bảng eForm), `AccessDenied.tsx` (prop `logOut`, Bug 118749), `prepare-settings.ts` (`MOBILE_APP_PROMOTION`, `APP_LINK_BASE_URL`). Muốn FE merge chạy được phải merge core V4.PL.0 vào core v3.0.2 và phát hành bản mới (ví dụ 2.4.21), rồi trỏ `package.json` root tới số đó.

---------------------------------------------------------------------------

## D. QUYẾT ĐỊNH CẦN CHỐT

1. **Công thức dedupe "Bỏ qua nếu trùng người bước sau" (111257 vs 114517).**
   - (a) v3.0.2: so với MỌI bước sau. (b) V4.PL.0/AFT 114517: chỉ so với bước sau có tích `skipWhenDuplicate`.
   - Đề xuất: (b), áp thống nhất ở `misc/workflow-step.ts` và `workflow-rule-service.ts`, xóa bản nội bộ trong RFADetail, giữ `approvers.length>0`. Nhờ QA chạy case B1-B4 của plan 114517 và case ngược lại (bước tích đứng sau bước không tích).
   - BACKEND CŨNG CÓ CÔNG THỨC DEDUPE RIÊNG (phát hiện khi đối chiếu ngược): `backend-rfa` `libs/rfa/src/services/workflow/workflow-start.service.ts:760-784` (`removeDuplicateSteps`, nhánh V4.PL.0). Nó dùng `seen = acc.flatMap(...)` trên MỌI bước sau (giống FE v3.0.2), nhưng commit V4.PL.0 `931ebe7` (thetv, 2026-10-23, "Lỗi bỏ qua bước khi không tích check trùng người duyệt") thêm: nếu approver của bước đang xét trùng với approver của bước sau KHÔNG tích `skipWhenDuplicate` thì giữ nguyên cả bước (`return [step, ...acc]`). Đây là công thức THỨ BA, khác cả FE v3.0.2 lẫn FE V4.PL.0 (FE V4.PL.0 không loại bỏ theo kiểu "uniqueApprovers"; BE còn lọc `uniqueApprovers` trong trường hợp không xung đột). Do đó FE preview (RFADetail/`workflow-step.ts`) và BE runtime có thể cho ra danh sách bước khác nhau. Điều này mâu thuẫn với nhận định "BE không dedupe" trong plan 114517. Việc cần làm: chốt MỘT công thức nghiệp vụ rồi áp cho cả 3 nơi (FE `workflow-step.ts`, FE `workflow-rule-service.ts:1282`, BE `workflow-start.service.ts:760`). BE v3.0.2: không tìm thấy mẫu `const seen = acc.flatMap` trong file này (chưa xác minh chỗ dedupe tương đương nếu có).
2. **Khối `wfStageEdit`/`canEditStage`/`isDraftRound` trong `RFADetail` (commit `eb5d46cc` của V4.PL.0).**
   - (a) Giữ bản v3.0.2 (có `WorkflowStage` + `draftRoundRender`, prop `isDraftRound`, auto `setWfStageEdit(true)`). (b) Lấy bản V4.PL.0 (chỉ `WorkflowDetail`).
   - Đề xuất: (a), vì không thấy lý do liên quan tới lỗi "mất bước" (chưa xác minh động cơ); hỏi sonni/AFT trước khi bỏ. LƯU Ý: (a) đòi hỏi hoàn nguyên TAY 3 hunk merge im lặng (H1 điều kiện ~4492, H2 `canEditStage`/`setWfStageEdit(true)` ~4480 và useMemo ~350, H3 `isDraftRound` ~4575; chi tiết B.2.3), không chỉ chọn "ours" ở vùng conflict, nếu không khối `else if (wfStageEdit)` thành code chết.
3. **Toán tử điều kiện `CONTAIN` cho PEOPLE multiple (condition-func).**
   - Đây KHÔNG phải lựa chọn của khách: commit 112629 của V4.PL.0 chỉ refactor biểu thức sang `extractIds` và giữ nguyên `.join(' and ')` của base; v3.0.2 về sau đổi sang `or`. Tức là V4.PL.0 rẽ nhánh sớm hơn, không có quyết định nghiệp vụ nào của Phú Long ở đây, nên không đưa cho V4.PL.0 "chọn".
   - Mặc định lấy v3.0.2 (`or`). Chỉ cần thông báo cho Phú Long rằng các quy tắc "chứa" nhiều người/đơn vị đã cấu hình trước đây sẽ đổi nghĩa (từ "tất cả" thành "bất kỳ") sau khi lên bản mới.
4. **Script build và pipeline V4.PL.0 (`buildonprem` + template 80 + compose phulongsit).**
   - (a) Giữ cấu hình V4.PL.0 cho `phulongsit/phulonguat`. (b) Quay về v3.0.2 (`build:rfa`, `template.v4`).
   - Đề xuất: (a), vì đó là khác biệt theo khách; phải cùng thống nhất với backend-rfa (pipeline BE V4.PL.0 `template.80`). Xác nhận cố ý bỏ `VITE_USE_CUSTOM_PDF_VIEWER` ở cả 2 môi trường.
5. **Báo cáo Excel (ArisingType, RFAArising, FaControl): client hay server.**
   - (a) Theo v3.0.2 (BE async). (b) Giữ client của PL.
   - Đề xuất: (a); đồng thời xác nhận BE sau merge xuất đúng `customStatusEn` khi ngôn ngữ EN.
6. **Phiên bản `@ngo/core` và `@ngo/rfa`.**
   - (a) 2.4.19 + 0.0.99 (v3.0.2 nguyên). (b) core mới sau khi merge core V4.PL.0 + `@ngo/rfa` bump 0.0.100.
   - Đề xuất: (b). (a) làm mất `setDefaultValueIfEmpty`, `MobileAppPromotion`, `curStepApprover`.
7. **Hai kiểu thông báo khi Từ chối.**
   - (a) Giữ cả hai. (b) Chỉ giữ của v3.0.2.
   - Đề xuất: (a); BE gộp cả hai nhánh; ghi chú nguy cơ trùng mail người nhận; seed template `TASK_REJECT_PREVIOUS_APPROVERS`.
8. **Cờ `ENABLE_ACTIVITY_REQUEST_TEXT` (mặc định tắt).**
   - (a) Giữ mặc định tắt như V4.PL.0 (nhãn lịch sử bỏ chữ "tờ trình"), bật theo khách. (b) Đổi mặc định để giữ hành vi v3.0.2 (luôn nối).
   - Đề xuất: (b) cho các khách khác ngoài V4.PL.0, tức đảo logic thành "mặc định nối, có cờ để tắt" hoặc seed `ENABLE_ACTIVITY_REQUEST_TEXT=true` cho mọi khách trừ PL. Cần BA chọn.
9. **Gộp `customStatusEn` vào các màn mới của v3.0.2** (RFAList requestStatus, ExportExcelButton requestStatus, ITTicketReport, TabHandoverInformation).
   - (a) Sửa ngay trong PR merge. (b) Để task riêng.
   - Đề xuất: (a), 4 dòng.
10. **Banner lỗi lưu quy trình khi `HIDE_WORKFLOW_GENERAL_TAB=true`.**
    - (a) Chuyển banner ra ngoài tab General. (b) Chấp nhận (người dùng sẽ không thấy lỗi tên bắt buộc).
    - Đề xuất: (a).
11. **Dọn `scripts/claude_pr_review.py` và khóa API trong `azure-pipelines.claude.yml`.**
    - (a) Xóa file như V4.PL.0, thu hồi/chuyển key vào variable group. (b) Giữ nguyên.
    - Đề xuất: (a). Việc thu hồi key là việc của chủ hệ thống.
12. **Quy tắc giải conflict thực thi** (để thống nhất): với `.plans/*`, giữ cả hai; với file `RFADetail.tsx`, `WorkflowTemplateDetail.tsx`, `RFATabHistoryDetail.tsx`, `StepJumpRuleDetail.tsx` giải thủ công theo bảng B.2.1; với `yarn.lock` chạy lại `yarn install` sau khi chốt số core.
    - (a) Một người giải 4 file nhạy cảm, các file còn lại lấy v3.0.2. (b) Chia nhỏ.
    - Đề xuất: (a), kèm smoke test: tạo/trình/Trả lại/chỉnh quy trình, ký số (VNPAY/nội bộ), lịch sử (EN/VI), danh sách + export Excel, cấu hình bước (export template, watermark, ẩn khi in), màn Từ chối có 2 nhóm thông báo.
13. **Ký số: guard `firstDownloadStarted` của V4.PL.0 119082 với `UpdatePositionDocumentSign` local của v3.0.2.**
    - (a) Bỏ guard `firstDownloadStarted` (chỉ dùng vòng chờ `getSignedPdfs/getNotSignedPdfs`) hoặc chờ 1 tick render trước `loadData()`. (b) Giữ nguyên PL.
    - Đề xuất: (a), kèm test ký VNPAY/CMC/nội bộ; (b) có nguy cơ chặn ký toàn bộ (phân tích B.2.7).
14. **Backend V4.PL.0 cần mang theo (đối chiếu ngược BE V4.PL.0 -> FE).** `e176af1` (116833, giờ phê duyệt lấy theo bước cấu hình `isWatermarkApproverStep`: `request.service.ts` +15/-5, đổi `[rfa_approved_date]/[rfa_approved_time]` trong mẫu in), `d5bbea7` (hiển thị chữ ký khi bước nhiều người duyệt, `request.service.ts` 4 dòng), `931ebe7` (dedupe, xem D.1), `29a48bb` (117274, chỉ `Dockerfile` 3 dòng, không ảnh hưởng FE). Các thay đổi này chỉ ở BE, không có trường DTO mới nào FE phải gọi (`isWatermarkApproverStep` đã có UI ở FE V4.PL.0). Nếu BE v3.0.2 không mang các commit này thì FE V4.PL.0 hiển thị cờ nhưng BE không dùng (cờ "không hiệu lực" cho đến khi merge BE).
    - (a) Merge BE V4.PL.0 cùng đợt với FE. (b) Merge FE trước, BE sau.
    - Đề xuất: (a).

---------------------------------------------------------------------------

## E. Chưa xác minh (ghi rõ)

- Động cơ thật của việc xóa khối `wfStageEdit` trong `eb5d46cc`.
- Việc BE v3.0.2 + V4.PL.0 sau merge xuất đúng `customStatusEn` ở 2 báo cáo Arising mới.
- Danh sách "public app-settings" mà API trả cho FE có chứa `HIDE_WORKFLOW_GENERAL_TAB`, `ENABLE_ACTIVITY_REQUEST_TEXT`, `MOBILE_APP_PROMOTION` hay không.
- Hành vi `UpdatePositionDigitalSignModal` (V4.PL.0 119082) trên bản merge: chưa chạy thử, chỉ đối chiếu bằng đọc code và grep ref ref của `UpdatePositionDocumentSign`.
- `VITE_FX_MOBILE` có bị Joi schema của `vite.config.ts` chặn khi khai báo trong env hay không.
