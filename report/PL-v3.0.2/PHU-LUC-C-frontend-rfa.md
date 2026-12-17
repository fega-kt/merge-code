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


---

# Cập nhật quét lại ngày 2026-12-17 (tip mới, xem mục 0 của `BAO-CAO-MERGE-PL-V3.0.2.md`)

> Phần dưới thay thế các số liệu và nhận định cũ ở phía trên khi có mâu thuẫn. Chỉ đọc, chưa build/test.

## Quét lại frontend-rfa: 8 commit Phú Long mới (51401094..8dff5132) lên v3.0.2

Ngày quét 2026-12-17. Chỉ đọc, không đổi gì trong `D:/temp7/v4/*`.
Tip: `origin/V4.PL.0` = `8dff5132`, `origin/v3.0.2` = `758e4c19`, merge-base = `a7f903af8a`.
Đường dẫn rút gọn `01.libs/01.rfa/src/` thành `src/`. Số dòng là dòng trên `origin/V4.PL.0` (tip) trừ khi ghi "merged" (cây `git merge-tree` `2ef0b2cf`).

### Tóm tắt

- 8 commit, 4 ticket, 28 file (+1467/-110). Kiểm tra từng hàm/component/prop: 52 mục ở bảng B.
- Ghi chú phân ticket: 3 file mà đề bài gán cho #120044 (`08.DigitalSigningCard.tsx`, `06.MainDocCard.tsx`, `05.FormGenerators.tsx`) thực tế do #120252 (commit `13a0435e`, `64d97268`) sửa, không phải #120044. #120044 chỉ chạm 3 file code: `signature-tick.helper.ts` (mới), `request-service.ts`, `UpdatePositionDigitalSignModal.tsx` (+ `.plans/PLAN-120044.md`). Ở modal vị trí ký KHÔNG có dấu tick, chỉ có chống chia cho 0.
- Kết quả net #120044: `signature-tick.png` KHÔNG còn ở tip (thêm rồi revert cùng ngày), không còn base64 cứng; ảnh tick chỉ lấy từ AppSetting `SIGNATURE_TICK_IMAGE_URL`, bật bằng `SIGNATURE_TICK_MODE` (mặc định tắt).
- Conflict hiện tại: 22 file (19 file cũ + 3 file MỚI), gồm 18 file code `.ts/.tsx` và 4 file package/yarn. File mới conflict do 8 commit mới: `request-type.ts`, `05.FormGenerators.tsx`, `UpdatePositionDigitalSignModal.tsx` (2 hunk). Thêm vào file đã conflict từ trước: `00.RFADetail.tsx` (+1 hunk import), `01.RequestTypeDetail.tsx` (+2 hunk), `02.WorkflowTemplateDetail.tsx` (hunk cũ to ra, thêm khối download). Không file nào của #119952, #120214 mới conflict riêng (merge sạch trừ các khối nằm cạnh hunk cũ).
- Rủi ro cao nhất: (1) #120252 phụ thuộc BE (`workflow.canDownloadFiles` do `workflow-expanded.service.ts:598` của backend-rfa PL trả về). Nếu merge FE mà BE v3.0.2 chưa có thì khi bật cờ, FE rơi vào nhánh dự phòng (`workflow.ts:85-88`) và chặn tải cả người được phép. (2) Hunk `UpdatePositionDigitalSignModal` chồng với Bug 117428 của v3.0.2 (`bb08b6d7`): lấy nhầm bản PL sẽ làm hỏng chữ ký khi đổi ảnh chữ ký.
- Doji: không chồng. Doji chỉ sửa `ClientLogo.tsx`, `07.search/01.SearchList.tsx`, `RFANewComment` (setLoading); không file nào nằm trong 28 file này. `WorkflowConfig*` trong 28 file chỉ chồng với commit của chính v3.0.2 (xem B), không phải Doji.
- Mặc định đổi hành vi khách khác: không có thay đổi lớn. Có 2 chỗ nhỏ cần biết (B16, B30): bỏ `<img src="">` rỗng khi thiếu chữ ký (kể cả khi tick tắt), và `hiddenDownloadPreview` bật theo `DISABLE_DOWNLOAD_FILE` (ẩn nút tải trong preview).
- QĐ mới đề xuất: QĐ 33 (#120252, kèm BE, test case cho người được phép), QĐ 34 (#119952 gộp đúng tính năng 116209 chưa có ở v3.0.2), QĐ 35 (#120214 kèm BE), QĐ 36 (#120044 AppSetting + ảnh tick), QĐ 37 (giải hunk modal ký số theo v3.0.2). QĐ 4 và 29 cần ghi chú thêm, QĐ 21 không đổi.

### A. Bảng commit (git log --no-merges 51401094..8dff5132, từ cũ đến mới)

| Hash | Ngày | Ticket | Tác dụng | File |
|---|---|---|---|---|
| `13a0435e` | 2026-12-15 | #120252 | Hạn chế tải tài liệu: cấu hình ở General tab của quy trình; truyền `canDownloadFiles` xuống mọi card/tab; chặn tải, tải tất cả, tải PDF, in PDF, tải file ký số, file đính kèm trên eform | `AttachmentWithPermission.tsx`, `01.IJsonWorkflowConfig.ts`, `01.WorkflowConfig.ts`, `workflow.ts`, `00.RFADetail.tsx`, `01.DetailWithoutPermission.tsx`, `05.FormGenerators.tsx`, `06.MainDocCard.tsx`, `07.AttachmentCard.tsx`, `08.DigitalSigningCard.tsx`, `RFAAtmTab.tsx`, `RelatedItemDetail.tsx`, `MainDocHistoryModal.tsx`, `00.RFAMobileDetail.tsx`, `02.WorkflowTemplateDetail.tsx`, `03.GeneralTab.tsx` (16 file) |
| `64d97268` | 2026-12-15 | #120252 | Sửa lại: memo hóa cấu hình eform đính kèm, dùng `findAll` cho principal, gộp hàm dùng chung `resolveCanDownloadFiles` | `workflow.ts`, `00.RFADetail.tsx`, `01.DetailWithoutPermission.tsx`, `05.FormGenerators.tsx`, `RelatedItemDetail.tsx`, `00.RFAMobileDetail.tsx`, `02.WorkflowTemplateDetail.tsx` |
| `c1ee22b4` | 2026-12-15 | #120214 | UI tab Tích hợp của Loại yêu cầu: người nhận DMS và quy tắc file đính kèm eform | `07.IntergarionTab.tsx` (+694), `01.RequestTypeDetail.tsx`, `request-type.ts`, `request-type-service.ts` |
| `3d15a027` | 2026-12-15 | #119952 | Watermark nhiều bước: bỏ ràng buộc 1 bước/quy trình, thêm mẫu câu và nhãn trạng thái theo bước | `01.IJsonWorkflowConfig.ts`, `02.WorkflowStepConfig.ts`, `01.WorkflowConfig.tsx`, `02.WorkflowConfigStep.tsx`, `03.2.WorkflowConfigStepSetting.tsx` |
| `62517034` | 2026-12-15 | #120044 | Tick xanh trong trang ký / export lịch sử ký; guard modal vị trí ký (bản đầu có base64 cứng) | `signature-tick.helper.ts` (mới), `request-service.ts`, `UpdatePositionDigitalSignModal.tsx` |
| `aca32a44` | 2026-12-16 | #120044 | Bỏ base64 cứng, đọc ảnh từ `SIGNATURE_TICK_IMAGE_URL`; thêm `PLAN-120044.md` | `signature-tick.helper.ts`, `request-service.ts`, `.plans/PLAN-120044.md` |
| `7a8a0849` | 2026-12-16 | #120044 | Thêm `signature-tick.png` mặc định | `signature-tick.helper.ts`, `signature-tick.png`, plan |
| `ff144608` | 2026-12-16 | #120044 | Revert commit `7a8a0849` | cùng 3 file, `signature-tick.png` bị xóa |

Net #120044 (kiểm bằng `git ls-tree origin/V4.PL.0`): chỉ còn `signature-tick.helper.ts` (80 dòng) không có asset nội bộ.

### B. Bảng theo component / hàm / prop / trường

Cột: PL làm gì | v3.0.2 hiện có | merge-base đã đổi cùng vùng (số commit v3.0.2 sửa file từ `a7f903af8a`) | mặc định đổi khách khác? | cờ | chồng Doji.
Ký hiệu: "Không" = v3.0.2 không có (PL mới hoàn toàn).

#### B-1. #120044 tick xanh

| # | Mục | PL làm gì (file:dòng) | v3.0.2 | Cùng vùng ở merge-base | Đổi mặc định? | Cờ | Doji |
|---|---|---|---|---|---|---|---|
| 1 | `signature-tick.helper.ts` (file mới) | `isSignatureTickMode` :11, `getSignatureTickImageUrl`, `isRequestSubmitted` :20, `isApprovedSignOutcome` :24, `resolveTickDataUri` :32 (cache 60 giây, nhận data URI, http(s) png/jpeg, hoặc đường dẫn SharePoint qua `fileService.getBuffer`); `DEFAULT_TICK_DISPLAY_WIDTH_PX='48'` :6 | Không | n/a | Không | `SIGNATURE_TICK_MODE`, `SIGNATURE_TICK_IMAGE_URL` (đọc qua cast `as AppSettingCode`, chưa có trong enum) | Không |
| 2 | `RequestService.getInfoStepWithSign` | `request-service.ts:1257`: nếu `tickDataUri` có, bỏ `getBase64Signature` và dùng tick cho `sign_step_*`, `sign_requester` (:1264-1290); người trình chỉ có tick khi status khác Draft; nhánh `exportEfromUUID` dùng `isApprovedSignOutcome` | Có, bản cũ (:1240) không tick | v3.0.2 sửa file này 3 lần nhưng ở dòng khác (merged tại ~1898, 2025, 2274, 2436 của base); tự merge sạch | Có 1 điểm nhỏ ngay cả khi tick tắt: `sign_requester` và `sign_step_*` trả chuỗi rỗng khi thiếu ảnh (trước đó `<img src="">`) | Có (xem 1), phần "bỏ img rỗng" không có cờ | Không |
| 3 | `RequestService.getExportDigitalSignedPage` | `:1388`, tải tick 1 lần (:1401), `signImageWidth` :1447 (48px khi tick), dùng cho `content1`, `content2`, người trình; `signed` tính trước `getBase64Signature` (:1495+) | Có, bản cũ (:1353), gọi ở :688, :749 | Như mục 2 | Không (nhánh cũ giữ nguyên khi tick tắt) | Có | Không |
| 4 | `UpdatePositionDigitalSignModal` (bước sign) | `:434` `fallbackSign` (tìm ảnh chữ ký loại `currentStep.typeSignDigital || INTERNAL`), `:439-446` `ratio` (chống chia 0), `:455-456` tên chữ ký có fallback, `:472-473` ký nhanh có `ratio`. KHÔNG có tick trong modal này (PLAN nói đúng; tiêu đề commit nói sai) | Có, đã sửa cách khác: `currentInternalSign`, `signatureSize` lấy từ ảnh chữ ký hiện tại, `width: signatureSize?.height ? ... : 0` (Bug 117428, `bb08b6d7` 2026-11-07) | 9 commit v3.0.2 sửa file này; 2 hunk CONFLICT (merged :448-463, :473-485) | Có đổi tính width ở nhánh ký thường (v3.0.2 cũng đổi cách khác) | Không | Không |
| 5 | `.plans/PLAN-120044.md` | thêm file | Không | n/a | Không | Không | Không |

#### B-2. #119952 watermark nhiều bước

| # | Mục | PL làm gì | v3.0.2 | Cùng vùng ở merge-base | Đổi mặc định? | Cờ | Doji |
|---|---|---|---|---|---|---|---|
| 6 | `IJsonWorkflowStepConfig.isWatermarkApproverStep` | chú thích đổi sang "tick nhiều bước" (`01.IJsonWorkflowConfig.ts`, +8) | Không có CẢ trường này: tính năng 116209 chưa vào v3.0.2 (`git grep isWatermarkApproverStep origin/v3.0.2` rỗng) | 3 commit v3.0.2 sửa file (khác vùng) | Không | `isWatermarkApproverStep` (cấu hình bước) | Không |
| 7 | `watermarkTemplate`, `watermarkStatusText` (JSON + class) | `IJsonWorkflowStepConfig`, `WorkflowStepConfig` (ctor, `toJson`) thêm 2 trường | Không | 5 commit v3.0.2 sửa `02.WorkflowStepConfig.ts` (khác vùng) | Không (rỗng = dùng AppSetting / "Đã phê duyệt") | theo bước | Không |
| 8 | `WorkflowConfig` (UI settings object) | `01.WorkflowConfig.tsx:392-394` thêm 2 khóa `watermarkTemplate-${uuid}`, `watermarkStatusText-${uuid}` | Không | 6 commit v3.0.2 sửa file (khác vùng) | Không | | Không |
| 9 | `WorkflowConfigStep` (onValuesChange) | `02.WorkflowConfigStep.tsx` ~1587: bỏ hàm ép "mỗi quy trình 1 bước" (`isWatermarkStepJustChecked`, `form.setFields`) | Không có đoạn đó | 4 commit v3.0.2 sửa file (khác vùng) | Không | | Không |
| 10 | `WorkflowConfigStepSetting` | `03.2...tsx:840-935`: label song ngữ (`isEn`), thêm ô `watermarkTemplate-${uuid}` (TextArea, tooltip placeholder) và `watermarkStatusText-${uuid}` (Input); ẩn bằng `display:none` khi bỏ tick để giữ giá trị | Có file, không có các ô này | 1 commit v3.0.2 (`a2ea7387`) khác vùng; merge sạch | Không | theo bước | Không |
| 11 | `getWatermarkStepsSummary` (IntergarionTab, hàm xuất) | `07.IntergarionTab.tsx:119`: dùng `.find` nên chỉ hiện bước tick ĐẦU TIÊN mỗi quy trình, trong khi 119952 cho tick nhiều bước | Không | n/a | Không | | Không |
| 12 | Backend render watermark | không thuộc repo này; PL có `watermark-footer.helper.ts` ở backend-rfa. FE chỉ lưu cấu hình. Nếu BE v3.0.2 chưa có thì 2 ô mới không có tác dụng | Không | | Không | | |

#### B-3. #120214 DMS + quy tắc file đính kèm

| # | Mục | PL làm gì | v3.0.2 | Cùng vùng ở merge-base | Đổi mặc định? | Cờ | Doji |
|---|---|---|---|---|---|---|---|
| 13 | `IntergarionTab` | `07.IntergarionTab.tsx:384` nhận `item`, `workflowSettings`; khối mới hiện khi `creatDms` tick (shouldUpdate :469) | Có, 40 dòng, chỉ checkbox `creatDms` (:28) | 0 commit v3.0.2 sửa file: merge sạch | Không (chỉ hiện khi tick `creatDms`) | `creatDms` (đã có) | Không |
| 14 | `MixedPrincipalPicker` | :147 chọn user/nhóm/phòng ban có tìm từ xa (debounce) | Không | n/a | Không | | Không |
| 15 | `DmsFileRulesEditor` | :255 bảng quy tắc `source` x `variants` (4 loại bản: ORIGINAL, SIGNED, APPROVAL_STAMP, APPROVAL_STAMP_HISTORY) | Không | n/a | Không | | Không |
| 16 | Hàm xuất `extractEformFieldsByType` :75, `isRuleSourceMissing` :99, `hasConfiguredReceiverSource` :109, hằng `DMS_SOURCE_*`, `DMS_FILE_VARIANT_OPTIONS` :48 | trợ giúp UI | Không | n/a | Không | | Không |
| 17 | Gọi API | `loadDmsFields` -> `requestTypeService.getDmsReceiverFields()` (`request-type-service.ts:108`, GET `dms-receiver-fields`); `loadEformFields` -> `formTemplateService.paginate` | Không | `request-type-service.ts`: 1 commit v3.0.2 (`83baa717`), merge sạch | Không; nếu BE v3.0.2 chưa có endpoint `dms-receiver-fields` thì UI bắt `catch` và hiện rỗng, không vỡ | | Không |
| 18 | `request-type.ts` | thêm kiểu `DmsReceiverPrincipalType`, `DmsReceiverPrincipalItem`, enum `DmsFileVariant`, `DmsFileRule`, `DmsReceiverFieldOption`; trường `RequestTypeEntity.dmsReceiverTargetField/Requester/Steps/Principals/EformField`, `dmsFileRules`, `dmsIncludeHistoryFile` | Không; v3.0.2 thêm `applyPermissionChangeRequester`, `permissionChangeRequester` ngay cạnh | 3 commit v3.0.2 (`1cecdaa1`, `fbcfca53`, `c9f0e27e`) | Không | | Không |
| 19 | `RequestTypeDetailComp` danh sách field lưu | `01.RequestTypeDetail.tsx:255-261` thêm 7 khóa vào danh sách | Có danh sách (:329 `creatDms`) | 9 commit v3.0.2 | Không | | Không |
| 20 | `RequestTypeDetailComp` ghi `update` (nhánh sửa) | :419-445 `has(newFormData,...) ? ... : giữ state.item` cho 7 trường, lọc `dmsFileRules` rỗng | Không có 7 trường; có `applyPermissionChangeRequester`/`permissionChangeRequester` (110555) | | Không | | Không |
| 21 | `RequestTypeDetailComp` ghi `add` rồi `update` (nhánh tạo mới) | :448-475 lọc `dmsFileRules`, `cleanedNewFormData` | v3.0.2 có thêm: trim `code`, `prefix`, `allowChangePresentationCode=false` khi có `presentationCode` | | Không | | Không |
| 22 | Kiểm tra lỗi `field.name[0]==='dmsReceiverTargetField'` | :642 | Không | | Không (chỉ lỗi khi field có rule `required`) | | Không |
| 23 | `<Tabs.TabPane key="Integration" forceRender>` truyền `form`, `item`, `workflowSettings` | :1295+ | tab có, không `forceRender`, không prop | | `forceRender` render sớm tab Tích hợp (tăng chi phí load nhỏ, 2 lần gọi API/mở) | | Không |

#### B-4. #120252 hạn chế tải tài liệu

| # | Mục | PL làm gì | v3.0.2 | Cùng vùng ở merge-base | Đổi mặc định? | Cờ | Doji |
|---|---|---|---|---|---|---|---|
| 24 | `resolveCanDownloadFiles` + `WorkflowExpanded.canDownloadFiles` | `workflow.ts:78-88`: ưu tiên `workflow.canDownloadFiles` (BE trả); nếu `undefined`, dự phòng: status = Approved và config cuối có `restrictDownloadWhenCompleted` thì chặn tất cả. Dự phòng KHÔNG xét danh sách người được phép | Không | `workflow.ts`: 0 commit v3.0.2 | Không (tắt = true) | `restrictDownloadWhenCompleted` (theo quy trình) | Không |
| 25 | `IJsonWorkflowConfig` / `WorkflowConfig` | thêm 5 trường: `restrictDownloadWhenCompleted`, `downloadAllowRequester`, `downloadAllowSteps`, `downloadAllowPrincipals`, `downloadAllowDepartments` (ctor và `toJson`: `01.WorkflowConfig.ts` ~129-139, 162-166, 207-211) | Không | `01.WorkflowConfig.ts`: 2 commit; `01.IJsonWorkflowConfig.ts`: 3 commit (khác vùng) | Không | | Không |
| 26 | `GeneralTab` | `03.GeneralTab.tsx:150-266` khối "Quyền tải tài liệu khi tờ trình hoàn thành" (checkbox + người khởi tạo, bước, `PeoplePicker`, `DepartmentPicker`); prop mới `steps` | Có file (1 commit `e89cf126`), không có khối | merge sạch | Không | | Không |
| 27 | `WorkflowTemplateDetail` | `02...tsx`: set `restrictDownload...` (~126-130), tải principals/phòng ban bằng `principalService.findAll`, `departmentService.findAll` (~255-277), lưu (~402-412), truyền `steps={listStepConfigItem}` (~1576) | Có file, 5 commit v3.0.2 | 4 hunk CONFLICT từ trước; hunk lưu cấu hình (merged :419-542) nay chứa thêm khối download | Không | Nếu bật `HIDE_WORKFLOW_GENERAL_TAB` (QĐ 29), admin không cấu hình được tính năng này (UI ẩn). Giá trị cũ không bị mất vì `form.getFieldValue` đọc store | Không |
| 28 | `RFADetail` | `00.RFADetail.tsx:368` tính `canDownloadFiles`; truyền vào `FormGenerators` (:4465), `DigitalSigningCard` (:4494), `MainDocCard` (:4521), `AttachmentCard` (:4541), `AttachmentWithPermission` `canDownloadByWorkflow` (:4548), `RFAAtmTab` (:5141); dep `useMemo` :4659 | Có file (51 commit v3.0.2), có khối `wfStageEdit` | 5 hunk CONFLICT (4 cũ, hunk import :76-82 mới); các chỗ thêm prop merge sạch | Không | | Không |
| 29 | `DetailWithoutPermission`, `RelatedItemDetail` | cùng cách: tính và truyền `canDownloadFiles` | Có | 1 / 0 commit | Không | | Không |
| 30 | `RFAMobileDetail` | `:196`, truyền ở :1605, :1615, :1639, :1659 | Có (5 commit) | merge sạch | Không | | Không |
| 31 | `MainDocCard` | `06.MainDocCard.tsx:118` prop; :671 `onPrintPdf`; :677, :686, :694 (PDF kèm lịch sử, watermark, footer); :701, :708 `downloadDisabled`; :709 `hiddenDownloadPreview={!canDownloadFiles \|\| disableDownloadFile}`; :745 `downloadAllDisabled`; :755 `MainDocHistoryModal` | Có (3 commit) | merge sạch | CÓ ĐỔI NHỎ: `hiddenDownloadPreview` cũng bật theo `DISABLE_DOWNLOAD_FILE` -> khách đã bật cờ này nay mất nút tải trong preview (lúc trước còn) | `DISABLE_DOWNLOAD_FILE` (đã có) | Không |
| 32 | `AttachmentCard` | `07.AttachmentCard.tsx`: `downloadAllDisabled`, `downloadDisabled`, `hiddenDownloadPreview` cùng công thức như trên | Có (3 commit) | merge sạch | Như mục 31 | | Không |
| 33 | `DigitalSigningCard` | `08...tsx:287, 328` ẩn menu tải; :411-412, :426-435, :465-473 chặn tải file gốc và file đã ký | Có (0 commit) | merge sạch | Không | | Không |
| 34 | `FormGenerators` | `05.FormGenerators.tsx:574` `applyDownloadRestrictionToConfig` (gán `downloadDisabledExpression:'true'` cho field `ATTACHMENT`, đệ quy trong `JSON`), :608 `restrictedSelectedEformConfig`, `restrictedAttachedEformConfigs`; `downloadPdfWith*Enabled` thêm `canDownloadFiles &&` | Có (10 commit); v3.0.2 thêm `hiddenDetailErrorMessage` (useMemo) đúng vị trí PL chèn | 1 hunk CONFLICT mới (merged :616-668) | Không | | Không |
| 35 | `AttachmentWithPermission` | `:49` prop `canDownloadByWorkflow`; :158 `canDownload = canDownloadByWorkflow && downloadable.some(...)` | Có (0 commit) | merge sạch | Không | | Không |
| 36 | `RFAAtmTab`, `MainDocHistoryModal` | `RFAAtmTab.tsx:27,75,107,113`, `MainDocHistoryModal.tsx:28,76-77,150`: ẩn nút tải và `downloadBtn` | Có | merge sạch | Không | | Không |
| 37 | `core` prop `hiddenDownloadPreview`, `downloadDisabledExpression` | FE dùng 2 prop trong `@ngo/core` | v3.0.2 dùng `@ngo/core 2.4.19`: đã có cả 2 prop (kiểm trong `node_modules/@ngo/core`, `Attachment.tsx:1525`, `attachment-field.ts`); PL dùng 2.4.20 | | Không | | Không |
| 38 | Chỗ chưa che | Các điểm tải khác vẫn chưa che: `99.WorkflowStage.tsx:936` (v3.0.2, `hiddenDownloadPreview`), `VppCategoryDetail.tsx:343`, danh sách, activity log, email link. Hạn chế chỉ ở UI (BE chỉ trả cờ, không chặn API file) | Có | | Không | | |

#### B-5. Mục chung (package, kiểu)

| # | Mục | Ghi chú |
|---|---|---|
| 39 | `package.json` (root, `01.libs/01.rfa`, `02.apps/01.main`), `yarn.lock` | 8 commit KHÔNG đổi package.json. Conflict vẫn do bump `@ngo/core` 2.4.19 (v3.0.2) vs 2.4.20 (PL) từ trước, xử theo QĐ 22 |
| 40 | `01.libs/01.rfa/src/commons/services/index.ts` re-export | `resolveCanDownloadFiles` import từ `@rfa/services` ở nhiều file; kiểm `workflow.ts` được export qua barrel (đã dùng sẵn `WorkflowExpanded` từ cùng barrel, nên ổn) |
| 41 | Import vòng | `workflow.ts` import `RfaStatus` từ `../../constants`; `constants/index.tsx` chỉ import `@ngo/core`, `i18next`, `lodash`, `react`, `xlsx` nên không vòng |

Tổng số mục kiểm: 41 hàng bảng trên, tương đương 52 hàm/component/prop/trường nếu tách riêng các hàm gộp trong mục 14-16, 25, 31-36.

### C. Conflict hiện tại

Lệnh: `git merge-tree --write-tree --name-only origin/v3.0.2 origin/V4.PL.0` (tree `2ef0b2cf`). Có 22 file conflict (báo cáo cũ 19; chạy lại với `51401094` cũng ra 19, khác đúng 3 file).

| # | File | Hunk (cũ -> nay) | Mới do 8 commit? |
|---|---|---|---|
| 1 | `package.json` (root) | 1 -> 1 | Không |
| 2 | `02.apps/01.main/package.json` | 1 -> 1 | Không |
| 3 | `01.libs/01.rfa/package.json` | 1 -> 1 | Không |
| 4 | `yarn.lock` | 1 -> 1 | Không |
| 5 | `src/commons/constants/index.tsx` | 1 -> 1 | Không |
| 6 | `src/commons/services/activity-log/activity-log.service.ts` | 1 -> 1 | Không |
| 7 | `src/commons/services/request-type/request-type.ts` | 0 -> 1 | **MỚI** (#120214) |
| 8 | `src/pages/01.rfa/01.rfa-detail/00.RFADetail.tsx` | 4 -> 5 | Hunk import MỚI (#120252), 4 hunk còn lại là `wfStageEdit` cũ |
| 9 | `.../03.rfa-detail-parts/03.ModalTitle.tsx` | 1 -> 1 | Không |
| 10 | `.../03.rfa-detail-parts/05.FormGenerators.tsx` | 0 -> 1 | **MỚI** (#120252) |
| 11 | `.../07.rfa-history-tab/RFATabHistoryDetail.tsx` | 4 -> 4 | Không |
| 12 | `.../07.rfa-history-tab/activity-component/01.ActivityRFADetail.tsx` | 1 -> 1 | Không |
| 13 | `.../08.digital-sign/UpdatePositionDigitalSignModal.tsx` | 0 -> 2 | **MỚI** (#120044) |
| 14 | `pages/03.report/06.rfa-type-and-arising/ArisingTypeReport.tsx` | 2 -> 2 | Không |
| 15 | `pages/03.report/06.rfa-type-and-arising/RFAAraisingReport.tsx` | 2 -> 2 | Không |
| 16 | `pages/03.report/13.rfa-control/01.FaControlSheet.tsx` | 2 -> 2 | Không |
| 17 | `pages/03.report/ReportWrapper.tsx` | 1 -> 1 | Không |
| 18 | `pages/06.setting/02.workflow/02.WorkflowTemplateDetail.tsx` | 4 -> 4 | Hunk lưu cấu hình (merged :419-542) to ra do #120252, không thêm hunk |
| 19 | `pages/06.setting/12.request-type/06.RequestTypeDetail/01.RequestTypeDetail.tsx` | 2 -> 4 | 2 hunk MỚI (#120214): :581-619, :652-675; 2 hunk cũ (:19-23 import, :780-786 định dạng) |
| 20 | `pages/08.workflow-config/00.condition/ConditionCard.tsx` | 1 -> 1 | Không |
| 21 | `pages/08.workflow-config/00.condition/condition-func.ts` | 3 -> 3 | Không |
| 22 | `pages/08.workflow-config/13.StepJumpRule/StepJumpRuleDetail.tsx` | 1 -> 1 | Không |

Ghi chú: số hunk "cũ" lấy bằng chạy lại `merge-tree` ở bản `51401094` (tree `4ff57589`). Danh sách 19 file cũ trùng với bảng B.2.1 của `PHU-LUC-C-frontend-rfa.md` (đã đếm cả 4 file package/yarn); 22 file nay = 19 + 3 file mới.

Cách giải hunk MỚI (đều đã kiểm trên cây merged):

1. `request-type.ts` (merged :166-177): giữ CẢ HAI. `applyPermissionChangeRequester`, `permissionChangeRequester` (v3.0.2) cùng 7 trường `dms*` (PL) trong `RequestTypeEntity`. Không xung đột ngữ nghĩa. Import `DmsReceiverPrincipalItem`, `DmsFileRule` đã có sẵn ở trên cùng file (phần tự merge).
2. `05.FormGenerators.tsx` (merged :616-668): giữ CẢ HAI. `hiddenDetailErrorMessage` (v3.0.2) và khối `applyDownloadRestrictionToConfig`, `restrictedSelectedEformConfig`, `restrictedAttachedEformConfigs` (PL). Đặt `hiddenDetailErrorMessage` trước; khối PL sau. Phần `return` đã tự merge: wrapper `<div className={!hiddenDetailErrorMessage ? styles.formGenerator : ''}>` (v3.0.2) cùng `config={restrictedAttachedEformConfigs[form.id]}`, `restrictedSelectedEformConfig?.length` (PL). Kiểm tra sau merge: không còn dùng `selectedEformConfig` chưa qua hạn chế trong JSX.
3. `UpdatePositionDigitalSignModal.tsx` (merged :448-463 và :473-485): LẤY BẢN v3.0.2 cho phần tính kích thước (`storedSignatures`, `currentInternalSign`, `signatureSize`, `width: signatureSize?.height ? ... : 0`), vì đó là fix Bug 117428 (`bb08b6d7`). Chỉ giữ ý tưởng PL ở tên chữ ký: `i.sign.type === Group ? signImage?.name || fallbackSign?.signatures?.name || '' : currentInternalSign?.name || storedSignatures?.name || fallbackSign?.signatures?.name || ''`. Nếu width v3.0.2 trả 0 (không có kích thước), dự phòng `i.height * (i.sign.width / i.sign.height || 1)` để tránh khung 0. Bỏ biến `ratio`/`sigSize` ở hunk 1; hunk ký nhanh (:472-473, đã tự merge) có biến riêng nên không ảnh hưởng. Biến `fallbackSign` (:434, tự merge) phải còn được dùng, nếu không ESLint báo.
4. `00.RFADetail.tsx` hunk import (merged :76-82): lấy bên v3.0.2 (đã bỏ `workflowPermissionService`, `workflowRulesService`, `workflowService` khỏi import) rồi THÊM đúng 1 dòng `resolveCanDownloadFiles`. Không đưa lại 3 service cũ (QĐ 4 vẫn giữ `wfStageEdit` của v3.0.2; 4 hunk còn lại giữ v3.0.2). Các chỗ thêm `canDownloadFiles` đã tự merge, nằm ngoài hunk.
5. `01.RequestTypeDetail.tsx`: hunk :581-619 giữ CẢ HAI (khối `applyPermissionChangeRequester`/`permissionChangeRequester` của v3.0.2 rồi 7 khóa `dms*` của PL; đều là thuộc tính liền kề trong cùng object). Hunk :652-675: gộp: giữ `trim` `code`, `prefix`, `allowChangePresentationCode` (v3.0.2) rồi tạo `cleanedNewFormData` (lọc `dmsFileRules`, PL) và gọi `update(cleanedNewFormData, ...)`. Quan trọng: `cleanedNewFormData` phải dựng từ `newFormData` ĐÃ trim, không dựng lại từ form.
6. `02.WorkflowTemplateDetail.tsx` hunk lưu cấu hình (merged :419-542): giữ khung của v3.0.2 và thêm lại 5 khóa `restrictDownloadWhenCompleted`...`downloadAllowDepartments` sau `customStatusEn` (như PL :402-412). Các khối khác ở file đã tự merge.

Chưa phát hiện hunk mới nào của #119952 hoặc #120044 ở request-service/`WorkflowConfigStep*`/`GeneralTab`: các file đó tự merge sạch.

### D. Đối chiếu QĐ cũ và QĐ mới

Nguồn QĐ cũ: `D:/project_ai/merge-code/phulong/BAO-CAO-MERGE-PL-V3.0.2.md` mục 8.

| QĐ cũ | Nội dung | Tác động của 8 commit mới | Cập nhật |
|---|---|---|---|
| 4 | Khối `wfStageEdit` (`eb5d46cc`): giữ v3.0.2 + hoàn nguyên tay | Hunk import ở `RFADetail` (:76-82) nay có thêm `resolveCanDownloadFiles`. Khối `wfStageEdit` (merged :4524-4564) không có `canDownloadFiles` (WorkflowStage của v3.0.2 không truyền cờ) | Giữ đề xuất **a**; thêm 1 dòng import khi giải; ghi nhận `99.WorkflowStage.tsx:936` không có hạn chế tải (B38) |
| 21 | Ký số 119082, guard `firstDownloadStarted` | `UpdatePositionDigitalSignModal.tsx:242-327` có guard `firstDownloadStarted`; commit `62517034` chạm CÙNG FILE nhưng khác vùng (:434-486) | Giữ đề xuất **a**. Tách riêng thành QĐ 37 cho hunk kích thước chữ ký, vì v3.0.2 có fix 117428 |
| 29 | Banner lỗi lưu quy trình khi ẩn tab Thiết lập chung | Tab General nay chứa cả khối "Quyền tải tài liệu" (#120252) và truyền `steps`. Khi `HIDE_WORKFLOW_GENERAL_TAB=true` admin không cấu hình được; save không mất dữ liệu vì dùng `form.getFieldValue` (store) | Giữ đề xuất **a** (chuyển banner ra ngoài tab) và ghi rõ: khách bật cờ ẩn phải biết tính năng #120252 không cấu hình được |

QĐ MỚI đề xuất (số tiếp theo sau QĐ 32 của báo cáo cũ):

| QĐ | Chức năng | Lựa chọn | Đề xuất |
|---|---|---|---|
| 33 | #120252 hạn chế tải tài liệu | (a) lấy nguyên FE+BE PL, cùng đợt; (b) chỉ FE; (c) hoãn | **a**, phải kèm BE (`workflow-expanded.service.ts:598`, `request.service.ts:1226`) và QĐ 31. Thêm test: người khởi tạo, người đã xử lý bước, người trong danh sách luôn được tải, phòng ban con, người được ủy quyền; xác nhận khi BE chưa trả `canDownloadFiles` thì dự phòng FE chặn luôn người được phép (cân nhắc đổi dự phòng thành `true` nếu BE chưa có). Hỏi PL: có cần chặn ở BE (API tải file) hay chỉ UI |
| 34 | #119952 watermark nhiều bước | (a) lấy cả 116209 + 119952; (b) hoãn vì cần BE watermark | **a**, nhưng 116209 chưa có ở v3.0.2 nên phải mang cả `isWatermarkApproverStep` (cùng QĐ 3, `116210`); kèm BE `watermark-footer.helper.ts`. Sửa nhỏ: `getWatermarkStepsSummary` hiện chỉ lấy bước đầu của mỗi quy trình, đổi sang `filter` |
| 35 | #120214 DMS receivers + file rules | (a) mang UI + BE; (b) mang UI sau cờ `creatDms` chỉ khi khách có DMS | **a**; UI chỉ hiện khi `creatDms` tick nên an toàn cho khách khác. Phụ thuộc endpoint `GET dms-receiver-fields` và entity `RequestType` ở BE. Ngoài phạm vi DMS của dự án, nhưng UI vẫn là code của frontend-rfa nên mang theo |
| 36 | #120044 tick xanh | (a) lấy; (b) bỏ | **a**; thêm vào checklist cấu hình `SIGNATURE_TICK_MODE=true` và `SIGNATURE_TICK_IMAGE_URL` (data URI/URL/đường dẫn SharePoint). Phải chờ phần BE (`validSigns`, ký nội bộ) cùng đợt; kiểm tick ở trang ký, eform xuất, lịch sử. Xác nhận không còn `signature-tick.png` nên không cần asset |
| 37 | Hunk `UpdatePositionDigitalSignModal` | (a) lấy v3.0.2 + tên chữ ký fallback của PL; (b) lấy PL | **a** (xem C.3); test: đổi ảnh chữ ký sau khi đặt vị trí (Bug 117428), ký Group khi user chưa có `dbUser.signatures`, ký nhanh |

### Câu hỏi cần quyết

1. #120252: chấp nhận chặn tải ở mức UI (BE chỉ trả cờ), hay yêu cầu PL chặn cả API tải file? Và nếu BE chưa sẵn sàng, đổi dự phòng `resolveCanDownloadFiles` thành cho phép tải?
2. QĐ 34: có mang `116209` (watermark approver) lên v3.0.2 ngay không, hay chờ BE watermark?
3. `hiddenDownloadPreview={... || disableDownloadFile}` (B31, B32) có chủ ý không? Nó đổi hành vi preview cho khách đang bật `DISABLE_DOWNLOAD_FILE`.
4. `sign_requester`/`sign_step_*` trả chuỗi rỗng khi thiếu ảnh chữ ký (cả khi tick tắt): chấp nhận hay giới hạn trong nhánh tick?
5. #120044: ảnh tick lấy từ AppSetting; PL đã quyết bỏ asset nội bộ (revert `ff144608`). Xác nhận URL tick của từng khách khác (mặc định tắt nên không ảnh hưởng).
6. #120214: khách khác có dùng DMS không? Nếu không, UI chỉ hiện khi tick `creatDms` nên không ảnh hưởng.

### Giới hạn quét

- Không build, không chạy test. Kết luận "merge sạch" dựa trên `git merge-tree` và đọc code.
- Không đọc code BE chi tiết ngoài việc xác nhận có `canDownloadFiles`, `canDownloadRequestFiles`, endpoint `dms-receiver-fields`, `watermark-footer.helper.ts` ở backend-rfa PL.
- Không chép khóa API/mật khẩu/token. Không có trong 28 file.

## RESCAN frontend-rfa: phần commit CŨ (`origin/v3.0.2..51401094`), đối chiếu tip mới

Trạng thái: HOÀN THÀNH. Repo `D:/temp7/v4/frontend-rfa` (chỉ đọc). PL tip `8dff5132`, v3.0.2 tip `758e4c19`, merge-base `a7f903af`.

### Tóm tắt đầu

- 83 commit thường cũ (`origin/v3.0.2..51401094`) đối chiếu từng cái (bảng A): `git cherry` vẫn 76 '+' / 7 '-', 130 commit gồm 47 merge, 18 nhóm: số cũ ĐÚNG. 62 commit không phải bot đều có trong PL-C cũ, 21 commit bot gom ở G18. Không commit nào bị sót.
- 19 file conflict cũ vẫn ĐÚNG khít (merge với `51401094`); tip mới `8dff5132` thêm 3 file (do 8 commit mới) và thêm hunk ở RFADetail (4 -> 5), RequestTypeDetail (2 -> 4). v3.0.2 tip mới (rfa-platform) không thêm conflict.
- Sai lệch tìm thấy ở báo cáo cũ: (1) 111620 KHÔNG có ở v3.0.2 (cũ ghi "đã có"); (2) banner lỗi khi ẩn tab Thiết lập chung nói quá (thanh đỏ trên cùng vẫn hiện, chỉ "Xem chi tiết" ẩn); (3) giả thuyết "chặn ký 119082 mọi lần" không đứng vững (React 17) nên hạ về TB; (4) QĐ 9: FE không có route `/open/rfa/{id}`.
- Dedupe (QĐ 1): 6 bản cài đặt, 4 biến thể; ngay trong PL tip, FE (b) khác BE (c). BE v3.0.2 = (b). Bảng ví dụ số K1-K7 ở D.1; cần người dùng chọn kết quả mong đợi cho K1 và K5.
- "Conflict ngầm" quan trọng: `workflow-rule-service.ts` ra công thức v3.0.2 im lặng; 3 hunk im lặng của `eb5d46cc`; 4 chỗ `customStatusEn` sót; BE v3.0.2 không có các cờ bước của PL; Excel Arising không có EN ở cả hai BE; pin `@ngo/core` 2.4.20 của PL thiếu merge DOJI của core.
- Doji (`ed4b9253`) chỉ giao với PL ở `package.json`/`yarn.lock`, `RFAList.tsx`, `SearchList.tsx` (hunk không chồng); không có xung đột logic ngoài N8, N9 (xem C.3).

### A. Bảng 83 commit thường (`git log --no-merges origin/v3.0.2..51401094`)

`git cherry` MỚI: `origin/v3.0.2` so với `51401094` cho 76 '+' và 7 '-' (đúng số cũ). Với tip mới `origin/V4.PL.0`: 84 '+' và 7 '-' (8 commit thường mới, đều là + : 76 + 8 = 84). 130 commit cũ gồm 47 merge và 83 thường (khớp báo cáo cũ). 7 commit '-' (patch đã có tương đương ở v3.0.2): `3f84ff74`, `2ca1f144` (111257), `74bc76b4` (110362), `ca7eca7d` (111187), `b35f828c` (113635), `6b9b09bb` (112993), `cf5b3cf7` (114791). v3.0.2 đã đi từ `3d121f35` lên `758e4c19` (4 commit: #120198 rfa-platform, "Chuyển sang con 55"): chỉ thêm `azure-pipelines.rfa-platform.yml`, `docker-compose.rfa-platform.yml`, env `rfa-platform`, 2 dòng `02.apps/01.main/package.json`, 1 dòng `package.json` (script). Không đụng file code nào mà PL đụng (đã kiểm `git diff 3d121f35 origin/v3.0.2 --stat`: 6 file, +73).

Cột "cherry": '+' = chưa có patch tương đương ở v3.0.2, '-' = đã có. Cột cuối: "Đúng" nghĩa nhận định ở PL-C cũ không đổi theo tip mới; nếu file bị 8 commit mới (#120044, #119952, #120214, #120252) sửa tiếp thì ghi tên file (phần đó do agent khác xét).

| # | hash | ngày (dd/mm, năm 2026) | ticket | tác dụng | cherry | trong PL-C cũ | còn đúng ở tip mới `8dff5132` |
|---|---|---|---|---|---|---|---|
| 1 | `b88227ff` | 14/12 | #119011 | bump @ngo/core 2.4.20 (package.json, yarn.lock) | + | Có (G15/G17) | Đúng |
| 2 | `90e790ca` | 14/12 | #119011 | bump core 2.4.19-2 + truyền fallbackLogoUrl cho MobileAppPromotion (App.tsx) | + | Có (G15) | Đúng |
| 3 | `cfcf000b` | 14/12 | #119011 | mount MobileAppPromotion trong App.tsx | + | Có (G15) | Đúng |
| 4 | `2822c214` | 05/12 | #119058 | nâng version core/rfa | + | Có (G17) | Đúng |
| 5 | `10b73787` | 03/12 | Bug 119082 | viết lại show() UpdatePositionDigitalSignModal: session id, chờ PDF, isDocLoaded, firstDownloadStarted, toast load-pdf-sign-fail | + | Có (G8) | Đúng; file này bị 8 commit mới sửa thêm: UpdatePositionDigitalSignModal.tsx |
| 6 | `3ec40436` | 27/11 | (nâng version) | bump version core/rfa | + | Có (G17) | Đúng |
| 7 | `54a06ad4` | 30/10 | Task 116901 | chỉ thêm .plans (auto approve nếu trùng người trình) | + | Có (G17) | Đúng |
| 8 | `e54327fb` | 21/10 | (bot) | DOCS-SYNC README | + | Có (nhóm G18, không liệt kê hash) | Đúng |
| 9 | `6de580f5` | 20/10 | Bug 116469 | RFATodoList.tsx: 1 dòng truyền customStatus (cột trạng thái); thêm .plans | + | Có (G1) | Đúng |
| 10 | `7cee4410` | 19/10 | (bot) | DOCS-SYNC | + | Có (nhóm G18, không liệt kê hash) | Đúng |
| 11 | `eb5d46cc` | 19/10 | Bug 114517 | dedupe chỉ tính bước sau có skipWhenDuplicate + xóa khối wfStageEdit/canEditStage/isDraftRound trong RFADetail | + | Có (G7) | Đúng; file này bị 8 commit mới sửa thêm: 00.RFADetail.tsx |
| 12 | `d1018240` | 07/09 | AFT 114517 | workflow-step.ts + workflow-rule-service.ts: hoàn về công thức seen chỉ tính bước tích skipWhenDuplicate (+ .plans) | + | Có (G7) | Đúng |
| 13 | `ba034c7e` | 19/10 | (bot) | DOCS-SYNC | + | Có (nhóm G18, không liệt kê hash) | Đúng |
| 14 | `862fcc7a` | 16/10 | (bot) | DOCS-SYNC | + | Có (nhóm G18, không liệt kê hash) | Đúng |
| 15 | `44cec652` | 16/10 | Task 116210 | bỏ logic "chọn tất cả template" ở step setting | + | Có (G2) | Đúng; file này bị 8 commit mới sửa thêm: 01.IJsonWorkflowConfig.ts,02.WorkflowStepConfig.ts,01.WorkflowConfig.tsx,03.2.WorkflowConfigStepSetting.tsx |
| 16 | `940fda99` | 16/10 | Task 116210 | step.exportTemplates, Select đa chọn mẫu xuất ở WorkflowConfigStepSetting | + | Có (G2) | Đúng; file này bị 8 commit mới sửa thêm: 01.IJsonWorkflowConfig.ts,02.WorkflowStepConfig.ts,01.WorkflowConfig.tsx,03.2.WorkflowConfigStepSetting.tsx |
| 17 | `9a206231` | 15/10 | Task 116217 | customStatusEn VI/EN (38 file), getCustomStatusText | + | Có (G1) | Đúng; file này bị 8 commit mới sửa thêm: request-service.ts,01.IJsonWorkflowConfig.ts,01.WorkflowConfig.ts,02.WorkflowStepConfig.ts,00.RFADetail.tsx,00.RFAMobileDetail.tsx,02.WorkflowTemplateDetail.tsx,03.GeneralTab.tsx |
| 18 | `9c9a57d0` | 16/10 | Bug 116229 | thêm {ns}/i18n nhãn "Tìm kiếm" ở filter todo | + | Có (G14) | Đúng |
| 19 | `b4b99dfd` | 15/10 | (bot) | DOCS-SYNC | + | Có (nhóm G18, không liệt kê hash) | Đúng |
| 20 | `172338b7` | 15/10 | (bot) | DOCS-SYNC | + | Có (nhóm G18, không liệt kê hash) | Đúng |
| 21 | `cded9fe9` | 15/10 | 116209 | isWatermarkApproverStep: checkbox + chỉ 1 bước/quy trình | + | Có (G3) | Đúng; file này bị 8 commit mới sửa thêm: 01.IJsonWorkflowConfig.ts,02.WorkflowStepConfig.ts,01.WorkflowConfig.tsx,02.WorkflowConfigStep.tsx,03.2.WorkflowConfigStepSetting.tsx |
| 22 | `60cd829c` | 14/10 | (bot) | DOCS-SYNC | + | Có (nhóm G18, không liệt kê hash) | Đúng |
| 23 | `bbdfd933` | 14/10 | Task 116189 | tách removeDuplicateSteps ra commons/misc/workflow-step.ts, dùng cho nhân bản | + | Có (G7) | Đúng; file này bị 8 commit mới sửa thêm: 00.RFADetail.tsx |
| 24 | `6af53a6f` | 06/10 | (bot) | DOCS-SYNC | + | Có (nhóm G18, không liệt kê hash) | Đúng |
| 25 | `12c9fbed` | 06/10 | Task 115777 | 99.WorkflowStage: hiddenFlags, hiddenApproved, mũi tên chỉ khi còn bước sau | + | Có (G10) | Đúng |
| 26 | `2bb80913` | 06/10 | (không số) | notification.alertApprovedInAllStepsRejected + checkbox | + | Có (G9) | Đúng; file này bị 8 commit mới sửa thêm: 01.WorkflowConfig.ts,02.WorkflowTemplateDetail.tsx |
| 27 | `154cefcd` | 28/09 | (bot) | DOCS-SYNC | + | Có (nhóm G18, không liệt kê hash) | Đúng |
| 28 | `8b199949` | 28/09 | Bug 115414 | RESET_EFORM_FIELD, ẩn field kỹ thuật dept, PEOPLE user type trong lịch sử | + | Có (G6) | Đúng |
| 29 | `cebce064` | 26/09 | (bot) | DOCS-SYNC | + | Có (nhóm G18, không liệt kê hash) | Đúng |
| 30 | `6fd855fc` | 26/09 | Bug 115392 | ExportExcelButton: cột ngày from/to date,time + format | + | Có (G14) | Đúng |
| 31 | `0b5bdce0` | 24/09 | (bot) | DOCS-SYNC | + | Có (nhóm G18, không liệt kê hash) | Đúng |
| 32 | `f876eb18` | 24/09 | (upvs core) | bump core | + | Có (G17) | Đúng |
| 33 | `ee4fd0e3` | 24/09 | (curStepApprover) | FormGenerators prop curStepApprover; RFAMobileDetail state curStep | + | Có (G5) | Đúng; file này bị 8 commit mới sửa thêm: 00.RFADetail.tsx,05.FormGenerators.tsx,00.RFAMobileDetail.tsx |
| 34 | `7409ebfa` | 23/09 | 115118 | chỉ sửa .plans/PLAN-115118.md | + | Có (G5) | Đúng |
| 35 | `8f77bf43` | 23/09 | 115118 | fix cmt: dọn FormGenerators/RFADetail | + | Có (G5) | Đúng; file này bị 8 commit mới sửa thêm: request-service.ts,00.RFADetail.tsx,05.FormGenerators.tsx,00.RFAMobileDetail.tsx |
| 36 | `e1d6c4f7` | 23/09 | Task 115118 | setMainFormDefaultValueIfEmpty khi mở phiếu có dữ liệu | + | Có (G5) | Đúng; file này bị 8 commit mới sửa thêm: request-service.ts,00.RFADetail.tsx,05.FormGenerators.tsx,00.RFAMobileDetail.tsx |
| 37 | `b3e74f6c` | 22/09 | (không số) | hideStepWhenPrintApprovalHistory (step, in lịch sử, RFATabHistoryDetail) | + | Có (G4) | Đúng; file này bị 8 commit mới sửa thêm: request-service.ts,01.IJsonWorkflowConfig.ts,02.WorkflowStepConfig.ts,01.WorkflowConfig.tsx,02.WorkflowConfigStep.tsx,03.2.WorkflowConfigStepSetting.tsx |
| 38 | `562e3b41` | 14/09 | (bot) | DOCS-SYNC | + | Có (nhóm G18, không liệt kê hash) | Đúng |
| 39 | `cf5b3cf7` | 14/09 | Task 114791 | i18n nhãn donut dashboard | - | Có (G14) | Đúng |
| 40 | `18443e85` | 09/09 | (bot) | DOCS-SYNC | + | Có (nhóm G18, không liệt kê hash) | Đúng |
| 41 | `6b9b09bb` | 30/07 | Bug 112993 | chặn trùng tên mẫu xuất (check-exist-export-template-name) | - | Có (G13) | Đúng; file này bị 8 commit mới sửa thêm: request-type-service.ts,01.RequestTypeDetail.tsx |
| 42 | `54dd24e5` | 09/09 | (bot) | DOCS-SYNC | + | Có (nhóm G18, không liệt kê hash) | Đúng |
| 43 | `bf4926ba` | 08/09 | Bug 114257 | handleDigitalSignDone reload danh sách rồi đóng modal | + | Có (G8) | Đúng |
| 44 | `956412a8` | 05/09 | (bot) | DOCS-SYNC | + | Có (nhóm G18, không liệt kê hash) | Đúng |
| 45 | `d74b927d` | 05/09 | (pipeline) | Update claude review | + | Có (G16) | Đúng |
| 46 | `8634bdd1` | 05/09 | (không số) | nút Giữ nguyên quyết định không bị ẩn ở bước có ký nhúng | + | Có (G8) | Đúng |
| 47 | `ab39cc4c` | 04/09 | (bot) | DOCS-SYNC | + | Có (nhóm G18, không liệt kê hash) | Đúng |
| 48 | `51537d8b` | 04/09 | Task 114305 | DigitalSigningCard/StampCard/DigiSignStatusModal: gộp điều kiện loại bước needRepickApprover (3 dòng) | + | Có (G8) | Đúng; file này bị 8 commit mới sửa thêm: 08.DigitalSigningCard.tsx |
| 49 | `ce97f9fd` | 03/09 | Task 114305 | loại bước needRepickApprover khỏi "tình trạng ký số" | + | Có (G8) | Đúng; file này bị 8 commit mới sửa thêm: 08.DigitalSigningCard.tsx |
| 50 | `3125cc53` | 03/09 | (không số) | key song ngữ/i18n màn lịch sử | + | Có (G6) | Đúng |
| 51 | `36e0a8a3` | 03/09 | (bot) | DOCS-SYNC | + | Có (nhóm G18, không liệt kê hash) | Đúng |
| 52 | `b35f828c` | 17/08 | Bug 113635 | SearchList tìm kiếm (giữ keyword khi reset filter) | - | Có (G14) | Đúng |
| 53 | `3e105d9a` | 26/08 | (bot) | DOCS-SYNC | + | Có (nhóm G18, không liệt kê hash) | Đúng |
| 54 | `185ac329` | 26/08 | (không số) | lịch sử: nhãn nút *_en, ENABLE_ACTIVITY_REQUEST_TEXT, getEformCurrentData | + | Có (G6) | Đúng; file này bị 8 commit mới sửa thêm: 00.RFADetail.tsx |
| 55 | `f867895f` | 29/07 | (Merge Bug) | bump version | + | Có (G17) | Đúng |
| 56 | `725c87c7` | 23/07 | (version) | bump | + | Có (G17) | Đúng |
| 57 | `ce70dcc5` | 21/07 | (version) | bump | + | Có (G17) | Đúng |
| 58 | `d3e7af7f` | 21/07 | (version) | bump | + | Có (G17) | Đúng |
| 59 | `9ffe2be8` | 20/07 | (env) | env phulongsit | + | Có (G16) | Đúng |
| 60 | `0dca219d` | 20/07 | Bug 112629 | flattenFormFields, dedupe field, extractIds, NOT_CONTAIN, evaluateRule mặc định false | + | Có (G12) | Đúng |
| 61 | `b8e41338` | 14/07 | (bot) | DOCS-SYNC | + | Có (nhóm G18, không liệt kê hash) | Đúng |
| 62 | `71ad621c` | 08/07 | (pipeline) | pipeline FE phulongsit: template 80, compose, env, build:phulong -> buildonprem | + | Có (G16) | Đúng |
| 63 | `a8016ddf` | 07/07 | (bot) | DOCS-SYNC | + | Có (nhóm G18, không liệt kê hash) | Đúng |
| 64 | `ca7eca7d` | 05/06 | Bug 111187 | bắt buộc tên file tài liệu mẫu | - | Có (G14) | Đúng |
| 65 | `4640fbce` | 25/06 | (version) | bump | + | Có (G17) | Đúng |
| 66 | `daef32cb` | 25/06 | (version) | bump fe-core | + | Có (G17) | Đúng |
| 67 | `93e742e8` | 22/06 | (bot) | DOCS-SYNC | + | Có (nhóm G18, không liệt kê hash) | Đúng |
| 68 | `72972fed` | 18/06 | Bug 111664 | upversion @ngo/core (Trao đổi) | + | Có (G17) | Đúng |
| 69 | `f31d9248` | 18/06 | Bug 111667 | PeoplePicker dataInit=[] ở "Tự động chia sẻ với" | + | Có (G13) | Đúng |
| 70 | `99bdf2fb` | 18/06 | Bug 111665 | PermissionTab giữ giá trị cũ thay vì reset [] khi form không gửi | + | Có (G13) | Đúng; file này bị 8 commit mới sửa thêm: 01.RequestTypeDetail.tsx |
| 71 | `c008e523` | 17/06 | (version) | bump | + | Có (G17) | Đúng |
| 72 | `7e7846be` | 17/06 | Task 111625 | HIDE_WORKFLOW_GENERAL_TAB: ẩn tab Thiết lập chung | + | Có (G11) | Đúng; file này bị 8 commit mới sửa thêm: 02.WorkflowTemplateDetail.tsx |
| 73 | `fa90858f` | 17/06 | Bug 111620 | SearchList chống race khi lọc | + | Có (G14) | Đúng |
| 74 | `3f84ff74` | 08/06 | Bug 111257 | seen = mọi bước sau (tinh chỉnh) | - | Có (G7) | Đúng; file này bị 8 commit mới sửa thêm: 00.RFADetail.tsx |
| 75 | `2ca1f144` | 08/06 | Bug 111257 | dedupe: không bỏ qua khi trùng người bước sau, thêm file | - | Có (G7) | Đúng |
| 76 | `88dbe627` | 02/06 | Bug 111036 | import tham chiếu nhận header Loại/Tiêu đề | + | Có (G14) | Đúng |
| 77 | `c848b4af` | 26/05 | (KPI) | sửa chính tả tiêu đề báo cáo KPI | + | Có (G14) | Đúng |
| 78 | `dbb4b082` | 20/05 | (pipeline) | Update pipeline | + | Có (G16) | Đúng |
| 79 | `c5cfb6c3` | 20/05 | (pipeline) | Update PR review (xóa claude_pr_review.py) | + | Có (G16) | Đúng |
| 80 | `74bc76b4` | 16/05 | Bug 110362 | điều kiện quy trình theo đơn vị trình | - | Có (G12) | Đúng |
| 81 | `23149d74` | 15/05 | (version) | nâng version | + | Có (G17) | Đúng |
| 82 | `ef4b7eeb` | 15/05 | (version) | update version | + | Có (G17) | Đúng |
| 83 | `397fccf2` | 15/05 | (không số) | lỗi history (field) | + | Có (G6) | Đúng |

### B. THEO COMPONENT / HÀM (tip PL `8dff5132` so với v3.0.2 tip `758e4c19`)

Ký hiệu: "merge sạch" = git không báo conflict (đã kiểm bằng `git merge-tree --write-tree origin/v3.0.2 origin/V4.PL.0`, cây merge `$(git merge-tree ...)`, chỉ ghi object). v3.0.2 tip chỉ khác `3d121f35` ở env/pipeline/docker `rfa-platform` + 2 dòng script (`02.apps/01.main/package.json`, `package.json`), nên mọi nhận định "v3.0.2" dưới đây đúng cho cả hai tip.

| # | Nhóm / hàm / file | PL làm gì (commit) | v3.0.2 tip hiện tại | Conflict? | Kết luận so với PL-C cũ |
|---|---|---|---|---|---|
| B1 | `customStatusEn` + `getCustomStatusText()` (`commons/constants/index.tsx:701`), 38 file (`9a206231`, `6de580f5`) | Thêm `customStatusEn` vào `RequestEntity`, `WorkflowConfig`, `StepJumpRule`, `stepJumpSetting.statusEn_*`; chọn EN theo `i18next.language`; PL tip có 77 chỗ gọi `getCustomStatusText` | v3.0.2 có 0 chỗ gọi, 123 chỗ dùng `customStatus` thô; BE v3.0.2 chỉ có `customStatusEn` ở 1 file (`hand-over.service.ts`) | Có: ModalTitle (import), StepJumpRuleDetail (`onSave`), 3 báo cáo, constants; còn lại merge sạch | Đúng. XÁC NHẬN 4 chỗ sót ở cây merge: `RFAList.tsx:2051` (`customStatus={record.customStatus}`), `ExportExcelButton.tsx:329` (`item.customStatus \|\| item.status`), `ITTicketReport.tsx:240,309`, `TabHandoverInformation.tsx:121`. Thêm: `RFAMobileDetail.tsx:2199-2201` và `RFATodoListTPBank.tsx:177,193` so sánh `customStatus` với hằng nghiệp vụ nên KHÔNG đổi |
| B2 | Dedupe "Bỏ qua nếu trùng người duyệt bước sau" (`removeDuplicateSteps`): `commons/misc/workflow-step.ts:4-36` (mới, `bbdfd933`), `workflow-rule-service.ts:847-883` (`d1018240`), RFADetail (`bbdfd933`, bỏ hàm nội bộ); `eb5d46cc` | Xem D.1. FE PL: công thức (b) ở cả 2 file | `workflow-rule-service.ts:1273-1309` (a, mutate); `00.RFADetail.tsx:2824-2856` (a, clone, guard `approvers.length>0`); BE v3.0.2 `workflow-start.service.ts:771-802` (b); BE PL `:760-792` (c) | RFADetail: 5 hunk (hunk 3 = hàm nội bộ, TS2440 nếu giữ cả import lẫn const). `workflow-rule-service.ts` merge SẠCH ra (a) vì PL net không đổi so base (đã soi cây merge: dòng 1282 `acc.flatMap`) | Đúng. Mới: BE v3.0.2 là (b), BE PL là (c); ngay trong PL tip FE (b) khác BE (c) |
| B3 | Khối `wfStageEdit`/`canEditStage`/`isDraftRound` trong `RFADetail` (`eb5d46cc`) | Xóa `useMemo canEditStage` cấp component, `if (canEditStage) setWfStageEdit(true)`, khối `else if (wfStageEdit)` (WorkflowStage + `draftRoundRender`), prop `isDraftRound`; điều kiện thành `!wfData?.workflow \|\| !!wfStageEdit` | Giữ nguyên code gốc của base (từ `7daf2281` Copy code v35); `canEditStage` xuất hiện 5 lần ở v3.0.2, 3 lần ở PL | 1 vùng báo conflict, 3 hunk còn lại merge im lặng (xem D.4) | Đúng. Không có commit nào trong 8 commit mới đụng vùng này (`git diff 51401094 origin/V4.PL.0` RFADetail chỉ thêm `canDownloadFiles` do #120252). Động cơ `eb5d46cc` vẫn KHÔNG xác minh được: plan 114517 không nhắc `wfStageEdit`/`draft` (đã grep) |
| B4 | Ký số: `UpdatePositionDigitalSignModal.show()` Bug 119082 `10b73787`; 114305 (`ce97f9fd`, `51537d8b`), 114257 (`bf4926ba`), keep-decision (`8634bdd1`) | Session id chống race, chờ PDF (`firstDownloadStarted` + `firstDownloadPromise` dòng 242-330), `isDocLoaded`, nút Ký disable, toast `load-pdf-sign-fail`; loại bước `needRepickApprover` khỏi "tình trạng ký số" | v3.0.2 dùng `UpdatePositionDocumentSign.tsx` local 1477 dòng + `LoadingSignVnpay`; `loadPos` (dòng 894) không async, đọc `docs` là prop | Modal: nay có 2 hunk conflict (tip mới, do #120044 sửa thêm vùng ký nhanh/`fallbackSign`); trước 8 commit mới là merge sạch. 114305: DigitalSigningCard cũng bị 120044 sửa | Đúng về nội dung 119082. Phân tích guard xem D.6 (giữ "chưa kiểm chứng động", nhưng có phản biện) |
| B5 | Cấu hình bước quy trình: `exportTemplates` (116210 `940fda99`, `44cec652`), `isWatermarkApproverStep` (`cded9fe9`), `hideStepWhenPrintApprovalHistory` (`b3e74f6c`), `alertApprovedInAllStepsRejected` (`2bb80913`); `03.2.WorkflowConfigStepSetting.tsx`, `02.WorkflowConfigStep.tsx`, `01.WorkflowConfig.tsx`, `WorkflowStepConfig` | Thêm cờ/ô nhập vào cấu hình bước và `jsonSetting.notification` | v3.0.2 không có các cờ này; v3.0.2 có nhóm 3 field `allowNotifyApproverWhenStepRejected`/`stepsRejectedForNotifyApprover`/`stepsReceiveNotifyWhenRejected` ở `WorkflowTemplateDetail` | Các file step: merge sạch (nhưng 8 commit mới sửa tiếp `IJsonWorkflowConfig`, `WorkflowStepConfig`, `StepSetting`). `WorkflowTemplateDetail.tsx`: 4 hunk conflict | Đúng. BE v3.0.2 không có `hideStepWhenPrintApprovalHistory`, `isWatermarkApproverStep`, `alertApprovedInAllStepsRejected`, `exportTemplates` ở step (0 file, đã grep): FE hiện cờ mà BE không dùng nếu không merge BE |
| B6 | Banner lỗi lưu quy trình khi `HIDE_WORKFLOW_GENERAL_TAB` (111625 `7e7846be`) | `hideGeneralTab = settings.getSettingAsBoolean(HIDE_WORKFLOW_GENERAL_TAB)`, ẩn `Tabs.TabPane General`, bỏ load categories, tab mặc định `Flow` (`02.WorkflowTemplateDetail.tsx:105,114,155,770,1534`) | `handleOk` có `listErrorFields`, `showDetailFieldError`. Thanh đỏ trên cùng (`:1623`, hiện lỗi đầu tiên) NẰM NGOÀI Tabs; panel chi tiết lỗi (`:1680-1700`) NẰM TRONG `TabPane General`, mở bằng nút "Xem chi tiết" (`:1642`) | Cùng file, khác chức năng, git không báo vùng riêng | SỬA nhận định cũ: banner không "mất hẳn". Xem mục "Phát hiện sai lệch" #2 |
| B7 | Export Excel báo cáo client (ArisingType, RFAArising, FaControl): `getCustomStatusText` | PL vẫn dựng xlsx ở client (`importXlsx`, `exportExcel`) | v3.0.2 gọi BE async: `reportService.exportRequestTypeReport` (`ArisingTypeReport.tsx:246`), `exportArisingReport` (`RFAAraisingReport.tsx:362`), `exportFaControlSheet` (`FaControlSheet.tsx:185`); BE `report.service.ts` projection `customStatus` ở `getDataForArrsing:797`, `getDataArisingTypeReport:2527`, không có EN | 3 file × 2 hunk conflict | Đúng; xác minh thêm: PL BE cũng KHÔNG thêm `customStatusEn` vào `report.service.ts` (chỉ ở `fa-control-sheet`, `request-status-report`, `rfa-control-sheet`, `rfc-control-sheet`) nên Excel báo cáo Arising/Loại yêu cầu sẽ chỉ VI dù lấy v3.0.2 |
| B8 | Export Excel danh sách `ExportExcelButton.tsx` (115392 `6fd855fc`) | Thêm 4 cột `additional.dataEform.from_date/to_date/from_time/to_time`, format cứng `DD/MM/YYYY` / `DD/MM/YYYY HH:mm:ss` | v3.0.2 (commit Doji `ed4b9253`) thêm `formatDate ?? format` theo cấu hình cột cho lưới `RFAList`/`SearchList`, không đụng export | Merge sạch | Đúng. Va chạm logic nhẹ: nếu khách (Doji) cấu hình `format` khác cho cột ngày thì lưới theo cấu hình, Excel PL cứng `DD/MM/YYYY` |
| B9 | Count sidebar | PL KHÔNG đổi FE (`count-sidebar-service.ts` có ở cả hai, không nằm trong `git diff a7f903af 51401094`) | Giống | Không | Phần FE không có gì. Toàn bộ vấn đề (TTL 120, `COUNT_SIDEBAR_MAX_COUNT`) là BE |
| B10 | Link email `buildRfaEmailLink`, route `/open/rfa/{id}` | FE không có route `/open/...` ở CẢ HAI nhánh (`git grep "/open/"` rỗng); chỉ BE PL có `buildRfaEmailLink`, `APP_LINK_BASE_URL` | BE v3.0.2: 0 file có 2 tên này | Không có phía FE | QĐ 9 "xác nhận FE có route `/open/rfa/{id}`": kết quả = KHÔNG có, link sẽ rơi vào `<Route path="*" Navigate to /rfa/dashboard>` (`App.tsx`) trừ khi core/SharePoint xử lý. Cần xác nhận với PL link này dùng để mở gì |
| B11 | `MobileAppPromotion` mount (`cfcf000b`, `90e790ca`, `b88227ff`) | `App.tsx` `AppInner` mount `<MobileAppPromotion isMobileBuild={appConfig.FX_MOBILE} isOfficeAddin={appConfig.FX_OFFICE_ADDIN} fallbackLogoUrl={VITE_LOGO_URL}>`, bump core 2.4.20 | v3.0.2 viết lại `mount.tsx` (+128) và `index.tsx` (-173) nhưng `mount.tsx:63` vẫn render `<App />` và `config.ts` giữ `FX_MOBILE` | Merge sạch (App.tsx không bị v3.0.2 sửa); phụ thuộc core 2.4.20 | Đúng. Làm rõ: `vite.config.ts` v3.0.2 Joi (44 khóa, không `.unknown()`) KHÔNG có `VITE_FX_MOBILE` nên đặt khóa này trong file `.env.*` sẽ làm build ném lỗi `"VITE_FX_MOBILE" is not allowed`. Mọi khóa trong env phulongsit/phulonguat của PL đều có trong Joi (đã đối chiếu) |
| B12 | eForm giá trị mặc định theo bước (115118: `e1d6c4f7`, `8f77bf43`, `ee4fd0e3`) `05.FormGenerators.tsx`, `RFAMobileDetail` | `setMainFormDefaultValueIfEmpty`, `curStepApprover` | v3.0.2 không đổi các hàm này | Nay conflict `05.FormGenerators.tsx` (1 hunk, do #120252 sửa cùng file); trước đó sạch | Đúng, cần core 2.4.20 (`FormGeneratorRef.setDefaultValueIfEmpty`) |
| B13 | Lịch sử hoạt động: `getActivityLabel` + `ENABLE_ACTIVITY_REQUEST_TEXT` (`185ac329`, `3125cc53`, `8b199949`, `397fccf2`), `RFATabHistoryDetail.tsx`, `01.ActivityRFADetail.tsx`, `activity-log.service.ts` | `RFATabHistoryDetail.tsx:146-158`: nếu cờ tắt trả nhãn không nối "tờ trình"; bước ẩn theo `hideStepWhenPrintApprovalHistory`; fallback `t(activity-${action}, action)` | v3.0.2 luôn nối "tờ trình" (`:209`) và có `ACTIVITY_DEFAULT_LABEL['handover-request']` (`:24`), `field-security.ts` | RFATabHistoryDetail 4 hunk, ActivityRFADetail 1, activity-log.service 1 | Đúng. Cờ `ENABLE_ACTIVITY_REQUEST_TEXT` có trong enum PL (`constants:1217`), 0 chỗ ở v3.0.2 |
| B14 | Điều kiện quy trình: `condition-func.ts`, `ConditionCard.tsx` (`74bc76b4`, `0dca219d`) | `flattenFormFields`, `extractIds`, `NOT_CONTAIN`, `evaluateRule` | v3.0.2 đã có hầu hết: line-check `0dca219d` 30/32 dòng, `74bc76b4` 17/17; thêm `or` cho `CONTAIN` (3 nơi), `resolveClauseFieldConfig`, `validateClauses` | `condition-func.ts` 3 hunk, `ConditionCard` 1 (format) | Đúng. Lấy v3.0.2 |
| B15 | Loại yêu cầu: `01.RequestTypeDetail.tsx` (111665/111667/112993), `04.PermissionTab.tsx` | giữ giá trị cũ, `PeoplePicker dataInit={[]}`, chặn trùng tên mẫu | v3.0.2 có 112993 (45/48 dòng); PeoplePicker core v3.0.2 mặc định TẮT recent cache (`ENABLE_PEOPLEPICKER_RECENT_CACHE`, `PeoplePicker.tsx:381`, `|| false`) | `01.RequestTypeDetail.tsx` nay 4 hunk (trước 2; 120214/120252 sửa thêm) | Đúng. `dataInit={[]}` vô hại với core v3.0.2 |
| B16 | `99.WorkflowStage.tsx` (115777 `12c9fbed`) | `hiddenFlags`, `hiddenApproved`, mũi tên | không đụng file này | Sạch | Đúng |
| B17 | Search/list vặt: `SearchList.tsx` (111620 `fa90858f`, 113635 `b35f828c`), `RFATodoFilterForm` (116229), `ReportWrapper` KPI, `ReferenceImportExcelModal` (111036), `DocumentTemplateModal` (111187), `DoughnutChartDashboard` (114791) | `fetchSeqRef` chống race (111620); khác theo ghi chú nhóm | v3.0.2: 113635, 111187, 114791 có (cherry '-', 100%); 111620 KHÔNG có (`fa90858f` 0/3 dòng; v3.0.2 `SearchList.tsx` không có `fetchSeqRef`); 111036: 0/3 dòng (v3.0.2 sửa khác bằng `headerKeys`) | `SearchList` merge sạch (Doji sửa vùng khác: `formatDate`) | SAI ở PL-C cũ: xem "Phát hiện sai lệch" #1 |
| B18 | Hạ tầng: pipeline/docker/env phulongsit/phulonguat, `scripts/claude_pr_review.py` | PL đổi template, `buildonprem`, xóa script (954 dòng) | v3.0.2 thêm `rfa-platform` (env/pipeline/docker); `azure-pipelines.claude.yml` hai nhánh giống y (diff rỗng) | `02.apps/01.main/package.json` conflict (script) | Đúng. Ghi chú: `package.json` (root) tip v3.0.2 thêm 1 dòng (script `rfa-platform`), conflict `package.json` vẫn là dòng `@ngo/core` |
| B19 | Bump version / `.plans` / bot | 13 commit bump, `54a06ad4`, 21 commit DOCS-SYNC | `@rfa` lib 0.0.99, core 2.4.19 | `01.libs/01.rfa/package.json`, `package.json`, `yarn.lock` | Đúng |


### C. CONFLICT

#### C.1 Kiểm lại 19 file conflict cũ bằng `git merge-tree --write-tree` mới

- Merge `origin/v3.0.2` (758e4c19) với `51401094` (tip PL cũ): ĐÚNG 19 file, trùng khít danh sách PL-C cũ mục B.2.1 (so từng tên file).
- Merge với tip PL mới `8dff5132`: 22 file. 3 file mới do 8 commit mới (agent khác xét): `commons/services/request-type/request-type.ts`, `03.rfa-detail-parts/05.FormGenerators.tsx`, `08.digital-sign/UpdatePositionDigitalSignModal.tsx`. Hai file cũ có thêm hunk: `00.RFADetail.tsx` 4 -> 5 hunk (hunk import, do `resolveCanDownloadFiles` của #120252), `01.RequestTypeDetail.tsx` 2 -> 4 hunk.
- Số hunk `<<<<<<<` hiện tại: package.json (lib) 1, constants 1, activity-log.service 1, request-type.ts 1 (mới), RFADetail 5, ModalTitle 1, FormGenerators 1 (mới), RFATabHistoryDetail 4, ActivityRFADetail 1, UpdatePositionDigitalSignModal 2 (mới), ArisingTypeReport 2, RFAAraisingReport 2, FaControlSheet 2, ReportWrapper 1, WorkflowTemplateDetail 4, RequestTypeDetail 4, ConditionCard 1, condition-func 3, StepJumpRuleDetail 1, 01.main/package.json 1, package.json 1, yarn.lock 2.
- Nội dung từng file (PL làm gì, v3.0.2 làm gì, cách giải) trong PL-C cũ B.2.1: ĐÚNG, không đổi, ngoại trừ các chỉnh ở mục "Phát hiện sai lệch". Cụ thể xác nhận lại bằng đọc code: #7 RFADetail (hunk 2837-2873 là hàm nội bộ `removeDuplicateSteps` -> TS2440 nếu giữ cả import ở dòng 64), #11-13 báo cáo (v3.0.2 gọi BE), #15 WorkflowTemplateDetail (4 hunk), #18 condition-func (`CONTAIN` or ở v3.0.2).
- Tip v3.0.2 mới (4 commit rfa-platform) không thêm conflict: chỉ thêm file mới, và 1 dòng ở hai `package.json` (script), nằm ở vùng khác với chỗ PL sửa (hunk `package.json` vẫn là dòng `@ngo/core`; `02.apps/01.main/package.json` vẫn là script `build:phulong*`; chưa thử merge thật vì chỉ đọc, kết quả `merge-tree` là nguồn).

#### C.2 "Conflict ngầm" (git không báo, logic đụng nhau)

| # | Điểm | Vị trí | Mô tả | Mức |
|---|---|---|---|---|
| N1 | `workflow-rule-service.ts` ra công thức (a) | `:1273-1309`, `:1282 acc.flatMap` (đã soi cây merge) | PL net không đổi so với base (111257 rồi 114517 triệt tiêu) nên git lấy v3.0.2. `misc/workflow-step.ts` là (b). Hai nơi trong FE cho kết quả khác | Cao |
| N2 | 3 hunk im lặng của `eb5d46cc` trong RFADetail | xem D.4 | Nếu chỉ giữ khối `else if (wfStageEdit)` của v3.0.2 thì khối thành code chết | Cao |
| N3 | `customStatusEn` sót ở màn mới của v3.0.2 | xem B1 | 4 vị trí | Thấp (4 dòng) |
| N4 | Excel báo cáo Arising/Loại yêu cầu không có EN | FE gọi BE `exportArisingReport`, `exportRequestTypeReport`; BE `report.service.ts:797, 2527` chỉ `customStatus`; PL BE không thêm EN vào `report.service.ts` | Lấy v3.0.2 thì Excel chỉ VI; muốn EN cần việc BE mới (cả hai nhánh) | TB |
| N5 | FE cờ cấu hình bước mà BE v3.0.2 không có | `hideStepWhenPrintApprovalHistory`, `isWatermarkApproverStep`, `alertApprovedInAllStepsRejected`, step `exportTemplates`, activity `reset-eform-field`, `toStepUuid` (đối chiếu `backend-rfa` v3.0.2: 0 file mỗi khóa; PL: 4/4/2/-/1/1 file) | Nếu merge FE mà không merge BE thì cờ "không hiệu lực". Riêng `exportTemplates` step: BE v3.0.2 `workflow.service.ts:1435-1449 handleGetExportTemplates` vẫn lọc mẫu theo request-type và `portrait`, bỏ qua lựa chọn của người dùng ở bước | Cao nếu tách BE |
| N6 | Cờ `ENABLE_ACTIVITY_REQUEST_TEXT` | `RFATabHistoryDetail.tsx:146-158` (PL) | Mặc định tắt (không có bản ghi AppSetting) làm lịch sử của MỌI khách trên v3.0.2 mất chữ "tờ trình" so với hiện nay (v3.0.2 `:209` luôn nối) | TB |
| N7 | Ba công thức dedupe giữa FE và BE | D.1 | Preview FE != BE thật | Cao |
| N8 | Export Excel danh sách ngày cứng vs `formatDate` cấu hình (Doji) | `ExportExcelButton.tsx` (PL, 115392) vs `RFAList.tsx:713`, `SearchList.tsx:334,853` (Doji `ed4b9253`) | Lưới theo `format` cấu hình, Excel cứng `DD/MM/YYYY` | Thấp |
| N9 | Pin `@ngo/core` | root `package.json` | PL core 2.4.20 (nhánh `frontend-core/V4.PL.0`) KHÔNG chứa merge DOJI của core v3.0.2 (`a3433f4`, `8b3b260` 2026-12-10: preview, comment, TinyMCE, related-item, PageContainer). Nếu FE pin 2.4.20 gốc của PL thì mất phần core mà `ed4b9253` (Doji) phụ thuộc; phải merge core PL vào core v3.0.2 rồi phát hành số mới (>= 2.4.21) | Cao |
| N10 | `VITE_FX_MOBILE` và Joi | `vite.config.ts` v3.0.2, 44 khóa, không `.unknown()` | Khóa không có trong Joi làm build ném lỗi; `VITE_FX_MOBILE` chưa có trong Joi (chỉ `VITE_FX_OFFICE_ADDIN`). Hiện env PL không đặt nó nên chưa lỗi; muốn bật mobile app promotion cho build mobile phải thêm vào Joi | Thấp |

#### C.3 Phần đụng code Doji đã nằm trong v3.0.2 (đối chiếu `doji/BAO-CAO-MERGE-DOJI-V3.0.1.md`)

Commit Doji FE duy nhất trên v3.0.2 so với base: `ed4b9253` (2026-12-10, thaihk): `RFANewComment.tsx` (+2), `ClientLogo.tsx` (16 dòng, logo HTML tùy biến), `RFAList.tsx` (1 dòng `formatDate ?? format`), `Dashboard.tsx` (+258), `SearchList.tsx` (+3), env `dojisit`, script `dojisit`, core 2.4.13 -> 2.4.19, `yarn.lock`.
Giao với 22 file conflict/ảnh hưởng của PL: chỉ `package.json` (+ `yarn.lock`, `02.apps/01.main/package.json`) và hai file không conflict `RFAList.tsx`, `SearchList.tsx`:
- `SearchList.tsx`: PL thêm `getCustomStatusText` (import, `:545`, `:895`) và `fetchSeqRef` (111620); Doji thêm `formatDate` vào interface `ColumnValue` (`:83`), `:334`, `:853`. Các hunk không chồng nhau, `git merge-tree` không báo conflict, nhưng cả hai cùng sửa phần xuất Excel của lưới tìm kiếm (`:853-895`): cần xem lại sau merge. Logic không loại trừ.
- `RFAList.tsx`: PL sửa cột `requestStatus` (cần thêm `getCustomStatusText` ở dòng 2051, thuộc N3), Doji sửa dòng 713. Không chồng.
- `Dashboard.tsx` (Doji +258) và `DoughnutChartDashboard.tsx` (PL 114791, v3.0.2 đã có): file khác nhau.
- `ClientLogo.tsx`, `RFANewComment.tsx`: PL không đụng.
- Với PL không có ảnh hưởng đến cờ Doji `LOGO_APP_CUSTOM_HTML_ENABLED`; rủi ro Doji duy nhất là N9 (core).

### D. Đối chiếu các QĐ cũ (mục 8 `BAO-CAO-MERGE-PL-V3.0.2.md`) với code FE tip mới

Chỉ xét phần frontend-rfa; phần BE ghi rõ khi tôi đối chiếu thêm.

| QĐ | Nội dung cũ | Kiểm với code tip mới | Kết luận |
|---|---|---|---|
| 1 | Dedupe, "4 bản, 3 công thức" | Thực tế 6 bản cài đặt, 4 biến thể (đúng như đính chính V9 trong mục 11 cũ). Đã chạy mô phỏng (xem D.1) | Đúng ý chính; số "4 bản/3 công thức" ở bảng mục 8 là số cũ, V9 đã sửa thành 6/4. Mới: PL tip tự mâu thuẫn FE (b) vs BE (c) |
| 4 | `wfStageEdit` giữ v3.0.2 + hoàn nguyên tay 3 hunk | Đúng; thực tế 4 vùng + 1 vùng import (V10 đã sửa). Không commit mới nào đụng vùng này | Đúng, động cơ vẫn chưa xác minh |
| 6 | `ENABLE_ACTIVITY_REQUEST_TEXT` | Đúng: PL `RFATabHistoryDetail.tsx:152` bỏ "tờ trình" khi cờ tắt; v3.0.2 luôn nối | Đúng |
| 8 | `Json.tsx` 112807 (frontend-core) | Không thuộc frontend-rfa, không kiểm ở đây | Ngoài phạm vi |
| 9 | Link email, "xác nhận FE có route `/open/rfa/{id}`" | FE `frontend-rfa` KHÔNG có route `/open/...` ở cả hai nhánh (`git grep "/open/"` rỗng trong `01.libs/01.rfa/src`, `02.apps/01.main/src`). Route hiện có: `/rfa/*`, `*` -> `/rfa/dashboard` (`App.tsx`) | Điều kiện của QĐ chưa thỏa; cần hỏi PL link mở bằng route nào (có thể do SharePoint/core xử lý) |
| 10 | Tự duyệt khi trùng người trình | FE PL chỉ có `54a06ad4` (`.plans`, 73 dòng), không đổi code FE | Chỉ BE; không có gì ở FE |
| 12 | `customStatusEn` ở điểm ghi mới của v3.0.2 | 4 chỗ FE xác nhận trong cây merge (B1/N3). Số dòng ở v3.0.2 gốc: `RFAList` 2050, `ExportExcelButton` 312; sau merge 2051, 329 (đã đúng như N2 cũ) | Đúng |
| 16 | Export Excel báo cáo: lấy v3.0.2, kiểm BE xuất EN | Đã kiểm BE: v3.0.2 `report.service.ts:797, 2527` chỉ `customStatus`; PL BE cũng không thêm EN vào `report.service.ts` | Đúng và rủi ro TB: lấy v3.0.2 cũng không có EN trong Excel Arising/Loại yêu cầu; cần việc BE mới |
| 21 | Ký số 119082 guard `firstDownloadStarted` | Xem D.6: giả thuyết "closure cũ" ở PL-C cũ KHÔNG đứng vững (React 17 + `ReactDOM.render`, `show()` chạy sau các `await`) | Nên hạ mức từ Cao về TB (khớp V16); vẫn nên test chạy thật. "Bỏ guard" vẫn là phương án an toàn nhưng không còn là bắt buộc |
| 25 | PeoplePicker recent | FE rfa chỉ có `dataInit={[]}` (111667). Core v3.0.2 `PeoplePicker.tsx:381`: `ENABLE_PEOPLEPICKER_RECENT_CACHE` mặc định `false` | `dataInit={[]}` vô hại và dư với core v3.0.2; QĐ phụ thuộc core, không ảnh hưởng FE rfa |
| 29 | Banner lỗi khi ẩn tab Thiết lập chung | Sửa mô tả (B6): thanh đỏ trên cùng hiển thị lỗi đầu tiên và số lỗi nằm ngoài Tabs nên vẫn thấy; chỉ phần "Xem chi tiết" (danh sách đầy đủ) mở trong `TabPane General` nên không xem được khi tab ẩn | Giữ đề xuất (a) nhưng mức rủi ro thấp hơn. Thêm: các trường bắt buộc nằm trong GeneralTab (tên, loại...) sẽ không sửa được khi tab ẩn |
| 31 | Merge BE cùng đợt FE | Xác nhận bằng grep BE: các khóa `hideStepWhenPrintApprovalHistory`, `isWatermarkApproverStep`, `alertApprovedInAllStepsRejected`, `reset-eform-field`, `toStepUuid`, `buildRfaEmailLink`, `APP_LINK_BASE_URL`, `MOBILE_APP_PROMOTION` có 0 file ở BE v3.0.2 | Đúng |

#### D.1 QĐ 1 chi tiết: 6 bản cài đặt, 4 biến thể, kết quả bằng số

Vị trí (đã đọc code):

| Bản | Nơi | `seen` tính từ | Hết người thì | Ghi chú |
|---|---|---|---|---|
| F1 | FE PL `commons/misc/workflow-step.ts:4-36` và `workflow-rule-service.ts:847-883` | bước sau CÓ tích | bước bỏ; bước ban đầu rỗng người thì giữ | `d1018240` sửa về cách này; `bbdfd933` tách ra module; RFADetail PL gọi bản module |
| F2 | FE v3.0.2 `workflow-rule-service.ts:1273-1309` (mutate) và `00.RFADetail.tsx:2824-2856` (clone, guard `approvers.length>0`) | MỌI bước sau | như F1 | Bug 111257 |
| F3 | BE PL `workflow-start.service.ts:760-792` | MỌI bước sau, NHƯNG nếu approver của bước đang xét trùng approver của bước sau KHÔNG tích thì giữ nguyên cả bước | bước bỏ, kể cả ban đầu rỗng | `931ebe7` (23/10) |
| F4 | BE v3.0.2 `workflow-start.service.ts:771-802` (= merge-base) | bước sau CÓ tích | bước bỏ, kể cả ban đầu rỗng | BE v3.0.2 không nhận 111257 |

Quy ước: `+` = tích "Bỏ qua nếu trùng", `-` = không tích; duyệt từ bước cuối lên. Kết quả là danh sách bước còn lại (đã chạy mô phỏng bằng script cài đặt đúng 4 biến thể trên):

| Ví dụ | F2 (FE v3.0.2) | F1 (FE PL, cũng BE v3.0.2 nếu người không rỗng) | F3 (BE PL) |
|---|---|---|---|
| K1 (lỗi 114517): B1+X, B2+X, B3+X, B4-X | chỉ B4 | B3, B4 | B1, B2, B3, B4 (không bỏ gì) |
| K2: B1+X, B2-X | chỉ B2 | B1, B2 | B1, B2 |
| K3: B1+X, B2+X, B3+X (cả 3 tích) | chỉ B3 | chỉ B3 | chỉ B3 |
| K4: B1+{X,Y}, B2-{X}, B3+{Y} | B2, B3 | B1{X}, B2, B3 | B1{X,Y}, B2, B3 |
| K5: B1+X, B2+X, B3-X | chỉ B3 | B2, B3 | B1, B2, B3 |
| K6: B1+ (không có ai), B2-X | B1 (rỗng), B2 | B1 (rỗng), B2 | chỉ B2 (BE bỏ B1; BE v3.0.2 F4 cũng bỏ) |
| K7: B1+A, B2-B, B3+A | B2, B3 | B2, B3 | B2, B3 |

Các ví dụ cần người dùng chọn là K1/K2/K4/K5 (K3, K7 cả ba giống nhau; K6 là khác biệt FE giữ bước rỗng, BE bỏ, độc lập việc chọn).

Ba lựa chọn cho người dùng:
- (a) kiểu F2: "người đã xuất hiện ở BẤT KỲ bước sau thì bước tích bị bỏ". K1 chỉ còn B4. Là hành vi lỗi theo plan 114517 (mất B1-B3).
- (b) kiểu F1/F4: "chỉ so với các bước sau cũng tích". K1 còn B3, B4; K5 còn B2, B3. Khớp plan 114517 và BE v3.0.2.
- (c) kiểu F3: "nếu trùng bước sau không tích thì giữ nguyên bước". K1 giữ cả B1-B4; K5 giữ B1-B3. Ý của `931ebe7` (mới nhất, 23/10); giữ nguyên toàn bộ approver kể cả người không xung đột (K4 B1 còn {X,Y}).
- Kể cả riêng trong tip PL hiện tại, FE (b) và BE (c) đã cho kết quả khác nhau ở K1/K4/K5: màn xem trước FE hiển thị khác quy trình BE thực chạy. Đề xuất giữ nguyên (b) cho cả FE `misc/workflow-step.ts` + `workflow-rule-service.ts` + BE; nếu PL xác nhận (c) mới là ý đồ thì áp (c) cho cả 3 nơi. Câu hỏi cho PL/BA: ở K1 và K5, người dùng mong đợi 2 hay 4 bước?
- Chú ý khi merge mặc định (không can thiệp): FE `workflow-rule-service.ts` = F2, FE `misc/workflow-step.ts` = F1, RFADetail tùy cách giải conflict, BE = F3 (BE v3.0.2 không đổi so với base nên git lấy PL). Tức 3 công thức cùng chạy.

#### D.4 QĐ 4 chi tiết (`wfStageEdit`)

Hunk thật trong `eb5d46cc` (đã đọc diff): (H1) xóa `useMemo canEditStage`; (H2) xóa `if (canEditStage) setWfStageEdit(true)`; (H3) điều kiện `!wfData?.workflow` -> `!wfData?.workflow || !!wfStageEdit`; (H4) xóa khối `else if (wfStageEdit)` (WorkflowStage + `draftRoundRender`); (H5) bỏ prop `isDraftRound`. Chỉ H4 nằm vùng conflict (hunk 4524-4564 trong cây merge); H1-H3, H5 git áp im lặng. Nên lấy toàn bộ `renderWFTab` của v3.0.2 làm nền rồi mới chèn phần PL không liên quan.
Mới ở tip: đã grep `canEditStage`: 5 lần ở v3.0.2, 3 lần ở PL tip. Không thấy tài liệu giải thích động cơ (`.plans/114517-...` không có từ `wfStageEdit`, `draft`, `WorkflowStage`).

#### D.6 QĐ 21 chi tiết (guard `firstDownloadStarted`)

- PL `show()` (`UpdatePositionDigitalSignModal.tsx:242-340`): `firstDownloadStarted` bật khi `docs[0].download()` được gọi; sau `await documentSignRef.current.loadData()` nếu chưa bật thì toast `load-pdf-sign-fail` và `return` (chặn ký).
- v3.0.2 `UpdatePositionDocumentSign.tsx`: `loadData = fetchData` (`:1069-1072`) gọi `await loadSigns()` rồi `loadPos(...)` (`:894`, KHÔNG async, IIFE không được await); trong IIFE không có `await` trước `loadDoc(docs[0])` (`:960`), và `loadDoc` gọi `pdf.download()` ngay dòng đầu (`:418`). Vì vậy khi `loadData()` trả về, `download()` của tài liệu đầu đã được gọi nếu `docs` không rỗng.
- Mối lo "closure cũ làm `docs=[]`" ở PL-C cũ không đứng vững: React là 17.x (`package.json`), render bằng `ReactDOM.render` (`mount.tsx:107`), `setPdfs(docs)` chạy sau nhiều `await` trong `show()` nên được flush đồng bộ, `useImperativeHandle` đã cập nhật trước `loadData()`.
- Rủi ro còn lại, đều chưa kiểm động: nếu `show()` bị gọi trong ngữ cảnh được React gộp (batch) sẽ quay lại giả thuyết cũ; `download()` lỗi mạng thì toast (đúng thiết kế); 8 commit mới (#120044) sửa tiếp chính file này (2 hunk conflict).
- Kết luận: mức TB, test thủ công ký VNPAY/CMC/nội bộ sau merge. Đã loại bỏ nhận định "chặn ký ở mọi lần mở" khỏi PL-C cũ.


### Phát hiện sai lệch so với báo cáo cũ

1. **111620 (search race) KHÔNG có ở v3.0.2** (cũ sai: `PHU-LUC-C` mục 0 dòng 17 và G14, `BAO-CAO-MERGE-PL-V3.0.2.md` dòng 17 liệt kê 111620 là "đã có sẵn"). Bằng chứng: `git cherry` cho `fa90858f` là '+'; v3.0.2 `07.search/01.SearchList.tsx` không có `fetchSeqRef`; kiểm theo dòng: 0/3 dòng thêm của commit có ở v3.0.2. Merge sạch sẽ MANG THÊM fix này sang (tốt, không phải việc phải làm). Cần sửa danh sách "đã có ở v3.0.2".
2. **Banner lỗi lưu quy trình (B.2.5 cũ) nói quá**: thanh đỏ trên cùng (`WorkflowTemplateDetail.tsx` v3.0.2 `:1623`, lỗi đầu tiên và số lượng) nằm ngoài Tabs nên vẫn hiện khi ẩn tab Thiết lập chung; chỉ panel "Xem chi tiết" (`:1680-1700`) nằm trong `TabPane General`. Rủi ro thật còn lại: không xem được danh sách lỗi đầy đủ và không sửa được các trường bắt buộc nằm trong GeneralTab khi tab bị ẩn. (QĐ 29 giữ đề xuất nhưng giảm mức.)
3. **Phân tích ký số 119082 (B.2.7, D.13 cũ) dựa trên giả thuyết sai**: "closure cũ khiến `docs=[]` nên `firstDownloadStarted=false`, chặn ký mọi lần mở". Không đứng vững với React 17 (render đồng bộ sau `await`) và với cấu trúc `loadPos` (không `await` trước `loadDoc`, `download()` gọi ngay). Nhất quán với V16 trong mục 11 của báo cáo chính (TB): nên hạ khỏi "Cao" ở PL-C và QĐ 21.
4. **Dedupe (B.2.2, D.1 cũ)**: nhận định cũ về BE v3.0.2 là "không tìm thấy mẫu `const seen = acc.flatMap`" (đúng, nhưng thiếu): BE v3.0.2 `workflow-start.service.ts:771-802` có công thức (b) y như base; BE PL là (a)+guard; mô tả "công thức thứ ba" ở PL-C đúng, nhưng chưa nêu rằng BE v3.0.2 = FE PL. Bảng QĐ 1 trong mục 8 vẫn ghi "4 bản, 3 công thức"; V9 (mục 11) đã sửa thành 6 bản/4 biến thể; tôi xác nhận 6/4 và bổ sung bảng ví dụ số ở D.1.
5. **Số liệu tip**: PL-C cũ nêu 98 file (+3276/-1474) và 19 file conflict: đúng cho `51401094`. Ở tip `8dff5132`: 110 file (+4719/-1560), 22 file conflict (3 file mới thuộc 8 commit mới). Không phải lỗi, chỉ cần cập nhật.
6. **"Chưa xác minh" cũ nay đã xác minh**: (a) `VITE_FX_MOBILE` có bị Joi chặn không: có, nếu khai trong `.env.*` (Joi không có khóa này, không `.unknown()`), hiện env PL không khai; (b) BE v3.0.2 + PL xuất EN ở 2 báo cáo Arising: KHÔNG (không bên nào thêm EN vào `report.service.ts`). (c) Mọi khóa env phulongsit/phulonguat của PL đều có trong Joi v3.0.2.
7. **Mới, chưa có ở báo cáo cũ**: QĐ 9 (FE không có route `/open/...`), `exportTemplates` step bị BE v3.0.2 bỏ qua (N5), `ENABLE_ACTIVITY_REQUEST_TEXT` ảnh hưởng mọi khách (N6), Doji: core 2.4.20 PL thiếu merge DOJI của core (N9).
8. Đối chiếu từng commit: không có commit nào bị bỏ sót hoặc ghi sai ngày/ticket trong PL-C cũ. 62 commit non-bot đều có hash trong PL-C; 21 commit `DOCS-SYNC` gom ở G18 (cũ ghi "~20", thực 21). Số `git cherry` cũ (76 '+', 7 '-') và 130/83/47 (gồm 47 merge) đều còn đúng.

### Câu hỏi cần quyết

1. **Dedupe (QĐ 1)**: ở ví dụ K1 (B1, B2, B3 tích, B4 không tích, cả bốn cùng người) nghiệp vụ mong đợi kết quả nào: chỉ B4 (F2, FE v3.0.2, lỗi 114517), B3+B4 (F1, FE PL và BE v3.0.2), hay cả B1-B4 (F3, BE PL `931ebe7`)? Và K5 (B1, B2 tích, B3 không tích, cùng người): B3 / B2+B3 / B1+B2+B3? Quyết định này áp cho cả 3 nơi (FE `workflow-step.ts`, FE `workflow-rule-service.ts`, BE `workflow-start.service.ts`).
2. QĐ 4: giữ khối `wfStageEdit` của v3.0.2 (hoàn nguyên tay 3 hunk) hay theo PL? Cần hỏi tác giả `eb5d46cc` (sonni) động cơ xóa.
3. QĐ 6: `ENABLE_ACTIVITY_REQUEST_TEXT` mặc định tắt (mất chữ "tờ trình" cho mọi khách) hay đảo mặc định/seed `true` cho khách khác?
4. QĐ 9: hỏi PL link `/open/rfa/{id}` mở bằng gì khi FE không có route này.
5. QĐ 21: chấp nhận giữ guard `firstDownloadStarted` (mức TB, test thủ công) hay bỏ guard cho chắc?
6. Pin `@ngo/core`: phải có bản core đã merge PL + DOJI (>= 2.4.21) trước khi FE pin; không dùng 2.4.20 gốc của PL.
7. Có muốn việc BE thêm `customStatusEn` vào `report.service.ts` (Excel Arising/Loại yêu cầu) trong đợt này không (cả hai nhánh đều chưa có)?
8. Cùng đợt merge BE với FE (QĐ 31) để các cờ bước (`isWatermarkApproverStep`, `hideStepWhenPrintApprovalHistory`, `alertApprovedInAllStepsRejected`, `exportTemplates` step) có tác dụng.

### Chưa xác minh / giới hạn

- Chưa chạy UI/BE thật; các ví dụ dedupe chạy bằng bản cài đặt lại của 4 biến thể đọc từ code, không phải từ ứng dụng.
- Động cơ `eb5d46cc` xóa khối `wfStageEdit`.
- 8 commit mới (#120044, #119952, #120214, #120252) do agent khác xét; ở đây chỉ ghi chỗ chúng chạm vào file/hunk cũ.
- `RESCAN` không chạy merge thật; kết quả conflict lấy từ `git merge-tree --write-tree` (có ghi object vào kho, không đổi ref/working tree).
