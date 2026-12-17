# Log chi tiết merge V4.PL.0 lên v3.0.2 (sau khi soát lại từng mục theo code)

Nhánh: `origin/v3.0.2` (bản chuẩn đã khóa, trùng v3.0.1) và `origin/V4.PL.0` (Phú Long), 7 repo `D:/temp7/v4`, ngày đo 2026-12-15. Số dòng là số dòng trong file ở đầu từng nhánh hôm nay. Chỉ đọc code, chưa chạy build/test; mục ghi "chưa xác minh" là suy từ đọc code.

Mỗi mục: V4.PL.0 làm gì, v3.0.2 làm gì, khác nhau ở đâu, ví dụ, ảnh hưởng, đề xuất, rủi ro, task, và **đính chính** so với báo cáo trước. Bảng tổng hợp và quyết định cần chốt: `BAO-CAO-MERGE-PL-V3.0.2.md` và `BANG-MERGE-PHULONG-V3.0.2.xlsx`.

## Mục lục

- [V1](#v1) Tự động phê duyệt khi người duyệt trùng người trình (backend-rfa) — rủi ro **TB**
- [V2](#v2) Count sidebar: cache, giới hạn đếm, invalidate — rủi ro **TB**
- [V3](#v3) Link trong email: APP_LINK_BASE_URL / activeTab=Exchange / bỏ dấu / thừa — rủi ro **Thấp**
- [V4](#v4) updateStepJump: trạng thái song ngữ (statusEn) x nhánh request_to_update — rủi ro **Cao**
- [V5](#v5) sendMailToApproves / getRejectPreviousApprovers: workEmail || loginName — rủi ro **TB**
- [V6](#v6) Job tự bỏ qua bước khi quá hạn SLA (skip-task-overdue.ts, mainFunction) — rủi ro **Thấp**
- [V7](#v7) Quyền trình startWorkflow (controller) và hành vi khi lỗi — rủi ro **Thấp**
- [V8](#v8) digi-sign-account.service.ts: validSigns, import NJRS_REQUEST/lodash, createDigisignInternalAccout, getUsersAndAccounts — rủi ro **Cao**
- [V9](#v9) Dedupe 'Bỏ qua nếu trùng người duyệt' - hàm removeDuplicateSteps (FE + BE, 2 nhánh) — rủi ro **Cao**
- [V10](#v10) Khối wfStageEdit / canEditStage / isDraftRound trong RFADetail (eb5d46cc) — rủi ro **Cao**
- [V11](#v11) Toán tử CONTAIN (and/or) cho field nhiều giá trị trong điều kiện quy tắc (condition-func.ts) — rủi ro **TB**
- [V12](#v12) Export Excel báo cáo Arising / Loại yêu cầu / FaControl: client vs server — rủi ro **TB**
- [V13](#v13) Thông báo email khi Từ chối: FE cấu hình (WorkflowTemplateDetail) + BE gửi mail — rủi ro **Thấp**
- [V14-Json.tsx](#v14jsontsx) Json.tsx (frontend-core): hoist fieldRules, dấu * bắt buộc, chặn ngày khi paste — rủi ro **TB**
- [V14-NativeCell.tsx](#v14nativecelltsx) NativeCell.tsx: cell ATTACHMENT gọi onCellChange ngay — rủi ro **Thấp**
- [V14-PeoplePicker.tsx](#v14peoplepickertsx) PeoplePicker.tsx: danh sách recent theo type (User/Group), cờ ENABLE_PEOPLEPICKER_RECENT_CACHE — rủi ro **Thấp**
- [V14-prepare-settings.ts](#v14preparesettingsts) prepare-settings.ts: enum AppSettingCode thêm MOBILE_APP_PROMOTION, APP_LINK_BASE_URL — rủi ro **Thấp**
- [V15](#v15) Dockerfile backend-core (và Dockerfile-job): node 24, vips/g++ cho sharp, --dns-result-order=ipv4first — rủi ro **Thấp**
- [V16](#v16) Modal vị trí ký số UpdatePositionDigitalSignModal - guard firstDownloadStarted (bug 119082) — rủi ro **TB**
- [N1](#n1) Tự xuất mẫu eForm khi duyệt (handleAutoAddFile) - nguồn danh sách mẫu xuất — rủi ro **Cao**
- [N2](#n2) customStatusEn thiếu ở các điểm ghi/hiển thị customStatus mới của origin/v3.0.2 (BE + FE) — rủi ro **TB**
- [N3](#n3) startWorkflow ném lỗi + rollback workflow/task mồ côi (#119647) và ảnh hưởng luồng tích hợp ECM — rủi ro **TB**
- [N4](#n4) Job UpdateUserHandleRequest cần AppSetting ENABLE_JOB_UPDATE_USER_HANDLE — rủi ro **TB**
- [N5](#n5) Count sidebar: giới hạn COUNT_SIDEBAR_MAX_COUNT=1000 và cache TTL 120s — rủi ro **TB**
- [N6](#n6) nj-request-scope còn import sót sau khi origin/v3.0.2 gỡ dependency — rủi ro **Thấp**
- [N7](#n7) workflow-rule-service.ts giữ acc.flatMap (v3.0.2) trong khi misc/workflow-step.ts (V4.PL.0) đổi — rủi ro **Cao**
- [N8](#n8) removeDuplicateSteps khai báo trùng trong RFADetail — rủi ro **TB**
- [N9](#n9) Gửi mail Từ chối cho người duyệt trước (getRejectPreviousApprovers) bỏ qua cờ DISABLE_SEND_MAIL_BY_LOGIN_NAME — rủi ro **Thấp**
- [N10](#n10) validSigns chỉ lấy account active:true, active nullable -> chữ ký INTERNAL cũ mất — rủi ro **Cao**
- [N11](#n11) missingDepartments.length === 0 -> .length (createDigisignInternalAccout) — rủi ro **Cao**
- [N12](#n12) Json.tsx hoist fieldRules bằng useMemo([fieldConfig.rules]) -> formData cũ — rủi ro **TB**
- [N13](#n13) /user/update-digi-sign gỡ @Permissions; updateDigiSignatures không kiểm chủ sở hữu — rủi ro **Cao**
- [T1](#t1) Chữ ký nội bộ / ký số: 112014, 116794, upload ảnh chữ ký — rủi ro **Cao**
- [T2](#t2) Trạng thái tùy chỉnh song ngữ customStatusEn (116217, 116469) — rủi ro **TB**
- [T3](#t3) Phần BE của tính năng chọn mẫu tự xuất theo bước (exportTemplates) — rủi ro **Cao**
- [T4](#t4) Watermark lấy theo bước cấu hình, chữ ký nhiều người, khổ ngang A4, bước Bảo lưu (xuất tờ trình) - phần BE — rủi ro **TB**
- [T5](#t5) In lịch sử phê duyệt ẩn bước (hideStepWhenPrintApprovalHistory) - phần BE — rủi ro **Thấp**
- [T6](#t6) eForm giá trị mặc định theo bước (defaultValueInstep) và reset field theo toStepUuid (115118) - phần FE + core — rủi ro **TB**
- [T7](#t7) Thông báo người đã/đang duyệt khi Từ chối (alertApprovedInAllStepsRejected) - phần BE — rủi ro **Thấp**
- [T8](#t8) Ẩn người duyệt/bước không có task trong sơ đồ quy trình (115777) — rủi ro **Thấp**
- [T9](#t9) Ẩn tab 'Thiết lập chung' của quy trình (111625, AppSetting HIDE_WORKFLOW_GENERAL_TAB) — rủi ro **TB**
- [T10](#t10) Link email theo APP_LINK_BASE_URL (/open/rfa/{id}) — rủi ro **TB**
- [T11](#t11) MobileAppPromotion (task 119011): popup/banner mở app mobile — rủi ro **Thấp**
- [T12](#t12) Bảng eForm: race attachment (112608), minWidth cột (112788), dấu * bắt buộc (112807), paste ngày (111837), `value` cho validate — rủi ro **TB**
- [T13](#t13) Đồng bộ DMS khi ký số; tìm user theo workEmail (tự duyệt); skipWhenDuplicate; heartbeat RabbitMQ - phần BE — rủi ro **TB**
- [T14](#t14) Loại yêu cầu: giữ giá trị cũ khi form không gửi onlySharedWith / disableWith... (111665, 111667) — rủi ro **Thấp**
- [T15](#t15) Export Excel danh sách yêu cầu: thêm cột ngày giờ eForm (115392) + export user (112754) — rủi ro **Thấp**
- [T16](#t16) Hạ tầng Phú Long: pipeline, Docker, compose, env, job ký số, task 117274 — rủi ro **TB**
- [P1](#p1) WorkflowService.handleGetExportTemplates bị origin/V4.PL.0 xóa — rủi ro **TB**
- [P2](#p2) origin/V4.PL.0 xóa 19 script package.json (commit f05c607) và đổi phiên bản @ngo/backend — rủi ro **Thấp**
- [P3](#p3) Logic tự duyệt inline (autoApproveWhenApproverIsRequester) bị thay bằng autoApproveTasksOfRequester (commit f48eaf0) — rủi ro **Cao**
- [P4](#p4) Biến VITE_USE_CUSTOM_PDF_VIEWER bị bỏ khỏi env phulongsit/phulonguat production — rủi ro **TB**
- [P5](#p5) AppSetting ENABLE_ACTIVITY_REQUEST_TEXT (commit 3125cc53): hậu tố 'tờ trình' ở nhãn lịch sử hoạt động — rủi ro **TB**


---
## A. Tính năng vênh (conflict trực tiếp)

### V1 — Tự động phê duyệt khi người duyệt trùng người trình (backend-rfa)

- **Rủi ro:** TB
- **Repo / file:** libs/rfa/src/services/workflow/workflow-start.service.ts:backend-rfa; libs/rfa/src/services/workflow/workflow-approve.service.ts:backend-rfa; libs/rfa/src/services/workflow/workflow-sendemail.service.ts (lookup người duyệt theo email):backend-rfa; libs/rfa/src/consts/index.ts (AUTO_APPROVE_WHEN_APPROVER_IS_REQUESTER_DESCRIPTION):backend-rfa

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0 viết lại hoàn toàn bằng 1 hàm dùng chung `WorkflowApproveService.autoApproveTasksOfRequester(requestId, taskIds, step)` (workflow-approve.service.ts:1285-1350), commit f48eaf0 (hadh, 2026-10-30, Task 116901).
- Điều kiện kích hoạt duy nhất: `step.autoApproveWhenApproverIsRequester` bật (dòng 1290). Task khớp khi `approver.type === User` và (user id trùng requester HOẶC principal id trùng) (dòng 1302-1309). KHÔNG còn điều kiện `allApproverInCurrStep.length === 1` và KHÔNG còn giới hạn chỉ bước đầu.
- 3 nơi gọi: (1) startWorkflow workflow-start.service.ts:739-744 `await this.wfApproveService.autoApproveTasksOfRequester(itemId, newTasks.map(t=>t.id), listStep[0])` (đặt sau `this.sendEmailAfterStartWorkflow(itemId)` dòng 737, trước handleAutoIntegration dòng 746); (2) restartWorkflow workflow-start.service.ts:1090-1097 `return autoApproveResult || resultReq`; (3) approveWorkflow: dòng 635-636 gán `nextStepAutoApprove = { taskIds, step: nextStep }` (nằm TRONG khối `if (nextStepTasks)` tạo task bước kế), rồi dòng 1101-1107 gọi sau khi đã ghi xong phiếu và invalidate sidebar, trả `autoApproveResult` nếu có.
- Mỗi task: bỏ qua nếu không còn IN_PROGRESS (dòng 1317); gọi approveWorkflow với approverEmail = `requester.loginName || requester.workEmail`, tham số thứ 19 `autoApproveByRequester=true` => outcome `AUTO_APPROVED` (workflow-approve.service.ts:412); lỗi từng task chỉ logger.error, nuốt (dòng 1342, 1347).
- Mô tả (description) lấy từ i18n key `rfa-detail-auto-approve-approver-is-requester` (getAutoApproveByRequesterDescription, dòng 1352-1362; ưu tiên vi, fallback en, fallback cứng 'Tự động phê duyệt do người phê duyệt trùng với người trình'). Không còn đọc AppSetting AUTO_APPROVE_WHEN_APPROVER_IS_REQUESTER_DESCRIPTION.
- Khối tính cũ trong approveWorkflow (v3.0.2 dòng 355-377, 377, 443) bị xóa; khi requester tự bấm duyệt thủ công thì description = ghi chú thật, outcome = APPROVED.
- Phụ trợ cùng nhóm: commit 8dd4d61 (hadh, 2026-06-19, Bug 111285) đổi tra user theo approverEmail từ `{loginName}` sang `{$or:[{loginName},{workEmail}]}` (workflow-approve.service.ts:170, và cancel:103, reject:66, return:74, workflow.service.ts:203,847).

**origin/v3.0.2 làm gì:**

origin/v3.0.2 KHÔNG đổi gì ở vùng này kể từ merge-base; vẫn là logic inline cũ ở 2 nơi (git log -S trên v3.0.2 không có commit nào đụng `autoApproveWhenApproverIsRequester` sau merge-base; dòng blame: 3ab8b6b haihm 2025-11-27 và 068676c hadh 2026-01-06, đều trước merge-base).
(a) workflow-start.service.ts:726-762: chỉ xử lý `newTasks[0]` của bước đầu, điều kiện `(approverUserId===requesterUserId || approverPrincipalId===requesterPrincipalId) && firstTask.allApproverInCurrStep.length === 1` (dòng 737-740); mô tả = AppSetting AUTO_APPROVE_WHEN_APPROVER_IS_REQUESTER_DESCRIPTION || 'Tự động phê duyệt' (741-744); gọi `approveWorkflow(firstTask.id, desc, firstTask.createdBy?.workEmail, autoApproveWhenApproverIsRequester /*tham số 4 = autoApprove*/, false, ...)` (dòng 746-761). Không có tự duyệt khi trình lại (restartWorkflow) và không tự duyệt bước kế.
(b) workflow-approve.service.ts:355-377: khi requester tự bấm duyệt 1 task ở bước bật setting, nếu approver==requester và bước chỉ 1 người duyệt thì ghi description = mô tả AppSetting (dòng 377) và outcome `AUTO_APPROVED` (dòng 443).
(c) Khác biệt kèm theo: dòng 724 `this.sendEmailAfterStartWorkflow(itemId, undefined, disableSendMail)` (V4.PL.0 dòng 737 chỉ truyền itemId), dòng 765 handleAutoIntegration giống nhau. Lỗi trong startWorkflow bị catch và nuốt (v3.0.2 không rethrow).

**Khác nhau ở đâu:**

1) Phạm vi: origin/V4.PL.0 tự duyệt MỌI bước (bước đầu khi start, bước kế sau mỗi lần duyệt, và sau trình lại); origin/v3.0.2 chỉ task đầu của bước đầu khi start.
2) Điều kiện số người duyệt: origin/V4.PL.0 bỏ ràng buộc `allApproverInCurrStep.length === 1` (bước có nhiều approver vẫn duyệt riêng task của requester); origin/v3.0.2 bắt buộc bước chỉ có đúng 1 approver.
3) Người thực hiện: origin/V4.PL.0 dùng `requester.loginName || requester.workEmail` + tra user 2 chiều ($or); origin/v3.0.2 truyền `createdBy.workEmail` rồi approveWorkflow tra theo `{loginName: approverEmail}` (workflow-approve.service.ts:170 của v3.0.2) => với khách có loginName khác workEmail (Phú Long: loginName là tên miền) không tìm ra user, lỗi bị catch nuốt, task không được duyệt (đây là gốc Bug 111285).
4) Tham số thứ 4 `autoApprove`: origin/v3.0.2 truyền `true` (kéo theo nhánh AUTO_APPROVE_DUPLICATED_TASK ở workflow-approve.service.ts:584-587 của v3.0.2); origin/V4.PL.0 truyền undefined và dùng cờ riêng thứ 19.
5) Mô tả: V4.PL.0 từ i18n; v3.0.2 từ AppSetting (mặc định 'Tự động phê duyệt').
6) Hành vi khi requester duyệt tay: V4.PL.0 ghi APPROVED + ghi chú thật; v3.0.2 gán nhãn AUTO_APPROVED + mô tả 'Tự động phê duyệt' (nếu bước chỉ 1 approver).
7) Lỗi: V4.PL.0 nuốt lỗi từng task (để requester tự duyệt); v3.0.2 nuốt lỗi cả hàm.

**Ví dụ:**

Ví dụ A: quy trình 2 bước; bước 1 approver = chính người trình (A), bước 2 approver = B; bước 1 bật `autoApproveWhenApproverIsRequester`, tên đăng nhập (loginName) của A là 'a.nguyen' còn workEmail là 'a.nguyen@pl.vn'.
- origin/V4.PL.0: A bấm Trình -> startWorkflow gọi autoApproveTasksOfRequester(listStep[0]) -> task bước 1 duyệt tự động (outcome AUTO_APPROVED, mô tả i18n) -> chuyển bước 2 cho B.
- origin/v3.0.2: gọi approveWorkflow với approverEmail='a.nguyen@pl.vn' -> tra `{loginName:'a.nguyen@pl.vn'}` không ra -> lỗi bị catch -> task bước 1 vẫn chờ A.
Ví dụ B: bước 2 approver = A (trùng người trình), bước 2 bật setting. origin/V4.PL.0: sau khi B/bước 1 duyệt xong, nextStepAutoApprove kích hoạt, task bước 2 tự duyệt luôn (không cần A bấm). origin/v3.0.2: task bước 2 chờ A; khi A bấm duyệt, outcome bị gắn AUTO_APPROVED với mô tả 'Tự động phê duyệt'.
Ví dụ C: bước 1 có 2 approver [A (người trình), C]. V4.PL.0: task của A tự duyệt, task của C vẫn chờ (xong bước theo quy tắc % / tất cả). v3.0.2: không tự duyệt vì length=2.

**Ảnh hưởng khi lấy bên nào:**

Lấy origin/V4.PL.0: mọi khách bật setting này chuyển sang hành vi mới (tự duyệt cả bước kế, trình lại, bước nhiều approver; mô tả lấy từ i18n; không còn đọc AppSetting mô tả). Cần tạo bản ghi i18n key `rfa-detail-auto-approve-approver-is-requester` (repo không có seed: grep chỉ thấy trong code và README; nếu thiếu thì dùng chuỗi cứng mặc định). Lấy origin/v3.0.2 nguyên: Phú Long mất yêu cầu Task 116901 và vẫn dính Bug 111285 (không tự duyệt vì tra loginName bằng workEmail).

**Đề xuất:**

Lấy phiên bản origin/V4.PL.0 cho khối này. Khi giải conflict ở workflow-start.service.ts: (1) XÓA TAY toàn bộ khối inline cũ của v3.0.2 (từ dòng 725 comment tới ngay trước dòng 765 handleAutoIntegration của v3.0.2) nếu còn sót, nếu không tự duyệt chạy 2 lần (inline + autoApproveTasksOfRequester; V4 đã có kiểm tra IN_PROGRESS nên lần 2 sẽ bỏ qua nhưng vẫn tốn truy vấn và có thể lệch thứ tự); (2) GIỮ dòng 724 của v3.0.2 `sendEmailAfterStartWorkflow(itemId, undefined, disableSendMail)` và `handleAutoIntegration(..., disableSendMail)` thay vì bản `sendEmailAfterStartWorkflow(itemId)` của V4.PL.0 (nếu không, phiếu mượn ECM có disableSendMail=true vẫn gửi mail); (3) approveWorkflow: chấp nhận xóa khối dòng 355-377 của v3.0.2 và đổi 2 chỗ description/outcome như V4.PL.0 (git auto-merge sạch, đã xác minh vì v3.0.2 không sửa vùng đó); (4) tạo i18n key; (5) báo các khách khác (đổi hành vi). QA: ca A, B, C ở trên + trình lại + bước kế có nhiều approver; kiểm `AUTO_APPROVE_DUPLICATED_TASK` không còn bị kích hoạt ngầm ở bước đầu.

**Task / Bug bên V4.PL.0:**
- 116901: RFA - PL - Cập nhật chức năng Tự động phê duyệt nếu trùng với người trình (f48eaf0, hadh, 2026-10-30)
- 111285: AFT_RFA - Lỗi không tự động phê duyệt khi người tạo trùng người duyệt (8dd4d61, hadh, 2026-06-19; đổi tra user sang $or loginName/workEmail)
- 111257: AFT - RFA - Lỗi không bỏ qua bước khi trùng người phê duyệt ở bước sau (9584780, hadh, 2026-06-09; liên quan V9, không thuộc V1)

**Task / Bug bên v3.0.2:**
- Không có task nào sửa vùng này kể từ merge-base (khối inline gốc từ 3ab8b6b haihm 2025-11-27 và 068676c hadh 2026-01-06)
- 111840: Thêm key App Setting DISABLE_SEND_MAIL_BY_LOGIN_NAME (b195e0e/77378f7 haihm 2026-06-24; liên quan V5, không phải V1)
- Task 112410 (9ca9a65 sonni 2026-09-04): chuyển workflow-start/approve sang NJRS_REQUEST của @ngo/backend (nguồn xung đột import)

**Đính chính so với báo cáo trước:**

Nhận định cũ (bảng 5.2 V1 và B.2.2) về cơ bản ĐÚNG. Bổ sung/thiếu: (1) bảng 5.2 chỉ nói 'xóa tay khối inline ở workflow-start'; thực tế v3.0.2 còn khối thứ 2 trong approveWorkflow (355-377, 377, 443), khối này git tự xóa sạch khi merge (đã xác minh v3.0.2 không sửa vùng đó) nên chỉ cần soát lại sau merge. (2) Báo cáo chưa nêu NGUYÊN NHÂN GỐC của Bug 111285: v3.0.2 truyền createdBy.workEmail rồi tra theo loginName; chỉ chạy được ở khách có loginName = email. (3) Chưa nêu khác biệt tham số 4 `autoApprove=true` ở v3.0.2 (kích hoạt nhánh AUTO_APPROVE_DUPLICATED_TASK). (4) Lo ngại 'nhánh returnToRequester của v3.0.2 nằm trước khối tạo task bước kế': ĐÃ KIỂM, nextStepAutoApprove chỉ gán trong `if (nextStepTasks)` (V4.PL.0 dòng 635) nên nhánh returnToRequester (v3.0.2 dòng 485-487) không tạo task thì không tự duyệt; không có rủi ro đó. (5) Chưa nêu: i18n key chưa có seed trong repo; sendEmailAfterStartWorkflow của V4.PL.0 không truyền disableSendMail.

**Phát hiện mới (git không báo):**

1) Merge sạch nhưng sai: nếu giải conflict workflow-start.service.ts bằng cách giữ cả hai vế, startWorkflow tự duyệt 2 lần; nếu lấy nguyên vế V4.PL.0 thì mất `disableSendMail` ở sendEmailAfterStartWorkflow (phiếu mượn ECM, request-integration.service.ts:307 của v3.0.2, vẫn gửi mail).
2) autoApproveTasksOfRequester chạy `await` trong startWorkflow và đệ quy qua approveWorkflow -> approveWorkflow (chuỗi nhiều bước liên tiếp có approver=requester) có thể kéo dài request /workflow-actions/start; không có giới hạn độ sâu.
3) Lỗi tự duyệt từng task bị nuốt (chỉ log), người dùng không biết vì sao task vẫn chờ.
4) Với bước có AUTO_APPROVE_DUPLICATED_TASK=true (AppSetting) nhánh duyệt trùng vẫn chạy bình thường ở approveWorkflow (workflow-approve.service.ts:545-548 V4.PL.0).

**Chưa xác minh:**

Chưa chạy thật các ca A/B/C; chưa xác minh bản ghi i18n key đã có trên DB Phú Long; chưa xác minh thứ tự chạy khi sau merge có cả hai khối.

### V2 — Count sidebar: cache, giới hạn đếm, invalidate

- **Rủi ro:** TB
- **Repo / file:** libs/rfa/src/services/count-sidebar/count-sidebar.service.ts:backend-rfa; libs/rfa/src/services/count-sidebar/count-sidebar.dal.ts:backend-rfa; libs/rfa/src/environments/index.ts:backend-rfa; libs/rfa/src/services/workflow-task/workflow-task.dal.ts:backend-rfa; libs/rfa/src/services/request/request.dal.ts:backend-rfa; libs/rfa/src/services/workflow/workflow-{approve,reject,return,skip,start,sendemail}.service.ts (điểm gọi invalidate):backend-rfa

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0:
- libs/rfa/src/environments/index.ts:4-5 (commit 716b4a2, TanDN 2026-05-15 'Tối ưu api rfa/count-sidebar'): `countSidebarCacheTtl: parseInt(process.env.COUNT_SIDEBAR_CACHE_TTL || '120')`, `countSidebarMaxCount: parseInt(process.env.COUNT_SIDEBAR_MAX_COUNT || '1000')`.
- count-sidebar.service.ts:68-82 `getCountSidebar`: `const ttl = environment.countSidebarCacheTtl` (dòng 69); `if (ttl>0 && userId && cacheManager)` đọc cache key `count-sidebar:{userId}` (dòng 48-50), miss thì tính và set; KHÔNG có gộp request đồng thời.
- count-sidebar.service.ts:59-66 `invalidateCache(userId)` (cacheManager.del) và `invalidateSidebarCacheForUsers(userIds)` (commit f8d328b sonni 2026-07-28, Bug 112909; b223031/30b1fdd thêm forwardRef cho RequestService dòng 23).
- Gọi invalidate ở 6 nơi (commit ec1e758 xson2582002 2026-07-30 + f8d328b): workflow-approve.service.ts:1098, workflow-reject.service.ts:528, workflow-return.service.ts:690, workflow-skip.service.ts:331, workflow-start.service.ts:479, workflow-sendemail.service.ts:147 (đầu `sendMailToApproves`, chạy TRƯỚC early return `disabledSendMailApprove`).
- count-sidebar.dal.ts:69,81 truyền `maxCount: environment.countSidebarMaxCount` vào getTodo/getMyRequests; workflow-task.dal.ts:3439-3440 và request.dal.ts:1841-1842 thêm `$limit maxCount` trước `$facet/$count` (maxCount>0 mới giới hạn).

**origin/v3.0.2 làm gì:**

origin/v3.0.2:
- count-sidebar.service.ts:55 `const ttl = 30; // seconds` cứng (commit 961df93 TanDN 2026-08-04 'Update /count-sidebar'); dòng 22 `private static readonly countSidebarInFlight = new Map()` (e72eee2 TanDN 2026-08-04) gộp các request song song của cùng user: `getCountSidebar` dòng 52-82 đọc cache, miss thì lấy inFlight (dòng 66-67) hoặc tạo task `dal.getCountSidebar().then(set cache).finally(delete inFlight)`.
- Không có invalidateCache, không có env TTL/maxCount (grep trên v3.0.2 không thấy COUNT_SIDEBAR*).
- count-sidebar.dal.ts viết lại (e72eee2, 961df93, 441f10d, 4f53c87 Bug 113138): lọc type không đếm được, `uniqBy` theo chữ ký (type|queryFrom|filterValues), `mapWithConcurrency` với `COUNT_CONCURRENCY = 4`, `filterValuesOf` thêm `requester` cho màn Tài liệu mượn (ECM_URLS.TAILIEU_MUON).
- request.dal.ts (v3.0.2:1923-1924) có tham số `maxCount` (từ commit 4f919ee hadh 2026-07-09) và dùng `$count` thay `$facet` (961df93); workflow-task.dal.ts của v3.0.2 KHÔNG có maxCount; `$group {_id:'$request'}` + `$count` thay `$replaceRoot`+`$facet`; kết quả đọc `count.count` thay vì `count.paginate.count`.
- Cache 30s cho cả getDocumentBorrowDashboard (service dòng 88-106).

**Khác nhau ở đâu:**

1) TTL: V4.PL.0 120s qua env (0 = tắt cache); v3.0.2 30s cứng.
2) Invalidate: V4.PL.0 xóa cache user ngay khi có hành động workflow (6 điểm) nên số đếm cập nhật tức thì dù TTL 120s; v3.0.2 không có, chỉ chờ hết 30s.
3) Giới hạn đếm: V4.PL.0 cắt số đếm ở 1000 (mặc định); v3.0.2 đếm đủ, nhưng tối ưu bằng dedupe + concurrency 4 + `$count`.
4) Chống dồn request: v3.0.2 có in-flight Map; V4.PL.0 không.
5) Cấu trúc kết quả aggregate: V4.PL.0 `count.paginate.count` (nhánh $facet) vs v3.0.2 `count.count` (nhánh $count) => hai bên sửa cùng đoạn của hai dal với kiểu kết quả khác nhau.
6) Hai bên cùng dùng cache key `count-sidebar:{userId}` nên ghép được.

**Ví dụ:**

User có 2.500 task cần xử lý. V4.PL.0: sidebar hiện 1000 (bị cắt, `$limit 1000` trước `$count`). v3.0.2: hiện 2500.
User X duyệt xong 1 task lúc t=0, rồi tải lại trang tại t=10s. V4.PL.0 (TTL 120): cache bị xóa ở workflow-approve.service.ts:1098 nên tải lại ra số mới. v3.0.2 (TTL 30): vẫn số cũ đến t=30s.
Race nếu gộp thô: lúc t=0 có 1 lượt tính đang bay (in-flight, bắt đầu t=-1s); X duyệt xong gọi invalidate (xóa cache nhưng không xóa in-flight); lượt bay xong set số cũ vào cache (30s hoặc 120s) -> số đếm cũ tồn tại tới hết TTL.

**Ảnh hưởng khi lấy bên nào:**

Lấy V4.PL.0 nguyên: mất tối ưu dedupe/concurrency/$count/in-flight của v3.0.2 (và dal conflict phải giải tay), số đếm bị cắt 1000 cho mọi khách. Lấy v3.0.2 nguyên: mất sửa Bug 112909 của Phú Long (số đếm cache lâu), không có invalidate.

**Đề xuất:**

Gộp: nền v3.0.2 (dal, in-flight, `$count`), thêm từ V4.PL.0: env (TTL mặc định 30, maxCount mặc định 0 để khách khác không đổi; Phú Long set COUNT_SIDEBAR_CACHE_TTL=120, COUNT_SIDEBAR_MAX_COUNT=1000), `invalidateCache`/`invalidateSidebarCacheForUsers`, `forwardRef(RequestService)` (bắt buộc để tránh lỗi vòng phụ thuộc khi workflow-* inject CountSidebarService), và 6 điểm gọi invalidate. Khi invalidate phải xóa luôn entry `countSidebarInFlight` của user (hoặc đánh dấu bỏ qua kết quả đang bay) để tránh race ghi đè số cũ. Trong workflow-sendemail.service.ts giữ lệnh invalidate ở ĐẦU hàm, trước các early return mới của v3.0.2 (`disabledSendMailApprove || disableSendMail || ...`). dal: lấy v3.0.2 làm nền, thêm `maxCount: environment.countSidebarMaxCount` vào 2 call trong `mapWithConcurrency`; workflow-task.dal.ts nhánh Upcoming: `$group` -> `...limitStage` -> `$count`, nhánh thường: `...limitStage` -> `$count`; request.dal.ts: `...limitStage, {$count:'count'}`; đọc kết quả `count.count`. Nhớ import NJRS_REQUEST từ @ngo/backend (v3.0.2) thay vì nj-request-scope (V4.PL.0).

**Task / Bug bên V4.PL.0:**
- 112909: [PL - RFA] Lỗi số đếm ở menu bị cache lâu (f8d328b sonni 2026-07-28; b223031, 30b1fdd, 0020808 PLAN-112909; ec1e758 invalidate các action workflow)
- 716b4a2: Tối ưu api rfa/count-sidebar (TanDN 2026-05-15, không số task; thêm env TTL/maxCount)

**Task / Bug bên v3.0.2:**
- e72eee2 / 961df93: Update /count-sidebar, Update getMyRequests (TanDN 2026-08-04, không số task)
- 441f10d: Update requests/getMyRequests và count-sidebar/document-borrow-dashboard (TanDN 2026-05-25)
- 113138: [SUN - Màn Tài liệu mượn] Lỗi tài khoản admin hiển thị sai số đếm ở leftmenu (4f53c87 sonni 2026-08-01)
- 112410: đổi import NJRS_REQUEST (9ca9a65 sonni 2026-09-04, chỉ đổi 1 dòng import)

**Đính chính so với báo cáo trước:**

Nhận định cũ ĐÚNG về cache/env/invalidate/maxCount. Thiếu/sai: (1) bảng 5.2 mô tả v3.0.2 chỉ 'cứng 30s, in-flight'; thực tế còn viết lại dal (dedupe, concurrency 4, `$count`) - phụ lục B có nêu đủ. (2) Báo cáo chưa nói rõ: workflow-task.dal.ts của v3.0.2 không có `maxCount` (chỉ request.dal.ts có, và không ai truyền). (3) Comment trong code V4.PL.0 ghi bug #112894 còn commit/plan ghi 112909 (nhầm số, không ảnh hưởng chạy). (4) Báo cáo chưa nhấn mạnh sendMailToApproves của v3.0.2 có early return mới nên invalidate phải đặt đầu hàm (V5).

**Phát hiện mới (git không báo):**

1) Race invalidate/in-flight (đã nêu trong báo cáo) là có thật: Map `countSidebarInFlight` là static theo user, invalidate hiện chỉ cache.del.
2) invalidate chỉ xóa key `count-sidebar:{userId}`; key `document-borrow-dashboard:{userId}` (chỉ có ở v3.0.2) không bị xóa, vẫn 30s.
3) Mặc định `maxCount` 1000 và FE có hiển thị '999+' hay số thô: chưa xác minh.

**Chưa xác minh:**

Chưa xác minh FE hiển thị khi số đếm bị cắt 1000; chưa đo hiệu năng; chưa xác minh `request` trong Map static có thể lẫn user khi service là singleton (comment trong code nói service là singleton).

### V3 — Link trong email: APP_LINK_BASE_URL / activeTab=Exchange / bỏ dấu / thừa

- **Rủi ro:** Thấp
- **Repo / file:** libs/rfa/src/services/email/email.service.ts (parseBody, dmsParseBody):backend-rfa; libs/rfa/src/services/email/rfa-email-link.helper.ts (file mới, chỉ V4.PL.0):backend-rfa; jobs/rfa-jobs/src/app/jobs/notificationNeedToHandleMail.ts:backend-rfa; jobs/rfa-jobs/src/app/jobs/overdue-mail.ts + services/overdue-mail/mail/mail.service.ts:backend-rfa

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0, commit faeb80b (longh, 2026-12-14, Task 119011 'support APP_LINK_BASE_URL in RFA email links'; file test 71ea264 đã xóa):
- Helper mới rfa-email-link.helper.ts: `normalizeAppLinkBaseUrl` (dòng 14-20) chỉ nhận chuỗi bắt đầu `https://`, bỏ `/` cuối; `buildRfaEmailLink` (dòng 27-39): nếu có base hợp lệ -> `{base}/open/rfa/{requestId}[/approve|/return]`, ngược lại `{appUrl}{rfaDetailPath || '?url=/rfa/rfa-detail'}/{requestId}[/approve|/return]`. Export ở libs/rfa/src/services/index.ts:84.
- email.service.ts:681-691 `parseBody`: đọc thêm AppSetting APP_LINK_BASE_URL; điều kiện `if ((appUrl || appLinkBaseUrl) && (request || task))` (dòng 686); dựng detailHref/approveHref/returnHref bằng buildRfaEmailLink; link ECM `/borrow-todo` bọc trong `if (appUrl)` (dòng 706); `dmsParseBody` dòng 829-834 cũng dùng helper.
- notificationNeedToHandleMail.ts:70-72,183-187 và overdue-mail.ts + mail.service.ts:142-146 dùng buildRfaEmailLink (thêm `JobMailService.appLinkBaseUrl`).
- KHÔNG có activeTab, KHÔNG bỏ `/` cuối của rfaDetailPath (RFA_MAIL_OPEN_FORM_URL).

**origin/v3.0.2 làm gì:**

origin/v3.0.2 (email.service.ts parseBody dòng 705-745):
- Điều kiện `if (appUrl && (request || task))` (dòng 705).
- Dòng 707: `const rfaDetailPath = (rfaMailOpenFormUrl || '?url=/rfa/rfa-detail').replace(/\/+$/, '')` - commit a14c1bf (hadh 2026-11-21, Bug 118389 'Link trong email thông báo yêu cầu xử lý bị thừa dấu /').
- Dòng 709: `const activeTabSuffix = comment ? '&activeTab=Exchange' : ''` gắn vào linkVIE/linkENG/linkTitle/linkCode (dòng 712-717); đầu tiên là '?activeTab=Exchange' (task 111167, d0c0ac2 tienpt 2026-06-04), sửa thành '&' ở 729ddb5 (tienpt 2026-06-06, bug 111253; có thời điểm thử dạng `${appUrl}#${rfaDetailPath}`).
- approve/return link dựng tay: `${appUrl}${rfaDetailPath}/${requestId}/approve|/return`.
- Job: notificationNeedToHandleMail.ts:173 dùng `${appUrl}?url=/rfa/rfa-detail/${request?._id}`; mail.service.ts của job dùng `appUrl` cũ.

**Khác nhau ở đâu:**

1) URL gốc: V4.PL.0 ưu tiên APP_LINK_BASE_URL (HTTPS) với route `/open/rfa/{id}`, bỏ qua RFA_MAIL_OPEN_FORM_URL; v3.0.2 luôn `{APP_URL}{rfaDetailPath}/{id}`.
2) Điều kiện vào khối: V4.PL.0 `appUrl || appLinkBaseUrl`; v3.0.2 chỉ `appUrl`.
3) Chuẩn hóa dấu `/` cuối của rfaDetailPath: chỉ v3.0.2 (Bug 118389); V4.PL.0 không => nếu setting kết thúc bằng '/' sẽ ra '//' (lỗi cũ quay lại ở nhánh không có APP_LINK_BASE_URL).
4) `activeTab=Exchange` khi email do bình luận: chỉ v3.0.2 (Task 111167/Bug 111253); V4.PL.0 không có -> link email bình luận không mở tab Trao đổi.
5) Job gửi mail (notificationNeedToHandleMail, overdue-mail): chỉ V4.PL.0 dùng APP_LINK_BASE_URL; v3.0.2 dùng appUrl.
6) Link ECM `/borrow-todo`: v3.0.2 luôn ghi (appUrl chắc chắn có); V4.PL.0 chỉ khi có appUrl.

**Ví dụ:**

Cài đặt: APP_URL = 'https://eoffice.pl.vn/', RFA_MAIL_OPEN_FORM_URL = '?url=/rfa/rfa-detail/', request id = 'abc123', email do bình luận.
- origin/v3.0.2: `https://eoffice.pl.vn/?url=/rfa/rfa-detail/abc123&activeTab=Exchange` (đã bỏ '/' cuối của path).
- origin/V4.PL.0, APP_LINK_BASE_URL rỗng: `https://eoffice.pl.vn/?url=/rfa/rfa-detail//abc123` (thừa '/', mất activeTab).
- origin/V4.PL.0, APP_LINK_BASE_URL = 'https://rfa.pl.vn/': `https://rfa.pl.vn/open/rfa/abc123` (không activeTab; approve: `.../open/rfa/abc123/approve`).
- Nếu gộp thô (giữ `&activeTab=Exchange` + nhánh base URL): `https://rfa.pl.vn/open/rfa/abc123&activeTab=Exchange` (sai, phải là '?activeTab=Exchange').

**Ảnh hưởng khi lấy bên nào:**

Lấy V4.PL.0: Phú Long có link /open/rfa/ (nếu FE hỗ trợ) nhưng các khách khác mất `activeTab=Exchange` và bị lại lỗi '//' (Bug 118389). Lấy v3.0.2: Phú Long mất APP_LINK_BASE_URL (Task 119011), job mail vẫn dùng appUrl.

**Đề xuất:**

Gộp: nâng `buildRfaEmailLink` nhận thêm tham số `activeTabSuffix` hoặc `activeTab` và tự chọn dấu nối: nhánh appUrl dùng '&activeTab=Exchange', nhánh APP_LINK_BASE_URL dùng '?activeTab=Exchange'; trong helper thêm `.replace(/\/+$/, '')` cho rfaDetailPath; trong parseBody giữ điều kiện `appUrl || appLinkBaseUrl`, giữ khối ECM link luôn có `if (appUrl)`. Giữ nguyên mọi dòng khác của v3.0.2 (VIE/ENG/title/code dùng detailHref + suffix). Cần xác nhận FE route `/open/rfa/{id}` có tồn tại và hỗ trợ query activeTab (grep 'open/rfa' trong frontend-rfa/frontend-core/backend-core ở cả hai nhánh không thấy: chưa xác minh, có thể do route cấu hình ngoài).

**Task / Bug bên V4.PL.0:**
- 119011: support APP_LINK_BASE_URL in RFA email links (faeb80b longh 2026-12-14; 71ea264 xóa test)

**Task / Bug bên v3.0.2:**
- 118389: FCN - RFA - Link trong email thông báo yêu cầu xử lý bị thừa dấu / (a14c1bf hadh 2026-11-21)
- 111167: (d0c0ac2 tienpt 2026-06-04) thêm activeTab cho email bình luận
- 111253: (729ddb5 tienpt 2026-06-06) đổi '?activeTab' thành '&activeTab'

**Đính chính so với báo cáo trước:**

Nhận định cũ ĐÚNG ở ý chính (V4.PL.0 buildRfaEmailLink + APP_LINK_BASE_URL; v3.0.2 activeTab). Chỉnh: (1) bảng 5.2 ghi v3.0.2 'link cũ' - thực tế v3.0.2 có 2 cải tiến riêng (activeTab=Exchange và bỏ '/' thừa Bug 118389), cần giữ cả hai (phụ lục B QĐ2 có nêu). (2) Báo cáo ghi 'activeTab=Exchange' ở cột V4.PL.0 của bảng 5.2 (`buildRfaEmailLink`, `APP_LINK_BASE_URL`, `activeTab=Exchange`): activeTab KHÔNG có ở V4.PL.0, chỉ ở v3.0.2. (3) Phát hiện thêm: gộp thô tạo URL sai vì dấu nối '&' không hợp với `/open/rfa/{id}` (phải '?').

**Phát hiện mới (git không báo):**

1) V4.PL.0 khi có APP_LINK_BASE_URL bỏ qua hoàn toàn RFA_MAIL_OPEN_FORM_URL: khách đã tùy chỉnh path mở form sẽ bị đổi link.
2) `normalizeAppLinkBaseUrl` chỉ nhận https; giá trị http bị bỏ im lặng và quay về appUrl (không log).
3) Job notificationNeedToHandleMail/overdue-mail của v3.0.2 vẫn dùng link cũ: nếu chỉ gộp email.service.ts mà quên import `buildRfaEmailLink` trong mail.service.ts của job (conflict import ở mail.service.ts) sẽ lỗi build.

**Chưa xác minh:**

FE có route `/open/rfa/{id}` và hỗ trợ `activeTab` hay không (không thấy trong 3 repo FE/core); dạng URL thật của khách Phú Long.

### V4 — updateStepJump: trạng thái song ngữ (statusEn) x nhánh request_to_update

- **Rủi ro:** Cao
- **Repo / file:** libs/rfa/src/services/workflow/workflow.service.ts (updateStepJump):backend-rfa; libs/rfa/src/services/workflow/workflow-approve.service.ts, workflow-reject.service.ts, workflow-return.service.ts, workflow-skip.service.ts (nơi dùng nextData.statusEn):backend-rfa; libs/rfa/src/services/workflow/workflow-request-to-change.service.ts (jumpStepOnRequestToChange):backend-rfa; libs/rfa/src/services/workflow/workflow-keep-decision.service.ts:backend-rfa; libs/rfa/src/services/workflow-permission/01.core/01.json/01.IJsonWorkflowConfig.ts (statusEn_*, customStatusEn):backend-rfa; libs/rfa/src/entities/request/request.entity.ts (customStatusEn):backend-rfa

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0, commit c23673b (sonni, 2026-10-15, Task 116217 'Trạng thái tùy chỉnh sau chuyển bước - Hỗ trợ song ngữ VI/EN'):
- workflow.service.ts:189 `updateStepJump(actionType: 'approve'|'reject'|'return'|'keep-decision', ...)` (KHÔNG có 'request_to_update', không có nhánh STEP_JUMP_RETURN_REQUESTER).
- Dòng 340-354 (nhánh END_PROCESS) trả thêm `statusEn: endStatusEn` lấy từ `selectedJumpRule.customStatusEn`, `nextStatusEn: undefined`.
- Dòng 619-660 viết lại cấu trúc if/else-if: `statusEn` (621-639) và `nextStatusEn` (643-660) tính song song với `status`/`nextStatus`, từ `jumpSetting.statusEn_approved|rejected|returned|keep_decision` hoặc `approved_extra/return_extra.customStatusEn`; dòng 662-666 nếu `inactive_status_approved && dataEformAction.skipStepJump` thì `status = ''; statusEn = ''`. Dòng 677 `return { nextStep, nextRound, status, statusEn, nextStatus, nextStatusEn }`.
- Nơi dùng: approve:463,749; reject:274,382; return:342,450; skip:143 gán `statusRequestEn = nextData.statusEn || ''` rồi ghi `customStatusEn` (approve:763,962; reject:451; return:613; skip:306).
- Thêm: workflow-request-to-change.service.ts:287-295 ghi `customStatusEn: statusEn_request_to_update` trực tiếp từ cấu hình bước; resume dòng 548 `statusEn_resume`; request.entity.ts:132 `customStatusEn`; validation request.validation.ts:35,118.
- Cũng ở V4.PL.0: workflow.service.ts:203 tra user theo `$or [loginName, workEmail]` (8dd4d61).

**origin/v3.0.2 làm gì:**

origin/v3.0.2, commit 74595a0 (sonni, 2026-10-30, Bug 115890 'Yêu cầu bổ sung thông tin không chuyển đến bước đích theo cấu hình rule') và 9e1feb1 (longh 2026-10-15, Bug 115859 'Người tạo'):
- workflow.service.ts:181-182 `updateStepJump(actionType: ... | 'request_to_update', ...)`; dòng 213 `request_to_update: 'request_to_update'` trong actionMap; dòng 297-299 `else if (actionType === 'request_to_update') valueCheck = stepUuid` (chỉ nhảy khi caller truyền bước đích).
- Dòng 304-314: nhánh `STEP_JUMP_RETURN_REQUESTER` (trả `{nextStep: undefined, nextRound, status: requesterStatus, nextStatus: undefined, returnToRequester: true}`) - phục vụ `returnRequestToRequester` (định nghĩa ngay sau updateStepJump).
- Dòng 612-640: `status` và `nextStatus` là biểu thức 3 tầng lồng nhau có thêm `actionType === 'request_to_update' ? status_request_to_update` (dòng 623-624) và `nextStatus = undefined` cho request_to_update (dòng 637-638). Return `{ nextStep, nextRound, status, nextStatus }` - KHÔNG có statusEn/nextStatusEn.
- Caller mới: workflow-request-to-change.service.ts:503-529 `jumpStepOnRequestToChange` gọi `updateStepJump('request_to_update', ..., targetStepUuid)` rồi dòng 629 `updateOne(requestId, { workflowHistory, customStatus: nextData.status || '', upcomingApprovers })`.
- v3.0.2 hand-over.service.ts:433 đã có `customStatusEn: 1` trong projection (nguồn gốc chưa xác minh) nhưng RequestEntity v3.0.2 chưa có field.
- keep-decision: workflow-keep-decision.service.ts:176-177,263 ghi `customStatus: statusRequest` từ `nextData.status` (commit 4cdc851 Jsonic86 2026-06-08, Bug 111280).

**Khác nhau ở đâu:**

1) Kiểu actionType: v3.0.2 có thêm 'request_to_update'; V4.PL.0 không có.
2) Giá trị trả về: V4.PL.0 có statusEn/nextStatusEn (và endStatusEn trong END_PROCESS); v3.0.2 không.
3) Cấu trúc code: V4.PL.0 if/else-if (else mặc định = 'return'); v3.0.2 biểu thức 3 tầng lồng (nhánh cuối cùng = 'return').
4) Nếu lấy cấu trúc V4.PL.0 mà không thêm nhánh: actionType 'request_to_update' rơi vào `else` (nhánh trả lại): status = status_returned (hoặc return_extra), nextStatus = nextJumpSetting.status_returned -> SAI (v3.0.2 yêu cầu status = status_request_to_update và nextStatus = undefined).
5) Nhánh returnToRequester của v3.0.2 không trả statusEn; tương tự khi gộp thì customStatusEn của rule có thể bị mất.
6) Caller khác nhau: các service approve/reject/return/skip của V4.PL.0 đọc `nextData.statusEn`; `jumpStepOnRequestToChange` và keep-decision của v3.0.2 chỉ đọc `nextData.status`.
7) Tra user theo approverEmail: V4.PL.0 `$or`, v3.0.2 `{loginName}` (workflow.service.ts:195).

**Ví dụ:**

Bước S có cấu hình stepJumpSetting: status_request_to_update='Chờ bổ sung', statusEn_request_to_update='Waiting for more info', status_returned='Đã trả lại'.
- origin/v3.0.2, người duyệt chọn 'Yêu cầu bổ sung' và nhảy tới bước T: updateStepJump('request_to_update') -> status='Chờ bổ sung', nextStatus=undefined; phiếu ghi customStatus='Chờ bổ sung'.
- Nếu merge lấy nguyên cấu trúc V4.PL.0: cùng thao tác -> actionType rơi vào else -> status='Đã trả lại' (sai); nextStatus = trạng thái 'trả lại' của bước T.
- Gộp đúng (thêm nhánh): status='Chờ bổ sung', statusEn='Waiting for more info'. Nhưng ở jumpStepOnRequestToChange (v3.0.2:629) nếu không ghi thêm `customStatusEn: nextData.statusEn || ''` thì phiếu có customStatus='Chờ bổ sung' mà customStatusEn giữ giá trị CŨ (vd 'Waiting for approval') => VI/EN lệch nhau.

**Ảnh hưởng khi lấy bên nào:**

Lấy nguyên V4.PL.0: mất Bug 115890 (request_to_update), trạng thái bước 'Yêu cầu bổ sung' bị tính sai nhánh. Lấy nguyên v3.0.2: mất toàn bộ tính năng song ngữ (Task 116217): statusEn/nextStatusEn undefined, customStatusEn rỗng ở mọi chuyển bước. Các nơi V4.PL.0 viết (approve/reject/return/skip) vẫn biên dịch được nhưng EN rỗng.

**Đề xuất:**

Giải tay workflow.service.ts: lấy cấu trúc if/else-if của V4.PL.0 và thêm (1) `'request_to_update'` vào kiểu actionType, (2) `else if (actionType === 'request_to_update') { status = jumpSetting?.status_request_to_update; statusEn = jumpSetting?.statusEn_request_to_update; }` và `nextStatus = undefined; nextStatusEn = undefined` cho nhánh nextStatus, đặt TRƯỚC nhánh else-trả-lại; (3) giữ actionMap/valueCheck/STEP_JUMP_RETURN_REQUESTER của v3.0.2 (và trả thêm `statusEn: selectedJumpRule.customStatusEn` ở nhánh returnToRequester); (4) giữ tra user `$or` của V4.PL.0. Sau đó vá các nơi v3.0.2 ghi customStatus: workflow-request-to-change.service.ts:629 thêm `customStatusEn: nextData.statusEn || ''`; workflow-keep-decision.service.ts:263 thêm `...(statusRequestEn ? { customStatusEn: statusRequestEn } : {})` (cần khai báo `statusRequestEn` từ `nextData.statusEn`). Kiểm các file còn lại v3.0.2 thêm nhánh `returnToRequester` (approve:485-487, reject, return) có gán `statusRequestEn`. Test: approve, reject, return, keep-decision, request_to_update (có và không nhảy bước), END_PROCESS, rule có customStatusEn, rule returnToRequester.

**Task / Bug bên V4.PL.0:**
- 116217: [RFA] Trạng thái tùy chỉnh sau chuyển bước - Hỗ trợ song ngữ VI/EN (c23673b sonni 2026-10-15)
- 111285: đổi tra user sang $or loginName/workEmail trong updateStepJump (8dd4d61 hadh 2026-06-19)

**Task / Bug bên v3.0.2:**
- 115890: (Thiết lập logic chuyển bước với rule engine) Hành động Yêu cầu bổ sung thông tin không chuyển đến bước đích theo cấu hình rule (74595a0 sonni 2026-10-30)
- 115859: [Thiết lập logic chuyển bước] Dropdown 'Chuyển tới bước' không hiển thị 'Người tạo' (9e1feb1 longh 2026-10-15; STEP_JUMP_RETURN_REQUESTER)
- 111280: IT Ticket: Bước Chuyển NCC không lấy trạng thái theo config (4cdc851 Jsonic86 2026-06-08; keep-decision ghi customStatus)

**Đính chính so với báo cáo trước:**

Nhận định cũ ĐÚNG ở ý chính (R2, Cao) nhưng cần SỬA 3 chỗ: (1) Báo cáo (bảng 'ẩn', dòng customStatusEn A5) nói workflow-keep-decision.service.ts:263 'cả V4.PL.0 lẫn v3.0.2 đều không sửa' và 'thiếu sót của chính V4.PL.0' - SAI về dữ kiện: v3.0.2 CÓ sửa file này kể từ merge-base (4cdc851, 9ca9a65, 9e1feb1, 1bb6a61; dòng 263 do 4cdc851 Bug 111280), V4.PL.0 KHÔNG sửa file (git diff 4acff83 origin/V4.PL.0 rỗng) và file V4.PL.0 không ghi customStatus. Kết luận vá vẫn đúng, nhưng nguyên nhân lệch là do v3.0.2 thêm ghi customStatus mà không có EN. (2) Bảng V4 nói v3.0.2 'nhánh request_to_update (Bug 115890)': còn thiếu nhánh returnToRequester (STEP_JUMP_RETURN_REQUESTER, Bug 115859) cũng chưa có statusEn. (3) Chưa nêu jumpStepOnRequestToChange (request-to-change.service.ts:629) cũng ghi customStatus không có EN.

**Phát hiện mới (git không báo):**

1) Git có thể merge workflow.service.ts 'sạch' ở vùng status nếu hai hunk không chồng, nhưng kết quả sai (rơi vào else); bắt buộc đọc lại hàm sau merge.
2) Sau merge: ba nơi v3.0.2 ghi customStatus mà không ghi customStatusEn -> VI/EN lệch: request-to-change.service.ts:629, keep-decision.service.ts:263, và nhánh returnToRequester (returnRequestToRequester v3.0.2 không đụng customStatus nên EN cũ còn nguyên).
3) V4.PL.0 workflow-request-to-change.service.ts:287-295 đọc `statusEn_request_to_update` từ stepConfig trực tiếp, còn v3.0.2 :373-380 ghi `status_request_to_update` (cùng vị trí, merge được) - nhưng đường nhảy bước mới (jumpStepOnRequestToChange) không dùng giá trị này.
4) v3.0.2 hand-over.service.ts:433 `customStatusEn: 1` hiện vô hại, có tác dụng sau khi entity V4.PL.0 vào.

**Chưa xác minh:**

Chưa chạy thật 6 kịch bản test; chưa xác minh `statusEn_request_to_update` có được FE cấu hình (V4.PL.0 có trong IJsonWorkflowConfig dòng 81).

### V5 — sendMailToApproves / getRejectPreviousApprovers: workEmail || loginName

- **Rủi ro:** TB
- **Repo / file:** libs/rfa/src/services/workflow/workflow-sendemail.service.ts:backend-rfa; libs/rfa/src/services/workflow/workflow-{approve,cancel,reject,return}.service.ts, workflow.service.ts (tra user theo approverEmail):backend-rfa; libs/rfa/src/services/workflow/workflow-start.service.ts (gọi sendMailToApproves):backend-rfa

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0:
- workflow-sendemail.service.ts:129 `sendMailToApproves(tasks, rfa, sendChecker?)`; dòng 186 `toUserLoginName: approver?.user?.workEmail || approver?.user?.loginName`, dòng 207 `userInGroup.workEmail || userInGroup.loginName` (commit 8dd4d61 hadh 2026-06-19, Bug 111285, chỉ đổi 2 dòng này trong file); dòng 147 thêm invalidate count-sidebar ở đầu hàm (V2). Không có Power Automate theo task, không có `disableSendMail`, không có cờ DISABLE_SEND_MAIL_BY_LOGIN_NAME.
- `getRejectPreviousApprovers(task, rejecter)` dòng 1114-1163 (commit 6f6eae3 FX\thetv 2026-10-06, 'Bổ sung cấu hình gửi thông báo cho người phê duyệt đã và đang xử lý khi tờ trình bị Từ chối'): lấy mọi task cùng phiếu/round, `step <= task.step`, status COMPLETED/IN_PROGRESS, loại các outcome REMOVED/SKIPPED/CANCELED/AUTO_CANCELED/SUPPORT_SUBMITTED/OPINION_SUBMITTED, gom người (approver hoặc completedBy, mở group), loại người từ chối; `email = u.workEmail || u.loginName` (dòng 1158), `loginNames` riêng. Gọi từ sendMailAfterWfAction dòng 485-495 khi `action==='reject' && allowNotifyPeopleOrGroupRejected && alertApprovedInAllStepsRejected`, rồi gửi mẫu `TASK_REJECT_PREVIOUS_APPROVERS` (dòng 504-520).
- Tra user theo approverEmail 2 chiều `$or [{loginName},{workEmail}]` trong workflow-approve:170, cancel:103, reject:66, return:74, workflow.service.ts:203,847 (8dd4d61).
- Các hàm khác (getUserApprovableEmails 238-251, sendMailAfterWfAction 339-352...) dùng `workEmail || loginName` không có cờ (đã có từ base).

**origin/v3.0.2 làm gì:**

origin/v3.0.2:
- workflow-sendemail.service.ts:126-131 `sendMailToApproves(tasks, rfa, sendChecker?, disableSendMail?): Promise<string[]>`; dòng 217 `toUserLoginName: approver?.user?.loginName` và dòng 239 `userInGroup.loginName` (KHÔNG đổi từ base, f4047bf hoangto 2024-06-24) => gửi Power Automate theo loginName; thêm `body` Power Automate theo mẫu (emailBodyMap/templateMap trước dòng 198; webhook ECM dòng 263-300), early return `disabledSendMailApprove || disableSendMail || (createNotifEcmUrl && !allowSendPowerAutomate)` (dòng 146-149), trả danh sách `sentTaskUuids`; khối webhook ECM tạo thông báo theo loginName (dòng 263-300).
- Các hàm còn lại ĐÃ dùng `workEmail || (blockLoginNameFallback ? '' : loginName)` với cờ AppSetting DISABLE_SEND_MAIL_BY_LOGIN_NAME (commit b195e0e/77378f7 haihm 2026-06-24, Task 111840): getUserApprovableEmails dòng 328-347, sendMailAfterWfAction dòng 492-511, 745, 854-859, 930-931, 1044-1245, 1323-1330.
- Không có `getRejectPreviousApprovers`, không có `alertApprovedInAllStepsRejected` (grep trong libs của v3.0.2 không thấy).
- Tra user theo approverEmail chỉ `{loginName}` (approve:170, cancel:103, reject:69, return:78, workflow.service.ts:195,879).

**Khác nhau ở đâu:**

1) Địa chỉ gửi ở sendMailToApproves: V4.PL.0 `workEmail || loginName`; v3.0.2 chỉ `loginName` (Power Automate dùng làm địa chỉ gửi và callback).
2) Cờ DISABLE_SEND_MAIL_BY_LOGIN_NAME: v3.0.2 tôn trọng ở hầu hết hàm; V4.PL.0 không có (không có Task 111840) và getRejectPreviousApprovers (V4.PL.0) tự ý `workEmail || loginName` không qua cờ.
3) Chữ ký hàm: v3.0.2 thêm disableSendMail và trả string[]; V4.PL.0 giữ chữ ký cũ.
4) getRejectPreviousApprovers: chỉ V4.PL.0 (tính năng mới, không đụng v3.0.2) -> merge sạch nhưng không tôn trọng cờ.
5) Tra user theo email: V4.PL.0 2 chiều; v3.0.2 chỉ loginName.

**Ví dụ:**

Người duyệt P: loginName='pl\\p.tran' (tên miền), workEmail='p.tran@pl.vn'. Power Automate cần email.
- origin/V4.PL.0 sendMailToApproves: toUserLoginName='p.tran@pl.vn'. origin/v3.0.2: toUserLoginName='pl\\p.tran' (PA không gửi/điều hướng được đúng).
- Khách có DISABLE_SEND_MAIL_BY_LOGIN_NAME=true và người duyệt Q chưa có workEmail: v3.0.2 các hàm khác bỏ Q (blockLoginNameFallback -> ''); V4.PL.0 getRejectPreviousApprovers vẫn thêm email='loginName của Q' vào danh sách gửi.
- approverEmail = 'p.tran@pl.vn' truyền vào approveWorkflow: V4.PL.0 tìm thấy user (qua workEmail); v3.0.2 tìm theo loginName -> không thấy (xem V1).

**Ảnh hưởng khi lấy bên nào:**

Lấy V4.PL.0 nguyên ở sendemail: mất Power Automate theo mẫu, disableSendMail, kiểu trả về string[], và cờ DISABLE_SEND_MAIL_BY_LOGIN_NAME của khách khác (conflict 3 hunk). Lấy v3.0.2 nguyên: Phú Long mất Bug 111285 (tra 2 chiều) và sendMailToApproves vẫn gửi theo loginName (không phải email).

**Đề xuất:**

Giải tay workflow-sendemail.service.ts: nền v3.0.2 (chữ ký 4 tham số, Power Automate, sentTaskUuids), đổi dòng 217 và 239 thành `workEmail || (blockLoginNameFallback ? '' : loginName)` (đọc cờ 1 lần đầu hàm bằng getValueByKeyAsBoolean(DISABLE_SEND_MAIL_BY_LOGIN_NAME)); với khối webhook ECM (263-300) giữ loginName vì khớp principal.description theo loginName. Giữ 3 lệnh invalidate count-sidebar ở đầu hàm trước các early return (V2). Thêm `getRejectPreviousApprovers` của V4.PL.0 và sửa dòng 1158 `const email = u.workEmail || (blockLoginNameFallback ? '' : u.loginName)`. Lấy `$or [loginName, workEmail]` của V4.PL.0 cho 6 chỗ tra user (git tự áp được vì v3.0.2 chỉ đổi dòng khác).

**Task / Bug bên V4.PL.0:**
- 111285: AFT_RFA - Lỗi không tự động phê duyệt khi người tạo trùng người duyệt (8dd4d61 hadh 2026-06-19)
- 6f6eae3: PL - Bổ sung cấu hình gửi thông báo cho người phê duyệt đã và đang xử lý khi tờ trình bị Từ chối (FX\thetv 2026-10-06, không số task trong commit)
- 112909: invalidate sidebar ở đầu sendMailToApproves (f8d328b)

**Task / Bug bên v3.0.2:**
- 111840: Thêm key App Setting để tắt tính năng gửi email qua LoginName (b195e0e, 77378f7 haihm 2026-06-24)
- 103205: nghiên cứu bảo mật powerautomate (c9a58cb, Nguyễn Đình Phan 2026-11-04; đụng workflow-actions controller và sendemail)
- Power Automate theo mẫu + disableSendMail (commit chưa xác minh số task; nằm trong 1bb6a61 merge doji 2026-12-10 hoặc trước đó)

**Đính chính so với báo cáo trước:**

Nhận định cũ phần lớn ĐÚNG nhưng cần chỉnh: (1) Bảng 5.2 V5 ghi v3.0.2 'loginName' chung chung; thực tế v3.0.2 đã dùng `workEmail || loginName` (kèm cờ) ở hầu hết hàm; chỉ `sendMailToApproves` (217, 239) còn thuần loginName. Phần 'workEmail' của V4.PL.0 ở các hàm khác là CÓ SẴN từ base, không phải thay đổi của V4.PL.0 (diff của 8dd4d61 trong sendemail chỉ 2 dòng 186, 207). (2) `getRejectPreviousApprovers` KHÔNG có ở v3.0.2 nên không phải 'khác biệt' mà là tính năng V4.PL.0 thêm; vấn đề thật là nó phớt lờ cờ DISABLE_SEND_MAIL_BY_LOGIN_NAME (N9 đúng). (3) Nhận định 'tra user 2 chiều' đúng, nhưng thiếu nêu nó chính là phần sửa Bug 111285 (liên quan V1) và nằm ở 6 chỗ.

**Phát hiện mới (git không báo):**

1) Merge sạch ở nhiều hàm nhưng không đồng nhất: hàm mới `getRejectPreviousApprovers` (V4.PL.0) dùng `workEmail || loginName` không cờ, trong khi mọi hàm quanh nó (v3.0.2) có cờ.
2) Với khối ECM webhook (v3.0.2:263-300): dùng loginName để regex principal.description; không được đổi sang workEmail.
3) `uniqBy(bodies, email.toUserLoginName)` v3.0.2 dòng 247-248 sẽ gộp theo workEmail nếu đổi; trường hợp 2 user cùng workEmail bị gộp (hiếm).

**Chưa xác minh:**

Chưa xác minh Power Automate flow của Phú Long cần email hay loginName ở trường toUserLoginName; chưa xác minh commit/Task số của phần Power Automate theo mẫu ở v3.0.2.

### V6 — Job tự bỏ qua bước khi quá hạn SLA (skip-task-overdue.ts, mainFunction)

- **Rủi ro:** Thấp
- **Repo / file:** jobs/rfa-jobs/src/app/jobs/skip-task-overdue.ts:backend-rfa

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0, file jobs/rfa-jobs/src/app/jobs/skip-task-overdue.ts; 1 commit sau merge-base: 26adee2 (hadh, 2026-05-16, Bug 110363 'Kiểm tra lại job tự động bỏ qua bước khi quá SLA đang không hoạt động').
- Dòng 40 `await this.mainFunction();` (trước đó không await).
- Dòng 74-79 gọi `getDuedateFromUser([t.approver.id], stepOfTask.hoursSkip || 1, currentUser, t.dueDate)`: truyền thêm `startDate = t.dueDate` (hàm getDuedateFromUser dòng 130 có tham số `startDate`).
- Dòng 80 `if (newDueDate[0] && newDueDate[0].getTime() <= new Date().getTime())` (bỏ phần `+7h` của bản gốc).
- Điều kiện vào: dòng 73 `stepOfTask.skipStepWhenOutOfDate && stepOfTask.hoursSkip` (hoursSkip=0 không bao giờ skip).
- Dòng 81, 92, 107: 3 khối `if` liền nhau (RETURNED -> returnWorkflow; REJECTED -> rejectWorkflow; rồi luôn chạy approveWorkflow) - không có else, nên sau trả lại/từ chối vẫn gọi tiếp lệnh duyệt.
- Lỗi từng task `console.log`; lỗi tổng bị nuốt (`catch { /* empty */ }`).

**origin/v3.0.2 làm gì:**

origin/v3.0.2, cùng file; có 3 commit của hadh sau merge-base: 76894aa (2026-05-16, cùng nội dung 26adee2 - cherry-pick; git cherry xác nhận 26adee2 đã có bản tương đương), 8cf04a5 (2026-05-20 'update job'), d93a3da (2026-05-21, Bug 110363).
- 76894aa: `await this.mainFunction()` (dòng 40) và truyền `t.dueDate` làm mốc (dòng 90-95; hàm getDuedateFromUser nhận startDate dòng 154-169) và điều kiện `<= now`.
- 8cf04a5: đổi lại điều kiện thành `newDueDate[0].getTime() < new Date(new Date().getTime() + 7*3600*1000).getTime()` (khôi phục +7 giờ của bản gốc).
- d93a3da: dòng 86 `hoursSkip != null` (cho phép 0); dòng 87-88 `let shouldSkip = stepOfTask.hoursSkip === 0` (0 = bỏ qua ngay khi quá hạn); dòng 96-97 `const nowPlus7 = new Date(Date.now()+7*3600*1000); shouldSkip = !!(newDueDate[0] && newDueDate[0].getTime() < nowPlus7.getTime())`; dòng 99-103 log `[SkipTaskOverDue] task=... auto-${outcome}`; dòng 104 và 114 tách `if / else if / else` (RETURNED -> return, REJECTED -> reject, còn lại -> approve); dòng 147 logger.error có stack.

**Khác nhau ở đâu:**

1) Điều kiện thời gian: V4.PL.0 `hạn_mới <= now`; v3.0.2 `hạn_mới < now + 7 giờ` (sớm hơn tối đa 7 giờ).
2) hoursSkip = 0: V4.PL.0 không bao giờ bỏ qua (falsy); v3.0.2 bỏ qua ngay khi quá hạn.
3) Cấu trúc nhánh: V4.PL.0 sau khi trả lại/từ chối vẫn chạy tiếp approveWorkflow cho cùng task (thường lỗi 'status changed' bị nuốt); v3.0.2 if/else-if/else đúng.
4) Log: V4.PL.0 console.log/nuốt lỗi; v3.0.2 log đầy đủ.
5) Giống nhau: await mainFunction, truyền t.dueDate làm mốc tính hạn (cả hai đều có).

**Ví dụ:**

Bước có hoursSkip=2, dueDate của task = 08:00, giờ làm việc 08:00-17:00 nên hạn mới (cộng 2 giờ làm việc từ 08:00) = 10:00; giờ job chạy (giờ máy chủ) = 09:30. V4.PL.0: 10:00 <= 09:30 sai -> chưa bỏ qua. v3.0.2: 10:00 < 16:30 đúng -> bỏ qua ngay (sớm 30 phút so với hạn, thậm chí tới 7 giờ). Lúc 11:00 cả hai đều bỏ qua. (số liệu minh họa; getDueDate lịch làm việc chưa xác minh).
Bước hoursSkip=0, outcomeAfterSkip=RETURNED, task quá hạn: V4.PL.0 không xử lý; v3.0.2 trả lại đúng 1 lần. Bước hoursSkip=2, outcomeAfterSkip=RETURNED, đến lúc skip: V4.PL.0 returnWorkflow rồi gọi tiếp approveWorkflow cho task đã trả lại; v3.0.2 chỉ returnWorkflow.

**Ảnh hưởng khi lấy bên nào:**

Lấy v3.0.2 nguyên file: job bỏ qua bước sớm hơn tối đa 7 giờ so với bản hiện hành của V4.PL.0 (nếu +7h là bù múi giờ thì thực tế lại đúng giờ), nhưng sửa được lỗi RETURNED/REJECTED vẫn duyệt và hoursSkip=0. Lấy V4.PL.0: giữ điều kiện `<= now` nhưng còn lỗi nhánh và không hỗ trợ hoursSkip=0.

**Đề xuất:**

Lấy nguyên file origin/v3.0.2 (mọi thay đổi (1)(2) của V4.PL.0 đã có sẵn; V4.PL.0 chỉ còn khác điều kiện `<= now` mà chính tác giả đổi lại ở 8cf04a5). Hỏi nghiệp vụ Phú Long: bước quá hạn phải bỏ qua đúng giờ hay được phép sớm tới 7 giờ (và `+7h` là bù múi giờ hay cố ý). Nếu cần đúng giờ: sửa 1 dòng ở v3.0.2 thành `<= now` sau khi kiểm múi giờ của getDueDate/server.

**Task / Bug bên V4.PL.0:**
- 110363: Kiểm tra lại job tự động bỏ qua bước khi quá SLA đang không hoạt động (26adee2 hadh 2026-05-16)

**Task / Bug bên v3.0.2:**
- 110363: cùng bug (76894aa 2026-05-16 = cherry-pick của 26adee2; 8cf04a5 2026-05-20; d93a3da 2026-05-21), tác giả hadh

**Đính chính so với báo cáo trước:**

Nhận định cũ ĐÚNG. Chỉnh nhỏ: bản tương đương của 26adee2 ở v3.0.2 là 76894aa (git cherry), nên 8cf04a5 là commit đổi lại điều kiện `<= now` thành `< now+7h`, tức +7h là của bản gốc, V4.PL.0 bỏ, v3.0.2 khôi phục 4 ngày sau. Không có thiếu sót khác.

**Phát hiện mới (git không báo):**

Với V4.PL.0 hiện tại: sau trả lại/từ chối vẫn gọi approveWorkflow cho cùng task (không chặn bằng else) - lỗi bị catch nên khó thấy.

**Chưa xác minh:**

Bù múi giờ của getDueDate (workflow-shift) và giờ chạy job; ý nghĩa nghiệp vụ của +7h.

### V7 — Quyền trình startWorkflow (controller) và hành vi khi lỗi

- **Rủi ro:** Thấp
- **Repo / file:** libs/rfa/src/controllers/workflow-actions/workflow-actions.controller.ts (POST /workflow-actions/start/:id):backend-rfa; libs/rfa/src/services/workflow/workflow-start.service.ts (startWorkflow, catch):backend-rfa; libs/rfa/src/services/request/request-integration.service.ts (caller phiếu mượn ECM):backend-rfa; libs/rfa/src/services/workflow/workflow.service.ts (convertPdfBeforeSigning):backend-rfa

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0, Task/Bug #119647 (longh, 2026-12-14 và 2026-12-15): b26ec8d, e03ea92, 91ec2dc.
- workflow-actions.controller.ts:85-91 `workflowStart`: `const curUserId = currentUser.dbUser.id` (86); `findById(id, {fields:['createdBy','requester']})` (87); `if (curUserId !== request?.createdBy?.id && curUserId !== request?.requester?.id && !currentUser.isSystemAdmin) throw new C403Exception(ResponseCode.PermissionDenied)` (88-89) - THROW (e03ea92 bỏ ép kiểu `|| (request.createdBy as unknown as string)`).
- workflow-start.service.ts: khai báo `createdWorkflowId`, `createdTaskIds`, `requestStatusUpdated` (dòng 171-173, đầu hàm); catch (dòng 747-): nếu `!requestStatusUpdated` thì `Promise.allSettled([wflTaskService.delete(createdTaskIds), wfService.delete(createdWorkflowId)])` (hard delete, 91ec2dc) rồi `throw error`; nếu đã cập nhật trạng thái phiếu thì vẫn nuốt lỗi như cũ.
- workflow.service.ts:1085-1092 (b26ec8d): `convertPdfBeforeSigning` ném Error rõ ràng khi createFilePDF không trả `data.uuid`.

**origin/v3.0.2 làm gì:**

origin/v3.0.2, commit 6e5ee43 (hoangnt, 2026-06-01, Bug 111056 'Chuyển người trình: Lỗi trình ký không thành công').
- workflow-actions.controller.ts:88-96 `workflowStart`: `curUser = (this.request?.user as CurrentUser).dbUser` (88); `findById(id,{fields:['createdBy','requester']})` (89); `if (curUser.id !== (request.createdBy?.id || request.createdBy) && curUser.id !== (request.requester?.id || request.requester)) { return new C403Exception(ResponseCode.PermissionDenied); }` (90-94) - RETURN đối tượng exception (không throw). Không có isSystemAdmin.
- startWorkflow của v3.0.2: catch chỉ console.error (dòng 766-767), nuốt mọi lỗi, không dọn workflow/task mồ côi.
- Nhánh integration: request-integration.service.ts:307 `await startWorkflow(result.id, ..., currentUser, true)` rồi callWebhooks (cùng ở V4.PL.0 dòng 296).

**Khác nhau ở đâu:**

1) Tập người được trình: V4.PL.0 = createdBy hoặc requester hoặc quản trị hệ thống (isSystemAdmin); v3.0.2 = createdBy hoặc requester (superset 1 phần, thiếu admin).
2) Cách từ chối: V4.PL.0 `throw` (HTTP 403 thật); v3.0.2 `return new C403Exception(...)` (trả đối tượng, FE có thể nhận mã 2xx kèm body - chưa xác minh).
3) So sánh id: v3.0.2 có fallback `|| request.createdBy` (trường hợp findById trả chuỗi id); V4.PL.0 bỏ fallback, chỉ `.id`.
4) Lỗi trong startWorkflow: V4.PL.0 rethrow (trừ khi phiếu đã chuyển trạng thái) và xóa cứng workflow/task mồ côi; v3.0.2 nuốt lỗi, API trả 201 dù phiếu vẫn nháp.
5) V4.PL.0 convertPdfBeforeSigning báo lỗi tường minh thay vì TypeError.

**Ví dụ:**

Quản trị hệ thống Z (không phải người tạo/người trình) bấm trình phiếu: V4.PL.0 cho phép; v3.0.2 từ chối (trả đối tượng 403).
Người trình B (đã Chuyển người trình, Bug 111056) bấm trình: cả hai cho phép.
Lỗi chuyển đổi PDF ở bước ký số khi trình: V4.PL.0 trả lỗi cho FE và xóa task/workflow vừa tạo (phiếu vẫn Nháp, trình lại được); v3.0.2 trả 201, phiếu còn Nháp với workflow/task mồ côi.
Phiếu mượn ECM (request-integration.service.ts:296/307): startWorkflow lỗi -> V4.PL.0 throw nên callWebhooks về ECM không được gọi; v3.0.2 vẫn gọi callWebhooks.

**Ảnh hưởng khi lấy bên nào:**

Lấy V4.PL.0: quyền rộng hơn (admin), lỗi hiển thị đúng, nhưng luồng tích hợp ECM có thể vỡ (lần đầu gặp throw) và nếu `findById` trả id dạng chuỗi thì người tạo cũng bị từ chối (không còn fallback). Lấy v3.0.2: giữ nuốt lỗi, giữ 201 giả, admin không trình được.

**Đề xuất:**

Lấy V4.PL.0 cho khối controller nhưng GIỮ fallback chuỗi của v3.0.2: `const createdById = request.createdBy?.id || (request.createdBy as unknown as string)` (tương tự requester), điều kiện `... && !currentUser.isSystemAdmin`, `throw new C403Exception(...)`. Lấy nguyên cơ chế rollback/rethrow của #119647 ở workflow-start.service.ts. Rà soát request-integration.service.ts:307 (bọc try/catch hoặc cho phép callback lỗi về ECM) và mọi job gọi startWorkflow (grep chỉ thấy controller và request-integration trong libs/jobs). Test: trình bằng creator, requester, admin, user lạ (phải 403 thật), PDF lỗi, phiếu mượn ECM lỗi.

**Task / Bug bên V4.PL.0:**
- 119647: prevent silent 201 and orphan workflow/tasks in startWorkflow (b26ec8d, e03ea92, 91ec2dc, f75696d xóa test; longh 2026-12-14/15)

**Task / Bug bên v3.0.2:**
- 111056: Chuyển người trình: Lỗi trình ký không thành công (6e5ee43 hoangnt 2026-06-01; thêm requester vào quyền trình)
- 103205: nghiên cứu bảo mật powerautomate (c9a58cb 2026-11-04, controller)

**Đính chính so với báo cáo trước:**

Nhận định cũ ĐÚNG (V4.PL.0 superset, throw; v3.0.2 Bug 111056 return). Chỉnh: (1) V4.PL.0 còn bỏ fallback chuỗi id (`|| request.createdBy`) mà v3.0.2 có; báo cáo chưa nêu, rủi ro nhỏ nhưng thật nếu findById trả id chuỗi. (2) N3 (caller ECM) đúng; cần nêu thêm hệ quả cụ thể: callWebhooks về ECM không chạy khi startWorkflow throw. (3) Hành vi rollback dùng xóa cứng (91ec2dc: wflTaskService.delete / wfService.delete), báo cáo chưa nêu.

**Phát hiện mới (git không báo):**

1) V4.PL.0 vẫn nuốt lỗi sau khi phiếu đã chuyển trạng thái (requestStatusUpdated=true) - lỗi ở khâu gửi mail/tích hợp/tự duyệt (V1) vẫn trả thành công.
2) autoApproveTasksOfRequester (V1) nằm sau mốc requestStatusUpdated nên lỗi của nó không rollback (chủ ý, nuốt).
3) Chuyển task xóa mềm sang xóa cứng (91ec2dc) làm mất dấu vết lỗi.

**Chưa xác minh:**

HTTP status thực tế khi `return new C403Exception` ở v3.0.2; `findById` với `fields` trả createdBy dạng entity hay chuỗi; hành vi ServiceBase.delete (xóa cứng theo message commit).

### V8 — digi-sign-account.service.ts: validSigns, import NJRS_REQUEST/lodash, createDigisignInternalAccout, getUsersAndAccounts

- **Rủi ro:** Cao
- **Repo / file:** libs/00.core-service/src/services/digi-sign-account/digi-sign-account.service.ts:backend-core-lib

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0 (merge-base b57c0cf) sửa file này qua 2 commit:
(1) 6967757 thaihk 2026-07-01 'Bug 112014: Phú Long - UAT - Không thiết lập được chữ ký nội bộ' (merge PR 33056, 33933f0): viết lại validSigns (dòng 93-182): gom I/O vào Promise.all, truy vấn digi-sign-accounts chỉ còn `active: true` (dòng 104), userService.paginate đổi thành findAll (dòng 107), tách mapToSignEntry/buildFilteredSign, Phase 2 tải ảnh SharePoint song song. Cùng commit: dòng 260 `userAndAccounts.missingDepartments.length === 0` thành `userAndAccounts.missingDepartments.length`; pipeline getUsersAndAccounts đổi $lookup sang `let: { userId: '$_id' }` + `$eq: ['$user','$$userId']` (dòng 374-376, trước đó localField/foreignField), cond account chính `$eq: [{ $ifNull: ['$$acc.department', null] }, null]` (dòng 435), `$not` dạng mảng; createDigiSignAccount thêm `active: true` (dòng 623). Import: `import { compact } from 'lodash'` (dòng 23), thêm PrincipalEntity (dòng 10), GIỮ `import { NJRS_REQUEST } from 'nj-request-scope'` (dòng 24).
(2) cf466ee sonni 2026-10-26 'Bug 116794: [PL - RFA] Lỗi không hiển thị chữ ký trong popup ký số' (merge PR 36996, ac9b82b): thêm phần tử thứ 4 vào Promise.all, dòng 111 `this.userService.findById(dbUser.id, {fields:[...'signatures'...], populate:['principal']})`, và currentUserSign lấy từ `currentUser` thay vì `dbUser`. Lý do (PLAN-116794.md): dbUser là CurrentUser được cache (TTL mặc định 30 phút) nên dbUser.signatures cũ, vừa thêm chữ ký chưa thấy trong popup.

**origin/v3.0.2 làm gì:**

origin/v3.0.2 KHÔNG sửa validSigns. Giữ nguyên bản merge-base: validSigns dòng 92-213; truy vấn account dòng 113-117 `$or: [{ type: { $ne: TypeSign.INTERNAL }, active: true }, { type: TypeSign.INTERNAL }]` (dòng 116: INTERNAL không cần active); chữ ký người dùng hiện tại lấy từ `dbUser.signatures` (dbUser = getCurrentUser(), dòng 112, có thể là bản cache). Điều kiện tạo account dòng 291 `userAndAccounts.missingDepartments.length === 0`. $lookup dùng localField/foreignField (dòng 405-407), cond account chính dòng 471 `$not: [{ $ifNull: ['$$acc.department', false] }]`. Chỉ có 1 commit đổi file: ad07040 sonni 2026-09-04 'migrate các import NJRS_REQUEST' (PLAN-114317, tối ưu tràn RAM ECM): bỏ import từ gói 'nj-request-scope' và import `NJRS_REQUEST` từ '../../../../00.core-shared/src' (dòng 31); gói nj-request-scope bị gỡ khỏi package.json của origin/v3.0.2, thay bằng nestjs-cls.

**Khác nhau ở đâu:**

1) Import: origin/V4.PL.0 vẫn import từ gói 'nj-request-scope' (dòng 24), origin/v3.0.2 import từ core-shared (dòng 31) và gói đó đã bị gỡ khỏi package.json của origin/v3.0.2 -> lấy import của origin/V4.PL.0 là LỖI BUILD (không resolve được module). Dòng lodash: origin/V4.PL.0 chỉ `compact` (bỏ concat/flatten vì không còn dùng), origin/v3.0.2 vẫn `compact, concat, flatten`.
2) validSigns: lọc `active:true` cho MỌI loại (origin/V4.PL.0) so với chỉ non-INTERNAL (origin/v3.0.2) -> xem N10. Người dùng hiện tại đọc lại từ DB (origin/V4.PL.0, sửa 116794) so với dbUser cache (origin/v3.0.2). Khi truyền userIds nhưng không tìm thấy user nào: origin/V4.PL.0 rơi về chữ ký người dùng hiện tại (`paginatedUsers.length ? ... : currentUserSign`), origin/v3.0.2 trả rỗng (khác biệt nhỏ, chưa thấy ảnh hưởng thực tế).
3) Điều kiện tạo account `.length === 0` so với `.length` -> xem N11 (đảo logic).
4) Pipeline getUsersAndAccounts: $lookup let/pipeline; cond account chính `department == null` (origin/V4.PL.0) thay vì `!department` (origin/v3.0.2): chỉ khác khi department là chuỗi rỗng/0/false. Chưa xác minh dữ liệu thật.
5) createDigiSignAccount: origin/V4.PL.0 ghi `active: true` cho account job tạo (dòng 623), origin/v3.0.2 để trống.

**Ví dụ:**

User A có 2 chữ ký: S1 INTERNAL do job tạo trước 2026-07 (digi-sign-accounts.active không có/null), S2 CMC active=true. validSigns() không truyền type: origin/v3.0.2 trả [S1, S2]; origin/V4.PL.0 trả [S2] (S1 biến mất khỏi popup ký số).
User A vừa upload chữ ký mới S3 (active=true) rồi mở popup ký trong vòng 30 phút: origin/v3.0.2 đọc dbUser.signatures (cache) nên có thể chưa thấy S3; origin/V4.PL.0 đọc DB nên thấy S3.
User B có account chính + ENABLE_INTERNAL_DEPARTMENT_ACCOUNT=true + còn thiếu phòng ban ['D2']: createDigisignInternalAccout: origin/v3.0.2 tạo account 'D2-<username>'; origin/V4.PL.0 ném lỗi 'Người dùng đã tạo tài khoản ký số'.

**Ảnh hưởng khi lấy bên nào:**

Lấy nguyên file origin/v3.0.2: mất toàn bộ sửa lỗi 112014 + 116794 (popup ký số không hiện chữ ký mới do cache 30 phút; lỗi thiết lập chữ ký nội bộ của Phú Long), nhưng không mất dữ liệu và không dính lỗi `.length`.
Lấy nguyên file origin/V4.PL.0: LỖI BUILD (nj-request-scope) + mất request-scope nội bộ của origin/v3.0.2 ở file này + dính N11 + mất chữ ký INTERNAL cũ (N10).
Gộp như báo cáo (import của origin/v3.0.2 + phần còn lại của origin/V4.PL.0): build được nhưng mang theo N10 và N11 nếu không xử lý.

**Đề xuất:**

Gộp thủ công: lấy import của origin/v3.0.2 (NJRS_REQUEST từ core-shared, không import nj-request-scope), giữ `compact` và PrincipalEntity của origin/V4.PL.0, giữ validSigns của origin/V4.PL.0 (kèm sửa 116794) nhưng (a) xử lý N10: đổi điều kiện về dạng origin/v3.0.2 (INTERNAL không cần active) hoặc chạy script set active:true cho INTERNAL cũ trước khi deploy; (b) HOÀN TÁC `.length` về `.length === 0` (N11) sau khi hỏi tác giả thaihk (6967757). Sau gộp phải build core-lib và chạy thử: tạo account kiêm nhiệm, mở popup ký số, người ký khác (userIds). Rủi ro: Cao nếu bỏ sót N10/N11, Thấp nếu làm đúng.

**Task / Bug bên V4.PL.0:**
- 112014: Phú Long - UAT - Không thiết lập được chữ ký nội bộ
- 116794: [PL - RFA] Lỗi không hiển thị chữ ký trong popup ký số

**Task / Bug bên v3.0.2:**
- 114317: tối ưu tràn RAM SHS sang ECM (request-scope nội bộ thay nj-request-scope, commit ad07040)

**Đính chính so với báo cáo trước:**

Dòng V8 của báo cáo chỉ nêu `validSigns`, `compact`, import `nj-request-scope`: đúng về import nhưng THIẾU: (1) cùng commit 6967757 còn đổi điều kiện `.length` (N11, dòng 260), viết lại pipeline getUsersAndAccounts và thêm `active: true` khi tạo account (dòng 623); (2) commit thứ hai là cf466ee (116794) đọc lại user từ DB để tránh cache 30 phút; (3) lỗi build là do gói nj-request-scope đã bị GỠ khỏi package.json của origin/v3.0.2, không chỉ khác đường dẫn import. Mức 'Thấp nếu làm đúng' đúng nhưng chỉ khi xử lý thêm N10/N11.

**Phát hiện mới (git không báo):**

Gốc rễ lỗi 116794 là cache CurrentUser (PLAN-116794.md): nếu lấy validSigns của origin/v3.0.2 thì lỗi quay lại. Các chỗ khác đọc getCurrentUser().signatures vẫn có thể cũ (PLAN-116794 tự ghi nhận).
Phiên bản gói lệch: backend-core-lib package.json origin/V4.PL.0 version 0.7.50 (thấp hơn origin/v3.0.2 là 0.7.81), @ngo/backend-entity 0.1.68 (origin/v3.0.2: 0.2.28), PL còn khai báo nj-request-scope và express-http-context; backend-core origin/V4.PL.0 dùng @ngo/backend 0.7.50 (package.json dòng 62), origin/v3.0.2 dùng 0.7.81 (dòng 63). Sau gộp phải đặt version mới >= 0.7.81 và entity >= 0.2.28.

**Chưa xác minh:**

Chưa chạy git merge thật nên chưa biết dòng import xung đột hay tự gộp (hai hunk kề nhau, nhiều khả năng xung đột). Chưa xác minh DB Phú Long có account INTERNAL thiếu `active`. Chưa xác minh cache CurrentUser ở origin/v3.0.2 còn TTL 30 phút hay đã đổi sau ad07040.

### V9 — Dedupe 'Bỏ qua nếu trùng người duyệt' - hàm removeDuplicateSteps (FE + BE, 2 nhánh)

- **Rủi ro:** Cao
- **Repo / file:** 01.libs/01.rfa/src/commons/misc/workflow-step.ts:frontend-rfa; 01.libs/01.rfa/src/commons/services/workflow-rule/workflow-rule-service.ts:frontend-rfa; 01.libs/01.rfa/src/pages/01.rfa/01.rfa-detail/00.RFADetail.tsx:frontend-rfa; libs/rfa/src/services/workflow/workflow-start.service.ts:backend-rfa

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0 có 3 bản cài đặt:
(A) FE misc/workflow-step.ts:4-36 (file mới, commit bbdfd933, Task 116189, sonni 2026-10-14). seen = chỉ người duyệt của các bước sau CÓ tích skipWhenDuplicate (dòng 14: `acc.filter((s) => s.skipWhenDuplicate).flatMap(...)`, sửa ở d10182408); guard `isSkippable && approvers.length > 0` (dòng 18); bước rỗng người thì giữ; không mutate (clone). Được RFADetail.tsx:2706 gọi (import ở dòng 67).
(B) FE workflow-rule-service.ts:847-883, seen ở dòng 856 cũng chỉ lấy bước sau có tích (commit d10182408, 'AFT - RFA - Mất bước khi trình phê duyệt' = Bug 114517, thetv 2026-09-07; trước đó 3f84ff74/2ca1f144 Bug 111257 đã đổi sang acc.flatMap rồi bị d10182408 đổi lại). Bước tích mà hết người mới bỏ (dòng 864), rỗng người thì giữ; MUTATE object gốc (dòng 868 `step.approver = uniqueApprovers`). Gọi ở dòng 887 (filterWorkflowSteps), filterWorkflowSteps được gọi ở dòng 699.
(E) BE workflow-start.service.ts:760-792: dòng 770 `seen = acc.flatMap(...)` (MỌI bước sau; commit 95847807 Bug 111257, hadh 2026-06-09); dòng 772-779 nếu bước tích có approver trùng với approver của bước sau KHÔNG tích thì `return [step, ...acc]` giữ nguyên cả bước (commit 931ebe7, '[PL - RFA] Lỗi bỏ qua bước khi không tích check trùng người duyệt', thetv 2026-10-23); dòng 780-782 bước tích mà uniqueApprovers rỗng (kể cả approver rỗng từ đầu) thì bị bỏ. Gọi ở dòng 314 (startWorkflow) và 909 (restartWorkflow).
Riêng RFADetail.tsx của origin/V4.PL.0 KHÔNG còn hàm nội bộ (bbdfd933 xóa).

**origin/v3.0.2 làm gì:**

origin/v3.0.2 có 3 bản cài đặt:
(C) FE workflow-rule-service.ts:1273-1309: dòng 1282 `seen = acc.flatMap(...)` = MỌI bước sau kể cả bước không tích (commit fd6a09f1, Bug 111257, hadh 2026-06-08); bước tích có approver mà bị loại hết thì bỏ (dòng 1290), rỗng người thì giữ; mutate (dòng 1294). Gọi ở dòng 1313, filterWorkflowSteps gọi ở dòng 1105.
(D) FE RFADetail.tsx:2824-2856 (hàm nội bộ useCallback): dòng 2834 `seen = acc.flatMap(...)` (2cdcccba, Bug 111257 hadh 2026-06-08), dòng 2838 guard `isSkippable && approvers.length > 0` (85a686aa, Bug 112612, sonni 2026-07-20); không mutate. Gọi ở dòng 2875, nằm trong deps dòng 2928.
(F) BE workflow-start.service.ts:771-802: dòng 782 `seen = acc.filter((s) => s.skipWhenDuplicate)...` (chỉ bước tích), giữ nguyên như merge-base (3ab8b6b0 'Copy code v35 to v4'); bước tích mà uniqueApprovers rỗng thì bỏ (dòng 786, kể cả approver rỗng từ đầu); không có nhánh 'xung đột với bước không tích'. Gọi ở dòng 316 và 906. origin/v3.0.2 KHÔNG nhận Bug 111257 phía BE.

**Khác nhau ở đâu:**

Thực tế là 6 bản cài đặt, 4 công thức (báo cáo ghi 4 bản/3 công thức):
- Công thức 1 (A=B): seen = chỉ bước sau có tích; bước rỗng người thì giữ [FE origin/V4.PL.0 cả 2 file; chỉ khác nhau mutate/clone].
- Công thức 2 (C=D): seen = mọi bước sau; rỗng người giữ [FE origin/v3.0.2 cả 2 nơi; C mutate, D clone].
- Công thức 3 (E): seen = mọi bước sau + nhánh 'giữ nguyên nếu trùng bước không tích'; rỗng người bỏ [BE origin/V4.PL.0].
- Công thức 4 (F): seen = chỉ bước sau có tích; rỗng người bỏ [BE origin/v3.0.2].
Lưu ý 3-way merge: BE v3.0.2 không đổi so với merge-base -> BE merge sạch lấy bản E của origin/V4.PL.0. FE workflow-rule-service.ts: origin/V4.PL.0 net = merge-base (3f84ff74 rồi d10182408 triệt tiêu), origin/v3.0.2 đổi sang flatMap -> git tự lấy bản C (flatMap) KHÔNG báo conflict. RFADetail.tsx: conflict (origin/V4.PL.0 xóa hàm nội bộ + import misc, origin/v3.0.2 sửa hàm nội bộ).

**Ví dụ:**

Quy ước: duyệt từ dưới lên; (tích)=skipWhenDuplicate.
VD1: B2(tích){X}, B3(không tích){X}. FE v3.0.2: seen={X} -> B2 hết người -> bỏ B2. FE V4.PL.0, BE v3.0.2: seen rỗng -> giữ B2{X} (X duyệt 2 lần). BE V4.PL.0: B2 trùng bước không tích -> giữ B2.
VD2: B2(tích){X,Y}, B3(không tích){X}, B4(tích){Y}. FE v3.0.2: seen={X,Y} -> bỏ B2. FE V4.PL.0 và BE v3.0.2: seen={Y} -> B2 còn {X}. BE V4.PL.0: {X,Y} giao {X} khác rỗng -> giữ nguyên B2 {X,Y}.
VD3: B2(tích) approver rỗng (không resolve được ai). FE cả 2 nhánh: giữ B2 (rỗng); sau đó filterWorkflowSteps mới xét skipWhenNoHandler. BE cả 2 nhánh: bỏ B2 (uniqueApprovers.length===0).

**Ảnh hưởng khi lấy bên nào:**

Nếu để git tự merge: BE chạy thật dùng công thức 3 (của origin/V4.PL.0), FE workflow-rule-service.ts dùng công thức 2 (flatMap), RFADetail tùy cách giải conflict -> preview quy trình trên màn hình và quy trình thật khi Trình phê duyệt cho ra danh sách bước khác nhau (mất bước / thừa bước, chính là loại lỗi Bug 114517 'Mất bước khi trình phê duyệt'). Nếu lấy nguyên origin/v3.0.2 thì lỗi 114517/116189/931ebe7 của Phú Long quay lại (X ở bước không tích làm mất bước tích phía trên). Nếu lấy nguyên origin/V4.PL.0 thì mất sửa 111257 phía FE của origin/v3.0.2 (nhưng chính origin/V4.PL.0 đã thay đổi cố ý ở d10182408).

**Đề xuất:**

Chốt MỘT công thức nghiệp vụ và áp cho 4 nơi (FE misc/workflow-step.ts, FE workflow-rule-service.ts, BE workflow-start.service.ts; xóa hàm nội bộ ở RFADetail, dùng import @rfa/misc/workflow-step, bỏ removeDuplicateSteps khỏi deps ở origin/v3.0.2:2928). Nghiêng về công thức 1 + guard approvers.length>0 (khớp ý fix 114517). Muốn BE khớp FE thì sửa BE (dòng 770-779) theo cùng công thức; nếu giữ nhánh 'xung đột bước không tích' (931ebe7) của BE thì phải đưa vào FE. Bắt buộc sửa workflow-rule-service.ts bằng tay (git không báo conflict). Nhờ QA chạy các case VD1-VD3 trên FE preview và BE thật.

**Task / Bug bên V4.PL.0:**
- 111257: AFT - RFA - Lỗi không bỏ qua bước khi trùng người phê duyệt ở bước sau (3f84ff74/2ca1f144 FE, 95847807 BE)
- 114517: AFT - RFA - Mất bước khi trình phê duyệt (d10182408)
- 116189: PL_ Merge code từ task bên AFT để xử lý lỗi tự động bỏ qua bước, đặc biệt khi nhân bản (bbdfd933)
- 931ebe7: [PL - RFA] Lỗi bỏ qua bước khi không tích check trùng người duyệt (BE, chưa có số task trong tiêu đề)

**Task / Bug bên v3.0.2:**
- 111257: AFT - RFA - Lỗi không bỏ qua bước khi trùng người phê duyệt ở bước sau (fd6a09f1, 2cdcccba chỉ FE)
- 112612: AFT_Lỗi hiển thị sai quy trình phê duyệt khi điều chỉnh trường trong eform (85a686aa, guard approvers.length>0 ở RFADetail)
- 112410: Kiểm tra và điều chỉnh logic tự động bỏ qua bước nếu trùng bước xử lý sau (9ca9a65 BE, chỉ import/đổi cấu trúc, không đổi công thức removeDuplicateSteps; chưa đọc hết diff)

**Đính chính so với báo cáo trước:**

Có. (1) Số bản cài đặt: thực tế 6 (không phải 4), 4 công thức (không phải 3): báo cáo bỏ sót workflow-rule-service.ts:847 của origin/V4.PL.0 (seen chỉ bước tích, mutate) và hàm nội bộ RFADetail.tsx:2824 của origin/v3.0.2 (flatMap + guard length>0, clone). (2) Báo cáo mô tả 'FE v3.0.2 giữ bước rỗng, mutate' chỉ đúng cho workflow-rule-service.ts:1273; hàm trong RFADetail origin/v3.0.2 không mutate và có guard. (3) Báo cáo nói ngay trong v3.0.2 FE và BE đã khác nhau: đúng. (4) Ví dụ 1-3 trong báo cáo: đã tính lại, đúng. (5) Thiếu thông tin quan trọng: BE origin/v3.0.2 không đổi so với merge-base nên merge BE sạch sẽ lấy bản origin/V4.PL.0; workflow-rule-service.ts merge sạch ra flatMap (không conflict) -> dễ quên.

**Phát hiện mới (git không báo):**

BE origin/V4.PL.0 dòng 772-779: điều kiện giữ bước dùng `approvers.some(a => nonSkippableLaterApprovers.has(a))` -> chỉ cần trùng MỘT người với bước không tích là giữ cả bước, kể cả các người khác trùng với bước tích phía sau (VD2 cho {X,Y} thay vì {X}); đây là chủ ý của 931ebe7 hay quá tay thì cần hỏi thetv/nghiệp vụ.

**Chưa xác minh:**

Chưa chạy thực tế các VD trên UI/BE; ý đồ nghiệp vụ chính xác của 931ebe7 so với d10182408 chưa xác minh (chỉ đọc code/plan).

### V10 — Khối wfStageEdit / canEditStage / isDraftRound trong RFADetail (eb5d46cc)

- **Rủi ro:** Cao
- **Repo / file:** 01.libs/01.rfa/src/pages/01.rfa/01.rfa-detail/00.RFADetail.tsx:frontend-rfa; 01.libs/01.rfa/src/pages/09.workflow-stage/99.WorkflowStage.tsx:frontend-rfa

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0 commit eb5d46cc (sonni 2026-10-19, 'Bug 114517: AFT - RFA - Mất bước khi trình phê duyệt', 3 insertions/50 deletions, chỉ file RFADetail.tsx) đã XÓA khối chỉnh sửa quy trình sau 'Trả lại' dùng WorkflowStage. Kết quả ở origin/V4.PL.0: không còn useMemo canEditStage cấp component; renderWFTab (dòng 4171-4175) chỉ khai báo biến cục bộ canEditStage; không còn `if (canEditStage) setWfStageEdit(true)`; dòng 4183 `if (!wfData?.workflow || !!wfStageEdit)` hiển thị <WorkflowDetail> (không truyền isRequesterChanged/onUserWfChange); dòng 4204 `else if (wfData?.workflow && !wfStageEdit)` hiển thị <WorkflowStage> không còn prop isDraftRound. Nút bật/tắt chỉnh sửa vẫn còn ở dòng 4249-4270 (setWfStageEdit(!wfStageEdit)) nên người dùng phải bấm 'Chỉnh sửa quy trình' mới vào chế độ sửa.

**origin/v3.0.2 làm gì:**

origin/v3.0.2 giữ nguyên code của merge-base (7daf2281 'Copy code v35 to v4', haihm 2025-11-27; không commit nào của v3.0.2 đổi vùng này): useMemo canEditStage dòng 394-402; trong renderWFTab dòng 4460-4463 biến cục bộ canEditStage rồi dòng 4464-4466 `if (canEditStage) setWfStageEdit(true)` (tự bật chế độ sửa, side-effect trong useMemo); dòng 4474 `if (!wfData?.workflow)` (WorkflowDetail có isRequesterChanged/onUserWfChange); dòng 4497-4534 khối `else if (wfStageEdit)` render <WorkflowStage ... draftRoundRender={<WorkflowDetail isDraftRound .../>}>; dòng 4535 `else if (wfData?.workflow && !wfStageEdit)`; dòng 4554 prop `isDraftRound={curRFA?.status === RfaStatus.Returned}`. WorkflowStage (99.WorkflowStage.tsx) ở v3.0.2 vẫn nhận draftRoundRender/isDraftRound (dòng 81-82, 111, 2046-2092).

**Khác nhau ở đâu:**

Commit eb5d46cc có 5 vùng sửa trong 00.RFADetail.tsx (1 vùng là đổi thứ tự import getCustomStatusText, bỏ qua):
(H1) xóa useMemo canEditStage cấp component (merge-base dòng 351-358; origin/v3.0.2 dòng 394-402). Grep cho thấy bản này chỉ khai báo, không được dùng ở đâu (bị biến cục bộ cùng tên trong renderWFTab che) -> code chết ở cả 2 nhánh.
(H2) xóa `if (canEditStage) { setWfStageEdit(true); }` (origin/v3.0.2 dòng 4464-4466; origin/V4.PL.0 không có).
(H3) đổi điều kiện `if (!wfData?.workflow)` (origin/v3.0.2 dòng 4474) thành `if (!wfData?.workflow || !!wfStageEdit)` (origin/V4.PL.0 dòng 4183).
(H4) xóa nguyên khối `else if (wfStageEdit) {...WorkflowStage + draftRoundRender...}` (origin/v3.0.2 dòng 4497-4534, 38 dòng).
(H5) bỏ prop `isDraftRound={curRFA?.status === RfaStatus.Returned}` (origin/v3.0.2 dòng 4554).
Khác biệt hành vi: v3.0.2 sau khi quy trình bị Trả lại và user có quyền runningEditWfAfterReturn thì tự vào chế độ sửa và thấy lịch sử vòng + vòng nháp (WorkflowStage kèm draftRoundRender); origin/V4.PL.0 không tự vào, khi bấm sửa chỉ thấy WorkflowDetail trần (không có lịch sử vòng) và sơ đồ bình thường có hiển thị WorkflowStage không isDraftRound. Chưa thấy tài liệu giải thích động cơ gắn với lỗi 'mất bước' (plan 114517 không nhắc wfStageEdit/draftRound).

**Ví dụ:**

Phiếu trạng thái Returned, user có quyền runningEditWfAfterReturn. origin/v3.0.2: mở tab quy trình -> tự bật wfStageEdit=true -> thấy WorkflowStage có vòng nháp (draft-round) với WorkflowDetail isDraftRound; nút đổi thành 'Hủy bỏ chỉnh sửa quy trình'. origin/V4.PL.0: mở tab quy trình -> hiện WorkflowStage thường (không isDraftRound) cùng nút 'Chỉnh sửa quy trình'; bấm nút mới hiện WorkflowDetail một mình.

**Ảnh hưởng khi lấy bên nào:**

Lấy origin/v3.0.2: giữ UI vòng nháp của sonni/AFT nhưng nếu hoàn nguyên sai sẽ quay lại lỗi 'mất bước' mà eb5d46cc đang xử lý (chưa xác minh quan hệ nhân quả). Lấy origin/V4.PL.0: mất tính năng hiển thị vòng nháp và tự mở chế độ sửa; WorkflowStage của v3.0.2 giữ props draftRoundRender/isDraftRound nhưng không còn nơi nào truyền -> thành code chết. Git merge: do 3-way, các hunk H1,H2,H5 nằm ở vùng v3.0.2 không đổi nên git tự áp dụng bản origin/V4.PL.0 (xóa) - nếu quyết định giữ khối của v3.0.2 thì phải hoàn nguyên tay H1,H2,H3,H4,H5; nếu chỉ chọn 'ours' ở vùng conflict thì còn sót H1/H2/H5 -> khối else-if wfStageEdit bị đưa lại nhưng điều kiện dòng đầu vẫn bắt wfStageEdit -> code chết.

**Đề xuất:**

Hỏi sonni (tác giả cả eb5d46cc lẫn các sửa 112612/114517) vì sao xóa khối; mặc định theo báo cáo: giữ khối của origin/v3.0.2 và hoàn nguyên tay H1-H5, rồi test ca 'Trả lại -> sửa quy trình -> Trình lại' kiểm tra không mất bước. Nếu không có lý do nghiệp vụ thì lấy cách của origin/V4.PL.0 nhưng khi đó phải mang theo props isRequesterChanged/onUserWfChange vào WorkflowDetail (xem mục 7 bảng 5.2 hunk a/d).

**Task / Bug bên V4.PL.0:**
- 114517: AFT - RFA - Mất bước khi trình phê duyệt (eb5d46cc, sonni 2026-10-19)

**Task / Bug bên v3.0.2:**
- Không có commit riêng trong origin/v3.0.2 (code từ merge-base 7daf2281 'Copy code v35 to v4')

**Đính chính so với báo cáo trước:**

Có một phần. (1) Báo cáo nói '3 hunk' phải hoàn nguyên tay: thực tế commit eb5d46cc có 4 vùng thực chất (H1 useMemo, H2 setWfStageEdit(true), H3 điều kiện + H4 khối else-if, H5 isDraftRound) cộng 1 vùng import không quan trọng; báo cáo gộp H3+H4 và đánh số dòng theo file đã merge (~4492, ~4480, ~350, ~4575). Số dòng chính xác trên origin/v3.0.2: 394-402, 4464-4466, 4474, 4497-4534, 4554. (2) useMemo canEditStage ở dòng 394 là code chết ở cả base lẫn origin/v3.0.2 (không dùng ở đâu), nên hoàn nguyên H1 chỉ để giữ cho khớp. (3) 'commit eb5d46cc của V4.PL.0' đúng.

**Phát hiện mới (git không báo):**

origin/v3.0.2 gọi setWfStageEdit(true) trong thân useMemo (side-effect khi render, dòng 4464) -> mỗi lần renderWFTab tính lại sẽ bật lại chế độ sửa kể cả khi người dùng vừa bấm 'Hủy bỏ chỉnh sửa' (vì toggle ở dòng 4596); có thể là lý do origin/V4.PL.0 bỏ. Chưa xác minh chạy thực tế.

**Chưa xác minh:**

Động cơ nghiệp vụ của eb5d46cc (liên quan thế nào tới 'mất bước'); hành vi runtime của vòng nháp.

### V11 — Toán tử CONTAIN (and/or) cho field nhiều giá trị trong điều kiện quy tắc (condition-func.ts)

- **Rủi ro:** TB
- **Repo / file:** 01.libs/01.rfa/src/pages/08.workflow-config/00.condition/condition-func.ts:frontend-rfa

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0: CONTAIN nối bằng `.join(' and ')` ở 3 nơi: PEOPLE/DEPARTMENT multiple dòng 149-153 (dòng 152), mảng primitive dòng 209-213 (dòng 212), dataSource multiple dòng 231-238 (dòng 237). NOT_CONTAIN đã là `and` (dòng 158, 217, 245; đổi từ `or` ở merge-base bằng commit 74bc76b4 Bug 110362, hadh 2026-05-16, đồng thời tạo extractIds ở dòng 151). origin/V4.PL.0 KHÔNG có commit 1f74a81d.

**origin/v3.0.2 làm gì:**

origin/v3.0.2: commit 1f74a81d (hoangnt 2026-05-28, 'Bug 110942: Chọn người duyệt theo đơn vị trình không lấy đúng quy tắc khi set nhiều giá trị') đổi 3 chỗ CONTAIN từ `and` sang `or`: dòng 211 (PEOPLE/DEPARTMENT multiple, `.join(' or ')`), dòng 280 (mảng primitive), dòng 305 (dataSource multiple). NOT_CONTAIN vẫn `and` (dòng 217, 285, 313; cùng nội dung 110362 = 4e3e400b). Plan .plans/PLAN-110942.md nêu lý do: field 'Đơn vị trình' là giá trị đơn, chọn nhiều phòng ban với CONTAIN thì AND không bao giờ đúng; mong muốn 'thuộc một trong các phòng ban'.

**Khác nhau ở đâu:**

CONTAIN nhiều giá trị: origin/V4.PL.0 = tất cả (and) ở cả 3 nơi; origin/v3.0.2 = bất kỳ (or) ở cả 3 nơi. NOT_CONTAIN: cả hai = không chứa giá trị nào (and), giống nhau. Hệ quả: ở origin/V4.PL.0 CONTAIN 'tất cả' còn NOT_CONTAIN 'không cái nào' không phải phủ định của nhau; ở origin/v3.0.2 hai toán tử là phủ định chính xác của nhau. Báo cáo chỉ nêu PEOPLE nhiều, thực tế là 3 nơi.

**Ví dụ:**

Quy tắc: Đơn vị trình CONTAIN [P1,P2]; phiếu thuộc P1. origin/V4.PL.0: `includes(P1) and includes(P2)` = false -> quy tắc không khớp. origin/v3.0.2: `includes(P1) or includes(P2)` = true -> khớp. Quy tắc Người xử lý CONTAIN [A,B] cho field nhiều người có {A}: V4.PL.0 false, v3.0.2 true.

**Ảnh hưởng khi lấy bên nào:**

Lấy origin/v3.0.2 (khuyến nghị): sửa lỗi 110942 nhưng các quy tắc Phú Long đã cấu hình theo nghĩa 'chứa tất cả' sẽ khớp rộng hơn (đổi nghĩa) sau khi nâng cấp. Lấy origin/V4.PL.0: giữ hành vi cũ, lỗi 110942 (Doji/AFT) tồn tại.

**Đề xuất:**

Lấy origin/v3.0.2 nguyên file condition-func.ts (đã gồm cả flattenFormFields của 112629 phía PL qua merge, kiểm tra lại import I18N_NS/StatusMessage). Thông báo Phú Long: quy tắc CONTAIN nhiều giá trị đổi từ 'tất cả' sang 'bất kỳ'; rà các quy tắc đang chạy bằng truy vấn cấu hình. Muốn giữ 'tất cả' thì cần thêm toán tử mới (ví dụ CONTAIN_ALL) chứ không đổi nghĩa CONTAIN.

**Task / Bug bên V4.PL.0:**
- 110362: Thiết lập quy trình: không lấy đúng quy tắc khi set theo đơn vị trình (74bc76b4, cùng nội dung 4e3e400b bên v3.0.2)
- 112629: [PL - Thiết lập quy trình] Lỗi không hiển thị một số trường trong eform (0dca219d, thêm flattenFormFields, không đụng and/or)

**Task / Bug bên v3.0.2:**
- 110942: Chọn người duyệt theo đơn vị trình không lấy đúng quy tắc khi set nhiều giá trị (1f74a81d, hoangnt 2026-05-28)
- 110362: giống bên V4.PL.0 (4e3e400b)

**Đính chính so với báo cáo trước:**

Có. (1) Báo cáo (D.3) nói commit 112629 của V4.PL.0 'chỉ refactor biểu thức sang extractIds': sai chi tiết. extractIds xuất hiện từ 74bc76b4/4e3e400b (Bug 110362, có ở cả hai nhánh); 112629 (0dca219d) thêm flattenFormFields. Kết luận cuối (V4.PL.0 không có quyết định nghiệp vụ nào về and; chỉ do chưa nhận 110942) vẫn đúng: origin/V4.PL.0 không có 1f74a81d. (2) CONTAIN đổi ở 3 nơi chứ không chỉ PEOPLE nhiều. (3) Dòng cụ thể thêm ở trên.

**Phát hiện mới (git không báo):**

Trên origin/V4.PL.0, NOT_CONTAIN đổi sang and (110362) nhưng CONTAIN còn and nên hai toán tử không đối ngẫu; sau khi lấy origin/v3.0.2 thì nhất quán. Chưa kiểm BE có tự đánh giá biểu thức CONTAIN riêng hay không (grep nhanh trong backend-rfa không thấy).

**Chưa xác minh:**

Chưa đối chiếu dữ liệu cấu hình thật của Phú Long để biết có quy tắc CONTAIN nhiều giá trị đang dùng.

### V12 — Export Excel báo cáo Arising / Loại yêu cầu / FaControl: client vs server

- **Rủi ro:** TB
- **Repo / file:** 01.libs/01.rfa/src/pages/03.report/06.rfa-type-and-arising/ArisingTypeReport.tsx:frontend-rfa; 01.libs/01.rfa/src/pages/03.report/06.rfa-type-and-arising/RFAAraisingReport.tsx:frontend-rfa; 01.libs/01.rfa/src/pages/03.report/13.rfa-control/01.FaControlSheet.tsx:frontend-rfa; libs/rfa/src/controllers/report/report.controller.ts:backend-rfa; libs/rfa/src/services/report/report.service.ts:backend-rfa; libs/rfa/src/services/report/fa-control-sheet.service.ts:backend-rfa

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0: export dựng Excel ngay trên trình duyệt (XLSX): ArisingTypeReport.tsx exportExcel dòng 224-284 (cột trạng thái dòng 268 `renderStatusRFA(t, getCustomStatusText(c) || c.status, ...)`), RFAAraisingReport.tsx dòng 349-395 (dòng 387 tương tự), FaControlSheet.tsx dòng 160-220 (đầu hàm lấy toàn bộ dữ liệu `reportService.getFaControlSheet(filterValues)).docs` dòng 164, dòng 194 `getStatus(getCustomStatusText(c) || c.status)`). getCustomStatusText được thêm ở Task 116217 (commit 9a206231, sonni 2026-10-15) nên Excel xuất trạng thái tùy chỉnh VI/EN. Không có commit nào của V4.PL.0 đổi sang server.

**origin/v3.0.2 làm gì:**

origin/v3.0.2: Task 111487 'Update chức năng xuất báo cáo với dữ liệu lớn' (hadh 2026-07-01; FE b6accf77, BE f868193): FE chỉ gom headers/listI18n rồi gọi BE: ArisingTypeReport.tsx:217-246 `reportService.exportRequestTypeReport(...)`, RFAAraisingReport.tsx:333-362 `exportArisingReport(...)`, FaControlSheet.tsx:154-185 `exportFaControlSheet(...)`; nếu BE trả {async:true} thì hiện thông báo email. BE report.controller.ts: exportFaControlSheet dòng 968, exportRequestTypeReport dòng 1125 (đếm count so với getMaxExportLimitReport; vượt ngưỡng -> exportRequestTypeReportAsync (report.service.ts:4105) / exportFaControlSheetAsync (fa-control-sheet.service.ts:378) chuyển cho dịch vụ .NET /ReportExport ghi file và gửi mail; không vượt -> stream trực tiếp exportRequestTypeStream report.service.ts:4005, exportRequestArisingStream :4198). Trạng thái trong stream: report.service.ts:4077 và :4258 `i18nEntry = listI18n?.find(e => e.key === c.status || e.key === c.customStatus); if (i18nEntry) status = i18nEntry.value` (mặc định lấy c.status).

**Khác nhau ở đâu:**

Nơi dựng file: client (origin/V4.PL.0) vs server stream hoặc job .NET (origin/v3.0.2). Dữ liệu lớn: client có thể treo/tràn bộ nhớ, server có ngưỡng và gửi mail. Nội dung cột Trạng thái: origin/V4.PL.0 in text customStatus/customStatusEn theo ngôn ngữ giao diện; origin/v3.0.2 chỉ in c.status đã dịch qua listI18n (listI18n FE gửi chỉ gồm các RfaStatus + WaitingForCancellation) nên customStatus tự do (Đổi tên trạng thái) KHÔNG xuất hiện, và không có EN. Với FaControl đường job .NET: chưa xác minh cách xử lý customStatus.

**Ví dụ:**

Phiếu status=WaitingForApproval, customStatus='Đang chờ kiểm tra' (customStatusEn='Pending check'), giao diện EN. origin/V4.PL.0: Excel hiện 'Pending check'. origin/v3.0.2 stream: i18nEntry không khớp customStatus -> hiện bản dịch của status ('In progress'/'Chờ phê duyệt'), mất 'Đang chờ kiểm tra'.

**Ảnh hưởng khi lấy bên nào:**

Lấy origin/v3.0.2 như báo cáo: được xuất dữ liệu lớn qua email nhưng Phú Long mất cột trạng thái tùy chỉnh song ngữ (116217) trong 3 file Excel nếu không bổ sung BE. Lấy origin/V4.PL.0: giữ trạng thái tùy chỉnh nhưng mất cơ chế dữ liệu lớn và Task 111487.

**Đề xuất:**

Lấy origin/v3.0.2 cho FE (xóa khối client, import thừa như bảng 5.2 dòng 11-13) NHƯNG bổ sung BE: report.service.ts:4077/4258 (và đường async .NET nếu .NET đọc trường này) dùng customStatusEn/customStatus theo ngôn ngữ; FE truyền thêm language hoặc BE nhận locale. Ghi nhận trước go-live. Nếu chưa kịp thì giữ khối client của origin/V4.PL.0 cho Phú Long (cờ cấu hình).

**Task / Bug bên V4.PL.0:**
- 116217: [RFA] Trạng thái tùy chỉnh sau chuyển bước - Hỗ trợ song ngữ VI/EN (9a206231)

**Task / Bug bên v3.0.2:**
- 111487: AFT - RFA - Update chức năng xuất báo cáo với dữ liệu lớn (b6accf77 FE, f868193 BE, hadh 2026-07-01)

**Đính chính so với báo cáo trước:**

Có, thiếu. Báo cáo ghi rủi ro 'Thấp' và nói 'BE V4.PL.0 đã thêm customStatusEn vào report service'. Thực tế các chỗ BE origin/V4.PL.0 thêm customStatusEn (fa-control-sheet.service.ts:293, request-status-report.service.ts:215, rfa-control-sheet.service.ts:270, rfc-control-sheet.service.ts:354) là truy vấn lưới danh sách; còn nhánh xuất Excel của origin/v3.0.2 (report.service.ts:4077,4258) không dùng customStatus tự do/EN. Do đó rủi ro nên là TB và phải có việc BE. Báo cáo cũng ghi ĐÚNG là origin/v3.0.2 gọi BE async.

**Phát hiện mới (git không báo):**

Đường xuất qua .NET (ReportExport, mongoUri+query) nằm ngoài các repo đang so; không kiểm được nó có đọc customStatus hay không.

**Chưa xác minh:**

Cách dịch vụ .NET ReportExport định dạng cột trạng thái (ngoài phạm vi 7 repo).

### V13 — Thông báo email khi Từ chối: FE cấu hình (WorkflowTemplateDetail) + BE gửi mail

- **Rủi ro:** Thấp
- **Repo / file:** 01.libs/01.rfa/src/pages/06.setting/02.workflow/02.WorkflowTemplateDetail.tsx:frontend-rfa; 01.libs/01.rfa/src/commons/services/workflow-permission/01.core/02.class-object/01.WorkflowConfig.ts:frontend-rfa; libs/rfa/src/services/workflow/workflow-sendemail.service.ts:backend-rfa; libs/rfa/src/services/workflow-permission/01.core/02.class-object/01.WorkflowConfig.ts:backend-rfa

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0 thêm cấu hình `alertApprovedInAllStepsRejected` (gửi thông báo cho người đã và đang duyệt ở mọi bước khi tờ trình bị Từ chối). Commit FE 2bb80913 (thetv 2026-10-06 'PL - Bổ sung cấu hình gửi thông báo cho người phê duyệt đã và đang xử lý khi tờ trình bị Từ chối'): WorkflowConfig.ts:45 (kiểu), WorkflowTemplateDetail.tsx dòng 89 (state), 143 (nạp), 245 và 386, 501 (lưu/deps), checkbox dòng 1230-1235, deps 1440. BE commit 6f6eae35 (cùng tác giả/ngày): workflow-sendemail.service.ts:485-496 `if (action==='reject' && settingNotification?.allowNotifyPeopleOrGroupRejected && settingNotification.alertApprovedInAllStepsRejected) previousApprovers = await getRejectPreviousApprovers(task, currentUser)` rồi gửi mail ở dòng 504+. Cờ cha allowNotifyPeopleOrGroupRejected có từ merge-base.

**origin/v3.0.2 làm gì:**

origin/v3.0.2 thêm cấu hình khác (Task 109944, zhizhu 2026-05-10, commit FE 8c49a429, BE 9ba031aa): 3 trường `allowNotifyApproverWhenStepRejected`, `stepsRejectedForNotifyApprover` (danh sách bước kích hoạt), `stepsReceiveNotifyWhenRejected` (danh sách bước nhận mail). FE WorkflowConfig.ts:27,52,53; WorkflowTemplateDetail.tsx dòng 104 (state), 170 (nạp), 265-266, 426-439 (lưu: form.getFieldValue cho 2 danh sách), 556 (deps), UI dòng 1444-1520 (checkbox + 2 Select bắt buộc khi bật, có icoRequired). BE workflow-sendemail.service.ts:551-575+: `if (action==='reject' && allowNotifyApproverWhenStepRejected && stepsRejectedForNotifyApprover?.includes(task.uuid) && stepsReceiveNotifyWhenRejected?.length)` -> lấy approver của các bước trong stepsReceiveNotifyWhenRejected, resolve user/nhóm và gửi mail theo template.

**Khác nhau ở đâu:**

Hai tính năng khác nhau và không loại trừ: V4.PL.0 = gửi cho tất cả người đã/đang duyệt (một cờ bool, điều kiện cần cờ cha allowNotifyPeopleOrGroupRejected); v3.0.2 = gửi cho người ở các bước được chọn khi từ chối ở bước được chọn (cờ độc lập allowNotifyApproverWhenStepRejected). Hai nhóm field cùng nằm trong jsonSetting.notification. Cùng file WorkflowTemplateDetail.tsx nhưng khác vùng; v3.0.2 còn viết lại handleOk (danh sách lỗi listErrorFields, showDetailFieldError, dòng 113, 1680).

**Ví dụ:**

Phiếu bị Từ chối ở bước 3. Cấu hình PL: bật allowNotifyPeopleOrGroupRejected + alertApprovedInAllStepsRejected -> mail đến người đã duyệt bước 1-2 và người đang xử lý. Cấu hình v3.0.2: allowNotifyApproverWhenStepRejected=true, stepsRejectedForNotifyApprover=[B3], stepsReceiveNotifyWhenRejected=[B1] -> mail đến approver của B1. Nếu bật cả hai và một người thuộc cả hai tập: có thể nhận 2 mail (hai nhánh gửi độc lập; chưa kiểm template/dedupe).

**Ảnh hưởng khi lấy bên nào:**

Giữ cả hai: tính năng đủ nhưng phải gộp tay đúng ở FE (mất một nhóm field khi lưu nếu gộp sai: cả hai khối `notification` ở dòng 245/265 và 386/426 phải có cả hai nhóm) và BE merge sạch (hai khối if khác nhau). Chỉ lấy một bên thì mất cấu hình của bên kia khi lưu quy trình.

**Đề xuất:**

Giữ cả hai (như báo cáo). FE: lấy khung origin/v3.0.2, gắn lại alertApprovedInAllStepsRejected (state, nạp, lưu, deps, checkbox). BE: để cả hai khối. Thêm dedupe người nhận nếu trùng. Kiểm vị trí checkbox PL khi hideGeneralTab bật.

**Task / Bug bên V4.PL.0:**
- Không số: 'PL - Bổ sung cấu hình gửi thông báo cho người phê duyệt đã và đang xử lý khi tờ trình bị Từ chối' (2bb80913 FE, 6f6eae35 BE, thetv 2026-10-06)

**Task / Bug bên v3.0.2:**
- 109944: Thiết lập quy trình - Bổ sung thông báo khi Từ chối (8c49a429 FE, 9ba031aa BE, zhizhu 2026-05-10)

**Đính chính so với báo cáo trước:**

Gần đúng. Báo cáo ghi PL 'thêm cho người đã duyệt', thực tế thêm cho cả người đã VÀ đang duyệt ở mọi bước, và phải bật kèm cờ cha allowNotifyPeopleOrGroupRejected. Báo cáo ghi v3.0.2 'thông báo riêng' - đúng, cụ thể là theo bước được chọn. Báo cáo ghi rủi ro 'Thấp' trong bảng tóm tắt nhưng bảng 5.2 dòng 15 ghi Cao nếu gộp tay sai (đúng cho phần FE).

**Chưa xác minh:**

Template mail và dedupe người nhận khi cả hai cờ bật; vị trí checkbox PL nằm trong tab General hay Flow (ảnh hưởng khi ẩn tab General - T9).

### V14-Json.tsx — Json.tsx (frontend-core): hoist fieldRules, dấu * bắt buộc, chặn ngày khi paste

- **Rủi ro:** TB
- **Repo / file:** src/components/form-generator/fields/json/Json.tsx:frontend-core

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0 (merge-base ec6b1cf) đổi Json.tsx ở 3 hunk:
H1 (00fb333 sonni 2026-07-23, Bug 112807 'Lỗi config bắt buộc nhập bảng'): thêm dòng 409-417 `const fieldRules = useMemo(() => { return getRules(fieldConfig.rules || [], { dataStore, fieldType: "JSON", getExpr, validatorStore, formData }); }, [fieldConfig.rules])`; xóa khối getRules cục bộ trong validate() (hàm bắt đầu dòng 419); validate dùng `fieldRules` ở dòng 430-431.
H2 (cùng 00fb333): label dòng 531-537 đổi từ `<span className="items-center required-mark hidden">` thành chỉ hiện dấu * khi `(!value || value.length === 0) && fieldRules.length > 0 && fieldRules[0].required === true`; deps dòng 540 `[fieldConfig.displayName, fieldConfig.internalName, fieldRules, t, value]`.
H3 (c4dd4cd hadh 2026-06-24, Bug 111837): onPaste dòng ~749-780 kiểm tra daysBeforeBlock/daysAfterBlock cho cột DATETIME/DATETIMEORIGIN, `message.error(... paste-date-block-violated)` và không nhận dữ liệu paste.

**origin/v3.0.2 làm gì:**

origin/v3.0.2 đổi Json.tsx qua: 02be5d3, 8c08025, 07e0302 hadh (Bug 110411 mất hàng mặc định), 7b28610 hadh 2026-06-24 (Bug 111837, cùng nội dung H3), 8c42f94 (Task 114250). Không hoist: validate() dòng 453 gọi getRules ngay trong hàm (dòng 465-471, dùng formData của state mới nhất); label dòng ~596-607 vẫn `className="items-center required-mark hidden"` (styles.module.scss:38 chỉ hiện dấu khi `.ant-form-item-has-error`). Paste chặn ngày có ở dòng ~826-846 (giống H3). Cả hai nhánh: formData khởi tạo `useState<any>({})` (dòng 63 PL / 65 v3.0.2), chỉ được set khi có sự kiện formEvent (PL dòng 402).

**Khác nhau ở đâu:**

H3 (paste 111837): giống hệt về chức năng, khác commit (c4dd4cd và 7b28610) -> không xung đột logic.
H1: origin/V4.PL.0 tính rule field-level MỘT LẦN theo [fieldConfig.rules] với formData ban đầu `{}`; origin/v3.0.2 tính lại mỗi lần validate với formData mới nhất -> khác khi rule có `requiredByExpression` hoặc customValidator EXPRESSION/COMPARE/FROM_STORE dùng formData/dataStore (xem N12).
H2: origin/V4.PL.0 hiện dấu * ngay khi bảng rỗng và rule đầu `required===true`; origin/v3.0.2 chỉ hiện dấu * khi form-item đang có lỗi.
Ngoài ra origin/v3.0.2 truyền thêm eformId/eformFunctionService/fieldPath vào getRules (cho customValidator FUNCTION); bản origin/V4.PL.0 không có các tham số này.

**Ví dụ:**

Rule bảng { required: false, requiredByExpression: "formData.loaiPhieu == 'A'" }. Người dùng chọn loaiPhieu='A' rồi Lưu khi bảng rỗng: origin/v3.0.2 evaluate với formData hiện tại -> required=true -> báo lỗi; origin/V4.PL.0 dùng fieldRules đã memo lúc formData={} -> required=false -> cho lưu (suy ra từ code, chưa chạy thử).
Rule `required:true` tĩnh, bảng rỗng: origin/V4.PL.0 hiện * ngay; origin/v3.0.2 chỉ hiện * sau khi validate lỗi.

**Ảnh hưởng khi lấy bên nào:**

Lấy origin/v3.0.2 cho cả file: mất sửa 112807 (dấu * bảng). Lấy origin/V4.PL.0 cho cả file: mất 110411 (hàng mặc định), 114250 (chọn đề nghị tạm ứng), tham số FUNCTION validator của origin/v3.0.2 -> hồi quy chức năng. Gộp: nền origin/v3.0.2 + thêm H2 (và H1 đã sửa deps).

**Đề xuất:**

Gộp tay, nền origin/v3.0.2. Với 112807: không hoist cố định; đổi thành `useMemo(..., [fieldConfig.rules, formData, dataStore, getExpr, validatorStore])` (hoặc để validate() tự tính lại như origin/v3.0.2 và chỉ dùng một bản memo riêng cho label), giữ truyền eformId/eformFunctionService/fieldPath. Test: bảng requiredByExpression, bảng required tĩnh rỗng/không rỗng, paste ngày vượt hạn. Rủi ro: TB.

**Task / Bug bên V4.PL.0:**
- 112807: Lỗi config bắt buộc nhập bảng
- 111837: Lỗi không chặn trước/sau trường Date khi copy paste

**Task / Bug bên v3.0.2:**
- 111837 (7b28610)
- 110411: IT Ticket mất hàng mặc định
- 114250: logic chọn Đề nghị tạm ứng (PR 35554)

**Đính chính so với báo cáo trước:**

Báo cáo 'Json gộp (QĐ 8)' đúng hướng. Cần đính chính: (1) mục T12 gộp 112608/112788/112807 vào Json.tsx nhưng Json.tsx chỉ thuộc 112807 (111837 đã có ở origin/v3.0.2); 112608 nằm ở FormGenerator.tsx và NativeCell.tsx, 112788 ở ResizableColumn.tsx; (2) 'validate nhận biến value' KHÔNG thuộc 112608/112788/112807 mà thuộc task 115118 (merge 2d2642c, PLAN-115118.md). Phụ lục A ghi hoist ở 'dòng 409' là đúng.

**Phát hiện mới (git không báo):**

origin/v3.0.2 truyền thêm tham số FUNCTION validator vào getRules ở validate(): nếu gộp theo hướng hoist mà quên các tham số này thì customValidator FUNCTION trên field JSON sẽ bị bỏ qua im lặng (validate.ts v3.0.2 gọi callback() khi thiếu eformFunctionService/fieldPath).

**Chưa xác minh:**

Chưa chạy giao diện để xem dấu * hiển thị đúng; chưa xác minh `fieldConfig.rules` có đổi identity giữa các render hay không (nếu đổi thì memo tính lại, giảm mức nghiêm trọng).

### V14-NativeCell.tsx — NativeCell.tsx: cell ATTACHMENT gọi onCellChange ngay

- **Rủi ro:** Thấp
- **Repo / file:** src/components/form-generator/fields/json/native-table/NativeCell.tsx:frontend-core

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0: 8b8cff2 hadh 2026-07-21 (Bug 112608; trước đó 3afbb6e): dòng 137-146 `if (column.type === "ATTACHMENT") { onCellChange(newValue, { columnIndex, rowId: rowDataRef.current.id }); } else { triggerOnChangeRef.current(newValue, rowDataRef.current.id, columnIndex); }`, deps thêm column.type, onCellChange.

**origin/v3.0.2 làm gì:**

origin/v3.0.2: 7d9da69 hoangnt 2026-05-19 (Bug 110420 IT Ticket: không lưu được data trường tài liệu): dòng 137-146 cùng cấu trúc if (ATTACHMENT) onCellChange else triggerOnChangeRef, deps gồm column.type, onCellChange.

**Khác nhau ở đâu:**

Chỉ khác định dạng (prettier thêm/bớt dấu phẩy cuối ở nhiều chỗ). `git diff -w` giữa hai nhánh chỉ cho các dòng dấu phẩy, không có khác biệt logic.

**Ví dụ:**

Cell ATTACHMENT đổi giá trị: cả hai nhánh gọi onCellChange ngay, không debounce 300ms.

**Ảnh hưởng khi lấy bên nào:**

Chọn bên nào cũng như nhau về chức năng.

**Đề xuất:**

Lấy origin/v3.0.2 (giảm xung đột). Rủi ro: Thấp.

**Task / Bug bên V4.PL.0:**
- 112608: Lỗi hiển thị thông báo lỗi khi lưu phiếu có file trong eform

**Task / Bug bên v3.0.2:**
- 110420: IT Ticket lỗi không lưu được data trường tài liệu

**Đính chính so với báo cáo trước:**

Không (báo cáo/Phụ lục A đúng: chỉ khác format).

### V14-PeoplePicker.tsx — PeoplePicker.tsx: danh sách recent theo type (User/Group), cờ ENABLE_PEOPLEPICKER_RECENT_CACHE

- **Rủi ro:** Thấp
- **Repo / file:** src/components/people-picker/PeoplePicker.tsx:frontend-core; src/components/people-picker/useRecentPeoplePicker.ts:frontend-core

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0 (merge-base ec6b1cf) chỉ có 1 commit chức năng: 208f8b9 thetvfxp 2026-07-29 'PL_Merge Bug' (merge ac38e96; README 2a45d02): showRecentUsers (dòng ~398-417) và handleSearch (dòng ~572-584): với type=User thì `recent.filter(item.type===User).map(item => item.user ? {...item.user, principal: item.id} : item)`, với type=Group chỉ filter `item.type===Group` (giữ nguyên item). Phần còn lại của diff là prettier thêm dấu phẩy cuối. Không có cờ cấu hình: luôn đọc getRecentPeople(loginName) (dòng 400, 572) và luôn addRecentPeople.

**origin/v3.0.2 làm gì:**

origin/v3.0.2: e347fca thetvfxp 2026-05-19 (convertRecentToType trong useRecentPeoplePicker.ts, dòng ~173-200), fed2e61 thetvfxp 2026-05-28 'thêm config cache people' (cờ AppSettingCode.ENABLE_PEOPLEPICKER_RECENT_CACHE, prepare-settings.ts dòng 33), cùng các commit sau (113483 tienpt, 113544 sonni, 114584 longh...). PeoplePicker dòng 378-381 `enableRecentCache`; dòng 443-451 `if (!dataSource && !dataInit && enableRecentCache) { recent = getRecentPeople(loginName); converted = convertRecentToType(recent, type) }`; dòng 621-633 (handleSearch) tương tự; dòng 653, 850, 1651 chỉ addRecentPeople khi enableRecentCache.

**Khác nhau ở đâu:**

1) Cờ bật/tắt: origin/v3.0.2 chỉ hiện/ghi 'người chọn gần đây' khi AppSetting ENABLE_PEOPLEPICKER_RECENT_CACHE bật (getSettingAsBoolean, mặc định false khi thiếu setting); origin/V4.PL.0 luôn bật.
2) type=User: kết quả giống nhau ({...item.user, principal: item.id}), nhưng bộ lọc khác: origin/V4.PL.0 lọc `item.type===User`, origin/v3.0.2 lọc `item.user` tồn tại.
3) type=Group: origin/v3.0.2 map `{...item.group, principal: item.id}` (convertRecentToType), origin/V4.PL.0 trả nguyên item recent (cấu trúc khác, không làm phẳng group).
4) origin/v3.0.2 còn thêm departmentCodes, sortBy(compact(value)), handleSelected useCallback, deps mới.

**Ví dụ:**

Người dùng từng chọn A (User). origin/V4.PL.0: mở picker kiểu User thấy ngay A trong gợi ý (không cần cấu hình). origin/v3.0.2: nếu AppSetting ENABLE_PEOPLEPICKER_RECENT_CACHE không bật thì không hiện gợi ý recent; nếu bật thì hiện A với `principal` = id principal.

**Ảnh hưởng khi lấy bên nào:**

Lấy origin/v3.0.2: hành vi 'recent' của Phú Long biến mất nếu setting không bật trên DB Phú Long (thay đổi nhìn thấy được). Lấy origin/V4.PL.0: mất cờ cấu hình và các sửa của 113483, 113544, 114584... -> hồi quy lớn.

**Đề xuất:**

Lấy origin/v3.0.2 nguyên PeoplePicker.tsx và useRecentPeoplePicker.ts. Hỏi nghiệp vụ Phú Long có cần 'recent' luôn bật không; nếu có thì seed AppSetting ENABLE_PEOPLEPICKER_RECENT_CACHE=true trên DB Phú Long (không sửa code). Rủi ro: Thấp (code) / TB (cấu hình).

**Task / Bug bên V4.PL.0:**
- PL_Merge Bug (208f8b9; bug 112126/112124 theo README, chưa tự xác minh số bug)

**Task / Bug bên v3.0.2:**
- IT Ticket (e347fca)
- Config cache people (fed2e61)
- 113483, 113544, 114584, 113431

**Đính chính so với báo cáo trước:**

Báo cáo 'PeoplePicker lấy v3.0.2' đúng. Bổ sung: khác biệt ở type=Group (origin/v3.0.2 làm phẳng group, origin/V4.PL.0 không); origin/V4.PL.0 không có enum ENABLE_PEOPLEPICKER_RECENT_CACHE.

**Chưa xác minh:**

Chưa xác minh giá trị ENABLE_PEOPLEPICKER_RECENT_CACHE trên DB Phú Long; số bug 112126/112124 lấy từ README, chưa đối chiếu ADO.

### V14-prepare-settings.ts — prepare-settings.ts: enum AppSettingCode thêm MOBILE_APP_PROMOTION, APP_LINK_BASE_URL

- **Rủi ro:** Thấp
- **Repo / file:** src/contexts/prepare/prepare-settings.ts:frontend-core

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0: ba9258b longh 2026-12-14 (Task 119011) thêm cuối enum AppSettingCode, dòng 1402-1406: `MOBILE_APP_PROMOTION = "MOBILE_APP_PROMOTION"` (dòng 1403) và `APP_LINK_BASE_URL = "APP_LINK_BASE_URL"` (dòng 1406), ngay sau HIDDEN_VNPAY_DIGITAL_CREDENTIALS_SETTING (dòng 1400).

**origin/v3.0.2 làm gì:**

origin/v3.0.2: thêm ở cuối enum (sau HIDDEN_VNPAY_DIGITAL_CREDENTIALS_SETTING dòng 1417) 7 khóa: DISABLED_EDIT_DOCUMENT_ATM (1420), CUSTOM_API_PREFIX (1423), CUSTOM_API_PREFIX_PATHS (1426), LIST_VALUE_MEAN_TRUE_IMPORT_EXCEL (1429), TABLE_COLUMN_RESIZE_ENABLED (1435), KEEP_TABLE_COLUMN_WIDTH_ENABLED (1437), GET_REMAININGDAYS_USER (1439); và ENABLE_PEOPLEPICKER_RECENT_CACHE ở dòng 33. Các commit: fed2e61, 112324 (a082e4b/9da2d37), 112546, 110741, c1f57bf, e029d8a (110767), 1f76005, a3433f4.

**Khác nhau ở đâu:**

Hai bên cùng chèn vào cuối enum, khác tên khóa, không trùng tên -> git báo xung đột văn bản nhưng không xung đột logic; kết quả đúng là hợp (union) hai tập khóa.

**Ví dụ:**

Sau gộp: AppSettingCode.MOBILE_APP_PROMOTION, APP_LINK_BASE_URL, CUSTOM_API_PREFIX... đều tồn tại. Nếu chọn một bên thì MobileAppPromotion.tsx:81 (dùng MOBILE_APP_PROMOTION) hoặc code origin/v3.0.2 (CUSTOM_API_PREFIX ở prepare-settings.ts:1494) lỗi biên dịch.

**Ảnh hưởng khi lấy bên nào:**

Lấy một bên: lỗi biên dịch TypeScript ở nơi dùng khóa của bên kia. Gộp đủ: không ảnh hưởng.

**Đề xuất:**

Gộp tay giữ cả hai tập khóa. Rủi ro: Thấp.

**Task / Bug bên V4.PL.0:**
- 119011: MobileAppPromotion

**Task / Bug bên v3.0.2:**
- 110741: CUSTOM_API_PREFIX
- 112324: ký tự đặc biệt khi upload
- 112546: upload song song
- 110767: resize handle
- ENABLE_PEOPLEPICKER_RECENT_CACHE

**Đính chính so với báo cáo trước:**

Không. Báo cáo 'gộp 2 key' đúng. Lưu ý thêm: origin/v3.0.2 còn có ENABLE_PEOPLEPICKER_RECENT_CACHE (dòng 33) mà origin/V4.PL.0 không có.

### V15 — Dockerfile backend-core (và Dockerfile-job): node 24, vips/g++ cho sharp, --dns-result-order=ipv4first

- **Rủi ro:** Thấp
- **Repo / file:** Dockerfile:backend-core; Dockerfile-job:backend-core

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0 (merge-base 049fd2b): e8a0920 tienpt 2026-11-06 'task 117274' (merge fd68a19): Dockerfile dòng 1 và 15 đổi node:20-alpine thành node:24-alpine; dòng 25 `ENV NODE_OPTIONS="--openssl-legacy-provider --dns-result-order=ipv4first"`. Dòng 5 vẫn `RUN corepack enable && yarn install --frozen-lockfile`; không có apk python3/make/g++/vips. Dockerfile-job KHÔNG đổi: vẫn node:20-alpine (dòng 1, 15), NODE_OPTIONS chỉ `--openssl-legacy-provider` (dòng 25). .nvmrc = 20.

**origin/v3.0.2 làm gì:**

origin/v3.0.2: TanDN 5e341d4 (2026-05-15), 22c6695 và d79dc3c (2026-09-24 'Fix lỗi docker'), dadf7aa (2026-11-02): Dockerfile dòng 1 node:24-alpine, dòng 2 `RUN apk add --no-cache python3 make g++ vips-dev`, dòng 9-10 cập nhật corepack, dòng 17 `yarn install --immutable --inline-builds` có log lỗi chi tiết, dòng 37 `FROM --platform=linux/amd64 node:24-alpine`, dòng 47 `ENV NODE_OPTIONS --openssl-legacy-provider`, dòng 48 `apk add ... vips vips-dev`. Dockerfile-job cũng sang node:24 + vips (dòng 1-2, 37, 47-48). .nvmrc = 24.

**Khác nhau ở đâu:**

Chung: node 24. Chỉ có ở origin/V4.PL.0: `--dns-result-order=ipv4first` (task 117274). Chỉ có ở origin/v3.0.2: build tool + vips cho gói sharp (backend-core-lib dùng sharp trong user.service.updateDigiSignatures), corepack mới, `--immutable`, log lỗi yarn, `--platform` cho stage runtime; Dockerfile-job cũng node 24 + vips (origin/V4.PL.0 vẫn node 20 và không có ipv4first).

**Ví dụ:**

Build image bằng Dockerfile origin/V4.PL.0: yarn install thiếu g++/vips-dev, nếu sharp phải build từ source thì lỗi node-gyp (suy luận theo comment dòng 6-7 của Dockerfile origin/v3.0.2, chưa chạy). Chạy container bằng Dockerfile origin/v3.0.2: Node 24 mặc định dns-result-order=verbatim; nếu máy chủ Phú Long phân giải ưu tiên IPv6 mà mạng không có IPv6 thì kết nối chậm/lỗi (có thể là lý do 117274, chưa xác minh).

**Ảnh hưởng khi lấy bên nào:**

Lấy Dockerfile origin/V4.PL.0: nguy cơ lỗi build sharp, mất log/đảm bảo cài đặt của origin/v3.0.2. Lấy origin/v3.0.2 nguyên: mất ipv4first, nếu lỗi mạng của 117274 xảy ra tại Phú Long thì tái diễn.

**Đề xuất:**

Lấy origin/v3.0.2 nguyên Dockerfile và Dockerfile-job rồi sửa dòng 47 thành `ENV NODE_OPTIONS="--openssl-legacy-provider --dns-result-order=ipv4first"`; áp ipv4first cho Dockerfile-job tùy xác nhận từ tienpt (117274). Rủi ro: Thấp.

**Task / Bug bên V4.PL.0:**
- 117274: (tên task không có trong commit; Dockerfile node 24 + ipv4first)

**Task / Bug bên v3.0.2:**
- Fix lỗi runtime trên aks (5e341d4)
- Fix lỗi docker (22c6695, d79dc3c)
- Fix lỗi ANBM + redis (dadf7aa)

**Đính chính so với báo cáo trước:**

Báo cáo V15 đúng ('nền origin/v3.0.2 + thêm ipv4first'). Bổ sung: Dockerfile-job của origin/V4.PL.0 vẫn node 20; .nvmrc khác (20 so với 24); origin/V4.PL.0 dùng `--frozen-lockfile`, origin/v3.0.2 `--immutable`.

**Phát hiện mới (git không báo):**

backend-core package.json: @ngo/backend origin/V4.PL.0 = 0.7.50 (dòng 62), origin/v3.0.2 = 0.7.81 (dòng 63): nếu giữ yarn.lock/phiên bản của origin/V4.PL.0 thì `--immutable` trong Dockerfile origin/v3.0.2 có thể lỗi lockfile (suy luận, chưa chạy).

**Chưa xác minh:**

Lý do thực của ipv4first (117274) không có trong commit; chưa xác minh trên máy chủ Phú Long.

### V16 — Modal vị trí ký số UpdatePositionDigitalSignModal - guard firstDownloadStarted (bug 119082)

- **Rủi ro:** TB
- **Repo / file:** 01.libs/01.rfa/src/pages/01.rfa/01.rfa-detail/08.digital-sign/UpdatePositionDigitalSignModal.tsx:frontend-rfa; 01.libs/01.rfa/src/pages/01.rfa/01.rfa-detail/08.digital-sign/UpdatePositionDocumentSign.tsx:frontend-rfa; src/components/document-sign/UpdatePositionDocumentSign.tsx:frontend-core

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0 commit 10b73787 (tienpt 2026-12-03, 'bug 119082', +205/-98) viết lại hàm show() trong useImperativeHandle (dòng 162-389): thêm showSessionIdRef (hủy phiên cũ), isDocLoaded (dòng 85), try/finally. Guard: dòng 242-247 khai báo firstDownloadStarted/firstDownloadSettled/firstDownloadPromise; dòng 276-294 download của file index 0 đặt firstDownloadStarted=true (dòng 277-279) rồi resolve(true/false) khi tải xong/lỗi; dòng 320-323 `if (!documentSignRef.current) return; await documentSignRef.current.loadData();`; dòng 326-340 `downloadOk = firstDownloadStarted ? await firstDownloadPromise : false; if (!downloadOk) { thông báo 'Không thể tải tài liệu để ký' ; return; }`; dòng 342-378 đợi tối đa 15s (maxWaitMs=15000) tới khi getSignedPdfs().length + getNotSignedPdfs().length >= pdfFiles.length; dòng 380 setIsDocLoaded(true). Nút ký (dòng 802, 806) bị vô hiệu khi `pdfs.length > 0 && !isDocLoaded`. Modal import UpdatePositionDocumentSign từ '@ngo/core' (dòng 14).

**origin/v3.0.2 làm gì:**

origin/v3.0.2: show() không có guard: dòng 255-270 tạo docs với download: () => downloader(p); dòng 284 setPdfs(docs); dòng 291 `await documentSignRef.current?.loadData(); setLoading(false)`. Modal import component CỤC BỘ './UpdatePositionDocumentSign' (dòng 53; file 1477 dòng, thêm VNPAY countdown/vị trí ký của Task 110013, 110225...). Lịch sử Modal bên v3.0.2: 0dfcba46/bb08b6d7 (Bug 117428, sonni 2026-11-07), 4d7e9ac6 (110013), 42f3bc98 (110083), 30a05d79 (110125, bị revert 2d28a7a7). Core origin/v3.0.2 có thêm 3e5a20e (Bug 116394, thaihk 2026-10-19: loadPos(dataSigns = []) và `await loadPos(dataSigns || [])`) mà core origin/V4.PL.0 không có.

**Khác nhau ở đâu:**

Chuỗi gọi (origin/V4.PL.0): show() -> setPdfs(docs) (dòng 312) -> documentSignRef.current.loadData() (323) = fetchData (core UpdatePositionDocumentSign.tsx:982-985) -> loadSigns() (:748) rồi loadPos(dataSigns) (:809, hàm KHÔNG async, chạy IIFE async không await) -> nếu docs.length (:871) thì loadDoc(docs[0]) (:874) -> pdf.download() (:303) -> chính là hàm download dòng 276 của Modal -> đặt firstDownloadStarted=true NGAY (đồng bộ, trước await đầu tiên). Vì React của frontend-rfa là 17.x (package.json dòng 123), setState ngoài event handler được flush đồng bộ nên khi vào dòng 323 handle của con đã có docs mới; do đó trong luồng bình thường firstDownloadStarted đã true trước khi loadData trả về -> guard dòng 327 không chặn. Chưa thấy bằng chứng 'chặn mọi lần mở' như báo cáo lo. Các đường làm guard chặn ký: (a) loadSigns trả undefined (return sớm dòng 749 `if (!typeSignDigital && isSign) return;` hoặc catch) + core origin/V4.PL.0 gọi loadPos(undefined) (thiếu default của 116394) -> TypeError trong IIFE (dataSigns.find) TRƯỚC loadDoc -> firstDownloadStarted=false -> thông báo lỗi + return -> isDocLoaded không bao giờ true -> nút ký bị khóa; (b) file 0 tải lỗi (cố ý); (c) await firstDownloadPromise không có timeout, nếu request treo thì spinner treo; (d) rfa.id rỗng -> UpdatePositionDocumentSign không render -> documentSignRef.current null -> return im lặng dòng 320-322 (nút ký khóa vì isDocLoaded=false nếu pdfs>0); (e) tải file đầu >15s KHÔNG áp dụng (poll chỉ bắt đầu sau khi đã tải xong file đầu) nhưng mạng chậm với nhiều file có thể quá 15s.

**Ví dụ:**

Phiếu 2 PDF, loại VNPAY, mạng tốt: origin/V4.PL.0: loadData -> download file 0 được gọi ngay -> firstDownloadStarted=true -> tải xong resolve(true) -> poll thấy 2 >= 2 -> isDocLoaded=true -> bấm Ký được. origin/v3.0.2: không chờ gì, loading tắt ngay sau loadData; bấm Ký lúc file chưa tải xong có thể thao tác với dữ liệu thiếu (là lý do bug 119082). Trường hợp loadSigns trả undefined ở core PL: PL báo 'Không thể tải tài liệu để ký', v3.0.2 vẫn hiện (nhờ default [] của 116394).

**Ảnh hưởng khi lấy bên nào:**

Merge git sạch: hunk 10b73787 chồng lên Modal của v3.0.2 nhưng dòng import component KHÁC (origin/V4.PL.0 import @ngo/core ở dòng 14; origin/v3.0.2 import local dòng 53) -> kết quả merge phụ thuộc cách git ghép; nếu lấy cả guard lẫn import local thì chuỗi gọi chạy qua bản local (cùng cấu trúc loadPos/loadDoc; local fetchData dòng 1069, loadPos 894, `if (docs.length)` 959, download 418) và vẫn dùng được guard. Nếu import trở về @ngo/core thì mất các tính năng vị trí ký/VNPAY countdown của v3.0.2 (110013/110083). Core merge phải lấy 3e5a20e để tránh đường (a).

**Đề xuất:**

Không bỏ guard vội. Giữ 10b73787 + import local của origin/v3.0.2, lấy core có 3e5a20e (default dataSigns=[]), thêm timeout cho await firstDownloadPromise (ví dụ 30s) và hiện lỗi thay vì treo; bắt buộc chạy thử trên staging: ký 1 file, nhiều file, VNPAY, mạng chậm, mở lại nhiều lần liên tiếp (session id), ký tạm (isSignTemp). Nếu thử thấy chặn thì bỏ nhánh `firstDownloadStarted ? ... : false` (coi chưa start = chờ loadedCount).

**Task / Bug bên V4.PL.0:**
- 119082: (bug 119082) Modal vị trí ký số - chờ tải tài liệu xong mới cho ký (10b73787, tienpt 2026-12-03)

**Task / Bug bên v3.0.2:**
- 117428: FCN - RFA - Ký số lỗi nếu đổi ảnh chữ ký sau khi thiết lập vị trí trong tờ trình (bb08b6d7, 0dfcba46)
- 110013: Cập nhật chức năng Thiết lập vị trí ký (4d7e9ac6)
- 110083: Bổ sung countdown vào thông báo xác thực VNPAY CA (42f3bc98)
- 116394 (core): Lỗi không hiển thị chữ ký và preview file khi nhấn ký số lần đầu (3e5a20e)

**Đính chính so với báo cáo trước:**

Có. Báo cáo ghi Cao và 'có thể chặn ký mọi lần mở'. Đọc code cho thấy ở luồng bình thường guard không chặn (React 17 flush đồng bộ, download() được gọi trong cùng tick của loadData); rủi ro thật là các đường (a)-(d) ở trên, nên TB chứ không phải 'mọi lần'. Báo cáo nói v3.0.2 'khác (VNPAY, UpdatePositionDocumentSign local)': đúng, nhưng thiếu việc import component local so với @ngo/core là khác biệt chính khi ghép. Ghi nhận mức Cao vẫn hợp lý vì chưa chạy thật.

**Phát hiện mới (git không báo):**

Nút ký ở origin/V4.PL.0 (dòng 802/806) bị khóa khi pdfs.length>0 && !isDocLoaded; mọi lệnh return sớm trong show() (kể cả dòng 320-322 documentSignRef null và 328-340) khiến người dùng không ký được và không có nút thử lại ngoài đóng modal mở lại.

**Chưa xác minh:**

Chưa chạy thực tế trên trình duyệt; giả định React 17 dựa vào package.json frontend-rfa (react 17.x) và việc chưa tìm thấy createRoot (grep main.tsx rỗng, chưa đọc entry thật).


---
## B. Vênh ngầm (git không báo)

### N1 — Tự xuất mẫu eForm khi duyệt (handleAutoAddFile) - nguồn danh sách mẫu xuất

- **Rủi ro:** Cao
- **Repo / file:** libs/rfa/src/services/workflow/workflow.service.ts:backend-rfa; libs/rfa/src/services/workflow/workflow-approve.service.ts:backend-rfa; libs/rfa/src/services/workflow-permission/01.core/01.json/01.IJsonWorkflowConfig.ts:backend-rfa; libs/rfa/src/services/workflow-permission/01.core/02.class-object/02.WorkflowStepConfig.ts:backend-rfa

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0 (Task 116210, commit 0c49317 sonni 2026-10-16, PR 36710 'Chọn mẫu xuất'):
- Xóa hẳn WorkflowService.handleGetExportTemplates. handleAutoAddFile đổi chữ ký thành handleAutoAddFile(requestData, exportTemplates) - workflow.service.ts:1406.
- Dòng 1408 `if (!exportTemplates?.length) this.logger.log('[handleAutoAddFile] error: Không có mẫu xuất file ')` chỉ log, không return; nhưng vòng `exportTemplates.map(...)` ở dòng 1507 chạy trên mảng rỗng nên KHÔNG xuất file nào.
- Caller workflow-approve.service.ts:707-708 `const exportTemplates = listStep.find(...)?.exportTemplates ?? []; await this.wfService.handleAutoAddFile(request, exportTemplates)` (nhánh có bước kế tiếp) và :725 `handleAutoAddFile(request, currentStep.exportTemplates ?? [])` (nhánh hoàn thành workflow). Vẫn cần cờ autoAddFileExportEformWhenApproval của bước.
- Trường mới exportTemplates?: AttachmentEntity[] trên bước: 01.IJsonWorkflowConfig.ts:401, 02.WorkflowStepConfig.ts:522 và :639 (gán từ jsonConfig).
- Khổ giấy suy ra từ đường dẫn mẫu: workflow.service.ts:1514 `template.folderServerRelativeUrl?.includes('portrait') ? 'portrait' : 'landscape'` => xuất được cả khổ ngang.
- checkExportConfigs (workflow.service.ts:1381) và flattenEformData (:1296) vẫn còn nhưng không còn nơi nào gọi (grep trong libs) => điều kiện exportConfigs không còn được áp dụng.

**origin/v3.0.2 làm gì:**

origin/v3.0.2 (code không đổi so với merge-base; git log -S handleGetExportTemplates trong khoảng merge-base..origin/v3.0.2 = 0 commit):
- workflow.service.ts:1429-1445 handleGetExportTemplates(requestData): lấy eForm của phiếu, nếu không có eForm trả []; lọc requestType.exportTemplates theo `isPortrait = endsWith(t.folderServerRelativeUrl, '/portrait')` VÀ (không có exportConfigs HOẶC checkExportConfigs(flattenEformData(eform), t.exportConfigs)).
- workflow.service.ts:1447-1451 handleAutoAddFile(requestData) tự gọi handleGetExportTemplates.
- workflow-approve.service.ts:742 (`handleAutoAddFile(request)` sau khi chuyển bước) và :778 (nhánh hoàn thành); cùng điều kiện cờ autoAddFileExportEformWhenApproval (:738-741, :777).
- Bước KHÔNG có trường exportTemplates (grep exportTemplates trong thư mục workflow-permission của origin/v3.0.2 = trống).

**Khác nhau ở đâu:**

1) Nguồn mẫu: origin/v3.0.2 lấy tất cả mẫu của loại phiếu (requestType.exportTemplates) rồi lọc; origin/V4.PL.0 chỉ lấy mẫu khách tick trên từng bước (step.exportTemplates).
2) Không chọn mẫu: origin/v3.0.2 = xuất mọi mẫu khổ dọc hợp lệ; origin/V4.PL.0 = không xuất gì (chỉ ghi log). Đây là thay đổi hành vi mặc định.
3) Khổ giấy: origin/v3.0.2 chỉ khổ dọc (/portrait); origin/V4.PL.0 cả dọc lẫn ngang.
4) Điều kiện exportConfigs (so field eForm): origin/v3.0.2 có; origin/V4.PL.0 bỏ (dead code).
5) Không có eForm: origin/v3.0.2 trả [] sớm; origin/V4.PL.0 vẫn đi tiếp tới đoạn lấy eForm trong handleAutoAddFile (dòng ~1413).
6) Chữ ký hàm handleAutoAddFile khác nhau (1 tham số vs 2 tham số) nên hai caller trong workflow-approve.service.ts phải đi cùng.

**Ví dụ:**

Phiếu loại X có 2 mẫu: A (portrait) và B (landscape); bước duyệt bật autoAddFileExportEformWhenApproval nhưng chưa tick mẫu nào (cấu hình sẵn của các khách hiện hữu).
- origin/v3.0.2: xuất A (khổ dọc), bỏ B => 1 file đính kèm vào tài liệu chính.
- origin/V4.PL.0: exportTemplates = [] => 0 file.
Nếu bước tick [B]: origin/v3.0.2 vẫn xuất A (không đọc cấu hình bước); origin/V4.PL.0 xuất B khổ ngang.

**Ảnh hưởng khi lấy bên nào:**

Lấy nguyên origin/V4.PL.0: mọi khách đang bật 'tự thêm file xuất eForm khi duyệt' mà chưa tick mẫu sẽ im lặng ngừng tự xuất sau khi nâng cấp; mất điều kiện exportConfigs.
Lấy nguyên origin/v3.0.2: mất chức năng Phú Long chọn mẫu theo bước (Task 116210); FE rfa (dropdown 'Mẫu xuất' theo bước) sẽ không có tác dụng.

**Đề xuất:**

Giữ chữ ký của origin/V4.PL.0 (đi cùng FE chọn mẫu) nhưng thêm fallback: nếu step.exportTemplates rỗng thì gọi lại logic cũ của origin/v3.0.2 (khôi phục handleGetExportTemplates, lọc dọc + exportConfigs) để khách cũ không đổi hành vi; chỉ khi bước có chọn mẫu mới dùng danh sách chọn (nên vẫn áp thêm exportConfigs nếu muốn giữ điều kiện). Cần hỏi nghiệp vụ: 'không chọn mẫu' của Phú Long là xuất tất cả hay không xuất.

**Task / Bug bên V4.PL.0:**
- 116210: [RFA - Phú Long] Tự động thêm file export eForm khi duyệt - Chọn mẫu xuất (commit 0c49317, PR 36710)

**Task / Bug bên v3.0.2:**
- 99898: Tự động đẩy mẫu xuất tờ trình vào tài liệu chính (logic gốc, có từ trước merge-base; không có commit mới ở origin/v3.0.2)

**Đính chính so với báo cáo trước:**

Báo cáo ghi 'workflow.service.ts:1406, workflow-approve.service.ts:742,778' là lẫn hai nhánh: dòng 1406 và 707/725 là của origin/V4.PL.0; dòng 742 và 778 là của origin/v3.0.2 (không có handleAutoAddFile hai tham số). Nhận định 'rỗng = không xuất' ĐÚNG, nhưng thiếu 3 điểm: (a) PL xuất cả khổ ngang còn v3.0.2 chỉ dọc; (b) điều kiện exportConfigs bị bỏ (checkExportConfigs thành dead code); (c) với rỗng PL chỉ log 'error' chứ không return - kết quả vẫn là không xuất.

**Phát hiện mới (git không báo):**

checkExportConfigs/flattenEformData còn trong origin/V4.PL.0 nhưng không ai gọi => nếu khôi phục fallback cần nối lại lời gọi. Mẫu đã chọn trong exportTemplates của bước không đồng bộ khi mẫu bị xóa khỏi Biểu mẫu xuất của loại phiếu (README libs/rfa của origin/V4.PL.0 cũng ghi).

### N2 — customStatusEn thiếu ở các điểm ghi/hiển thị customStatus mới của origin/v3.0.2 (BE + FE)

- **Rủi ro:** TB
- **Repo / file:** libs/rfa/src/services/workflow/workflow.service.ts:backend-rfa; libs/rfa/src/services/workflow/workflow-keep-decision.service.ts:backend-rfa; libs/rfa/src/services/workflow/workflow-request-to-change.service.ts:backend-rfa; libs/rfa/src/services/report/report.service.ts:backend-rfa; libs/rfa/src/services/hand-over/hand-over.service.ts:backend-rfa; 01.libs/01.rfa/src/pages/01.rfa/02.rfa-listing/01.RFAList.tsx:frontend-rfa; 01.libs/01.rfa/src/pages/01.rfa/02.rfa-listing/04.ExportExcelButton.tsx:frontend-rfa; 01.libs/01.rfa/src/pages/03.report/15.it-ticket/01.ITTicketReport.tsx:frontend-rfa; 01.libs/01.rfa/src/pages/06.setting/17.handover/04.TabHandoverInformation.tsx:frontend-rfa

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0 (Task 116217, BE c23673b sonni 2026-10-15; FE 9a206231; Bug 116469 FE 6de580f5 longh 2026-10-20): mọi điểm ghi customStatus đều ghi kèm customStatusEn: workflow-approve.service.ts:462-463, 748-749 (statusRequest/statusRequestEn = nextData.status/statusEn), 763, 962; workflow-reject.service.ts:273-274, 381-382, 451; workflow-return.service.ts:341-342, 449-450, 613; workflow-skip.service.ts:142-143, 196-197, 306; workflow-request-to-change.service.ts:287-295 và 548; workflow-cancel.service.ts:576, 1008, 1236; workflow-revoke.service.ts:132; workflow-start.service.ts:507-519; workflow.service.ts:339-345 (endStatusEn), 619-661 (statusEn/nextStatusEn). Hiển thị FE dùng hàm getCustomStatusText(entity) ở commons/constants/index.tsx:701-709 (EN và có customStatusEn thì lấy EN, ngược lại customStatus), ~25 màn.

**origin/v3.0.2 làm gì:**

origin/v3.0.2 không có customStatusEn ở BE ngoài hand-over.service.ts:433 (projection, Task 114058, commit 2609ca1 sonni 2026-10-21). Các điểm GHI/ĐỌC customStatus mới của origin/v3.0.2 nhận từ Bug 115859 (9e1feb1 longh 2026-10-15, 'Người tạo' = returnToRequester), Bug 115890 (74595a0 sonni 2026-10-30), Task 111417/111487... không có EN. BE: (1) workflow.service.ts:304-312 nhánh STEP_JUMP_RETURN_REQUESTER trả `status: requesterStatus` không có statusEn (origin/V4.PL.0 có endStatusEn/ statusEn); (2) workflow.service.ts:609-641 tính status/nextStatus có thêm nhánh actionType 'request_to_update' (dòng 623-624, 637-639) không có statusEn; (3) nhánh returnToRequester mới trong 4 service: workflow-approve.service.ts:487, workflow-reject.service.ts:378, workflow-return.service.ts:434, workflow-skip.service.ts:138-140: `statusRequest = nextData.status || ''` không có statusRequestEn; (4) workflow-keep-decision.service.ts:178-183 và :263 `...(statusRequest ? { customStatus: statusRequest } : {})` (customStatus ghi mà không ghi customStatusEn; dòng 263 blame 4cdc8512 Jsonic86 2026-06-08, dòng 176-183 từ 9e1feb1 Bug 115859); (5) workflow-request-to-change.service.ts:629 trong jumpStepOnRequestToChange (dòng 503, Bug 115890) `customStatus: nextData.status || ''` không EN; dòng 380 (requestStatus, base) PL đã thêm EN ở 295; (6) report.service.ts:4077 và :4258 (f868193c Task 111487) chọn trạng thái xuất Excel chỉ theo status/customStatus (xem V12), và select list dòng 797, 2527 không có customStatusEn. FE (v3.0.2 mới, hiển thị không qua getCustomStatusText): RFAList.tsx:2050 `customStatus={record.customStatus}` (ff23a78b, Bug 116123 màn Đã xử lý, 2026-10-13); ExportExcelButton.tsx:312 `renderStatusRFA(t, item.customStatus || item.status, ...)` (cột requestStatus, ff23a78b); ITTicketReport.tsx:240 `renderStatus(c.customStatus || c.status)` và :304/:309 (file mới, 2295c873 Task 111417, tienpt/Jsonic86 2026-06); TabHandoverInformation.tsx:121 `customStatus={record?.customStatus}` (558f897b Task 114058) kèm kiểu HandoverRequestRow thiếu customStatusEn (hand-over-service.ts:14). FE ghi: WorkflowTemplateDetail.tsx:138, 405 và StepJumpRuleDetail.tsx:320 là vùng conflict (bảng 5.2 mục 15, 19) cần gắn lại customStatusEn của origin/V4.PL.0 (dòng 124, 372; 315).

**Khác nhau ở đâu:**

origin/V4.PL.0 song ngữ toàn bộ; origin/v3.0.2 một ngôn ngữ. Các điểm v3.0.2 mới ghi customStatus (returnToRequester, keep-decision, requestToChange jump) sẽ để customStatusEn là giá trị cũ (task.request.customStatusEn gán ở dòng đầu từng service) hoặc rỗng -> trạng thái EN không khớp trạng thái VI.

**Ví dụ:**

Rule chuyển bước 'Trả về Người tạo' có customStatus='Chờ người tạo bổ sung', customStatusEn='Waiting for requester'. Sau merge: BE returnToRequester ghi customStatus VI nhưng customStatusEn giữ giá trị của bước trước (hoặc rỗng) -> giao diện EN hiện sai/ tiếng Việt. Màn Đã xử lý (RFAList:2050) trong EN luôn hiện bản VI.

**Ảnh hưởng khi lấy bên nào:**

Git merge sạch cho các file này nhưng logic song ngữ hụt ở 6 điểm BE và 5 điểm FE. Không gây lỗi chạy, chỉ sai/lẫn ngôn ngữ trạng thái.

**Đề xuất:**

BE: thêm statusEn vào return của updateStepJump (nhánh returnToRequester dòng 304-312 lấy selectedJumpRule.customStatusEn; nhánh request_to_update thêm statusEn_request_to_update), thêm `statusRequestEn = nextData.statusEn || ''` cạnh 4 chỗ returnToRequester, thêm customStatusEn vào keep-decision:263 và request-to-change:629, projection customStatusEn ở report.service.ts. FE: đổi 4 chỗ sang getCustomStatusText(record) (RFAList:2050, ExportExcelButton:312, ITTicketReport:240,309, TabHandoverInformation:121 + thêm customStatusEn vào kiểu HandoverRequestRow). Nhờ grep lại `customStatus` sau merge để bắt điểm mới.

**Task / Bug bên V4.PL.0:**
- 116217: Trạng thái tùy chỉnh sau chuyển bước - Hỗ trợ song ngữ VI/EN (BE c23673b, FE 9a206231)
- 116469: [PL - RFA] Lỗi màn danh sách không hiển thị trạng thái custom (6de580f5)

**Task / Bug bên v3.0.2:**
- 115859: Dropdown 'Chuyển tới bước' không hiển thị giá trị 'Người tạo' (9e1feb1)
- 115890: Hành động Yêu cầu bổ sung thông tin không chuyển đến bước đích theo rule (74595a0)
- 116123: Màn 'Đã xử lý' không hiển thị cột trạng thái tờ trình (ff23a78b)
- 111417: Xuất excel báo cáo IT Ticket (2295c873)
- 114058: Bàn giao tờ trình - bổ sung bàn giao vị trí ký (558f897b FE, 2609ca1 BE)
- 111487: Xuất báo cáo dữ liệu lớn (f868193)

**Đính chính so với báo cáo trước:**

Có, thiếu và lệch dòng. (1) Báo cáo chỉ nêu BE keep-decision:263 'nhánh requestToChange, returnToRequester'; thực tế điểm BE thiếu là 6 (liệt kê ở trường v3), gồm workflow.service.ts:304-312 và 4 nhánh returnToRequester ở approve/reject/return/skip mà báo cáo không kể tên. (2) FE: báo cáo ghi RFAList.tsx:2051 -> thực tế 2050; ExportExcelButton.tsx:329 -> thực tế 312 (dòng 335 là cột documentBorrowStatus, đã có từ aac41abc, PL cũng đã sửa); ITTicketReport.tsx:240,309 đúng; TabHandoverInformation.tsx:121 đúng.

**Phát hiện mới (git không báo):**

workflow.service.ts v3.0.2 thêm actionType 'request_to_update' vào updateStepJump (dòng 182, 297, 623-624, 637-639); khi merge với nhánh `else` của origin/V4.PL.0 (statusEn_returned) cần tự thêm nhánh statusEn_request_to_update để không lấy nhầm statusEn_returned.

**Chưa xác minh:**

Chưa chạy đối chiếu từng đầu ra sau khi giả định merge.

### N3 — startWorkflow ném lỗi + rollback workflow/task mồ côi (#119647) và ảnh hưởng luồng tích hợp ECM

- **Rủi ro:** TB
- **Repo / file:** libs/rfa/src/services/workflow/workflow-start.service.ts:backend-rfa; libs/rfa/src/services/request/request-integration.service.ts:backend-rfa; libs/rfa/src/controllers/workflow-actions/workflow-actions.controller.ts:backend-rfa; libs/rfa/src/services/workflow/workflow.service.ts:backend-rfa

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0, Bug 119647 (b26ec8d longh 2026-12-14, sửa tiếp 91ec2dc/e03ea92 2026-12-15, merge f89b8af PR 40341):
- workflow-start.service.ts:374 `createdWorkflowId = wflItem?.id`; :543 `requestStatusUpdated = true` (sau khi đổi Request.status sang WaitingForApproval); :202 thêm field 'requestType.code'.
- catch của startWorkflow (:747-757): `console.error(...)`; nếu `!requestStatusUpdated` thì xóa CỨNG task (`wflTaskService.delete(createdTaskIds)`) và workflow (`wfService.delete(createdWorkflowId)`) rồi `throw error`. Nếu lỗi xảy ra SAU khi đã đổi status thì vẫn nuốt lỗi như cũ.
- workflow.service.ts:1087 convertPdfBeforeSigning ném lỗi rõ khi createFilePDF trả về thiếu data.uuid.
- workflow-actions.controller.ts:80-91 POST /start/:id: `throw new C403Exception` (trước là return) và cho phép isSystemAdmin.
- Caller tích hợp request-integration.service.ts:296 `await this.workflowStartService.startWorkflow(result.id, undefined, undefined, undefined, currentUser, true)` nằm trong createRfaIntegration (:109), không có try/catch; dòng 300 `callWebhooks` chạy sau đó. Hàm được gọi từ request.controller.ts:1467 (POST tạo phiếu mượn ECM).

**origin/v3.0.2 làm gì:**

origin/v3.0.2:
- workflow-start.service.ts:765-768 catch chỉ `console.error('[workflow-start.service.ts] func startWorkflow issue:', error)` - nuốt lỗi, trả 201 giả, workflow/task tạo dở để lại (không có createdWorkflowId/requestStatusUpdated).
- workflow-actions.controller.ts:84-96: kiểm tra createdBy/requester nhưng `return new C403Exception(...)` (không throw => trả object lỗi với HTTP 201), không có isSystemAdmin.
- Caller request-integration.service.ts:307 là cùng một lời gọi startWorkflow (số dòng 307 trong báo cáo là của origin/v3.0.2; bên origin/V4.PL.0 là dòng 296).

**Khác nhau ở đâu:**

Khi startWorkflow lỗi trước khi đổi trạng thái phiếu: origin/v3.0.2 nuốt lỗi (API trả thành công, phiếu vẫn Đang soạn, workflow/task mồ côi); origin/V4.PL.0 xóa cứng workflow/task đã tạo và ném lỗi ra caller. Lỗi sau khi đã đổi status: cả hai nuốt. Controller: origin/V4.PL.0 throw 403 thật và cho system admin; origin/v3.0.2 return (không chặn thật).

**Ví dụ:**

Phiếu mượn ECM, convertPdfBeforeSigning lỗi do dịch vụ PDF trả chuỗi lỗi.
- origin/v3.0.2: createRfaIntegration chạy hết, gọi callWebhooks báo ECM thành công; phiếu RFA ở trạng thái Đang soạn, có workflow mồ côi.
- origin/V4.PL.0: startWorkflow throw => createRfaIntegration dừng, KHÔNG gọi callWebhooks (ECM không nhận callback), API trả 500; request vẫn tồn tại ở trạng thái Draft (đã tạo trước đó), workflow/task bị xóa cứng.

**Ảnh hưởng khi lấy bên nào:**

Lấy origin/V4.PL.0: sửa được bug 119647 nhưng luồng tích hợp ECM (createRfaIntegration, request-integration.service.ts) trước đây chưa từng gặp throw từ startWorkflow nên cần ECM xử lý lỗi 500 và phiếu Draft còn sót; ECM không được webhook khi lỗi.
Lấy origin/v3.0.2: giữ bug báo thành công giả.

**Đề xuất:**

Lấy origin/V4.PL.0 cho workflow-start.service.ts (đoạn catch/rollback), workflow-actions.controller.ts và workflow.service.ts:1087. Với request-integration.service.ts: bọc startWorkflow trong try/catch, khi lỗi vẫn gọi callWebhooks kèm trạng thái lỗi (hoặc xóa/hủy phiếu vừa tạo) và test với ECM. Rà các caller khác của startWorkflow (job tự trình, restart) để chắc không phụ thuộc việc nuốt lỗi. Lưu ý conflict: file workflow-start.service.ts ở origin/v3.0.2 đã đổi nhiều (vd. removeDuplicateSteps, inline tự duyệt) nên phải merge tay, không lấy một bên.

**Task / Bug bên V4.PL.0:**
- 119647: Phú Long - SIT - RFA - Không trình được phiếu (báo thành công nhưng vẫn Đang soạn)

**Task / Bug bên v3.0.2:**


**Đính chính so với báo cáo trước:**

Báo cáo đúng ý chính (startWorkflow nay throw; caller ECM trước chưa gặp throw). Cần sửa: số dòng 307 là của origin/v3.0.2, bên origin/V4.PL.0 là dòng 296; và 'throw' chỉ xảy ra khi lỗi trước khi đổi status phiếu (sau đó vẫn nuốt). Thiếu: xóa CỨNG (không phải xóa mềm) workflow/task, và thay đổi ở controller (throw 403, isSystemAdmin) và workflow.service.ts:1087.

**Phát hiện mới (git không báo):**

Caller createRfaIntegration không try/catch nên khi startWorkflow throw thì callWebhooks bị bỏ qua và phiếu RFA vừa tạo ở lại trạng thái Draft không ai xử lý. workflow-actions.controller.ts của origin/v3.0.2 vẫn dùng `return new C403Exception` (bug cũ, không chặn quyền).

**Chưa xác minh:**

Chưa xác minh phía ECM (repo khác) xử lý lỗi 500 từ createRfaIntegration ra sao.

### N4 — Job UpdateUserHandleRequest cần AppSetting ENABLE_JOB_UPDATE_USER_HANDLE

- **Rủi ro:** TB
- **Repo / file:** jobs/rfa-jobs/src/app/jobs/update-user-handle-request.ts:backend-rfa; libs/00.core-shared/src/consts/index.ts:backend-core-lib

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0, jobs/rfa-jobs/src/app/jobs/update-user-handle-request.ts:
- :38 `const enable = await this.appSettingService.getValueByKeyAsBoolean(AppSettingKey.ENABLE_JOB_UPDATE_USER_HANDLE);` :39 `if (!enable) return;` (cron EVERY_DAY_AT_10PM, :34).
- Phần ghi cũng đổi: dùng `this.orm.em.fork().nativeUpdate(RequestEntity, {_id: new ObjectId(request.id)}, {currentHandler:..., processedBy:...})` thay cho requestService.updateOne (bỏ currentUser/getSystemCurrentUser).
- Commit 43afc87 haihm 2026-05-09 'Bug 110034: AFT - RFA - Check key app setting ENABLE_JOB_UPDATE_USER_HANDLE'; def5fbd haihm 2026-05-15 thêm await trước nativeUpdate.

**origin/v3.0.2 làm gì:**

origin/v3.0.2 (file giữ nguyên như merge-base, không commit nào sau merge-base): :38-39 hai dòng kiểm tra bị COMMENT (`// const enable = ...; // if (!enable) return;`) => job luôn chạy hàng ngày lúc 22h; :40 `const currentUser = await this.userService.getSystemCurrentUser()` và ghi bằng `requestService.updateOne(request.id, {...}, {user: currentUser.dbUser})`. Khóa AppSettingKey.ENABLE_JOB_UPDATE_USER_HANDLE tồn tại ở cả hai nhánh (backend-core-lib libs/00.core-shared/src/consts/index.ts: dòng 134 ở origin/v3.0.2, 129 ở origin/V4.PL.0).

**Khác nhau ở đâu:**

1) Cổng bật/tắt: origin/V4.PL.0 phải có AppSetting ENABLE_JOB_UPDATE_USER_HANDLE=true mới chạy; origin/v3.0.2 chạy vô điều kiện.
2) Cách ghi: origin/V4.PL.0 nativeUpdate trực tiếp Mongo (không qua service, không audit/modified/hook); origin/v3.0.2 qua requestService.updateOne (có audit, cập nhật modified).

**Ví dụ:**

Hệ thống chưa tạo AppSetting ENABLE_JOB_UPDATE_USER_HANDLE.
- origin/v3.0.2: 22h mỗi đêm job quét phiếu (giới hạn theo JOB_UPDATE_USER_HANDLE_LIMIT_CREATE ngày nếu có) và cập nhật currentHandler/processedBy.
- origin/V4.PL.0: getValueByKeyAsBoolean trả false => job thoát ngay, không cập nhật gì.

**Ảnh hưởng khi lấy bên nào:**

Lấy origin/V4.PL.0: nơi nào đang dựa vào job đêm để đồng bộ currentHandler/processedBy mà chưa tạo setting sẽ ngừng cập nhật; nhưng đây là hành vi 'mặc định tắt' có chủ đích của bug 110034 (AFT). Lấy origin/v3.0.2: giữ nguyên chạy mặc định.
nativeUpdate bỏ qua audit/modified nên tìm kiếm theo `modified` (JOB_UPDATE_USER_HANDLE_LIMIT_CREATE) lần sau không bị đẩy lên bởi chính job.

**Đề xuất:**

Lấy origin/V4.PL.0 cho file này (đúng ý bug 110034) và thêm vào checklist triển khai: tạo AppSetting ENABLE_JOB_UPDATE_USER_HANDLE (true cho môi trường đang cần). Hỏi nghiệp vụ Phú Long có cần job này chạy mặc định không.

**Task / Bug bên V4.PL.0:**
- 110034: AFT - RFA - Check key app setting ENABLE_JOB_UPDATE_USER_HANDLE (commit 43afc87, def5fbd)

**Task / Bug bên v3.0.2:**


**Đính chính so với báo cáo trước:**

Báo cáo đúng (v3.0.2 chạy luôn). Làm rõ thêm: ở origin/v3.0.2 dòng kiểm tra bị comment chứ không phải chưa có; và origin/V4.PL.0 còn đổi cách ghi sang nativeUpdate (báo cáo không nhắc). Thay đổi này đến từ bug AFT 110034 (không phải task Phú Long).

**Phát hiện mới (git không báo):**

Hai thay đổi trong cùng file (cổng setting + nativeUpdate) có thể bị tách khi giải conflict; nếu lấy v3.0.2 sẽ mất cả hai.

### N5 — Count sidebar: giới hạn COUNT_SIDEBAR_MAX_COUNT=1000 và cache TTL 120s

- **Rủi ro:** TB
- **Repo / file:** libs/rfa/src/environments/index.ts:backend-rfa; libs/rfa/src/services/count-sidebar/count-sidebar.dal.ts:backend-rfa; libs/rfa/src/services/count-sidebar/count-sidebar.service.ts:backend-rfa; libs/rfa/src/services/workflow-task/workflow-task.dal.ts:backend-rfa; libs/rfa/src/services/request/request.dal.ts:backend-rfa

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0:
- environments/index.ts:4-5 `countSidebarCacheTtl: parseInt(process.env.COUNT_SIDEBAR_CACHE_TTL || '120', 10)` và `countSidebarMaxCount: parseInt(process.env.COUNT_SIDEBAR_MAX_COUNT || '1000', 10)`.
- count-sidebar.dal.ts:69 và :81 truyền `maxCount: environment.countSidebarMaxCount` vào getTodo (TODO) và getMyRequests (MY_REQUEST/TODO_REQUEST). Dal đếm: workflow-task.dal.ts:3439-3440 và request.dal.ts:1841-1842 `const maxCount = payload.query.maxCount ?? 0; limitStage = maxCount>0 ? [{$limit: maxCount}] : []` đặt trước $count.
- count-sidebar.service.ts:69 getCountSidebar dùng ttl mặc định 120s; thêm invalidateCache/invalidateSidebarCacheForUsers (:55-66) gọi ở approve/reject/return/skip/start/sendemail (vd workflow-approve.service.ts:1098, workflow-start.service.ts:479, workflow-reject.service.ts:528).
- Commit: 716b4a2 TanDN 2026-05-15 'Tối ưu api rfa/count-sidebar' (maxCount), f8d328b sonni 2026-07-28 Bug 112909 (cache + invalidate), b223031/30b1fdd (forwardRef).

**origin/v3.0.2 làm gì:**

origin/v3.0.2:
- environments/index.ts chỉ có isDev, spUrl (không có biến count sidebar).
- count-sidebar.service.ts:55 `const ttl = 30; // seconds` (cố định), cache theo key `count-sidebar:${userId}` (:60), có gộp request song song (countSidebarInFlight :18, :66-78), KHÔNG có hàm invalidate.
- count-sidebar.dal.ts: tự viết lại với mapWithConcurrency (:46-60) và loại trùng danh sách đếm; gọi getTodo/getMyRequests với `countOnly: true` KHÔNG truyền maxCount (:130-142) nên không giới hạn. (Lưu ý request.dal.ts:1923-1924 của origin/v3.0.2 có hỗ trợ maxCount nhưng workflow-task.dal.ts của origin/v3.0.2 không có maxCount.)
- Commit origin/v3.0.2: 961df93/e72eee2 TanDN 2026-08-04, 441f10d TanDN 2026-05-25, 4f53c87 sonni 2026-08-01 Bug 113138, cb62cf5 thaihk 109861, e44d3f2 Bug 110438.

**Khác nhau ở đâu:**

1) Giới hạn số đếm: origin/V4.PL.0 cắt ở 1000 (hiển thị tối đa 1000, từ 1001 trở lên vẫn hiện 1000); origin/v3.0.2 đếm đầy đủ.
2) Cache: origin/V4.PL.0 TTL 120s cấu hình qua env + xóa cache chủ động theo user khi thao tác (Bug 112909 'số đếm bị cache lâu'); origin/v3.0.2 TTL cứng 30s, không xóa chủ động, nhưng có chống đếm trùng song song và giới hạn song song (mapWithConcurrency).
3) Cả hai file dal và service đều bị sửa ở hai nhánh => chắc chắn conflict nội dung.

**Ví dụ:**

User có 1.500 phiếu cần xử lý.
- origin/V4.PL.0: badge sidebar hiện 1000 (cắt); sau khi duyệt 1 phiếu, cache user bị xóa nên số cập nhật ngay.
- origin/v3.0.2: badge hiện 1500; sau khi duyệt 1 phiếu, số cũ tồn tại tối đa 30 giây.
Với user 20 phiếu: cả hai hiện 20.

**Ảnh hưởng khi lấy bên nào:**

Lấy origin/V4.PL.0: nhanh hơn với dữ liệu lớn nhưng số đếm bị cắt ở 1000 (nghiệp vụ cần biết); mất tối ưu concurrency/in-flight của origin/v3.0.2. Lấy origin/v3.0.2: mất cơ chế invalidate (bug 112909 quay lại, số chậm tối đa 30s) và mất giới hạn 1000.

**Đề xuất:**

Lấy nền origin/v3.0.2 cho count-sidebar.dal.ts/service.ts (concurrency, in-flight), rồi vá thêm từ origin/V4.PL.0: (a) env countSidebarCacheTtl/countSidebarMaxCount; (b) truyền maxCount vào getTodo/getMyRequests; (c) hàm invalidateCache/invalidateSidebarCacheForUsers và các lời gọi ở 6 service workflow; (d) thêm maxCount vào workflow-task.dal.ts. Hỏi nghiệp vụ Phú Long: có chấp nhận số đếm tối đa 1000 không, nếu không đặt COUNT_SIDEBAR_MAX_COUNT=0 (0 = không giới hạn theo code).

**Task / Bug bên V4.PL.0:**
- 112909: [PL - RFA] Lỗi số đếm ở menu bị cache lâu
- Tối ưu api rfa/count-sidebar (commit 716b4a2, không có số task)

**Task / Bug bên v3.0.2:**
- 113138: [SUN - Màn Tài liệu mượn] Lỗi tài khoản admin hiển thị sai số đếm ở leftmenu
- 110438: [SUN - Trang chủ] Lỗi số đếm ở 3 box tài liệu mượn
- 109861: Update công thức thống kê tài liệu mượn sắp đến hạn trả ở Trang chủ

**Đính chính so với báo cáo trước:**

Báo cáo đúng về mặc định 1000. Thiếu: (1) TTL mặc định 120s và cơ chế invalidate; (2) origin/v3.0.2 không phải 'không có cache' mà có cache cứng 30s cùng tối ưu riêng (in-flight, concurrency) nên là xung đột logic hai bên chứ không chỉ thêm biến môi trường; (3) mặc định chỉ là 1000 khi không đặt COUNT_SIDEBAR_MAX_COUNT; giá trị 0 hoặc âm tắt giới hạn (maxCount>0 mới thêm $limit) - cần kiểm tra parseInt('0') có nhận 0 không: `|| '1000'` với chuỗi '0' vẫn là chuỗi '0' (truthy) nên 0 được giữ.

**Phát hiện mới (git không báo):**

workflow-task.dal.ts của origin/v3.0.2 không có maxCount nên nếu chỉ lấy dal.ts của origin/v3.0.2 và tham số environment thì phần getTodo sẽ không giới hạn dù cấu hình.

**Chưa xác minh:**

Chưa chạy thực tế để xác nhận hành vi hiển thị 1000+ trên FE.

### N6 — nj-request-scope còn import sót sau khi origin/v3.0.2 gỡ dependency

- **Rủi ro:** Thấp
- **Repo / file:** package.json:backend-rfa; apps/api/src/app/app.module.ts:backend-rfa; jobs/rfa-jobs/src/app/app.module.ts:backend-rfa; libs/rfa/src/module.ts:backend-rfa; 78 file trong libs/rfa/src/controllers và libs/rfa/src/services:backend-rfa

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0 (giống merge-base): 78 file .ts import `NJRS_REQUEST`/`RequestScopeModule` từ 'nj-request-scope' (vd libs/rfa/src/module.ts:5, jobs/rfa-jobs/src/app/app.module.ts:8, apps/api/src/app/app.module.ts:10, services/count-sidebar/count-sidebar.service.ts:9). package.json:64 vẫn khai `"nj-request-scope": "^1.0.8"`. Trong 78 file đó, origin/V4.PL.0 sửa nội dung 25 file (workflow.service.ts, request.service.ts, workflow-approve/reject/return/skip/start/sendemail/cancel/revoke, count-sidebar.service.ts, e-form.service.ts, integration.service.ts, các report, jobs app.module...). Origin/V4.PL.0 không thêm file mới nào import nj-request-scope (git diff --diff-filter=A ∩ danh sách = rỗng).

**origin/v3.0.2 làm gì:**

origin/v3.0.2, commit 9ca9a65 (message ghi nhầm 'Task 112410: ...', thực chất là Plan 114317 'Bỏ thư viện nj-request-scope, chuyển sang NJRS_REQUEST/RequestScopeModule từ @ngo/backend', .plans/PLAN-114317.md): sửa 78 file sang `import { NJRS_REQUEST } from '@ngo/backend'` (vd count-sidebar.service.ts:5, libs/rfa/src/module.ts:3, apps/api app.module.ts:13/35, jobs app.module.ts:8); package.json xóa nj-request-scope và express-http-context, nâng @ngo/backend 0.7.81, @ngo/backend-entity 0.2.28. Chỉ còn 1 comment nhắc tên thư viện (count-sidebar.service.ts:20).

**Khác nhau ở đâu:**

Cùng một danh sách 78 file nhưng nguồn import khác: origin/V4.PL.0 từ 'nj-request-scope' (package ngoài ^1.0.8), origin/v3.0.2 từ '@ngo/backend' (0.7.81). 25 file bị sửa ở cả hai nhánh nên khi git merge sẽ conflict ở dòng import chung với các thay đổi logic của Phú Long.

**Ví dụ:**

File workflow-approve.service.ts: origin/V4.PL.0 dòng 19 `import { NJRS_REQUEST } from 'nj-request-scope';`; origin/v3.0.2 dòng tương ứng `import { NJRS_REQUEST } from '@ngo/backend'` (đã gộp vào import @ngo/backend). Nếu merge giữ dòng của origin/V4.PL.0 trong khi package.json lấy của origin/v3.0.2 (đã gỡ nj-request-scope) => lỗi TS2307 không tìm thấy module khi build; nếu giữ package.json của origin/V4.PL.0 thì có hai bản NJRS_REQUEST khác token => DI request-scope lệch.

**Ảnh hưởng khi lấy bên nào:**

Chọn một bên phải nhất quán cả 78 file + app.module + package.json. Lẫn lộn sẽ fail build hoặc injection request không lấy đúng user (lỗi runtime đọc this.request.user).

**Đề xuất:**

Lấy origin/v3.0.2 làm chuẩn (đã khóa): với 25 file conflict, giữ code của origin/V4.PL.0 rồi đổi dòng import sang '@ngo/backend' (sed theo kịch bản trong PLAN-114317), sau đó chạy `grep -r "nj-request-scope" libs apps jobs --include=*.ts` phải ra 0 và `tsc`. Khi vá file mới/đổi của Phú Long không được kéo lại import cũ.

**Task / Bug bên V4.PL.0:**


**Task / Bug bên v3.0.2:**
- 114317: Backend bỏ thư viện nj-request-scope (commit 9ca9a65, message ghi nhầm Task 112410)

**Đính chính so với báo cáo trước:**

Báo cáo đúng hướng nhưng mơ hồ ('vài file'): thực tế là 78 file ở origin/V4.PL.0 và 25 trong số đó bị Phú Long sửa nội dung (đây là nơi dễ sót). Origin/V4.PL.0 không thêm file mới có import này. Commit gỡ là 9ca9a65 mang message của task khác (112410), dễ tìm nhầm.

**Phát hiện mới (git không báo):**

Message commit 9ca9a65 sai task (112410 thay vì 114317) nên khi truy vết dễ lẫn. Cần dùng @ngo/backend >= 0.7.81 (origin/v3.0.2); origin/V4.PL.0 dùng 0.6.51 nên nếu giữ package.json của origin/V4.PL.0 thì NJRS_REQUEST từ @ngo/backend không có.

**Chưa xác minh:**

Chưa chạy tsc để đếm số file còn sót sau merge thực tế.

### N7 — workflow-rule-service.ts giữ acc.flatMap (v3.0.2) trong khi misc/workflow-step.ts (V4.PL.0) đổi

- **Rủi ro:** Cao
- **Repo / file:** 01.libs/01.rfa/src/commons/services/workflow-rule/workflow-rule-service.ts:frontend-rfa; 01.libs/01.rfa/src/commons/misc/workflow-step.ts:frontend-rfa

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0: workflow-rule-service.ts:856 `seen = acc.filter((s) => s.skipWhenDuplicate).flatMap(...)` (d10182408 thetv 2026-09-07, Bug 114517; trước đó bị đổi sang flatMap bởi 3f84ff74/2ca1f144 Bug 111257 rồi đổi lại -> net bằng merge-base). misc/workflow-step.ts:14 cùng công thức (bbdfd933 + d10182408).

**origin/v3.0.2 làm gì:**

origin/v3.0.2: workflow-rule-service.ts:1282 `seen = acc.flatMap((s) => s.approver ?? [])` (fd6a09f1, Bug 111257, hadh 2026-06-08). Không có file misc/workflow-step.ts.

**Khác nhau ở đâu:**

Cùng một dòng logic hai nhánh khác nhau. 3-way merge: merge-base = filter(skippable), origin/V4.PL.0 = filter(skippable) (net không đổi), origin/v3.0.2 = flatMap -> git lấy flatMap của origin/v3.0.2 KHÔNG báo conflict. Kết quả: workflow-rule-service.ts (dùng ở dòng 1105 của origin/v3.0.2 khi tính cấu hình workflow theo rule) dùng công thức 'mọi bước sau' còn misc/workflow-step.ts (RFADetail) dùng 'chỉ bước tích' -> hai nơi tính khác nhau.

**Ví dụ:**

B2(tích){X}, B3(không tích){X}: workflow-rule-service.ts sau merge -> bỏ B2; RFADetail dùng misc -> giữ B2.

**Ảnh hưởng khi lấy bên nào:**

Màn hình xem quy trình theo rule và màn trình phê duyệt hiển thị số bước khác nhau.

**Đề xuất:**

Sửa tay workflow-rule-service.ts theo công thức đã chốt ở V9 (khuyến nghị: đổi dòng 1282 về filter skippable), hoặc cho hàm này gọi chung hàm trong misc/workflow-step.ts để chỉ còn một nơi.

**Task / Bug bên V4.PL.0:**
- 114517: AFT - RFA - Mất bước khi trình phê duyệt (d10182408)
- 116189 (bbdfd933)

**Task / Bug bên v3.0.2:**
- 111257: Lỗi không bỏ qua bước khi trùng người phê duyệt ở bước sau (fd6a09f1)

**Đính chính so với báo cáo trước:**

Đúng về kết luận. Bổ sung: origin/V4.PL.0 cũng sửa workflow-rule-service.ts (d10182408) nhưng net trùng merge-base nên git không đánh dấu; báo cáo ghi 'misc/workflow-step.ts đã đổi' nhưng thực tế cả hai file đã được thetv sửa cùng một commit.

### N8 — removeDuplicateSteps khai báo trùng trong RFADetail

- **Rủi ro:** TB
- **Repo / file:** 01.libs/01.rfa/src/pages/01.rfa/01.rfa-detail/00.RFADetail.tsx:frontend-rfa

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0 RFADetail.tsx dòng 67 `import { removeDuplicateSteps } from '@rfa/misc/workflow-step';` (bbdfd933, Task 116189 sonni 2026-10-14), dòng 2706 gọi; hàm nội bộ đã xóa; deps của filterWorkflowSteps (khoảng dòng 2757) là [curRFA, eforms, wfData?.workflow?.tasks].

**origin/v3.0.2 làm gì:**

origin/v3.0.2 dòng 2824 `const removeDuplicateSteps = useCallback((steps) => {...}, [])` (kết thúc 2856), gọi 2875, deps của filterWorkflowSteps dòng 2928 có removeDuplicateSteps; không có import từ misc.

**Khác nhau ở đâu:**

Nếu giữ cả import (PL) và const cục bộ (v3.0.2) trong cùng module thì TypeScript báo lỗi TS2440 'Import declaration conflicts with local declaration' (lỗi biên dịch), không phải 'ghi đè' im lặng. Hàm nội bộ của v3.0.2 là công thức flatMap, misc là công thức filter-skippable (xem V9).

**Ví dụ:**

Giữ cả hai -> build fail. Xóa import, giữ hàm nội bộ -> dùng công thức v3.0.2, bỏ file misc (misc vẫn có thể được import chỗ khác nhưng grep chỉ thấy RFADetail dùng).

**Ảnh hưởng khi lấy bên nào:**

Chỉ build/độ nhất quán công thức.

**Đề xuất:**

Xóa hàm nội bộ (dòng 2824-2856) và deps, import từ @rfa/misc/workflow-step, sửa công thức trong misc theo V9.

**Task / Bug bên V4.PL.0:**
- 116189: PL_ Merge code từ task bên AFT để xử lý lỗi tự động bỏ qua bước (bbdfd933)

**Task / Bug bên v3.0.2:**
- 111257 (2cdcccba), 112612 (85a686aa)

**Đính chính so với báo cáo trước:**

Gần đúng. 'lỗi/ghi đè' nên ghi rõ là lỗi biên dịch TS2440 (hunk nằm trong conflict #7 mục b của bảng 5.2 nên git buộc phải giải tay).

**Chưa xác minh:**

Chưa chạy tsc trên kết quả merge.

### N9 — Gửi mail Từ chối cho người duyệt trước (getRejectPreviousApprovers) bỏ qua cờ DISABLE_SEND_MAIL_BY_LOGIN_NAME

- **Rủi ro:** Thấp
- **Repo / file:** libs/rfa/src/services/workflow/workflow-sendemail.service.ts:backend-rfa; libs/rfa/src/consts/index.ts:backend-rfa

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0, workflow-sendemail.service.ts (Task Phú Long 'thông báo người đã/đang duyệt khi Từ chối', commit 6f6eae3 thetv 2026-10-06):
- :1114 getRejectPreviousApprovers(task, rejecter) gom user của các task COMPLETED/IN_PROGRESS tới bước task.step, loại user vừa từ chối; :1158 `const email = u.workEmail || u.loginName; if (email) emails.push(email)` và :1159 loginNames.push(u.loginName).
- Không có cờ DISABLE_SEND_MAIL_BY_LOGIN_NAME ở bất kỳ file nào của origin/V4.PL.0 (grep libs/jobs/apps = 0 kết quả) vì cờ này do task 111840 (77378f7 haihm 2026-06-24) chỉ có ở origin/v3.0.2.
- Toàn bộ code PL khác cũng dùng mẫu `workEmail || loginName` (vd workflow-sendemail.service.ts:186,207,238,339).

**origin/v3.0.2 làm gì:**

origin/v3.0.2:
- libs/rfa/src/consts/index.ts:106 `DISABLE_SEND_MAIL_BY_LOGIN_NAME` (APPSETTINGS_CODE).
- Đọc cờ ở workflow-sendemail.service.ts:328 (getUserApprovableEmails), :492 (sendMailAfterWfAction), :1044, :1323; email.service.ts:1403,1445; request.service.ts:5638; workflow-approve.service.ts:1098; workflow-cancel.service.ts:326,665,1085,1217; workflow-start.service.ts:1275.
- Mẫu: `selfEmail = user.workEmail || (blockLoginNameFallback ? '' : user.loginName)` (:497-512). Khi bật cờ, không dùng loginName làm địa chỉ email dự phòng.
- Không có getRejectPreviousApprovers (tính năng PL chưa có).

**Khác nhau ở đâu:**

origin/V4.PL.0 coi loginName là email dự phòng khi thiếu workEmail ở mọi nơi (không có cờ); origin/v3.0.2 cho phép tắt hẳn fallback này bằng AppSetting. Hàm mới getRejectPreviousApprovers là code chỉ có ở origin/V4.PL.0 nên git merge không báo conflict nhưng hàm vẫn dùng `workEmail || loginName` không đọc cờ.

**Ví dụ:**

User A không có workEmail, loginName = 'a.nguyen', AppSetting DISABLE_SEND_MAIL_BY_LOGIN_NAME=true; phiếu bị Từ chối, bước 1 do A duyệt.
- origin/v3.0.2: mọi mail khác bỏ A (không gửi tới 'a.nguyen'); (chưa có mail 'người đã duyệt').
- origin/V4.PL.0 (nếu merge sạch, không sửa): getRejectPreviousApprovers trả emails=['a.nguyen'] => gửi TASK_REJECT_PREVIOUS_APPROVERS tới 'a.nguyen' dù cờ đang tắt.

**Ảnh hưởng khi lấy bên nào:**

Nếu không vá: sinh mail tới địa chỉ không hợp lệ (loginName) hoặc gửi trái cấu hình khách (bounce, lộ thông tin). Ảnh hưởng nhỏ vì chỉ khi user không có workEmail và cờ đang bật.

**Đề xuất:**

Sau merge, trong getRejectPreviousApprovers (workflow-sendemail.service.ts ~:1158) đọc cờ: `const block = await appSettingService.getValueByKeyAsBoolean(APPSETTINGS_CODE.DISABLE_SEND_MAIL_BY_LOGIN_NAME); const email = u.workEmail || (block ? '' : u.loginName);` giữ loginNames cho webhook như hiện tại. Cũng rà các đoạn khác của origin/V4.PL.0 dùng `workEmail || loginName` (vd :186, :207 toUserLoginName từ Bug 111285) so với cờ.

**Task / Bug bên V4.PL.0:**
- Task PL không có số: PL - Bổ sung cấu hình gửi thông báo cho người phê duyệt đã và đang xử lý khi tờ trình bị Từ chối (commit 6f6eae3, 2026-10-06)

**Task / Bug bên v3.0.2:**
- 111840: Thêm key App Setting để tắt tính năng gửi email qua LoginName (commit 77378f7, PR 32867)

**Đính chính so với báo cáo trước:**

Báo cáo viết 'workEmail bỏ qua cờ' - chưa chính xác: thực ra phần FALLBACK sang loginName (khi thiếu workEmail) mới bỏ qua cờ. Đúng là hàm getRejectPreviousApprovers (dòng 1114 bên origin/V4.PL.0) nhưng cờ không tồn tại ở origin/V4.PL.0, nên đây là vấn đề ngầm sau merge, không phải do PL phớt lờ.

**Phát hiện mới (git không báo):**

Bug 111285 của origin/V4.PL.0 cũng đổi toUserLoginName thành `workEmail || loginName` (workflow-sendemail.service.ts:186, :207) trong khi origin/v3.0.2 vẫn là loginName (:217, :239) - xem mục T13.

**Chưa xác minh:**

Chưa kiểm tra nơi toUserLoginName được dùng (webhook/notification) để biết giá trị workEmail thay loginName có phá tích hợp không.

### N10 — validSigns chỉ lấy account active:true, active nullable -> chữ ký INTERNAL cũ mất

- **Rủi ro:** Cao
- **Repo / file:** libs/00.core-service/src/services/digi-sign-account/digi-sign-account.service.ts:backend-core-lib; libs/00.core/src/entities/digi-sign-account/digi-sign-account.entity.ts:backend-core-lib; 01.libs/07.admin/src/pages/public/06.setting/05.users/05.DigiSignUserCard.tsx:frontend-admin

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0 dòng 101-105: `this.repository.find({ user: dbUser.id, deleted: { $ne: true }, active: true })` (commit 6967757 thaihk 2026-07-01, Bug 112014). Account tạo bởi job nội bộ từ nay ghi `active: true` (dòng 623). UI tạo dòng mới `{ active: true }` (frontend-admin 05.DigiSignUserCard.tsx:191).

**origin/v3.0.2 làm gì:**

origin/v3.0.2 dòng 113-117: `$or: [{ type: { $ne: TypeSign.INTERNAL }, active: true }, { type: TypeSign.INTERNAL }]`: INTERNAL không cần active.

**Khác nhau ở đâu:**

Điều kiện lọc: INTERNAL cần active===true (origin/V4.PL.0) so với không cần (origin/v3.0.2). Entity digi-sign-account.entity.ts:36: `@Property({ type: types.boolean, nullable: true }) public active?: boolean` (ở cả hai nhánh, không default) nên account cũ có active null/không tồn tại. Với loại không phải INTERNAL cả hai nhánh đều yêu cầu active:true nên chỉ INTERNAL bị ảnh hưởng.

**Ví dụ:**

Account INTERNAL do job tạo trước bản này (active không có): origin/v3.0.2 hiện trong popup ký; origin/V4.PL.0 không hiện. Account INTERNAL tạo sau bởi job origin/V4.PL.0 hoặc qua UI (active:true): hiện ở cả hai. Account INTERNAL admin đã tắt (active:false): origin/v3.0.2 vẫn hiện (nút bật/tắt không có tác dụng với INTERNAL), origin/V4.PL.0 ẩn.

**Ảnh hưởng khi lấy bên nào:**

Lấy origin/V4.PL.0: có thể mất chữ ký nội bộ cũ khỏi popup nếu không migrate dữ liệu; nút tắt/bật ở UI có hiệu lực cho INTERNAL. Lấy origin/v3.0.2: giữ hành vi cũ, nút tắt không ẩn chữ ký INTERNAL.

**Đề xuất:**

Trước deploy chạy script trên DB Phú Long: set active:true cho digi-sign-accounts type INTERNAL chưa có active (null hoặc thiếu), deleted != true; hoặc đổi điều kiện INTERNAL thành `active: { $ne: false }` để tương thích ngược. Hỏi tác giả thaihk xem 112014 có chủ ý làm cho nút tắt có tác dụng. Rủi ro: Cao nếu không xử lý dữ liệu.

**Task / Bug bên V4.PL.0:**
- 112014: Phú Long - UAT - Không thiết lập được chữ ký nội bộ

**Task / Bug bên v3.0.2:**


**Đính chính so với báo cáo trước:**

Nhận định cũ ĐÚNG về cơ chế (đã kiểm lại bằng code). Chỉnh: (1) mức độ: account tạo qua UI hoặc bởi job origin/V4.PL.0 đều có active:true nên chỉ ảnh hưởng account INTERNAL tạo trước bản này (số lượng chưa biết); (2) giá trị null cũng bị loại; (3) với account bị admin tắt thì hành vi mới đúng hơn (ẩn), có thể là chủ đích; (4) 'script set active:true' trong báo cáo chưa tồn tại trong repo, chỉ là đề xuất.

**Chưa xác minh:**

Chưa biết số account INTERNAL cũ có active null trên DB Phú Long; không có PLAN-112014 trong repo nên ý định chủ đích chưa xác minh.

### N11 — missingDepartments.length === 0 -> .length (createDigisignInternalAccout)

- **Rủi ro:** Cao
- **Repo / file:** libs/00.core-service/src/services/digi-sign-account/digi-sign-account.service.ts:backend-core-lib

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0 dòng 256-262: `if (!userAndAccounts || (hasMainAccount && !enableInternalDepartmentAccount) || (hasMainAccount && userAndAccounts.missingDepartments.length && enableInternalDepartmentAccount)) throw Error('Người dùng đã tạo tài khoản ký số')` (dòng 260 `.length`, git blame = 6967757 thaihk 2026-07-01). Comment dòng 259 vẫn ghi 'đã có tài khoản chính và đủ acc kiêm nhiệm rồi'.

**origin/v3.0.2 làm gì:**

origin/v3.0.2 dòng 291 `userAndAccounts.missingDepartments.length === 0` (cùng cấu trúc if, nguyên bản merge-base).

**Khác nhau ở đâu:**

Mệnh đề thứ 3 của điều kiện throw: origin/v3.0.2 throw khi 'có account chính, bật kiêm nhiệm, KHÔNG còn phòng ban thiếu'; origin/V4.PL.0 throw khi 'có account chính, bật kiêm nhiệm, CÒN phòng ban thiếu' (đảo nghĩa). Dữ liệu vào: getUsersAndAccounts chỉ trả user có `hasMainAccount:false` HOẶC `missingDepartments != []` (PL dòng 473; v3.0.2 dòng 508-511), nên ca 'đủ rồi' thực ra đã bị loại bởi `!userAndAccounts` (mảng info rỗng).

**Ví dụ:**

User có account chính, ENABLE_INTERNAL_DEPARTMENT_ACCOUNT=true, missingDepartments=['D2','D3']: origin/v3.0.2 qua điều kiện, tạo cert + account 'D2-<u>', 'D3-<u>' (createDigiSignAccount dòng ~598-607). origin/V4.PL.0: `.length`=2 truthy -> throw 'Người dùng đã tạo tài khoản ký số', không tạo account kiêm nhiệm. User chưa có account chính (hasMainAccount=false): cả hai nhánh qua điều kiện.

**Ảnh hưởng khi lấy bên nào:**

Lấy origin/V4.PL.0: chức năng tạo tài khoản ký số kiêm nhiệm cho user đã có account chính bị chặn (khi bật ENABLE_INTERNAL_DEPARTMENT_ACCOUNT); mệnh đề trở nên thừa. Lấy origin/v3.0.2: hành vi gốc.

**Đề xuất:**

Hoàn tác về `.length === 0` (lấy origin/v3.0.2 cho dòng này). Hỏi thaihk (tác giả 6967757, cũng là git user của repo này) có chủ đích gì (ví dụ bug 112014 gặp lỗi do điều kiện gốc?) trước khi quyết. Nếu có chủ đích thì viết test 3 ca: chưa có main; có main + thiếu phòng ban; có main + đủ. Rủi ro: Cao (khi dùng kiêm nhiệm).

**Task / Bug bên V4.PL.0:**
- 112014: Phú Long - UAT - Không thiết lập được chữ ký nội bộ

**Task / Bug bên v3.0.2:**


**Đính chính so với báo cáo trước:**

Nhận định cũ ('nghi đảo điều kiện') ĐÚNG hướng và nay có bằng chứng chắc hơn: blame dòng 260 = 6967757; phân tích luồng cho thấy `.length` chặn đúng ca cần tạo account kiêm nhiệm. Vẫn ghi 'rất có khả năng lỗi, chưa chạy thử' vì không có mô tả của tác giả. Số dòng `:260` trong báo cáo đúng cho origin/V4.PL.0 (origin/v3.0.2 là 291).

**Phát hiện mới (git không báo):**

Cùng hàm: pipeline getUsersAndAccounts đổi $lookup sang let/pipeline và cond account chính (dòng 374-376, 435) - không thấy lỗi nhưng nên test lại danh sách user thiếu account.

**Chưa xác minh:**

Chưa chạy thử với DB; chưa xác nhận ý định tác giả.

### N12 — Json.tsx hoist fieldRules bằng useMemo([fieldConfig.rules]) -> formData cũ

- **Rủi ro:** TB
- **Repo / file:** src/components/form-generator/fields/json/Json.tsx:frontend-core; src/components/form-generator/validate.ts:frontend-core

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0 Json.tsx dòng 409-417 (00fb333 sonni 2026-07-23): `const fieldRules = useMemo(() => getRules(fieldConfig.rules || [], { dataStore, fieldType:'JSON', getExpr, validatorStore, formData }), [fieldConfig.rules])`. formData là state khởi tạo `{}` (dòng 63), chỉ cập nhật khi nhận sự kiện form (dòng 402 `setFormData(change.formData)`). validate() (dòng 419-485) và label (dòng 531-540) dùng fieldRules.

**origin/v3.0.2 làm gì:**

origin/v3.0.2 Json.tsx dòng 465-471 tính getRules bên trong validate() (deps có formData, dòng 453); không có label động.

**Khác nhau ở đâu:**

getRules (validate.ts) đọc `data.formData` khi evaluate `requiredByExpression` (PL dòng 122-130) và trong validator COMPARE/FROM_STORE/EXPRESSION (dòng 141-160). Với memo, `req` (kết quả requiredByExpression) được tính một lần và đóng băng theo formData lúc render đầu (thường là `{}`); các validator customValidator là closure nên cũng giữ tham chiếu formData cũ.

**Ví dụ:**

requiredByExpression="formData.loaiPhieu == 'A'", người dùng chọn loaiPhieu='A', bảng rỗng, bấm Lưu: origin/v3.0.2 -> required=true -> lỗi; origin/V4.PL.0 -> required đã tính false lúc formData={} -> không lỗi. Rule `required:true` tĩnh không bị ảnh hưởng.

**Ảnh hưởng khi lấy bên nào:**

Chỉ ảnh hưởng rule field-level của bảng (JSON field) có biểu thức phụ thuộc formData/dataStore. Lấy origin/v3.0.2 cho khối này thì không có vấn đề nhưng mất dấu * (112807).

**Đề xuất:**

Đổi deps thành `[fieldConfig.rules, formData, dataStore, getExpr, validatorStore]` hoặc tính trong validate() như origin/v3.0.2 và memo riêng cho label. Rủi ro: TB.

**Task / Bug bên V4.PL.0:**
- 112807: Lỗi config bắt buộc nhập bảng

**Task / Bug bên v3.0.2:**


**Đính chính so với báo cáo trước:**

Nhận định cũ ĐÚNG, nay xác nhận bằng code: formData khởi tạo `{}` nên stale ngay từ lần tính đầu (không chỉ 'dùng formData cũ'). Giới hạn: chỉ tác động khi rule dùng requiredByExpression/customValidator phụ thuộc formData; chưa chạy giao diện để thấy lỗi.

**Phát hiện mới (git không báo):**

Deps của useCallback validate (dòng 485) không liệt kê fieldRules; hiện chưa lỗi vì fieldRules chỉ đổi theo fieldConfig (có trong deps), nhưng khi sửa deps của fieldRules phải kiểm tra lại.

**Chưa xác minh:**

Chưa xác minh dữ liệu thực tế có field JSON dùng requiredByExpression; chưa kiểm tra identity của fieldConfig.rules giữa các lần render.

### N13 — /user/update-digi-sign gỡ @Permissions; updateDigiSignatures không kiểm chủ sở hữu

- **Rủi ro:** Cao
- **Repo / file:** libs/00.core/src/controllers/user/user.controller.ts:backend-core; libs/00.core-service/src/services/user/user.service.ts:backend-core-lib; libs/00.core-service/src/services/service-base.ts:backend-core-lib

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0 backend-core libs/00.core/src/controllers/user/user.controller.ts dòng 465-484 (8700958 FX\thetv 2026-10-23 '[PL - RFA] Lỗi không upload được ảnh chữ ký', merge 37001ca): bỏ `@Permissions(PermissionType.ManageUser)`, thêm `@CurrUser() currentUser`, dòng 476 `if (!currentUser.canAccessAny([ManageUser]) && !currentUser.dbUser.allowManageSignature) throw HttpException(PermissionDenied, FORBIDDEN)`, rồi gọi `userService.updateDigiSignatures(body.digiUserData, canAccessAny([ManageUser]) ? body.updateUserId : currentUser.dbUser.id, body.dataDelete)`. Service backend-core-lib user.service.ts dòng 1600+ (nguyên bản c82c92dc 2025-11-17): dòng 1654 recycle file theo `item.signatureUrl/fullInfoSignatureUrl` do client gửi; dòng 1820 `updateOne(item.id, {..., user: updateUserId, password: ...})` cho mọi item có id; dòng 1828-1831 `dataDelete?.map(e => { recycle(e.signatureUrl); recycle(e.fullInfoSignatureUrl); updateOne(e.id,{deleted:true}) })`; không kiểm item.id/e.id có thuộc updateUserId. ServiceBase.updateOne (service-base.ts:160) chỉ findOneOrFail theo id rồi assign.

**origin/v3.0.2 làm gì:**

origin/v3.0.2 user.controller.ts dòng 461-462: `@Post('/update-digi-sign')` + `@Permissions(PermissionType.ManageUser)`: chỉ người có ManageUser gọi được; updateUserId lấy từ body. updateDigiSignatures (user.service.ts dòng 1742; chỗ gọi updateOne dòng 1962, dataDelete dòng 1970-1973) y hệt origin/V4.PL.0 (diff hai nhánh trên hàm này trống).

**Khác nhau ở đâu:**

Cửa vào: origin/v3.0.2 chỉ admin (ManageUser); origin/V4.PL.0 cho thêm user có `allowManageSignature=true`, nhưng chỉ ép `updateUserId` về chính họ, KHÔNG kiểm tra id các account trong digiUserData/dataDelete và URL SharePoint do client gửi.

**Ví dụ:**

User thường U1 có allowManageSignature gọi POST /user/update-digi-sign với dataDelete=[{id:'<account của U2>', signatureUrl:'<đường dẫn file>'}]: origin/V4.PL.0 -> account U2 bị soft delete (`deleted:true`) và file bị recycle; với digiUserData=[{id:'<account U2>', ...}] -> account U2 bị gán `user: U1` và đổi dữ liệu. origin/v3.0.2 -> 403 vì thiếu ManageUser. (suy từ đọc code, chưa chạy thử).

**Ảnh hưởng khi lấy bên nào:**

Lấy controller origin/V4.PL.0: sửa được lỗi 'không upload được ảnh chữ ký' cho user thường nhưng mở lỗ hổng sửa/xóa chữ ký người khác và recycle file tùy ý (đường dẫn do client gửi). Lấy origin/v3.0.2: user thường tiếp tục không tự tải ảnh chữ ký (lỗi 8700958 tái diễn).

**Đề xuất:**

Giữ thay đổi controller của origin/V4.PL.0 nhưng với non-admin bổ sung kiểm tra: lấy danh sách account/signature của chính updateUserId từ DB rồi từ chối nếu item.id hoặc dataDelete[].id không thuộc họ; không dùng signatureUrl do client gửi (lấy từ DB). Test với 2 user. Rủi ro: Cao (bảo mật).

**Task / Bug bên V4.PL.0:**
- (không số): [PL - RFA] Lỗi không upload được ảnh chữ ký (8700958)

**Task / Bug bên v3.0.2:**


**Đính chính so với báo cáo trước:**

Nhận định cũ ĐÚNG, xác nhận bằng code. Chỉnh nhỏ: `user.service.ts:1742+` trong báo cáo là số dòng của origin/v3.0.2; ở origin/V4.PL.0 là dòng 1600+. Bổ sung: ngoài sửa/xóa account còn có recycle file theo URL client gửi (dòng 1654, 1829-1830) và đổi `password` account người khác. Lỗ hổng cho admin đã có từ trước, nay mở rộng cho người có allowManageSignature.

**Phát hiện mới (git không báo):**

Với admin, `updateUserId` do client chọn (đúng thiết kế) nhưng cũng không kiểm item.id thuộc updateUserId.

**Chưa xác minh:**

Chưa chạy thử API; chưa kiểm tra guard/interceptor toàn cục nào chặn thêm ở origin/V4.PL.0.


---
## C. Tính năng V4.PL.0 thêm

### T1 — Chữ ký nội bộ / ký số: 112014, 116794, upload ảnh chữ ký

- **Rủi ro:** Cao
- **Repo / file:** libs/00.core-service/src/services/digi-sign-account/digi-sign-account.service.ts:backend-core-lib; libs/00.core/src/controllers/user/user.controller.ts:backend-core; libs/00.core-service/src/services/user/user.service.ts:backend-core-lib; src/services/user/user-service.ts:frontend-core; 01.libs/07.admin/src/pages/public/06.setting/05.users/03.UserDetail.tsx:frontend-admin

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0: (a) 112014 = 6967757 thaihk 2026-07-01 backend-core-lib (validSigns, `.length`, `active:true`, pipeline) + 66d56b6 backend-core (nâng @ngo/backend); (b) 116794 = cf466ee sonni 2026-10-26 (validSigns đọc user từ DB) + version backend-core 1b60a4b; (c) ảnh chữ ký = 8700958 thetv 2026-10-23 backend-core user.controller.ts dòng 465-484. FE không đổi: frontend-core user-service.ts:462 endpoint /update-digi-sign; frontend-admin 03.UserDetail.tsx:201 truyền id người sửa; allowManageSignature đã có UI ở cả origin/v3.0.2.

**origin/v3.0.2 làm gì:**

origin/v3.0.2: không có sửa nào cho 3 mục (validSigns còn bản merge-base, controller còn @Permissions(ManageUser)); chỉ ad07040 đổi import NJRS_REQUEST ở digi-sign-account.service.ts. FE (allowManageSignature trong UserDetail/DigiSignUserCard/Header) có sẵn ở cả hai nhánh.

**Khác nhau ở đâu:**

Xem V8, N10, N11, N13. Tóm tắt: cả 3 chức năng là PL-only; xung đột văn bản chỉ ở import của digi-sign-account.service.ts; các lỗi ngầm N10/N11/N13 đến từ chính các commit PL-only này.

**Ví dụ:**

Xem V8, N10, N11, N13.

**Ảnh hưởng khi lấy bên nào:**

Bỏ T1 khi gộp: Phú Long mất 3 sửa lỗi. Mang T1 nguyên văn: mang theo N10, N11, N13.

**Đề xuất:**

Mang T1 sang kèm 3 sửa: (1) import theo origin/v3.0.2; (2) hoàn tác `.length` (N11) và xử lý dữ liệu active (N10); (3) thêm kiểm tra chủ sở hữu (N13). Rủi ro: Cao.

**Task / Bug bên V4.PL.0:**
- 112014: Phú Long - UAT - Không thiết lập được chữ ký nội bộ
- 116794: [PL - RFA] Lỗi không hiển thị chữ ký trong popup ký số
- (không số): [PL - RFA] Lỗi không upload được ảnh chữ ký

**Task / Bug bên v3.0.2:**


**Đính chính so với báo cáo trước:**

Báo cáo T1 đúng về phạm vi (core-lib, backend-core) và tiền điều kiện `users.allowManageSignature=true`. Đính chính: 'script set active:true cho INTERNAL cũ (QĐ 2)' chưa tồn tại trong repo, chỉ là đề xuất; 112014 còn có thay đổi `.length` (N11) mà dòng T1 không nhắc; commit ảnh chữ ký không có số task.

**Chưa xác minh:**

Số task của commit 8700958 không có trong thông điệp commit.

### T2 — Trạng thái tùy chỉnh song ngữ customStatusEn (116217, 116469)

- **Rủi ro:** TB
- **Repo / file:** 01.libs/01.rfa/src/commons/constants/index.tsx:frontend-rfa; 01.libs/01.rfa/src/pages/08.workflow-config/05.StepJumpSetting.tsx:frontend-rfa; 01.libs/01.rfa/src/pages/08.workflow-config/13.StepJumpRule/StepJumpRuleDetail.tsx:frontend-rfa; libs/rfa/src/services/workflow/workflow.service.ts:backend-rfa; libs/rfa/src/entities/request/request.entity.ts:backend-rfa

**origin/V4.PL.0 làm gì:**

BE c23673b (sonni 2026-10-15, 25 file, +198/-65): RequestEntity.customStatusEn (request.entity.ts:132), validation Joi (request.validation.ts:35,118), IJsonWorkflowConfig.ts:43,51, WorkflowConfig.ts:123,136, WorkflowStepConfig.ts:191; workflow.service.ts updateStepJump trả status/statusEn/nextStatusEn (dòng 339-350, 619-661); ghi customStatusEn ở approve/reject/return/skip/cancel/revoke/start/request-to-change (xem N2); select list report 4 service. FE 9a206231 (38 file): getCustomStatusText ở constants/index.tsx:701-709; ~25 màn dùng (RFADetail 2 chỗ, ModalTitle, RFAList:1114, ExportExcelButton:164/289, ArisingTypeReport:268/417, FaControlSheet:194/265...); UI cấu hình: StepJumpSetting.tsx (+33), StepJumpRuleDetail.tsx:315 và Form.Item name='customStatusEn' dòng 638, WorkflowTemplateDetail.tsx:124/372, GeneralTab.tsx (+11); env phulongsit/.env.development. Bug 116469 (6de580f5 longh 2026-10-20): RFATodoList.tsx thêm 1 dòng (màn danh sách chưa hiển thị trạng thái custom).

**origin/v3.0.2 làm gì:**

origin/v3.0.2 không có tính năng; chỉ có projection customStatusEn ở BE hand-over.service.ts:433. Có thêm nhiều điểm hiển thị/ghi customStatus mới chưa song ngữ (liệt kê ở N2).

**Khác nhau ở đâu:**

V4.PL.0: Request có thêm trường customStatusEn; origin/v3.0.2: không có trường này ở các luồng workflow. Điều kiện hiển thị: EN và có customStatusEn thì dùng EN, ngược lại customStatus.

**Ví dụ:**

customStatus='Đang kiểm tra', customStatusEn='Checking'. Ngôn ngữ en: V4.PL.0 hiện 'Checking'; nếu customStatusEn rỗng thì hiện 'Đang kiểm tra'. origin/v3.0.2: luôn 'Đang kiểm tra'.

**Ảnh hưởng khi lấy bên nào:**

Lấy cả hai (phải mang trọn bộ FE+BE của 116217) và vá thêm các điểm của v3.0.2 theo N2 (ít nhất 6 điểm BE, 5 điểm FE; báo cáo QĐ 12 ghi 4+ chỗ).

**Đề xuất:**

Merge giữ toàn bộ code 116217 + vá N2. Thêm kiểm thử: bật EN, chạy từng hành động (approve/reject/return/skip/keep-decision/requestToChange/cancel/returnToRequester) kiểm tra customStatusEn.

**Task / Bug bên V4.PL.0:**
- 116217: Trạng thái tùy chỉnh sau chuyển bước - Hỗ trợ song ngữ VI/EN
- 116469: [PL - RFA] Lỗi màn danh sách không hiển thị trạng thái custom

**Task / Bug bên v3.0.2:**
- Không có (chỉ 114058 thêm projection customStatusEn ở bàn giao)

**Đính chính so với báo cáo trước:**

Có. Báo cáo ghi 'cần vá thêm 4+ chỗ v3.0.2 mới (QĐ 12)': thực tế BE 6 + FE 5 điểm (xem N2). Dòng bảng T2 ghi repo backend-rfa, frontend-rfa: đúng; thiếu việc không đụng core/admin (không có commit 116217/116469 ở frontend-core, backend-core*, frontend-admin).

### T3 — Phần BE của tính năng chọn mẫu tự xuất theo bước (exportTemplates)

- **Rủi ro:** Cao
- **Repo / file:** libs/rfa/src/services/workflow/workflow.service.ts:backend-rfa; libs/rfa/src/services/workflow/workflow-approve.service.ts:backend-rfa; libs/rfa/src/services/workflow-permission/01.core/01.json/01.IJsonWorkflowConfig.ts:backend-rfa; libs/rfa/src/services/workflow-permission/01.core/02.class-object/02.WorkflowStepConfig.ts:backend-rfa

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0 (Task 116210, commit 0c49317 sonni 2026-10-16, PR 36710):
- Tính năng: ở cấu hình bước quy trình, khách tick cờ autoAddFileExportEformWhenApproval và chọn nhiều mẫu trong dropdown 'Mẫu xuất' (exportTemplates) - mẫu lấy từ Biểu mẫu xuất thông tin của loại phiếu. Khi bước đó được duyệt, hệ thống xuất eForm theo đúng các mẫu đã chọn và đính vào tài liệu chính.
- Mã BE: IJsonWorkflowConfig.ts:400-401 và WorkflowStepConfig.ts:521-522, :639 (field exportTemplates); workflow-approve.service.ts:707-708 và :725 truyền danh sách vào workflow.service.ts:1406 handleAutoAddFile(requestData, exportTemplates); vòng xuất ở :1507; khổ theo `folderServerRelativeUrl.includes('portrait')` :1514.
- Validation Joi/zod loại phiếu không đổi (request-type.validation.ts:26,113 exportTemplates đã có từ trước).

**origin/v3.0.2 làm gì:**

origin/v3.0.2 không có trường exportTemplates trên bước (grep trong workflow-permission = rỗng). Tính năng tương ứng cũ: tự xuất theo loại phiếu - workflow.service.ts:1429-1451 (handleGetExportTemplates lọc requestType.exportTemplates theo khổ dọc + exportConfigs), gọi bởi workflow-approve.service.ts:742 và :778 khi bước bật autoAddFileExportEformWhenApproval. Cấu hình duy nhất cần có: cờ autoAddFileExportEformWhenApproval của bước (01.IJsonWorkflowConfig.ts:384).

**Khác nhau ở đâu:**

Xem N1: origin/V4.PL.0 chọn mẫu theo từng bước (rỗng = không xuất), origin/v3.0.2 theo loại phiếu (tất cả mẫu dọc + exportConfigs). origin/V4.PL.0 thêm field cấu hình exportTemplates vào JSON/class của bước; origin/v3.0.2 không có nên dữ liệu cấu hình sẽ bị bỏ khi class WorkflowStepConfig của origin/v3.0.2 chuyển JSON -> object (field lạ không được gán).

**Ví dụ:**

Bước 2 'Giám đốc duyệt' tick autoAddFileExportEformWhenApproval và chọn mẫu 'To-trinh.docx' (landscape).
- origin/V4.PL.0: duyệt bước 2 => xuất đúng 'To-trinh.docx' khổ ngang.
- origin/v3.0.2: duyệt bước 2 => xuất mọi mẫu dọc của loại phiếu (có thể không có 'To-trinh.docx' vì khổ ngang).

**Ảnh hưởng khi lấy bên nào:**

Cần setting: cờ autoAddFileExportEformWhenApproval trên bước + chọn exportTemplates trên bước (FE rfa phải có dropdown, xem phần FE). Nếu không merge field exportTemplates vào WorkflowStepConfig thì cấu hình đã lưu không có tác dụng và không xuất được mẫu khổ ngang.

**Đề xuất:**

Merge cả 4 file cùng nhau (2 file type + workflow.service + workflow-approve.service); thêm fallback như N1 để khách cũ không đổi. Đồng bộ với FE rfa (cùng task 116210) rồi kiểm tra bước có/không chọn mẫu.

**Task / Bug bên V4.PL.0:**
- 116210: [RFA - Phú Long] Tự động thêm file export eForm khi duyệt - Chọn mẫu xuất

**Task / Bug bên v3.0.2:**
- 99898: Tự động đẩy mẫu xuất tờ trình vào tài liệu chính (nền cũ)

**Đính chính so với báo cáo trước:**

Không về nội dung (báo cáo đúng 'đổi hành vi mặc định, xem R1'). Bổ sung: cần setting gồm cả cờ autoAddFileExportEformWhenApproval lẫn exportTemplates; tính năng thuộc BE+FE đúng như báo cáo.

**Chưa xác minh:**

Phần FE (dropdown) xem file chi tiết FE, không kiểm lại ở đây.

### T4 — Watermark lấy theo bước cấu hình, chữ ký nhiều người, khổ ngang A4, bước Bảo lưu (xuất tờ trình) - phần BE

- **Rủi ro:** TB
- **Repo / file:** libs/rfa/src/services/request/request.service.ts:backend-rfa; libs/rfa/src/services/workflow-permission/01.core/01.json/01.IJsonWorkflowConfig.ts:backend-rfa; libs/rfa/src/services/workflow-permission/01.core/02.class-object/02.WorkflowStepConfig.ts:backend-rfa

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0, request.service.ts (đều ở hàm sinh footer/watermark và xuất tờ trình):
(1) Watermark theo bước (Task 116209, d4286f1 thetv 2026-10-15; Task 116833, e176af1 sonni 2026-10-27): parseFooterTemplate :4786; :4834 `const watermarkStep = lastConfig?.steps?.find((step) => step.isWatermarkApproverStep)`; nếu bước đó đã có task APPROVED thì [rfa_final_approver] = tên người duyệt ở round mới nhất tại bước (uniq, nối ', '), :4836-4850 [rfa_approved_date/time] = thời điểm duyệt muộn nhất của bước đó (116833); không có thì giữ logic cũ (người ở bước cuối, request.approvalDate) :4853. Cờ isWatermarkApproverStep: IJsonWorkflowConfig.ts:398, WorkflowStepConfig.ts:519, :638 (mỗi quy trình chỉ 1 bước).
(2) Chữ ký nhiều người (cbf715f, d5bbea7, aad1b5e thetv 2026-10-15; PR 36675): request.service.ts:4210-4230 khi bước (uuid != 'requester') có >1 chữ ký => mỗi người một khối (ảnh - họ tên - thời gian) xếp dọc theo thời gian duyệt vào htmlByUuid[`${uuid}_sign`], đồng thời xóa `${uuid}_completedBy`/`_completedDate`.
(3) Khổ ngang A4 (7197735, e688ffa thetv 2026-08-25): :3361-3362 hằng A4_LANDSCAPE_WIDTH_MM=297/HEIGHT=210; :3684 và :3737 `if (layout === 'landscape') body.append('pageWidth', ...); body.append('pageHeight', ...)` khi gọi API tạo PDF.
(4) Bảo lưu (9fb3745, f30db86, 91eb97f thetv 2026-09-03): :3993 getKeepDecisionAction, lấy lượt bảo lưu gần nhất của mỗi bước vào result[`${uuid}_completedBy/_completedDate/_noteApprove/_approverJobTitle`]; :4124 thêm TaskOutcome.DECISION_KEPT vào bộ lọc outcome lấy chữ ký.

**origin/v3.0.2 làm gì:**

origin/v3.0.2, request.service.ts:
- parseFooterTemplate :5042: [rfa_final_approver] chỉ lấy theo bước cuối (lastStepConfig.approver, :5076 approverFinal) và [rfa_approved_date] luôn `dayjs(request.approvalDate)` (:5112); KHÔNG có isWatermarkApproverStep (grep = rỗng).
- Chữ ký: dòng ~4470-4495 mỗi uuid một khối `<div style="display:inline-block">` chỉ có ảnh (:4489), không họ tên/thời gian, không tách riêng nhiều người.
- Không có tham số pageWidth/pageHeight (grep pageWidth trong libs/jobs = rỗng) => khổ ngang không ép A4 ngang khi tạo PDF.
- Không có DECISION_KEPT/getKeepDecisionAction trong request.service.ts.

**Khác nhau ở đâu:**

origin/V4.PL.0 có 4 cải tiến xuất tờ trình mà origin/v3.0.2 hoàn toàn không có (isWatermarkApproverStep, khối chữ ký nhiều người, ép A4 ngang 297x210, hiển thị người bảo lưu). Điều kiện kích hoạt: (1) chỉ khi quy trình có bước tick isWatermarkApproverStep, (2) khi một bước có >1 chữ ký, (3) khi layout='landscape', (4) khi bước có KEEP_DECISION.

**Ví dụ:**

Quy trình có 3 bước, bước 2 tick isWatermarkApproverStep, bước 3 (cuối) do giám đốc duyệt; watermark có [rfa_final_approver].
- origin/V4.PL.0: ghi tên người duyệt bước 2 (vd 'Trần B') và ngày giờ duyệt bước 2.
- origin/v3.0.2: ghi tên người ở bước 3 (vd 'Nguyễn C') và request.approvalDate.
Bước 2 có 2 người ký: origin/V4.PL.0 in 2 khối (ảnh, tên, 'DD/MM/YYYY HH:mm') xếp dọc; origin/v3.0.2 in 2 ảnh ký cạnh nhau, không tên/giờ.

**Ảnh hưởng khi lấy bên nào:**

Cần setting: cờ isWatermarkApproverStep trên bước (FE bước quy trình phải có checkbox) và template xuất có field `${uuid}_sign`. Không merge thì Phú Long mất các yêu cầu 116209/116833 và xuất ngang bị lệch khổ. Request.service.ts của hai nhánh chênh nhau hàng nghìn dòng (v3.0.2 dòng 3883-5499 so với PL 3558-5264) nên conflict lớn.

**Đề xuất:**

Merge tay từng chức năng vào request.service.ts của origin/v3.0.2 (4 nhóm thay đổi độc lập, mỗi nhóm một commit để dễ cherry-pick: 116209+116833, nhiều chữ ký, landscape, bảo lưu) kèm 2 file kiểu cấu hình bước. Kiểm tra bằng xuất thử một tờ trình khổ ngang có bước nhiều người ký.

**Task / Bug bên V4.PL.0:**
- 116209: [RFA - PL] Watermark xuất tờ trình - Lấy người phê duyệt theo bước được cấu hình
- 116833: PL_RFA Lấy thời gian phê duyệt theo bước cấu hình
- [RFA - PL] Xuất thông tin tờ trình - Hiển thị chữ ký khi một bước có nhiều người duyệt (không số, PR 36675)
- [RFA] Lỗi file xuất thông tin khi in ra không đúng khổ ngang A4 (không số)
- PL_Bổ sung hiển thị thông tin ký duyệt ở các bước có nút Bảo lưu khi xuất thông tin tờ trình (không số)

**Task / Bug bên v3.0.2:**


**Đính chính so với báo cáo trước:**

Báo cáo đúng về nội dung nhưng thiếu: số task 116209 (watermark người duyệt), 116833 (thời gian duyệt) và tên cờ chỉ là isWatermarkApproverStep; 'bảo lưu' và 'landscape A4' là các commit riêng (tháng 8-9) không phải 116209/116833; chữ ký nhiều người không có số task. Báo cáo xếp T4 chung 'BE + FE rfa' - phần BE đủ 4 nhóm như trên.

**Phát hiện mới (git không báo):**

Bước cuối (chữ ký cuối) chữ ký nhiều người chỉ áp dụng khi uuid khác 'requester'; điều kiện items.length > 1 nghĩa là bước chỉ có 1 chữ ký thì giữ khối cũ (không hiện tên/giờ) - hành vi không đồng nhất.

**Chưa xác minh:**

Chưa xác minh phía FE và việc template xuất đã có merge field cho `_sign` mới ở môi trường Phú Long.

### T5 — In lịch sử phê duyệt ẩn bước (hideStepWhenPrintApprovalHistory) - phần BE

- **Rủi ro:** Thấp
- **Repo / file:** libs/rfa/src/services/request/request.service.ts:backend-rfa; libs/rfa/src/services/integration/integration.service.ts:backend-rfa; libs/rfa/src/services/workflow-permission/01.core/01.json/01.IJsonWorkflowConfig.ts:backend-rfa; libs/rfa/src/services/workflow-permission/01.core/02.class-object/02.WorkflowStepConfig.ts:backend-rfa

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0, commit d7efb2f thetv 2026-09-22 'PL_Update chức năng in lịch sử phê duyệt - không hiển thị các bước của Chuyên viên' (không số task):
- Cờ mới hideStepWhenPrintApprovalHistory: IJsonWorkflowConfig.ts:362, WorkflowStepConfig.ts:481 và :604 (gán) và :779 (xuất JSON).
- request.service.ts:7093 getExportDigitalSignedPage: `activeStep = workflow.steps.filter(st => !st.disabledExportDigitalSignedPage && !st.hideStepWhenPrintApprovalHistory)` (bỏ bước ẩn khỏi trang ký số xuất ra).
- request.service.ts:7373 getWorkflowHistoryTemplate: hàm con isStepHiddenFromApprovalHistory (tra step theo uuid trong request.workflow.config) và lọc task ẩn ở bảng lịch sử.
- integration.service.ts:243 getWorkflowHistoryTemplate (bản gửi DMS): cùng hàm con, lọc ở nhánh simpleHistory và nhánh đầy đủ (`wfTasks.docs.filter(!isStepHiddenFromApprovalHistory)`).

**origin/v3.0.2 làm gì:**

origin/v3.0.2: không có cờ hideStepWhenPrintApprovalHistory (grep = rỗng). request.service.ts:7333 `activeStep = workflow.steps.filter((st) => !st.disabledExportDigitalSignedPage)`; request.service.ts:7571 getWorkflowHistoryTemplate và integration.service.ts:227 getWorkflowHistoryTemplate (lần sửa gần nhất 9ca9a65) in toàn bộ task, không lọc bước theo cờ nào.

**Khác nhau ở đâu:**

origin/V4.PL.0 cho ẩn từng bước khỏi (1) trang ký số xuất, (2) bảng lịch sử phê duyệt in, (3) lịch sử gửi DMS - qua cờ trên bước; origin/v3.0.2 chỉ có disabledExportDigitalSignedPage (ảnh hưởng trang ký số) chứ không ảnh hưởng bảng lịch sử.

**Ví dụ:**

Quy trình 3 bước, bước 1 'Chuyên viên' tick hideStepWhenPrintApprovalHistory.
- origin/V4.PL.0: bảng lịch sử in chỉ còn bước 2, 3; trang ký số không có bước 1; lịch sử đẩy DMS cũng ẩn bước 1.
- origin/v3.0.2: in cả 3 bước (cờ không tồn tại).

**Ảnh hưởng khi lấy bên nào:**

Cần cấu hình cờ trên bước (FE bước quy trình có checkbox, xem phần FE). Không merge thì mất yêu cầu ẩn bước Chuyên viên của Phú Long; merge thiếu integration.service.ts thì bản in trong RFA ẩn nhưng bản đẩy DMS vẫn đủ bước (lệch nhau).

**Đề xuất:**

Merge cả 4 file cùng nhau, đặc biệt cả integration.service.ts (copy lọc 2 chỗ) và request.service.ts (7093 + 7373). Kiểm thử: in lịch sử có/không simpleHistory và xuất DMS.

**Task / Bug bên V4.PL.0:**
- Không có số: PL_Update chức năng in lịch sử phê duyệt - không hiển thị các bước của Chuyên viên (d7efb2f)

**Task / Bug bên v3.0.2:**


**Đính chính so với báo cáo trước:**

Không. Báo cáo ghi '(không số)' và 'cờ trên bước' đều đúng; bổ sung thêm ba vị trí áp dụng cụ thể (request.service.ts hai nơi, integration.service.ts một nơi) và rằng nó ảnh hưởng cả luồng đẩy DMS.

### T6 — eForm giá trị mặc định theo bước (defaultValueInstep) và reset field theo toStepUuid (115118) - phần FE + core

- **Rủi ro:** TB
- **Repo / file:** src/components/form-generator/FormGenerator.tsx:frontend-core; src/components/form-generator/field-config/01.field-base.ts:frontend-core; 01.libs/01.rfa/src/pages/01.rfa/01.rfa-detail/00.RFADetail.tsx:frontend-rfa; 01.libs/01.rfa/src/pages/01.rfa/01.rfa-detail/03.rfa-detail-parts/05.FormGenerators.tsx:frontend-rfa; 01.libs/01.rfa/src/pages/01.rfa/03.rfa-mobile-detail/00.RFAMobileDetail.tsx:frontend-rfa; libs/rfa/src/services/workflow/workflow.service.ts:backend-rfa

**origin/V4.PL.0 làm gì:**

Task 115118 (tienpt, 2026-09-23/24; 'Tự động điền Ngày nhận khi Phòng HC mở phiếu xử lý'). core origin/V4.PL.0 (2d2642c/3f19b41): FormGenerator.tsx thêm FormGeneratorRef.setDefaultValueIfEmpty (dòng 101, 216-269, 360-362): chỉ điền field đang trống + đang hiển thị + đúng bước (f.config.defaultValueInstep {from:'value'|'expression', value}, dòng 234-267, so khớp toStepUuid với dataStore.curStepUuid); field-base.ts:78-97 thêm defaultValueInstep, toStepUuid, resetOnStepReturn, auditFieldHistory; validate.ts sửa customValidator EXPRESSION dùng value live; package.json @ngo/core 2.4.20. FE rfa (commit đầu e1d6c4f7; bản cuối sau 8f77bf43/7409ebfa đã bỏ phần giờ server): 05.FormGenerators.tsx:102 (khai báo) và :245 (setMainFormDefaultValueIfEmpty), RFADetail.tsx:1654-1659 (sau khi nạp phiếu đã có curEform gọi setMainFormDefaultValueIfEmpty trong setTimeout; else dòng 1662 vẫn setMainFormDefaultValues), RFAMobileDetail.tsx:1002. BE 2725e31 (cùng task): workflow.service.ts resetMarkedFieldsForRequest dòng 1825 (reset field có toStepUuid); gọi ở updateStepJump:369 khi nhảy lùi (nextStep.stepWorkflow < currentStep.stepWorkflow, targetStepOrdinal), workflow-start.service.ts:331 (startWorkflow, unconditional) và :877 (restartWorkflow, unconditional), workflow-request-to-change.service.ts:182; e-form.controller.ts ghi log auditFieldHistory.

**origin/v3.0.2 làm gì:**

origin/v3.0.2: không có defaultValueInstep/setDefaultValueIfEmpty/resetMarkedFieldsForRequest ở core, FE hay BE (grep rỗng); RFADetail.tsx của v3.0.2 vẫn chỉ có setMainFormDefaultValues (dòng 606, 829, 1738); v3.0.2 có thay đổi liên quan đến nhảy bước: updateStepJump nhánh STEP_JUMP_RETURN_REQUESTER (workflow.service.ts:304-312, Bug 115859) và jumpStepOnRequestToChange (workflow-request-to-change.service.ts:503-629, Bug 115890).

**Khác nhau ở đâu:**

Chức năng chỉ có ở origin/V4.PL.0 nhưng điểm reset BE nằm ở những hàm mà origin/v3.0.2 đã thêm nhánh nhảy bước mới: nhánh returnToRequester (workflow.service.ts v3.0.2:304) return trước đoạn reset ở dòng 355-374 của origin/V4.PL.0; jumpStepOnRequestToChange của origin/v3.0.2 không gọi reset.

**Ví dụ:**

Form Đề nghị đi công tác, field 'Ngày nhận' có defaultValueInstep, toStepUuid=bước Phòng HC. Mở phiếu ở bước HC chưa có giá trị -> tự điền (không lưu DB đến khi bấm Lưu). Trả về Người tạo (rule v3.0.2) rồi Người tạo sửa: field vẫn giữ giá trị cũ cho đến khi Trình lại (startWorkflow reset unconditional).

**Ảnh hưởng khi lấy bên nào:**

Phải mang cả core (2.4.20), FE, BE cùng lúc, nếu thiếu một repo thì lỗi runtime `eFormRef.current?.setDefaultValueIfEmpty is not a function`. Cấu hình eFormSettings (defaultValueInstep/toStepUuid) là dữ liệu của template Phú Long, không nằm trong code.

**Đề xuất:**

Merge nguyên bộ. Sau merge vá BE: gọi resetMarkedFieldsForRequest trong nhánh returnToRequester của updateStepJump và trong jumpStepOnRequestToChange khi nhảy lùi. Kiểm thử trên template có toStepUuid.

**Task / Bug bên V4.PL.0:**
- 115118: Tự động điền Ngày nhận khi Phòng HC mở phiếu xử lý (FE e1d6c4f7, core 2d2642c, BE 2725e31)

**Task / Bug bên v3.0.2:**
- 115859 (returnToRequester), 115890 (jump khi requestToChange) là các điểm liên quan nhưng không thuộc 115118

**Đính chính so với báo cáo trước:**

Có. (1) Báo cáo mô tả 'reset field theo toStepUuid' thuộc 'core+BE+FE': đúng, nhưng FE cuối cùng không còn getServerTime/setServerNow (bản đầu e1d6c4f7 có, bị bỏ ở 8f77bf43); đọc plan sẽ hiểu sai. (2) Thiếu: v3.0.2 đã thêm các nhánh nhảy bước không đi qua điểm reset của PL (phát hiện mới).

**Phát hiện mới (git không báo):**

Nhánh returnToRequester (v3.0.2 workflow.service.ts:304-312) và jumpStepOnRequestToChange (v3.0.2 workflow-request-to-change.service.ts:503) là đường nhảy bước mới không gọi resetMarkedFieldsForRequest của origin/V4.PL.0 -> git merge sạch nhưng reset 'Ngày nhận' khi nhảy lùi theo các đường này bị bỏ qua (được che một phần bởi reset khi Trình lại).

**Chưa xác minh:**

Chưa xác minh jumpStepOnRequestToChange sau merge có còn nhận khối reset dòng 172-188 của origin/V4.PL.0 (biến stepJumUuid có thể đã bị đổi tên ở origin/v3.0.2: jumpTargetStepUuid).

### T7 — Thông báo người đã/đang duyệt khi Từ chối (alertApprovedInAllStepsRejected) - phần BE

- **Rủi ro:** Thấp
- **Repo / file:** libs/rfa/src/services/workflow/workflow-sendemail.service.ts:backend-rfa; libs/rfa/src/services/workflow-permission/01.core/02.class-object/01.WorkflowConfig.ts:backend-rfa; libs/rfa/src/consts/index.ts:backend-rfa

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0, commit 6f6eae3 thetv 2026-10-06 'PL - Bổ sung cấu hình gửi thông báo cho người phê duyệt đã và đang xử lý khi tờ trình bị Từ chối' (không số task; plan .plans/PL_thong-bao-nguoi-phe-duyet-da-xu-ly-khi-tu-choi.md):
- Cấu hình: `notification.alertApprovedInAllStepsRejected` (01.WorkflowConfig.ts:42) cạnh allowNotifyPeopleOrGroupRejected (:39). FE thiết lập: frontend-rfa 02.WorkflowTemplateDetail.tsx (checkbox alertApprovedInAllStepsRejected).
- Enum email mới EmailTemplate.TASK_REJECT_PREVIOUS_APPROVERS (consts/index.ts:905).
- workflow-sendemail.service.ts:486-521 trong sendMailAfterWfAction nhánh finalStatus: nếu `action==='reject' && settingNotification.allowNotifyPeopleOrGroupRejected && settingNotification.alertApprovedInAllStepsRejected` => getRejectPreviousApprovers (:1114) rồi, sau khi gửi mail TASK_REJECT thường (:497-503), gọi emailService.sendEmailWorkflow(TASK_REJECT_PREVIOUS_APPROVERS, ..., previousApprovers.emails, loginNames, rejectNote, undefined, task, task.attachments) (:505-518). Mọi lỗi đều try/catch riêng nên không làm hỏng mail TASK_REJECT.
- getRejectPreviousApprovers (:1114-1165): lấy task cùng request/round, step <= bước bị từ chối, trạng thái COMPLETED/IN_PROGRESS; bỏ outcome REMOVED/SKIPPED/CANCELED/AUTO_CANCELED/SUPPORT_SUBMITTED/OPINION_SUBMITTED; task IN_PROGRESS/REJECTED lấy approver (gồm cả group), task đã xong lấy completedBy; loại người vừa từ chối; gộp theo user id.

**origin/v3.0.2 làm gì:**

origin/v3.0.2: không có alertApprovedInAllStepsRejected, TASK_REJECT_PREVIOUS_APPROVERS, getRejectPreviousApprovers (grep = rỗng). Chỉ có allowNotifyPeopleOrGroupRejected (01.WorkflowConfig.ts:43) và khối cho phép gửi tới người tùy chọn khi Reject ở workflow-sendemail.service.ts:1379 (withPeopleOrGroupRejected, approversOfFollowingStepsRejected). Mail Từ chối chỉ tới danh sách cấu hình sẵn.

**Khác nhau ở đâu:**

origin/V4.PL.0 thêm một mail riêng (template khác) tới toàn bộ người đã/đang duyệt (đến bước bị từ chối) khi bật cờ; origin/v3.0.2 không có. Điều kiện: cần đồng thời allowNotifyPeopleOrGroupRejected=true và alertApprovedInAllStepsRejected=true.

**Ví dụ:**

Phiếu 3 bước: A duyệt bước 1, B duyệt bước 2, C đang ở bước 3 và Từ chối.
- origin/V4.PL.0 (cờ bật): A và B nhận mail 'TASK_REJECT_PREVIOUS_APPROVERS' kèm ghi chú từ chối (C bị loại), cộng mail TASK_REJECT thường.
- origin/v3.0.2: A, B không nhận mail (trừ khi được liệt kê trong withPeopleOrGroupRejected).

**Ảnh hưởng khi lấy bên nào:**

Cần setting: (1) tick 'Cho phép thông báo người/nhóm khi từ chối' + 'thông báo người đã duyệt ở mọi bước' trong cấu hình thông báo của quy trình (FE rfa WorkflowTemplateDetail), (2) email template có code TASK_REJECT_PREVIOUS_APPROVERS trong collection WorkflowEmail của DB (plan ghi 'đã có sẵn trong DB'; không có seed trong repo - thiếu template => sendEmailWorkflow throw, bị catch và chỉ ghi log).

**Đề xuất:**

Merge cả consts (enum), WorkflowConfig (field), workflow-sendemail.service.ts (khối :486-521 + hàm :1114) và vá cờ DISABLE_SEND_MAIL_BY_LOGIN_NAME như N9. Kiểm tra template trong DB môi trường Phú Long.

**Task / Bug bên V4.PL.0:**
- Không có số: PL - Thông báo người phê duyệt đã và đang xử lý khi tờ trình bị Từ chối (commit 6f6eae3; README docs-sync 0a0cde0, PR 36387)

**Task / Bug bên v3.0.2:**


**Đính chính so với báo cáo trước:**

Không về nội dung. Bổ sung: điều kiện cần cả allowNotifyPeopleOrGroupRejected; template KHÔNG có seed trong repo (do DB); và lỗi dùng loginName fallback ở N9.

**Phát hiện mới (git không báo):**

Vì file workflow-sendemail.service.ts bị sửa ở cả hai nhánh (cờ DISABLE_SEND_MAIL_BY_LOGIN_NAME bên origin/v3.0.2, getRejectPreviousApprovers bên origin/V4.PL.0) nên conflict nhiều chỗ; xem N9.

**Chưa xác minh:**

Chưa xác minh nội dung template TASK_REJECT_PREVIOUS_APPROVERS trên DB.

### T8 — Ẩn người duyệt/bước không có task trong sơ đồ quy trình (115777)

- **Rủi ro:** Thấp
- **Repo / file:** 01.libs/01.rfa/src/pages/09.workflow-stage/99.WorkflowStage.tsx:frontend-rfa

**origin/V4.PL.0 làm gì:**

Commit 12c9fbed (tienpt 2026-10-06, 'task 115777', chỉ file 99.WorkflowStage.tsx): thêm import RfaStatus; dòng 729-743 tính `isCurrentRound` và mảng hiddenFlags cho từng bước: ẩn nếu (step.hide và mọi task DRAFT) hoặc hiddenInProgress (hideApproverStep, có task đã tạo ở bước sau cùng vòng, và bước này chưa có task) hoặc hiddenApproved (vòng hiện tại, request.status===Approved, hideApproverStep, bước chưa có task); dòng 760 `showStepArrow = hiddenFlags.slice(index+1).some(h => !h)`; dòng 763 `hidden = hiddenFlags[index]`. Chế độ danh sách task dòng 1455-1463: hidden = hiddenInProgress || hiddenApproved (`!task.isTaskCreated && curStep?.hideApproverStep && request.status === RfaStatus.Approved`).

**origin/v3.0.2 làm gì:**

origin/v3.0.2 không đổi file này so với merge-base (git log merge-base..origin/v3.0.2 rỗng): dòng 747-755 ẩn chỉ khi hideApproverStep và có task đã tạo ở bước sau; dòng 1447-1451 tương tự; mũi tên dòng ~740 `index + 1 < listItemRender.length`. Chỉ khác là file có props draftRoundRender/isDraftRound (dòng 81-82) từ merge-base.

**Khác nhau ở đâu:**

V4.PL.0: ẩn thêm bước chưa có task khi phiếu đã Phê duyệt (vòng hiện tại), và tính mũi tên theo bước còn hiển thị phía sau. origin/v3.0.2: chỉ ẩn khi có task ở bước sau (khi chưa duyệt xong), phiếu Approved bước chưa có task vẫn hiện.

**Ví dụ:**

Quy trình 3 bước, bước 2 hideApproverStep, tự bỏ qua nên không có task; phiếu Approved. V4.PL.0: bước 2 ẩn, mũi tên bước 1->3 đúng. v3.0.2: nếu bước 3 có task thì cũng ẩn (đúng) nhưng khi bước 2 là bước cuối và không có task ở bước sau thì vẫn hiện.

**Ảnh hưởng khi lấy bên nào:**

Merge sạch (v3.0.2 không đổi). Phía v3.0.2 tự nhận hành vi mới (hiển thị khác cho các khách hàng có bật hideApproverStep).

**Đề xuất:**

Lấy origin/V4.PL.0 nguyên file; thông báo thay đổi cho khách hàng dùng hideApproverStep. Test với vòng nháp isDraftRound (hiddenFlags dùng roundIdx).

**Task / Bug bên V4.PL.0:**
- 115777: Ẩn người duyệt/bước không có task (12c9fbed)

**Task / Bug bên v3.0.2:**
- Không có

**Đính chính so với báo cáo trước:**

Không (báo cáo ghi 'Rủi ro –'; đúng, tăng thêm số dòng và hành vi Approved).

### T9 — Ẩn tab 'Thiết lập chung' của quy trình (111625, AppSetting HIDE_WORKFLOW_GENERAL_TAB)

- **Rủi ro:** TB
- **Repo / file:** 01.libs/01.rfa/src/pages/06.setting/02.workflow/02.WorkflowTemplateDetail.tsx:frontend-rfa; 01.libs/01.rfa/src/commons/constants/index.tsx:frontend-rfa; 01.libs/01.rfa/src/pages/06.setting/02.workflow/03.GeneralTab.tsx:frontend-rfa

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0: commit 7e7846be (hadh 2026-06-17, Task 111625 'AFT - RFA - Ẩn tab Thiết lập chung ở màn hình Thiết lập quy trình', merge c28c3c3e): enum AppSettingCodeRFA.HIDE_WORKFLOW_GENERAL_TAB (constants/index.tsx:1216); WorkflowTemplateDetail.tsx dòng 105 `hideGeneralTab = settings.getSettingAsBoolean(...)`, dòng 114 tab mặc định `!itemSettingInput && !hideGeneralTab ? 'General' : 'Flow'`, dòng 155-161 không nạp categories khi ẩn, dòng 252 deps, dòng 770 và 796 (bộ chọn tab), dòng 1534-1538 không render TabPane 'General'.

**origin/v3.0.2 làm gì:**

origin/v3.0.2 không có HIDE_WORKFLOW_GENERAL_TAB/hideGeneralTab (grep rỗng). Tab General luôn có (dòng 126-128 `setCurrentTab('General')`, GeneralTab dòng 1707); thêm banner lỗi showDetailFieldError (dòng 113, 1680) nằm trong tab General và validation danh sách lỗi (listErrorFields) viết lại trong handleOk.

**Khác nhau ở đâu:**

Phía PL cho ẩn tab bằng AppSetting (mặc định false = vẫn hiện). Phía v3.0.2 handleOk bắt buộc kiểm tra các field General và báo lỗi trong tab General.

**Ví dụ:**

AppSetting HIDE_WORKFLOW_GENERAL_TAB=true: PL không hiện tab General, tạo quy trình mới vào thẳng Flow. Sau merge với v3.0.2: nếu General có field bắt buộc (category) thì handleOk có thể chặn lưu mà không hiển thị tab chứa lỗi.

**Ảnh hưởng khi lấy bên nào:**

Ghép đúng được nhưng cần banner lỗi hiển thị cả khi tab General ẩn.

**Đề xuất:**

Lấy khung origin/v3.0.2 rồi gắn lại hideGeneralTab ở 7 vị trí trên (xem bảng 5.2 mục 15). Đặt banner showDetailFieldError ngoài tab General. Test với AppSetting bật/tắt.

**Task / Bug bên V4.PL.0:**
- 111625: AFT - RFA - Ẩn tab Thiết lập chung ở màn hình Thiết lập quy trình (7e7846be)

**Task / Bug bên v3.0.2:**
- Không có tương ứng; liên quan: 109944 thông báo từ chối (nhóm field trong tab General?)

**Đính chính so với báo cáo trước:**

Không về nội dung. Thiếu: dấu hiệu rủi ro validation của v3.0.2 khi tab General bị ẩn (chưa xác minh runtime).

**Chưa xác minh:**

Vị trí các checkbox thông báo (V13) nằm tab nào chưa xác minh; GeneralTab có field required hay không chưa đọc.

### T10 — Link email theo APP_LINK_BASE_URL (/open/rfa/{id})

- **Rủi ro:** TB
- **Repo / file:** libs/rfa/src/services/email/rfa-email-link.helper.ts:backend-rfa; libs/rfa/src/services/email/email.service.ts:backend-rfa; libs/rfa/src/consts/index.ts:backend-rfa; jobs/rfa-jobs/src/app/jobs/notificationNeedToHandleMail.ts:backend-rfa; jobs/rfa-jobs/src/app/jobs/overdue-mail.ts:backend-rfa

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0, Task #119011 (faeb80b longh 2026-12-14, merge 1759e89 PR 40359 2026-12-15):
- File mới rfa-email-link.helper.ts: normalizeAppLinkBaseUrl (:14-20) chỉ nhận chuỗi https:// và cắt '/' cuối; buildRfaEmailLink (:27-39): nếu có base hợp lệ => `${base}/open/rfa/${requestId}[/approve|/return]`, không thì `${appUrl}${rfaDetailPath || '?url=/rfa/rfa-detail'}/${requestId}[...]`.
- AppSetting mới APPSETTINGS_CODE.APP_LINK_BASE_URL (consts/index.ts:164).
- email.service.ts:684 đọc APP_LINK_BASE_URL; :689-691 detailHref/approveHref/returnHref; :834 link danh sách; điều kiện `if ((appUrl || appLinkBaseUrl) && (request || task))` (:685).
- Jobs: notificationNeedToHandleMail.ts:72, overdue-mail.ts:102 và :151, overdue-mail/mail/mail.service.ts đều dùng helper.

**origin/v3.0.2 làm gì:**

origin/v3.0.2: không có APP_LINK_BASE_URL hay helper. email.service.ts:701-723 dựng link thủ công `${appUrl}${rfaDetailPath}/${requestId}${activeTabSuffix}`; rfaDetailPath đã `.replace(/\/+$/, '')` (:707) để bỏ '/' thừa; có activeTabSuffix = comment ? '&activeTab=Exchange' : '' (:709, commit d0c0ac2 tienpt 2026-06-04 task 111167) và linkEcm `${appUrl}/borrow-todo` (:710-711); điều kiện `if (appUrl && (request || task))` (:705).

**Khác nhau ở đâu:**

1) origin/V4.PL.0 thêm dạng link mới `/open/rfa/{id}` (HTTPS bắt buộc) khi đặt APP_LINK_BASE_URL; origin/v3.0.2 luôn link dạng `?url=/rfa/rfa-detail/{id}`.
2) Bản của origin/V4.PL.0 viết lại cả khối dựng link bằng helper nên MẤT các tính năng của origin/v3.0.2: activeTabSuffix (&activeTab=Exchange khi là mail bình luận), bỏ '/' cuối rfaDetailPath, linkEcm borrow-todo (cần đối chiếu kỹ khi gộp).
3) Nếu chưa đặt APP_LINK_BASE_URL thì origin/V4.PL.0 giữ link cũ (không đổi hành vi).

**Ví dụ:**

APP_URL='https://eoffice.x.vn/', APP_LINK_BASE_URL='https://link.x.vn/', mail nhận phiếu id 65f...:
- origin/V4.PL.0: link = https://link.x.vn/open/rfa/65f... (và /approve, /return).
- origin/v3.0.2: https://eoffice.x.vn/?url=/rfa/rfa-detail/65f... (setting mới bị bỏ qua).
Mail bình luận: origin/v3.0.2 thêm '&activeTab=Exchange'; origin/V4.PL.0 (nếu lấy nguyên) không thêm.

**Ảnh hưởng khi lấy bên nào:**

Cần: AppSetting APP_LINK_BASE_URL (https) VÀ trang/route `/open/rfa/:id` bên FE/gateway (chưa tìm thấy route 'open' ở frontend-rfa/core/admin của hai nhánh). Nếu lấy origin/V4.PL.0 nguyên khối email.service.ts sẽ làm mất activeTab Exchange của task 111167 và linkEcm.

**Đề xuất:**

Dùng nền email.service.ts của origin/v3.0.2, thêm helper + dùng buildRfaEmailLink nhưng truyền kèm activeTabSuffix (thêm tham số) và giữ linkEcm; giữ cả 4 file job. Cần xác nhận với DevOps route /open/rfa.

**Task / Bug bên V4.PL.0:**
- 119011: support APP_LINK_BASE_URL trong link email RFA (faeb80b, PR 40359)

**Task / Bug bên v3.0.2:**
- 111167: link mail bình luận mở tab Exchange (commit d0c0ac2, activeTabSuffix)

**Đính chính so với báo cáo trước:**

Báo cáo 'HTTPS; FE phải có route đó' đúng. Thiếu: (1) viết lại khối dựng link làm mất activeTabSuffix/bỏ '/' cuối/linkEcm của origin/v3.0.2; (2) mặc định không đặt biến thì không đổi gì; (3) áp dụng cả job nhắc việc/quá hạn, không chỉ email.service.ts. Không thấy route '/open' ở FE trong 2 nhánh (chưa xác minh phía gateway).

**Phát hiện mới (git không báo):**

Gộp email.service.ts có nguy cơ làm biến mất activeTab=Exchange (task 111167) mà git merge có thể không báo conflict nếu chỉ vài dòng; cần soát lại sau merge.

**Chưa xác minh:**

Route /open/rfa/:id nằm ở đâu (FE/gateway) chưa tìm thấy trong 7 repo.

### T11 — MobileAppPromotion (task 119011): popup/banner mở app mobile

- **Rủi ro:** Thấp
- **Repo / file:** src/components/mobile-app-promotion/MobileAppPromotion.tsx:frontend-core; src/components/mobile-app-promotion/index.ts:frontend-core; src/components/mobile-app-promotion/mobile-app-promotion.utils.ts:frontend-core; src/components/index.ts:frontend-core; src/constants/index.tsx:frontend-core; src/contexts/prepare/prepare-settings.ts:frontend-core; 02.apps/01.main/src/app/App.tsx:frontend-rfa; 02.apps/01.main/src/app/misc/config.ts:frontend-rfa

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0 frontend-core: ba9258b longh 2026-12-14 (+27dd2e1 polish, 8c2ee53 xóa test, 17645e0 bump; merge 32bffa9 PR 40356, version 2.4.20): thư mục mobile-app-promotion/ mới (MobileAppPromotion.tsx 461 dòng, utils 358 dòng, index.ts 3 dòng), `export * from './mobile-app-promotion'` ở src/components/index.ts:161, I18N_NS.MOBILE_APP_PROMOTION = "mobileAppPromotion" ở src/constants/index.tsx:396, AppSettingCode MOBILE_APP_PROMOTION (prepare-settings.ts:1403) và APP_LINK_BASE_URL (1406). Component đọc setting MOBILE_APP_PROMOTION (MobileAppPromotion.tsx:81), props isMobileBuild/isOfficeAddin (dòng 61-63) hoặc coreConfig.FX_MOBILE/FX_OFFICE_ADDIN (145-147). frontend-rfa App.tsx:63-67 mount <MobileAppPromotion>; config.ts:21 FX_MOBILE = VITE_FX_MOBILE === 'YES'. frontend-admin KHÔNG dùng.

**origin/v3.0.2 làm gì:**

origin/v3.0.2 không có thư mục mobile-app-promotion, không có hai khóa setting, không có I18N_NS tương ứng; frontend-core version 2.4.19 (origin/V4.PL.0 là 2.4.20). coreConfig.FX_MOBILE/FX_OFFICE_ADDIN đã có sẵn ở origin/v3.0.2 (src/misc/config.ts:20).

**Khác nhau ở đâu:**

PL-only hoàn toàn, thêm mới nên không xung đột logic; xung đột văn bản chỉ ở enum prepare-settings.ts, constants/index.tsx, components/index.ts (có thể), package.json version.

**Ví dụ:**

Người dùng mở app trên trình duyệt di động với AppSetting MOBILE_APP_PROMOTION={enabled:true,...}: origin/V4.PL.0 hiện popup/banner gợi ý tải app; origin/v3.0.2 không có tính năng.

**Ảnh hưởng khi lấy bên nào:**

Không mang sang: frontend-rfa origin/V4.PL.0 (App.tsx) không biên dịch được vì thiếu export MobileAppPromotion. Mang sang: cần setting trên DB và biến môi trường VITE_FX_MOBILE.

**Đề xuất:**

Mang nguyên thư mục + gộp enum/constants; bump version core mới. Seed AppSetting MOBILE_APP_PROMOTION và APP_LINK_BASE_URL trên DB Phú Long. Rủi ro: Thấp.

**Task / Bug bên V4.PL.0:**
- 119011: MobileAppPromotion (popup/banner mở app mobile)

**Task / Bug bên v3.0.2:**


**Đính chính so với báo cáo trước:**

Báo cáo T11 đúng. Chỉnh nhỏ: VITE_FX_OFFICE_ADDIN/VITE_FX_MOBILE được đọc qua coreConfig ở frontend-rfa (config.ts), không do core tự đọc; frontend-admin không mount component. Tác giả: longh.

**Chưa xác minh:**

Chưa xác minh VITE_FX_MOBILE có bị Joi trong vite.config.ts chặn hay không (Phụ lục C đã nêu, chưa kiểm).

### T12 — Bảng eForm: race attachment (112608), minWidth cột (112788), dấu * bắt buộc (112807), paste ngày (111837), `value` cho validate

- **Rủi ro:** TB
- **Repo / file:** src/components/form-generator/FormGenerator.tsx:frontend-core; src/components/form-generator/fields/json/native-table/NativeCell.tsx:frontend-core; src/components/form-generator/fields/json/native-table/ResizableColumn.tsx:frontend-core; src/components/form-generator/fields/json/Json.tsx:frontend-core; src/components/form-generator/validate.ts:frontend-core

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0 (merge-base ec6b1cf):
- 112608 (3afbb6e, 8b8cff2 hadh 2026-07-21): FormGenerator.tsx dòng 403-428 syncAttachments: `await Promise.race([new Promise(r => { atmSyncResolver.current = r; triggerOnChange(); }), new Promise(r => setTimeout(r, 500))])` (đặt resolver TRƯỚC triggerOnChange, thêm fallback 500ms); NativeCell.tsx dòng 137-146 (ATTACHMENT gọi onCellChange ngay).
- 112788 (55d5e73 sonni 2026-07-23): ResizableColumn.tsx dòng 21 `const minWidth = c.columnProps?.minWidth || 50`, dùng ở dòng 30-31 thay hằng 50.
- 112807 (00fb333 sonni 2026-07-23): Json.tsx dòng 409-417, 531-540 (xem V14-Json.tsx, N12).
- 111837 (c4dd4cd hadh): Json.tsx onPaste dòng ~749-780.
- biến `value` trong EXPRESSION: validate.ts dòng 157 `value,` (merge 2d2642c, task 115118, PR 35994; không phải 3 bug trên).

**origin/v3.0.2 làm gì:**

origin/v3.0.2: 110420 (7d9da69) đã có nhánh ATTACHMENT của NativeCell (dòng 138-146); 111837 có (7b28610) giống hệt; FormGenerator.tsx syncAttachments dòng 415-436 KHÔNG có race fix: `await new Promise<void>((r) => { atmSyncResolver.current = r; })` đặt SAU triggerOnChange() (dòng 430-433), không có timeout; ResizableColumn.tsx dòng 29-30 vẫn hằng `50` (json-field.ts:33 có kiểu `minWidth?: number` nhưng không dùng ở ResizableColumn); Json.tsx không có dấu *; validate.ts EXPRESSION (dòng 164-168) không truyền `value` (dòng 222 `value,` thuộc FUNCTION validator mới).

**Khác nhau ở đâu:**

Chỉ origin/V4.PL.0 có: race fix 112608 (FormGenerator), minWidth theo cột (112788), dấu * (112807), `value` trong EXPRESSION (115118). Giống nhau: paste ngày (111837) và ATTACHMENT trong NativeCell. Chỉ origin/v3.0.2 có: FUNCTION customValidator trong validate.ts (dòng ~191-232), nên validate.ts có hunk riêng của hai bên ở cùng hàm getRules (PL dòng 157; v3.0.2 dòng 164-168 và 191+): có thể tự gộp hoặc xung đột tùy khoảng cách dòng.

**Ví dụ:**

112608: lưu phiếu eform đã có file đã upload: origin/v3.0.2 có thể báo 'Có lỗi xảy ra khi tải lên tệp đính kèm!' (lúc được lúc không, theo PLAN-112608) vì debounce triggerOnChange fire trước khi resolver được set; origin/V4.PL.0 chờ tối đa 500ms rồi đi tiếp. 112788: cột columnProps.minWidth=120: origin/v3.0.2 vẫn kéo xuống 50px; origin/V4.PL.0 chặn ở 120px.

**Ảnh hưởng khi lấy bên nào:**

Lấy origin/v3.0.2: Phú Long mất 4 sửa lỗi (race lưu phiếu, minWidth, dấu *, `value` cho validator của 115118). Lấy origin/V4.PL.0 cho các file này: mất cải tiến của origin/v3.0.2 trong Json.tsx/validate.ts (FUNCTION validator, hàng mặc định).

**Đề xuất:**

Gộp từng file: FormGenerator.tsx (lấy hunk race fix của PL + setDefaultValueIfEmpty của 115118), ResizableColumn.tsx lấy origin/V4.PL.0 (origin/v3.0.2 không đổi), NativeCell.tsx lấy origin/v3.0.2, validate.ts thêm `value,` vào EXPRESSION, Json.tsx gộp tay (V14-Json.tsx/N12). Test: lưu phiếu có file; kéo cột có minWidth; bảng required rỗng. Rủi ro: TB.

**Task / Bug bên V4.PL.0:**
- 112608: Lỗi hiển thị thông báo lỗi khi lưu chỉnh sửa phiếu có file trong eform
- 112788: Lỗi giao diện khi upload file trong bảng
- 112807: Lỗi config bắt buộc nhập bảng
- 111837: Không chặn trước/sau Date khi paste
- 115118: defaultValueInstep (nguồn của `value` trong validate)

**Task / Bug bên v3.0.2:**
- 110420: Lỗi không lưu data trường tài liệu (NativeCell)
- 111837 (7b28610)
- 114250: Đề nghị tạm ứng (validate.ts/Json.tsx)

**Đính chính so với báo cáo trước:**

Báo cáo T12 gom '112608, 112788, 112807 ... validate nhận biến value' và gán cho Json.tsx. ĐÍNH CHÍNH: (1) `value` trong validate.ts thuộc task 115118 (merge 2d2642c), không thuộc 3 bug nêu; (2) 112608 là FormGenerator.tsx (NativeCell phần ATTACHMENT trùng origin/v3.0.2), 112788 là ResizableColumn.tsx; chỉ 112807 sửa Json.tsx; (3) bug 111837 giống hệt origin/v3.0.2 nên net = 0; (4) 'Json.tsx cần gộp tay (QĐ 8)' đúng.

**Phát hiện mới (git không báo):**

Hunk `value,` của PL trong validate.ts nằm cùng hàm getRules với hunk FUNCTION validator của origin/v3.0.2; cần kiểm tra sau gộp để không mất tham số.

**Chưa xác minh:**

Không chạy UI để xác nhận 112608 tái hiện trên origin/v3.0.2; chưa xác minh TABLE_COLUMN_RESIZE_ENABLED (origin/v3.0.2) tác động tới minWidth (grep không thấy dùng trong form-generator).

### T13 — Đồng bộ DMS khi ký số; tìm user theo workEmail (tự duyệt); skipWhenDuplicate; heartbeat RabbitMQ - phần BE

- **Rủi ro:** TB
- **Repo / file:** jobs/rfa-jobs/src/app/services/digi-sign/digi-sign.service.ts:backend-rfa; libs/rfa/src/services/workflow/workflow-approve.service.ts:backend-rfa; libs/rfa/src/services/workflow/workflow-cancel.service.ts:backend-rfa; libs/rfa/src/services/workflow/workflow-reject.service.ts:backend-rfa; libs/rfa/src/services/workflow/workflow-return.service.ts:backend-rfa; libs/rfa/src/services/workflow/workflow.service.ts:backend-rfa; libs/rfa/src/services/workflow/workflow-sendemail.service.ts:backend-rfa; libs/rfa/src/services/workflow/workflow-start.service.ts:backend-rfa; jobs/rfa-jobs/src/app/app.module.ts:backend-rfa

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0 gồm 4 phần:
(a) DMS khi ký số - Bug 114741 (c6813a6 sonni 2026-09-15 + 5749c45 'resolve comment'): digi-sign.service.ts:970 `const dmsId = await createDMSFromRFA(...)`, :971-973 log, :974-983 `if (dmsId) await requestService.updateOne(latestRequest.id, { dmsId }, { user: user || ({ id: SYSTEM_USER_ID } as UserEntity) })` else logger.error. Nguyên nhân gốc (PLAN-114741): updateOne trước đó fire-and-forget và thiếu `{ user }` trong job không có request context nên dmsId không lưu.
(b) workEmail - Bug 111285 (8dd4d61 hadh 2026-06-19, PR 32666): đổi `{ loginName: approverEmail }` thành `{ $or: [{ loginName: approverEmail }, { workEmail: approverEmail }] }` ở workflow-approve.service.ts:170, workflow-cancel.service.ts:103, workflow-reject.service.ts:66, workflow-return.service.ts:74, workflow.service.ts:203 và :847; workflow-sendemail.service.ts:186 và :207 `toUserLoginName: ...workEmail || ...loginName`.
(c) skipWhenDuplicate: Bug 111257 (9584780 hadh 2026-06-09, PR 32046) workflow-start.service.ts:760-: `seen = acc.flatMap(s => s.approver ?? [])` (xét mọi bước sau); rồi 931ebe7 thetv 2026-10-23 '[PL - RFA] Lỗi bỏ qua bước khi không tích check trùng người duyệt' thêm :769-775 nonSkippableLaterApprovers/hasConflictWithNonSkippable (nếu bước skip có người trùng bước sau KHÔNG tích skip thì giữ nguyên bước).
(d) heartbeat RabbitMQ: jobs/rfa-jobs/src/app/app.module.ts:49 `heartbeatIntervalInSeconds: 60, reconnectTimeInSeconds: 5` (b357ffa thetvfxp 2026-07-03).

**origin/v3.0.2 làm gì:**

origin/v3.0.2:
(a) digi-sign.service.ts:970-971 `const dmsId = await createDMSFromRFA(latestRequest, user); this.requestService.updateOne(latestRequest.id, { dmsId });` - không await, không user, không kiểm tra dmsId => bug 114741 còn.
(b) workflow-approve.service.ts:170, workflow-cancel.service.ts:103, workflow-reject.service.ts:69, workflow-return.service.ts:78, workflow.service.ts:195 và :879 vẫn chỉ `{ loginName: approverEmail }`; workflow-sendemail.service.ts:217 và :239 `toUserLoginName: ...loginName`. Điểm gọi tự duyệt workflow-start.service.ts:~748 truyền `firstTask.createdBy?.workEmail` làm approverEmail => tìm theo loginName không ra user nếu workEmail khác loginName.
(c) workflow-start.service.ts:771-790 removeDuplicateSteps vẫn là bản gốc: `seen = acc.filter(s => s.skipWhenDuplicate).flatMap(...)` (chỉ tính các bước sau CÓ tích skip).
(d) jobs app.module.ts:89 `heartbeatIntervalInSeconds: 60, reconnectTimeInSeconds: 5` - đã CÓ y hệt (từ 9591bab thetvfxp 2026-05-21).

**Khác nhau ở đâu:**

(a) origin/v3.0.2 chưa sửa lỗi lưu dmsId của job ký số; origin/V4.PL.0 đã sửa (await + user + log).
(b) origin/v3.0.2 chỉ tìm user theo loginName; origin/V4.PL.0 tìm theo loginName hoặc workEmail (6 chỗ).
(c) removeDuplicateSteps: origin/v3.0.2 chỉ xét các bước sau có tích skip; origin/V4.PL.0 xét mọi bước sau nhưng giữ nguyên bước nếu trùng với bước sau không tích skip. Suy luận từ code: kết quả giống nhau khi bước bị loại hết người; khác ở bước nhiều approver trộn hoặc chuỗi 3 bước cùng người (vd X skip, X skip, X không skip: origin/v3.0.2 giữ 2 bước, origin/V4.PL.0 giữ 3 bước).
(d) heartbeat: KHÔNG khác (cả hai đều có) - không phải việc cần đưa sang.

**Ví dụ:**

(a) Phiếu có ký số, bước cuối ký xong, requestType.creatDms=true: origin/V4.PL.0 lưu dmsId => có urlDMS; origin/v3.0.2 updateOne lỗi âm thầm (thiếu user) => request.dmsId rỗng, không có urlDMS.
(b) Người trình có workEmail='a@x.vn', loginName='anguyen'; bước 1 tự duyệt: origin/v3.0.2 gọi approveWorkflow với approverEmail='a@x.vn' => findAll({loginName:'a@x.vn'}) rỗng => currentUser.dbUser undefined => tự duyệt lỗi; origin/V4.PL.0 tìm được user.
(c) Bước 1 X(skip), bước 2 X(skip), bước 3 X(không skip): origin/v3.0.2 còn bước 2,3; origin/V4.PL.0 giữ cả 3.

**Ảnh hưởng khi lấy bên nào:**

Lấy origin/v3.0.2 nguyên: mất 3 bug fix (114741, 111285, 111257/931ebe7) của Phú Long/AFT. Lấy origin/V4.PL.0 nguyên: mất cờ/code khác của origin/v3.0.2 trong cùng các file. Cần vá từng chỗ nhỏ (đều ít dòng nên rủi ro nhỏ).

**Đề xuất:**

Lấy nền origin/v3.0.2 rồi áp 3 vá: (a) digi-sign.service.ts khối :970-987 của origin/V4.PL.0 (nhớ import SYSTEM_USER_ID, UserEntity; origin/v3.0.2 import SYSTEM_USER_ID ở nơi khác nên cần thêm ở file này); (b) 6 chỗ $or loginName/workEmail + 2 chỗ toUserLoginName (cân nhắc cờ DISABLE_SEND_MAIL_BY_LOGIN_NAME ở N9); (c) removeDuplicateSteps của origin/V4.PL.0 (cả 2 commit) - hỏi nghiệp vụ muốn nhánh nào cho chuỗi X-skip,X-skip,X-không-skip; bỏ qua (d).

**Task / Bug bên V4.PL.0:**
- 114741: [PL-RFA] Lỗi không tạo đồng bộ DMS khi quy trình có ký số
- 111285: AFT_RFA_ Lỗi không tự động phê duyệt khi người tạo trùng người duyệt
- 111257: AFT - RFA - Lỗi không bỏ qua bước khi trùng người phê duyệt ở bước sau
- [PL - RFA] Lỗi bỏ qua bước khi không tích check trùng người duyệt (931ebe7, không số)

**Task / Bug bên v3.0.2:**


**Đính chính so với báo cáo trước:**

Báo cáo đúng về DMS, workEmail, skipWhenDuplicate nhưng sai ở mục 'heartbeat RabbitMQ job': origin/v3.0.2 đã có cấu hình heartbeat y hệt (jobs app.module.ts:89), không có gì cần mang sang. Thiếu: skipWhenDuplicate gồm 2 commit (111257 rồi 931ebe7 sửa ngược lại một phần) chứ không phải 'tối ưu'; số task 111285 thực chất là lỗi tìm user theo loginName (6 chỗ), không chỉ 'tự duyệt'. Bug 114741 phải kèm 5749c45 (thêm user) mới hết lỗi.

**Phát hiện mới (git không báo):**

Với Bug 114741, commit đầu c6813a6 chỉ thêm await mà chưa truyền { user } - theo chính PLAN-114741 sẽ nổ lỗi, Nack, RabbitMQ redeliver và tạo nhiều DMS trùng; chỉ commit 5749c45 mới sửa. Khi cherry-pick phải lấy cả 2 commit. Bug 111285: điểm gọi tự duyệt inline ở origin/v3.0.2 (workflow-start.service.ts:~748) bị xóa ở P3 nên phần fix workEmail phải xét cùng P3.

**Chưa xác minh:**

Chưa chạy thử trường hợp chuỗi 3 bước X-skip để xác nhận kết quả removeDuplicateSteps (chỉ suy luận từ code).

### T14 — Loại yêu cầu: giữ giá trị cũ khi form không gửi onlySharedWith / disableWith... (111665, 111667)

- **Rủi ro:** Thấp
- **Repo / file:** 01.libs/01.rfa/src/pages/06.setting/12.request-type/06.RequestTypeDetail/01.RequestTypeDetail.tsx:frontend-rfa; 01.libs/01.rfa/src/pages/06.setting/12.request-type/06.RequestTypeDetail/04.PermissionTab.tsx:frontend-rfa

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0: 99bdf2fb (Hoang Long 2026-06-18, Bug 111665 'AFT - RFA - Lỗi bị mất thông tin ở màn hình Phân quyền / chia sẻ', merge 22bc77cb): 01.RequestTypeDetail.tsx dòng 378-396 đổi fallback `[]` thành `get(this.state.item, '<field>', [])` cho onlySharedWith (378-380), disableWithDepartments (384), disableWith (388), userGroupRequester (392), userGroupNeedShareWithRequester (396). f31d9248 (Bug 111667, merge e6014907): 04.PermissionTab.tsx:218 thêm `dataInit={[]}`.

**origin/v3.0.2 làm gì:**

origin/v3.0.2: 01.RequestTypeDetail.tsx dòng 536-550 vẫn `has(newFormData,k) ? get(...) : []` (onlySharedWith dòng 536, disableWithDepartments 538-540, disableWith 542, userGroupRequester 544-546, userGroupNeedShareWithRequester 548-550); autoShareRequestWith dòng 532-534 đã dùng get(this.state.item,...) từ merge-base. Không có dataInit={[]} ở PermissionTab. File ở v3.0.2 có thêm nhiều thay đổi (115270, 115571...).

**Khác nhau ở đâu:**

Khi người dùng không đụng tab Phân quyền thì form không có key mới: PL giữ giá trị đã lưu; v3.0.2 ghi đè thành []. Gây mất dữ liệu phân quyền khi lưu loại yêu cầu.

**Ví dụ:**

Loại yêu cầu có onlySharedWith=[A,B]; sửa tên rồi Lưu không mở tab Phân quyền. V4.PL.0: vẫn [A,B]. v3.0.2: lưu thành [] (mất).

**Ảnh hưởng khi lấy bên nào:**

Lấy v3.0.2 sẽ mất lại Bug 111665/111667 (do hai bug này là AFT cũng, chưa thấy đã có ở origin/v3.0.2).

**Đề xuất:**

Lấy origin/V4.PL.0 cho vùng này (merge sạch theo báo cáo vì không thuộc 19 conflict; vẫn nên kiểm tra sau merge các dòng 378-396 còn tồn tại do v3.0.2 sửa gần đó ở approversStepCanShare).

**Task / Bug bên V4.PL.0:**
- 111665: AFT - RFA - Lỗi bị mất thông tin ở màn hình Phân quyền / chia sẻ (99bdf2fb)
- 111667: AFT - RFA - Lỗi mất thông tin người dùng khi chọn nhóm người dùng ở list suggest (f31d9248)

**Task / Bug bên v3.0.2:**
- Không có tương ứng (không thấy commit 111665/111667 trên origin/v3.0.2)

**Đính chính so với báo cáo trước:**

Không. Ghi nhận: đây là fix AFT mà origin/v3.0.2 chưa nhận, không phải khác biệt của Phú Long.

**Chưa xác minh:**

Chưa chạy lại luồng lưu loại yêu cầu.

### T15 — Export Excel danh sách yêu cầu: thêm cột ngày giờ eForm (115392) + export user (112754)

- **Rủi ro:** Thấp
- **Repo / file:** 01.libs/01.rfa/src/pages/01.rfa/02.rfa-listing/04.ExportExcelButton.tsx:frontend-rfa; public/06.setting/05.users/01.UserList.tsx:frontend-admin

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0: commit 6fd855fc (sonni 2026-09-26, Bug 115392 '[PL - RFA] Lỗi hiển thị sai định dạng ngày khi xuất excel màn danh sách', merge 8397d683): 04.ExportExcelButton.tsx dòng 253-269 thêm 4 cột additional.dataEform.from_date/to_date (dayjs 'DD/MM/YYYY'), from_time/to_time ('DD/MM/YYYY HH:mm:ss'). Bug 112754 (frontend-admin eaa332d sonni 2026-07-22 + merge 95364a3): UserList.tsx sửa 4 dòng (giờ, cột modified) - có trên origin/V4.PL.0, chưa xác minh trên origin/v3.0.2.

**origin/v3.0.2 làm gì:**

origin/v3.0.2 không có 4 cột trên: 04.ExportExcelButton.tsx dòng 271-279 chỉ có fromDate/endDate/thoiGian... Xuất Excel danh sách vẫn dựng client (dòng 413-440), thêm cột requestStatus dòng 312 và các sửa khác (Bug 116123).

**Khác nhau ở đâu:**

Phú Long thêm cột ngày/giờ theo field eForm cụ thể (from_date, to_date, from_time, to_time) đã chuyển định dạng; v3.0.2 không có -> các cột này xuất giá trị thô/rỗng nếu có trong cấu hình cột. dayjs() dùng múi giờ trình duyệt (chưa kiểm múi giờ lưu trữ).

**Ví dụ:**

from_time='2026-09-20T01:00:00Z' (giờ UTC) -> V4.PL.0 xuất '20/09/2026 08:00:00' khi trình duyệt GMT+7; v3.0.2 không xuất cột này.

**Ảnh hưởng khi lấy bên nào:**

Merge sạch (v3.0.2 sửa vùng khác của file; thêm cột 312). Lấy origin/V4.PL.0 phần này.

**Đề xuất:**

Giữ hunk 6fd855fc, kiểm tra thứ tự dataIndex khớp với cột cấu hình. Nên dùng chung hàm định dạng ngày.

**Task / Bug bên V4.PL.0:**
- 115392: [PL - RFA] Lỗi hiển thị sai định dạng ngày khi xuất excel màn danh sách (6fd855fc)
- 112754: Phú Long - RFA - Lỗi xuất excel danh sách người dùng không hiển thị chính xác dữ liệu (frontend-admin eaa332d)

**Task / Bug bên v3.0.2:**
- 116123: Màn 'Đã xử lý' không hiển thị cột trạng thái (ff23a78b, liên quan nhưng khác vùng)

**Đính chính so với báo cáo trước:**

Không về nội dung. Báo cáo ghi '112754 (FE) frontend-admin, 115392 FE rfa': đúng. Bổ sung: 4 cột eForm hard-code tên field (from_date...), chỉ đúng cho eForm có tên field này.

**Chưa xác minh:**

112754 có trên origin/v3.0.2 hay không; múi giờ khi hiển thị.

### T16 — Hạ tầng Phú Long: pipeline, Docker, compose, env, job ký số, task 117274

- **Rủi ro:** TB
- **Repo / file:** Dockerfile:backend-core; Dockerfile-job:backend-core; .docker/docker-compose.phulong.yml:backend-core; .azure-pipelines/azure-pipelines.claude.yml:backend-core-lib; .azure-pipelines/azure-pipelines.claude.yml:backend-core; .azure-pipelines/azure-pipelines.claude.yml:frontend-core; .azure-pipelines/azure-pipelines.claude.yml:backend-rfa; .azure-pipelines/azure-pipelines.claude.yml:frontend-rfa; .azure-pipelines/azure-pipelines.claude.yml:frontend-admin; build.js:backend-core-lib; webpack.config.js:backend-core-lib; package.json:backend-core-lib; package.json:backend-core; Dockerfile:backend-rfa; .docker/docker-compose.phulong.yml:backend-rfa; .docker/docker-compose.phulong.job.yml:backend-rfa; .azure-pipelines/azure-pipelines.phulong.yml:backend-rfa; .azure-pipelines/azure-pipelines.phulong.job.yml:backend-rfa; ecosystem.job.config.js:backend-rfa; .azure-pipelines/azure-pipelines.phulongsit.yml:frontend-admin; .docker/docker-compose.phulongsit.yml:frontend-admin; 02.apps/01.main/env/phulongsit/.env.production:frontend-admin; 02.apps/01.main/env/phulonguat/.env.production:frontend-admin; .azure-pipelines/azure-pipelines.phulongsit.yml:frontend-rfa; .docker/docker-compose.phulongsit.yml:frontend-rfa; 02.apps/01.main/env/phulongsit/.env.production:frontend-rfa; 02.apps/01.main/env/phulonguat/.env.production:frontend-rfa

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0 (từng file):
- backend-core Dockerfile: node 24 + ipv4first (e8a0920 tienpt 2026-11-06, task 117274) - xem V15. .docker/docker-compose.phulong.yml: traefik rule Host đổi `phulongsit-api.sharepoint.com.vn` thành `phulong.sharepoint.net.vn` (5226991 MinhHieu 2026-07-08). package.json: @ngo/backend 0.5.70 thành 0.7.50.
- backend-core-lib: build.js viết lại (terser qua API, song song CPU-1, không execSync từng file), webpack.config.js TerserPlugin `parallel: true`, package.json script build gộp `nx run-many --targets=build,build-js` (đều trong commit 6967757 thaihk 2026-07-01 cùng bug 112014).
- backend-rfa: Dockerfile node 24 + ipv4first (29a48bb tienpt 2026-11-06); azure-pipelines.phulong.yml dùng template `azure-pipelines.template.80.yml` (bed72fd MinhHieu 2026-07-08); phulong.job.yml dùng `azure-pipelines.template.80.job.yml`; .docker/docker-compose.phulong.yml Host `phulong.sharepoint.net.vn`; docker-compose.phulong.job.yml thêm service `nodejs-phulong-digisign-job` (VAULT_SECRET_PATH=phulongsit-digisign-job) (b357ffa/ebc17d7 thetvfxp 2026-07-03); ecosystem.job.config.js thêm IS_DIGISIGN_JOB.
- frontend-admin (9bf65ea, 5ad69b5 MinhHieu 2026-07-08/14): azure-pipelines.phulongsit.yml template `azure-pipelines.80.template.yml`, tag 'phulongsit' (trước: loadbalancer80-65, 'phulongadmin'); docker-compose.phulongsit.yml service `phulongsit-admin-web`, image tag phulongsit, Host phulong.sharepoint.net.vn, PathPrefix `/web/admin`; env phulongsit: VITE_BACKEND_API_CORE/REDIRECT_URL đổi domain `phulong.sharepoint.net.vn`, logo `/sites/phulongsit/data/Logo/logo.svg`; env phulonguat: VITE_REDIRECT_URL `/web/admin/admin.aspx`, bỏ comment cuối dòng.
- frontend-rfa: azure-pipelines.phulongsit.yml template 80, `deploy_sit: true`, tag phulongsit (71ad621c MinhHieu); thêm docker-compose.phulongsit.yml (service phulong-rfa-web, image fe-rfa-web:phulongsit, PathPrefix /web/rfa); env phulongsit/phulonguat (9ffe2be8 hadh 2026-07-20): đổi API sang phulong.sharepoint.net.vn / eoffice-uat.phulong.com, thêm VITE_NO_PREPARE_SP=YES, VITE_IS_COMMON=YES và BỎ `VITE_USE_CUSTOM_PDF_VIEWER="YES"`.
- azure-pipelines.claude.yml (khóa API viết cứng, KHÔNG chép giá trị), vị trí dòng: origin/V4.PL.0: backend-core-lib 52; backend-core 56; frontend-core 52; backend-rfa 52; frontend-rfa 52; frontend-admin không có file. origin/v3.0.2: backend-core-lib 52; backend-core 52; frontend-core 52; backend-rfa 52; frontend-rfa 52; frontend-admin 48; backend-core-entity 52 (thư mục `.azure-pipilines`).

**origin/v3.0.2 làm gì:**

origin/v3.0.2: backend-core Dockerfile/Dockerfile-job node 24 + vips/g++ (không ipv4first); docker-compose.phulong.yml còn Host `phulongsit-api.sharepoint.com.vn`; backend-rfa Dockerfile node 24 (không ipv4first), phulong.yml/phulong.job.yml còn `azure-pipelines.template.yml`/`template.job.yml` nhưng template 80 TỒN TẠI; ecosystem.job.config.js ĐÃ có IS_DIGISIGN_JOB (dòng 2, 29); frontend-admin pipeline phulongsit dùng `template.loadbalancer80-65`, tag phulongadmin, template 80 có sẵn; frontend-rfa phulongsit dùng `template.v4`, pool `eoffice56`, secretPath, không có compose phulongsit, env còn domain `phulongsit-api.sharepoint.com.vn` và có VITE_USE_CUSTOM_PDF_VIEWER; backend-core-lib build.js bản cũ (execSync từng file), package.json 0.7.81 + nestjs-cls, entity 0.2.28.

**Khác nhau ở đâu:**

Cần quyết định theo cặp, không tách rời: (1) Host `phulong.sharepoint.net.vn` và tag image `phulongsit` của origin/V4.PL.0 phải đi cùng bộ pipeline template 80 + compose + env của frontend-admin/rfa; nếu lấy compose của PL mà pipeline của origin/v3.0.2 thì tag image (`phulongadmin` so với `phulongsit`) không khớp. (2) backend-rfa: chỉ khác 5 file (Dockerfile ipv4first, 2 pipeline template 80, 2 compose) so với origin/v3.0.2; ecosystem/digisign job đã có ở origin/v3.0.2. (3) backend-core-lib build.js/webpack/package.json: build nhanh hơn (PL) nhưng version/dependency lệch (0.7.50, entity 0.1.68, nj-request-scope + express-http-context) so với origin/v3.0.2 (0.7.81, entity 0.2.28, nestjs-cls) -> lấy package.json của origin/v3.0.2, chỉ lấy build.js/webpack/script `build` nếu muốn. (4) frontend-rfa env: PL bỏ cờ VITE_USE_CUSTOM_PDF_VIEWER (có ở origin/v3.0.2) -> đổi hành vi xem PDF. (5) claude.yml: đều chứa khóa cứng ở cả hai nhánh.

**Ví dụ:**

Pipeline frontend-admin origin/v3.0.2 build image tag `phulongadmin`, compose chạy service eofficev4-phulong-admin-web với Host phulongsit-api...; origin/V4.PL.0 build tag `phulongsit`, compose service phulongsit-admin-web với Host phulong.sharepoint.net.vn. Lấy pipeline PL + compose origin/v3.0.2: deploy kéo tag `phulongadmin` không được build.

**Ảnh hưởng khi lấy bên nào:**

Lấy hạ tầng của origin/v3.0.2: Phú Long deploy sai Host/tag/template (mất 117274, template 80, compose digisign job). Lấy hạ tầng origin/V4.PL.0 cho cả Dockerfile/package.json: mất vips/g++ (build sharp), mất cải tiến Docker của origin/v3.0.2, lệch phiên bản gói.

**Đề xuất:**

File phulong* (pipeline/compose/env của phulong, phulongsit, phulonguat) lấy origin/V4.PL.0 theo từng cặp; Dockerfile và package.json lấy origin/v3.0.2 + thêm ipv4first (V15); build.js/webpack lấy PL nếu đã kiểm tra build; claude.yml lấy origin/v3.0.2 rồi XÓA khóa cứng và thu hồi khóa (không chép giá trị). Hỏi Phú Long về VITE_USE_CUSTOM_PDF_VIEWER. Rủi ro: TB.

**Task / Bug bên V4.PL.0:**
- 117274: Dockerfile node 24 + ipv4first (backend-core, backend-rfa)
- (không số): update pipeline BE/FE Phú Long (MinhHieu 2026-07-08/14)
- (không số): tách job ký số và job rfa cho v4 (thetvfxp 2026-07-03)
- (không số): env phulongsit (hadh 2026-07-20)

**Task / Bug bên v3.0.2:**
- Fix lỗi runtime trên aks, Fix lỗi docker (TanDN)
- Fix lỗi ANBM + redis (dadf7aa)
- Update review pr / pipeline claude (TanDN)

**Đính chính so với báo cáo trước:**

Báo cáo T16 đúng nhìn chung. Đính chính: (1) job ký số riêng đã có sẵn ở origin/v3.0.2 (ecosystem.job.config.js IS_DIGISIGN_JOB), chỉ compose digisign job là mới ở PL; (2) pipeline phulonguat của frontend-admin KHÔNG đổi giữa hai nhánh (chỉ env phulonguat đổi); (3) frontend-rfa env bỏ VITE_USE_CUSTOM_PDF_VIEWER - báo cáo chưa nêu; (4) backend-core claude.yml khóa ở dòng 56 (origin/V4.PL.0) chứ không phải 52; frontend-admin origin/V4.PL.0 không có file claude.yml (chỉ origin/v3.0.2); (5) 117274 chỉ đổi Dockerfile (không thấy đổi env/compose trong commit đó).

**Phát hiện mới (git không báo):**

Dockerfile-job backend-core của origin/V4.PL.0 vẫn node:20 trong khi Dockerfile đã node 24, và .nvmrc = 20 - không nhất quán. frontend-rfa phulongsit pipeline PL có `deploy_sit: true` trong khi frontend-admin phulongsit không có tham số này và frontend-admin phulonguat đặt `deploy_sit: false` - cần xác nhận ý đồ.

**Chưa xác minh:**

Không có thông tin lý do kỹ thuật của ipv4first; chưa xác minh template 80 của frontend-rfa/admin hỗ trợ đủ tham số; chưa đọc toàn bộ nội dung claude.yml của PL (chỉ ghi vị trí khóa).


---
## D. V4.PL.0 bớt / cố ý xóa-đổi

### P1 — WorkflowService.handleGetExportTemplates bị origin/V4.PL.0 xóa

- **Rủi ro:** TB
- **Repo / file:** libs/rfa/src/services/workflow/workflow.service.ts:backend-rfa; libs/rfa/src/services/workflow/workflow-approve.service.ts:backend-rfa

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0: hàm handleGetExportTemplates không còn (git log -S 'handleGetExportTemplates' trong khoảng merge-base..origin/V4.PL.0 chỉ ra commit 0c49317 sonni 2026-10-16, Task 116210). handleAutoAddFile(requestData, exportTemplates) :1406 nhận danh sách từ caller; checkExportConfigs :1381 và flattenEformData :1296 còn nhưng không có nơi gọi (grep). README libs/rfa của origin/V4.PL.0 ghi rõ đã xóa hàm này.

**origin/v3.0.2 làm gì:**

origin/v3.0.2: workflow.service.ts:1429-1445 handleGetExportTemplates còn: findOne eForm, [] nếu không có eForm, lọc `isPortrait = endsWith(t.folderServerRelativeUrl, '/portrait')` và `(!hasExportConfigs || checkExportConfigs(flattenEformData(eform), t.exportConfigs))` (:1435-1443). Chỉ được handleAutoAddFile (:1449) gọi; không có caller nào khác trong libs/jobs/apps của origin/v3.0.2 (grep).

**Khác nhau ở đâu:**

Xem N1. Hàm bị xóa thì logic 'lọc theo khổ dọc + exportConfigs' biến mất và 'không chọn mẫu' không còn là 'xuất tất cả'.

**Ví dụ:**

Mẫu A có exportConfigs: [{sourceField:'loaiHD', targetField:'mua'}], chỉ xuất khi eForm loaiHD=mua.
- origin/v3.0.2: eForm loaiHD='ban' => không xuất A; loaiHD='mua' => xuất.
- origin/V4.PL.0: điều kiện bị bỏ; nếu A được tick ở bước thì luôn xuất bất kể loaiHD.

**Ảnh hưởng khi lấy bên nào:**

Xóa không làm vỡ build (không có caller khác) nhưng mất tính năng điều kiện exportConfigs. Cần giữ lại nếu chọn fallback N1.

**Đề xuất:**

Giữ lại hàm handleGetExportTemplates (khôi phục từ origin/v3.0.2) để dùng làm fallback khi step.exportTemplates rỗng; và/hoặc áp exportConfigs lên danh sách đã chọn. Hỏi nghiệp vụ: điều kiện exportConfigs có còn dùng ở Phú Long không.

**Task / Bug bên V4.PL.0:**
- 116210: [RFA - Phú Long] Tự động thêm file export eForm khi duyệt - Chọn mẫu xuất

**Task / Bug bên v3.0.2:**


**Đính chính so với báo cáo trước:**

Báo cáo đúng ('v3.0.2 không có caller khác'). Thiếu: checkExportConfigs/flattenEformData còn lại thành dead code ở origin/V4.PL.0.

### P2 — origin/V4.PL.0 xóa 19 script package.json (commit f05c607) và đổi phiên bản @ngo/backend

- **Rủi ro:** Thấp
- **Repo / file:** package.json:backend-rfa; yarn.lock:backend-rfa

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0, commit f05c607 thaihk 2026-10-14 '[#116191] Task 116191: Phú Long _ Update để tool tạo tài khoản ký nội bộ cho toàn bộ người dùng hoạt động': package.json còn 5 script: build, build:job, postinstall, lint:core, phulongsit (script phulongsit do f8d328b sonni 2026-07-28 thêm; trong f05c607 chỉ bị chuyển xuống cuối). Đã xóa 19 script fanxipan: afotech, afotech:rfa-jobs, afotechsit, feconsit, kdisit, ngositkeycloak, ngositminio, ngositofficewithadmin, ngositsponline, ngositsponprem, ntexp-sit, rfav4, rfav4:rfa-jobs, sunsit:ecm, thadicosit, thadicosit:contract, thadicositldap, thmqa:ecm, thmsit:ecm. Cùng commit nâng @ngo/backend 0.5.59 -> 0.6.51 (yarn.lock +32/-6). @ngo/backend-entity giữ 0.1.63; nj-request-scope ^1.0.8 và express-http-context ^1.2.4 còn.

**origin/v3.0.2 làm gì:**

origin/v3.0.2 package.json (23 script fanxipan): giữ đủ 19 script trên và thêm 4 script mới: dojisit, dojisit:rfa-jobs, kdi:rfa-jobs, rfav4:rfa-jobs-sign; KHÔNG có phulongsit. @ngo/backend 0.7.81, @ngo/backend-entity 0.2.28; đã xóa nj-request-scope và express-http-context (task 114317).

**Khác nhau ở đâu:**

Hai bên sửa cùng khối scripts theo hướng đối lập (origin/V4.PL.0 xóa 19 + giữ phulongsit; origin/v3.0.2 giữ 19 + thêm 4) và khác phiên bản @ngo/backend (0.6.51 vs 0.7.81) => conflict chắc chắn ở package.json và yarn.lock.

**Ví dụ:**

Merge sai theo origin/V4.PL.0: `yarn dojisit`, `yarn rfav4:rfa-jobs-sign` và 19 script cũ biến mất, dev các khách khác không chạy được. Merge theo origin/v3.0.2 mà quên script: mất `yarn phulongsit` của Phú Long.

**Ảnh hưởng khi lấy bên nào:**

Chỉ ảnh hưởng dev/CI (script chạy local), không ảnh hưởng runtime. Nhưng @ngo/backend 0.6.51 kéo theo build lỗi với code đã bỏ nj-request-scope (cần >= 0.7.81).

**Đề xuất:**

Lấy package.json của origin/v3.0.2 làm chuẩn (đủ script + @ngo/backend 0.7.81), rồi thêm lại đúng 1 dòng `phulongsit` (nếu nhóm còn dùng) và chạy `yarn install` để sinh yarn.lock; không lấy yarn.lock của origin/V4.PL.0.

**Task / Bug bên V4.PL.0:**
- 116191: Phú Long _ Update để tool tạo tài khoản ký nội bộ cho toàn bộ người dùng hoạt động (commit f05c607; xóa script chỉ là phần phụ của commit này)
- 112909: thêm script phulongsit (commit f8d328b)

**Task / Bug bên v3.0.2:**
- Thêm dojisit, dojisit:rfa-jobs, kdi:rfa-jobs, rfav4:rfa-jobs-sign (không rõ task; có trong khoảng merge-base..origin/v3.0.2)
- 114317: bỏ nj-request-scope, express-http-context; nâng @ngo/backend

**Đính chính so với báo cáo trước:**

Báo cáo ghi '~20 script' - số chính xác là 19 script khách khác bị xóa (phulongsit được giữ). Đúng khi nói commit f05c607. Thiếu: cùng commit nâng @ngo/backend 0.6.51 và origin/v3.0.2 đã thêm 4 script mới, không chỉ giữ cũ.

**Phát hiện mới (git không báo):**

Commit f05c607 có message về 'tool tạo tài khoản ký nội bộ' nhưng chỉ đổi package.json/yarn.lock (không có code tool trong commit) - khả năng task 116191 nằm ở repo khác hoặc commit khác; chưa xác minh.

**Chưa xác minh:**

Chưa xác minh 'tool tạo tài khoản ký nội bộ' thực tế nằm ở đâu.

### P3 — Logic tự duyệt inline (autoApproveWhenApproverIsRequester) bị thay bằng autoApproveTasksOfRequester (commit f48eaf0)

- **Rủi ro:** Cao
- **Repo / file:** libs/rfa/src/services/workflow/workflow-start.service.ts:backend-rfa; libs/rfa/src/services/workflow/workflow-approve.service.ts:backend-rfa

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0, Task 116901 (f48eaf0 hadh 2026-10-30 'Cập nhật chức năng Tự động phê duyệt nếu trùng với người trình'):
- Xóa khối inline trong startWorkflow và trong approveWorkflow (biến autoApproveWhenApproverIsRequester, autoApproveDescription và điều kiện allApproverInCurrStep.length === 1).
- Thêm WorkflowApproveService.autoApproveTasksOfRequester(requestId, taskIds, step) workflow-approve.service.ts:1285: nếu bước bật autoApproveWhenApproverIsRequester thì duyệt TỪNG task có approver là user = requester (so theo user id hoặc principal id; chỉ PrincipalType.User) tuần tự bằng approveWorkflow(..., autoApproveByRequester=true) (:1318-1340); lỗi từng task chỉ log và để requester duyệt tay (:1342). approverEmail truyền vào là requester.loginName || requester.workEmail (:1299).
- approveWorkflow thêm tham số cuối autoApproveByRequester (:160); outcome = AUTO_APPROVED khi true (:412).
- Mô tả task lấy từ i18n key 'rfa-detail-auto-approve-approver-is-requester' qua getAutoApproveByRequesterDescription (:1352-1362, mặc định 'Tự động phê duyệt do người phê duyệt trùng với người trình') thay vì AppSetting AUTO_APPROVE_WHEN_APPROVER_IS_REQUESTER_DESCRIPTION.
- Điểm gọi: workflow-start.service.ts:740 (startWorkflow, bước đầu), :1091 (restartWorkflow - MỚI, trước đây trình lại không tự duyệt, trả `autoApproveResult || resultReq`), workflow-approve.service.ts:635 và :1102 (khi chuyển tới bước có bật cờ).

**origin/v3.0.2 làm gì:**

origin/v3.0.2 (code cũ, không đổi từ merge-base):
- workflow-start.service.ts:726-760 trong startWorkflow: chỉ xét listStep[0], chỉ task đầu newTasks[0], điều kiện `(approverUserId===requesterUserId || principal trùng) && allApproverInCurrStep.length===1`, mô tả lấy AppSetting AUTO_APPROVE_WHEN_APPROVER_IS_REQUESTER_DESCRIPTION || 'Tự động phê duyệt' (:741-744), gọi approveWorkflow với approverEmail=`firstTask.createdBy?.workEmail` (:748).
- workflow-approve.service.ts:355-377 trong approveWorkflow: tính autoApproveWhenApproverIsRequester cho bước hiện tại (cũng chỉ khi allApproverInCurrStep.length===1), description :377 và outcome AUTO_APPROVED :443.
- restartWorkflow không có tự duyệt. approveWorkflow tìm user theo loginName (:170).

**Khác nhau ở đâu:**

1) Phạm vi: origin/v3.0.2 chỉ bước 1 (khi trình) và chỉ bước có đúng 1 người duyệt; origin/V4.PL.0 mọi bước có bật cờ (khi trình, trình lại, và khi chuyển bước), duyệt từng task của requester kể cả bước nhiều người duyệt.
2) Trình lại: origin/V4.PL.0 có, origin/v3.0.2 không.
3) Mô tả: origin/V4.PL.0 từ i18n (cần bản dịch trong Cài đặt - Song ngữ); origin/v3.0.2 từ AppSetting AUTO_APPROVE_WHEN_APPROVER_IS_REQUESTER_DESCRIPTION (còn khai báo ở consts nhưng origin/V4.PL.0 không còn dùng).
4) Tham số nhận diện: origin/V4.PL.0 truyền cờ tường minh autoApproveByRequester; origin/v3.0.2 tự suy ra trong approveWorkflow.
5) Email tìm user: origin/V4.PL.0 dùng loginName||workEmail và approveWorkflow tìm cả hai (Bug 111285); origin/v3.0.2 truyền workEmail nhưng chỉ tìm loginName.

**Ví dụ:**

Quy trình: bước 1 (A, B cùng duyệt - 2 người), bước 2 (người trình T). Bước 2 bật cờ.
- origin/v3.0.2: nếu T nằm trong 2 người ở bước 1 thì KHÔNG tự duyệt (điều kiện allApproverInCurrStep.length === 1 không thỏa); bước 2 chỉ T duyệt (length=1) thì tự duyệt khi tới bước đó.
- origin/V4.PL.0: nếu T là một trong 2 người bước 1 (cờ bước 1 bật) => task của T tự duyệt AUTO_APPROVED, task của người kia vẫn chờ. Trình lại sau Hủy cũng tự duyệt lại.

**Ảnh hưởng khi lấy bên nào:**

Lấy origin/V4.PL.0: đúng yêu cầu 116901 nhưng cần (i) i18n key rfa-detail-auto-approve-approver-is-requester, (ii) kiểm tra không còn dùng AppSetting mô tả cũ. Lấy origin/v3.0.2: mất tự duyệt nhiều người/trình lại; còn lỗi workEmail của Bug 111285 (tự duyệt có thể không tìm ra user).

**Đề xuất:**

Lấy origin/V4.PL.0 cho phần tự duyệt: xóa khối inline ở cả 2 file, thêm autoApproveTasksOfRequester + getAutoApproveByRequesterDescription + tham số autoApproveByRequester + 4 điểm gọi (start 740, restart 1091, approve 635 và 1102) vào file của origin/v3.0.2. Khi merge cần giữ các thay đổi riêng của origin/v3.0.2 trong cùng file. Thêm bản dịch i18n cho môi trường. Hỏi nghiệp vụ nếu muốn giữ mô tả AppSetting cũ làm fallback.

**Task / Bug bên V4.PL.0:**
- 116901: RFA - PL - Cập nhật chức năng Tự động phê duyệt nếu trùng với người trình (f48eaf0)
- 93612: tính năng gốc tự duyệt nếu trùng người trình (cờ autoApproveWhenApproverIsRequester)

**Task / Bug bên v3.0.2:**
- 93612: logic inline cũ (không có commit mới ở origin/v3.0.2)

**Đính chính so với báo cáo trước:**

Báo cáo đúng là logic cũ bị xóa ở f48eaf0. Thiếu: (1) trình lại (restartWorkflow) là hành vi mới; (2) bước nhiều người duyệt nay vẫn tự duyệt task của requester; (3) mô tả đổi từ AppSetting sang i18n (cần cấu hình song ngữ); (4) logic inline nằm ở CẢ startWorkflow và approveWorkflow chứ không chỉ start.

**Phát hiện mới (git không báo):**

AppSetting AUTO_APPROVE_WHEN_APPROVER_IS_REQUESTER_DESCRIPTION vẫn còn trong consts (origin/V4.PL.0:248) nhưng không còn nơi dùng => cấu hình đã nhập của khách bị bỏ qua, thay bằng văn bản i18n mặc định.

**Chưa xác minh:**

Chưa chạy luồng thực tế để xác minh tự duyệt tuần tự trong bước nhiều người; i18n key đã có trong DB Phú Long hay chưa chưa xác minh (PLAN-116901 chỉ yêu cầu thêm thủ công).

### P4 — Biến VITE_USE_CUSTOM_PDF_VIEWER bị bỏ khỏi env phulongsit/phulonguat production

- **Rủi ro:** TB
- **Repo / file:** 02.apps/01.main/env/phulongsit/.env.production:frontend-rfa; 02.apps/01.main/env/phulonguat/.env.production:frontend-rfa; 01.libs/01.rfa/src/commons/components/file-preview/FilePreview.tsx:frontend-rfa; src/misc/config.ts:frontend-core; src/components/attachment/services/attachment-sp-service.ts:frontend-core

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0: commit 71ad621c (DESKTOP-69TRINU\MinhHieu 2026-07-08, 'update pipeline fe rfa Phú Long', 5 file: azure-pipelines.phulongsit.yml, docker-compose.phulongsit.yml, package.json, 2 file env) ghi lại toàn bộ .env.production của phulongsit và phulonguat: xóa dòng `VITE_USE_CUSTOM_PDF_VIEWER="YES"` (merge-base: phulongsit/.env.production:7, phulonguat/.env.production:5), đổi API sang phulong.sharepoint.net.vn/eoffice-uat.phulong.com, thêm VITE_NO_PREPARE_SP=YES, VITE_IS_COMMON=YES, VITE_URL_PDF_WORKER_FILE. Còn giữ biến này ở phulongsit/.env.development:7. vite.config.ts:73 vẫn khai báo Joi.string().

**origin/v3.0.2 làm gì:**

origin/v3.0.2 giữ nguyên merge-base: phulongsit/.env.development:7, .env.production:7, phulonguat/.env.production:5 đều `VITE_USE_CUSTOM_PDF_VIEWER="YES"`; vite.config.ts:75.

**Khác nhau ở đâu:**

Cách dùng biến trong code: frontend-core src/misc/config.ts:66-67 `USE_CUSTOM_PDF_VIEWER: import.meta.env.VITE_USE_CUSTOM_PDF_VIEWER === "YES"`. (1) FilePreview.tsx:547 (RFA): `else if (pdf && config.USE_CUSTOM_PDF_VIEWER)` lấy buffer qua ATMSPService.getPreviewUrl rồi dòng 569-573 chỉ hiển thị <PdfViewer file={buffer}> khi config.USE_SP_ONPREMISE=true; các env Phú Long không đặt VITE_USE_SP_ONPREMISE nên nhánh này thực tế không chạy trong FilePreview. (2) core attachment-sp-service.ts:297 (v3.0.2: 307) trong getPreviewUrl: với PDF và USE_CUSTOM_PDF_VIEWER trả `this.sp.web.getFileById(file.uuid).getBuffer()` (hiển thị bằng trình xem PDF tự dựng) thay vì URL wopiframe/Office Online; getPreviewUrl được Preview.tsx:250 (modal xem trước tệp) dùng. Khi bỏ biến: PDF trong modal xem trước đi theo nhánh USE_SP_ONPREMISE/Office embed, không dùng PdfViewer tự dựng. Biến không ảnh hưởng ký số (UpdatePositionDigitalSignModal dùng attachmentService.preview).

**Ví dụ:**

Production Phú Long sau nâng cấp: xem trước tệp PDF ở modal đính kèm: có biến -> buffer qua SharePoint REST + PdfViewer; không biến -> iframe/URL SharePoint (cần đúng domain/quyền Office viewer). Môi trường phulongsit dev vẫn bật.

**Ảnh hưởng khi lấy bên nào:**

Lấy origin/v3.0.2 sẽ đặt lại biến =YES cho production Phú Long, có thể làm xem trước PDF dùng đường buffer SharePoint REST không còn phù hợp với hạ tầng mới (NO_PREPARE_SP=YES, domain sharepoint.net.vn). Lấy origin/V4.PL.0 giữ cấu hình mới.

**Đề xuất:**

Giữ origin/V4.PL.0 (env theo khách, đã có Quyết định D.4 trong báo cáo); hỏi Minh Hiếu/pipeline xem bỏ là cố ý hay do viết lại file; thử xem trước PDF trên UAT sau merge. Không tự thêm lại.

**Task / Bug bên V4.PL.0:**
- Không số: 'update pipeline fe rfa Phú Long' (71ad621c, MinhHieu 2026-07-08)

**Task / Bug bên v3.0.2:**
- Không có commit đổi biến này trên origin/v3.0.2 kể từ merge-base

**Đính chính so với báo cáo trước:**

Có bổ sung: báo cáo yêu cầu 'xác nhận cố ý bỏ ở cả 2 môi trường' nhưng chưa nêu commit và tác dụng. Commit 71ad621c (2026-07-08, MinhHieu). Tác dụng nằm ở 2 nơi (FilePreview.tsx:547 chỉ khi on-premise; core attachment-sp-service.ts:297 không phụ thuộc on-premise).

**Phát hiện mới (git không báo):**

Biến vẫn còn ở phulongsit/.env.development của origin/V4.PL.0 -> dev và production Phú Long hành vi xem PDF khác nhau.

**Chưa xác minh:**

Chưa xác minh có chủ ý hay không; chưa chạy xem trước PDF trên môi trường thật.

### P5 — AppSetting ENABLE_ACTIVITY_REQUEST_TEXT (commit 3125cc53): hậu tố 'tờ trình' ở nhãn lịch sử hoạt động

- **Rủi ro:** TB
- **Repo / file:** 01.libs/01.rfa/src/pages/01.rfa/01.rfa-detail/07.rfa-history-tab/RFATabHistoryDetail.tsx:frontend-rfa; 01.libs/01.rfa/src/commons/constants/index.tsx:frontend-rfa

**origin/V4.PL.0 làm gì:**

origin/V4.PL.0 commit 3125cc53 (thetv 2026-09-03, 'PL_Bổ sung key song ngữ/ tìm i18n của một số chỗ trên màn hình lịch sử/ thông báo'): constants/index.tsx:1217 thêm AppSettingCodeRFA.ENABLE_ACTIVITY_REQUEST_TEXT. RFATabHistoryDetail.tsx: dòng 29-32 `enableActivityRequestText = settings.getSettingAsBoolean(AppSettingCodeRFA.ENABLE_ACTIVITY_REQUEST_TEXT)`; dòng 100-133 getLabelByAction chọn nhãn EN (`isEn = i18n.language === 'en'`, dòng 109; dùng labelButton_*_en); dòng 146-157 getActivityLabel: nếu không có nhãn nút -> t(`...-activity-${action}`, action); nếu !enableActivityRequestText trả nhãn trần; ngược lại trả `${nhãn} ${t('...-activity-request','tờ trình')}`. Dùng ở dòng 221 (danh sách) và 239 (chi tiết).

**origin/v3.0.2 làm gì:**

origin/v3.0.2 RFATabHistoryDetail.tsx: không có setting này; dòng 208-210 và 230-237 luôn nối `${getLabelByAction(a)} ${t('...-activity-request','tờ trình')}` khi có nhãn nút, fallback t(`...-activity-${action}`, ACTIVITY_DEFAULT_LABEL[action] || action) (ACTIVITY_DEFAULT_LABEL dòng 24, 'handover-request'; thêm bởi 558f897b Task 114058). Không có nhãn EN.

**Khác nhau ở đâu:**

Trước 3125cc53 (và ở origin/v3.0.2): luôn 'Phê duyệt tờ trình'. Sau (origin/V4.PL.0): chỉ 'Phê duyệt' trừ khi AppSetting ENABLE_ACTIVITY_REQUEST_TEXT=true (mặc định false vì BE không seed - grep backend-rfa không thấy). Cộng thêm nhãn EN theo labelButton_*_en. Bản PL thay đổi hành vi mặc định cho cả khách hàng khác nếu merge.

**Ví dụ:**

Hoạt động APPROVE_TASK với nhãn nút 'Đồng ý'. origin/v3.0.2: 'đồng ý tờ trình'. origin/V4.PL.0 mặc định: 'đồng ý'; bật setting: 'đồng ý tờ trình'; ngôn ngữ en và có labelButton_approve_en='Agree': 'agree'.

**Ảnh hưởng khi lấy bên nào:**

Merge: file có conflict (mục 9 bảng 5.2). Nếu lấy getActivityLabel của PL, mọi khách hàng khác đang thấy 'tờ trình' sẽ mất hậu tố nếu không bật setting -> thay đổi giao diện không báo trước. Nếu lấy của v3.0.2 mất song ngữ cho Phú Long.

**Đề xuất:**

Dùng getActivityLabel của PL nhưng đảo mặc định: chỉ bỏ hậu tố khi setting tồn tại và =false; hoặc seed AppSetting ENABLE_ACTIVITY_REQUEST_TEXT=true cho khách hàng không phải PL; giữ ACTIVITY_DEFAULT_LABEL fallback (t(key, ACTIVITY_DEFAULT_LABEL[a.action] || a.action)).

**Task / Bug bên V4.PL.0:**
- Không số: 'PL_Bổ sung key song ngữ/ tìm i18n của một số chỗ trên màn hình lịch sử/ thông báo' (3125cc53, thetv 2026-09-03)

**Task / Bug bên v3.0.2:**
- 114058: Bàn giao tờ trình (558f897b, thêm ACTIVITY_DEFAULT_LABEL)

**Đính chính so với báo cáo trước:**

Có bổ sung. Báo cáo bảng 5.2 mục 9 mô tả đúng bản chất merge nhưng chưa nêu: (1) hành vi mặc định (setting rỗng) bỏ hậu tố 'tờ trình'; (2) fallback của PL thiếu ACTIVITY_DEFAULT_LABEL (báo cáo đã nhắc); (3) isEn so sánh chính xác i18n.language === 'en' (không nhận 'en-US').

**Phát hiện mới (git không báo):**

getSettingAsBoolean mặc định false cho setting không tồn tại là giả định (chưa đọc @ngo/core); nếu đúng thì đây là thay đổi hành vi ẩn.

**Chưa xác minh:**

Hành vi getSettingAsBoolean khi thiếu setting; có seed setting ở DB Phú Long hay không.
