# backend-rfa: so sánh `origin/V4.PL.0` (Phú Long, "V4.PL.0") với `origin/v3.0.2`

Repo: `D:/temp7/v4/backend-rfa`. Chỉ đọc, không checkout/merge/commit. Merge-base `4acff83` (2026-05-15). V4.PL.0 HEAD `f89b8af` (2026-12-15). v3.0.2 HEAD `d94a1ab` (2026-12-10).
Phạm vi: core + rfa (libs/rfa, jobs/rfa-jobs, hạ tầng build/deploy của repo).

## 0. Tóm tắt số liệu và phát hiện quan trọng

- V4.PL.0 có 128 commit riêng, trong đó 40 là merge commit. Còn **88 commit thường**.
- `git cherry origin/v3.0.2 origin/V4.PL.0` cho kết quả: **77 commit V4.PL.0 chưa có ở v3.0.2** và **11 commit đã có bản tương đương trong v3.0.2** (cùng patch-id, khác hash).
  - 11 commit đã có ở v3.0.2: `63181fd`, `3807957` (Bug 110178), `247da46` (Bug 110184), `26adee2` (Bug 110363), `147f11d` (Bug 110554), `424bc3f` (Task 110551), `53f2b9c` (fontsize), `a6b857c` (Bug 112993), `a9e5e1d`, `254d6e1` (script claude review), `4b6f849` (merge).
  - Hệ quả: `Bug 112993` (API `check-exist-export-template-name`) và `Bug 110363` (job skip quá SLA) **không phải tính năng riêng của V4.PL.0**. Một số hunk trong file conflict chỉ là phiên bản cũ hơn của chính thay đổi mà v3.0.2 đã làm tiếp.
- Trong 77 commit riêng, nhiều commit lặp "Sửa theo comment", `[DOCS-SYNC]` (chỉ sửa README), `.plans/*.md`. Code thật gom thành 12 nhóm ở mục A.
- Commit `1ec460c` (Task 115535, reset "Ngày nhận" khi YCBSTT) đã bị `068c9f6` ("revert commit") hoàn tác. **Net = 0**, tính năng này không có trong PL.
- `git merge-tree` cho 22 file conflict (đúng như đề bài). Danh sách khớp. Tree kết quả merge (chứa conflict marker) là `868372c`, dùng để đọc vùng conflict.
- **Phát hiện lớn về dependency**: v3.0.2 đã nâng `@ngo/backend` 0.5.59 -> **0.7.81**, `@ngo/backend-entity` 0.1.63 -> **0.2.28**, xóa `nj-request-scope` và `express-http-context` (import `NJRS_REQUEST` chuyển sang `@ngo/backend`). V4.PL.0 dừng ở `@ngo/backend` **0.6.51**, `backend-entity` 0.1.63 và vẫn dùng `nj-request-scope` (78 chỗ). Sau merge phải lấy dependency của v3. Còn sót `import ... from 'nj-request-scope'` ở các file conflict: `request-type.service.ts:27`, `integration.service.ts:491`, `workflow.service.ts:54` (tính theo tree `868372c`).
- **Phát hiện lớn về logic ngầm** (git merge sạch nhưng sai chức năng): xem mục 2.2 (customStatusEn thiếu ở các điểm ghi do v3.0.2 thêm; `handleAutoAddFile` đổi hành vi mặc định; khả năng `startWorkflow` giờ throw).
- **Bảo mật** (ngoài phạm vi merge nhưng nên báo): `.azure-pipelines/azure-pipelines.claude.yml:52-53` chứa `ANTHROPIC_API_KEY` ở dạng plaintext hardcode, ở **cả V4.PL.0 lẫn v3.0.2** (v3.0.2 dòng 52-53 cũng vậy). Khuyến nghị thu hồi/rotate key và chuyển sang variable group.

---

## A. THEO COMMIT (`git log --no-merges origin/v3.0.2..origin/V4.PL.0`)

Ký hiệu: [PL] = chỉ có ở V4.PL.0; [=v3.0.2] = đã có bản tương đương ở v3.0.2.

| # | Nhóm | Task/Bug | Tác giả, ngày | Commit | Làm gì (đọc từ diff) |
|---|---|---|---|---|---|
| A1 | Số đếm sidebar: tối ưu + cache + invalidation | Tối ưu api count-sidebar; Bug 112909 | TanDN 05-15; sonni 07-28..08-05; xson2582002 07-30 | `716b4a2`, `f8d328b`, `ec1e758`, `0020808`, `b223031`, `30b1fdd` [PL] | (1) `libs/rfa/src/environments/index.ts:4-5` thêm env `COUNT_SIDEBAR_CACHE_TTL` (mặc định 120) và `COUNT_SIDEBAR_MAX_COUNT` (mặc định 1000). (2) `request.dal.ts` + `workflow-task.dal.ts`: thêm `maxCount`, chèn `$limit` trước `$facet` khi `countOnly`. (3) `count-sidebar.service.ts:59,68`: cache theo user (`count-sidebar:{userId}`), `invalidateCache`, `invalidateSidebarCacheForUsers`. (4) Gọi invalidate sau approve/reject/return/skip/start và trong `sendMailToApproves`. (5) `forwardRef` cho `RequestService` và `CountSidebarService` để tránh vòng DI. |
| A2 | Link email RFA qua `APP_LINK_BASE_URL` | #119011 | longh 12-14 | `faeb80b`, `71ea264` [PL] | Thêm `rfa-email-link.helper.ts` (`buildRfaEmailLink`, `normalizeAppLinkBaseUrl`: chỉ nhận HTTPS, bỏ `/` cuối). Có base: link `{base}/open/rfa/{id}[/approve|/return]`. Không có: giữ `{appUrl}{rfaDetailPath}/{id}`. Áp vào `email.service.ts`, job `overdue-mail.ts`, `notificationNeedToHandleMail.ts`, `mail.service.ts`. Thêm key `APP_LINK_BASE_URL`. |
| A3 | Chống 201 giả và task mồ côi khi `startWorkflow` lỗi + quyền trình | #119647 | longh 12-14..15 | `b26ec8d`, `91ec2dc`, `e03ea92`, `f75696d` [PL] | `workflow-start.service.ts`: nhớ `createdWorkflowId`, `createdTaskIds`, cờ `requestStatusUpdated`. Nếu lỗi trước khi cập nhật request: hard-delete workflow/task vừa tạo và **`throw error`** (trước đây nuốt lỗi). Controller `workflow-actions.controller.ts:85-92`: cho phép `createdBy`, `requester` hoặc `isSystemAdmin`, dùng `throw` thay vì `return new C403Exception`. |
| A4 | Tự động phê duyệt khi trùng người trình (viết lại) | Task 116901; Bug 111285; Bug 111257; V4.PL.0 bug "bỏ qua bước khi không tích check trùng" | hadh 06-09, 06-19, 10-30; FX\thetv 10-23 | `f48eaf0`, `8dd4d61`, `9584780`, `931ebe7` [PL] | `f48eaf0`: **xóa** khối tự duyệt inline ở `startWorkflow` và `approveWorkflow`; thêm `WorkflowApproveService.autoApproveTasksOfRequester` (`workflow-approve.service.ts:1285`) và `getAutoApproveByRequesterDescription` (`:1352`, lấy mô tả từ i18n key `rfa-detail-auto-approve-approver-is-requester`). Xử lý mọi task của bước có approver = requester, ở cả bước đầu, bước kế tiếp (`nextStepAutoApprove` `:636`) và `restartWorkflow`. Thêm tham số cuối `autoApproveByRequester` cho `approveWorkflow` (`:160`). `8dd4d61`: tìm user theo `$or [loginName, workEmail]` ở approve/cancel/reject/return/workflow.service; `toUserLoginName: workEmail || loginName` ở `sendMailToApproves`. `9584780`, `931ebe7`: sửa `getListStepWithSkipDuplicate` ở `workflow-start.service.ts:765-790` (xét tất cả bước sau, thêm `hasConflictWithNonSkippable`). |
| A5 | Trạng thái tùy chỉnh song ngữ VI/EN | Task 116217 | sonni 10-15 | `c23673b` [PL] | `RequestEntity.customStatusEn` (`request.entity.ts`); DTO `customStatusEn` (create/update validation); `IJsonWorkflowConfig`: `customStatusEn`, `statusEn_{approved,rejected,returned,keep_decision,request_to_update,resume}`, `ExtraItem.customStatusEn`, `StepJumpRule.customStatusEn`; `updateStepJump` trả thêm `statusEn`, `nextStatusEn`; ghi `customStatusEn` ở approve/reject/return/skip/revoke/cancel/start/restart/request-to-change; thêm vào field list của report, car, meeting, `fieldsGetByIdKeys`, `disableDataWhenClone`. |
| A6 | Xuất thông tin tờ trình / mẫu xuất / watermark / lịch sử duyệt | 116210, 116209, 116833, 112652, 111658; bug A4 ngang; ký nhiều người; bảo lưu | sonni; FX\thetv; Hoang Long | `0c49317`, `e560400`, `e31fc65` (116210); `d4286f1` (116209); `e176af1` (116833); `a78bcc8` (112652); `adeb6c9` (111658); `7197735`, `e688ffa` (A4 ngang); `cbf715f`, `d5bbea7`, `aad1b5e` (nhiều người ký); `9fb3745`, `f30db86`, `91eb97f` (bảo lưu); `d7efb2f` (ẩn bước khi in lịch sử); `31a6332` (KPI) [PL] | 116210: bước có `autoAddFileExportEformWhenApproval` chọn được `exportTemplates` riêng; xóa `handleGetExportTemplates`; `handleAutoAddFile(request, exportTemplates)` (`workflow.service.ts:1406`) xuất đúng khổ của từng mẫu. 116209: cờ `isWatermarkApproverStep`, `[rfa_final_approver]`, `[rfa_approved_date/time]` lấy theo bước đó (`request.service.ts:4834`). 116833 cùng vùng. 112652: gom field người duyệt, thêm nhánh bảo lưu (`KEEP_DECISION`, `DECISION_KEPT`). 111658: merge field `rfaRequesterEmail` (`request.service.ts:3439`). A4 ngang: gửi `pageWidth=297`, `pageHeight=210` khi layout landscape (`request.service.ts:3361`). Nhiều người ký: mỗi người một khối ảnh + họ tên + giờ. `d7efb2f`: cờ `hideStepWhenPrintApprovalHistory`, lọc ở `request.service.ts` (:7093, :7373) và `integration.service.ts:241`. `31a6332`: hoán đổi cột "Tháng đánh giá"/"Mã nhân viên" trong báo cáo KPI. |
| A7 | Reset field eForm khi quay bước/trình lại | Task 115118 (tienpt); 115535 (net 0) | tienpt 09-23..24; sonni 09-29 | `2725e31`, `4630e5a`, `d1eaf3b`, `fcd5127`, `1880c85`, `69f399f`, `fa07a38`, `f10cb1b`, `131a5c6` [PL]; `1ec460c`+`068c9f6` triệt tiêu | `WorkflowService.resetMarkedFieldsForRequest` (`workflow.service.ts:1825`): duyệt cây `eform.settings`, field có `config.toStepUuid` sẽ bị `$unset` khỏi `dataEform` khi: start/restart (bắt buộc), nhảy ngược bước trong `updateStepJump` (`:369`), `requestToChange` có bước nhảy (`workflow-request-to-change.service.ts:182`). Dùng `EFormService.unsetDataEformFields` (`e-form.service.ts:38`, update atomic `$unset`) và ghi activity log `RESET_EFORM_FIELD = 'reset-eform-field'` (`consts/index.ts:1449`). |
| A8 | Thông báo người đã/đang duyệt khi bị từ chối | không rõ số task (commit ghi "V4.PL.0 - Bổ sung cấu hình gửi thông báo...") | FX\thetv 10-06 | `6f6eae3` [PL] | Cờ cấu hình `alertApprovedInAllStepsRejected` (`WorkflowSettingNotification`); `getRejectPreviousApprovers` (`workflow-sendemail.service.ts:1114`) gom approver các bước <= bước hiện tại; gửi template mới `EmailTemplate.TASK_REJECT_PREVIOUS_APPROVERS` (`consts/index.ts:905`). |
| A9 | Ký số: DMS đồng bộ khi quy trình có ký số | Bug 114741 | sonni 09-15 | `c6813a6`, `5749c45` [PL] | `digi-sign.service.ts:~970`: `await updateOne({dmsId}, {user})`, log, chỉ lưu khi `dmsId` có giá trị. Các thay đổi CMC (110551/110554/fontsize) đã có ở v3.0.2 [=v3.0.2]. |
| A10 | Job: update user handle, skip quá SLA, tách job ký số | Bug 110034; Bug 110363; (không số) | haihm 05-09, 05-15; hadh 05-16; thetvfxp 07-03 | `43afc87`, `def5fbd` [PL]; `26adee2` [=v3.0.2]; `b357ffa`, `ebc17d7` [PL nhưng nội dung đã tương đương v3.0.2] | `update-user-handle-request.ts:38`: bật lại `ENABLE_JOB_UPDATE_USER_HANDLE`, đổi sang `em.nativeUpdate` (`:110`). Tách job ký số/RFA bằng env `IS_DIGISIGN_JOB`: v3.0.2 đã có `9591bab` với nội dung giống hệt (`git diff origin/v3.0.2 origin/V4.PL.0` trống cho `ecosystem.job.config.js`, `jobs/index.ts`, `services/index.ts`). Hai file còn lại khác vì lý do khác: `app.module.ts` (v3.0.2 có Mongo OIDC, V4.PL.0 có heartbeat RabbitMQ), `environments/index.ts` (v3.0.2 có thêm `cronMonthlySuppliesReminder`). RabbitMQ heartbeat ở `app.module.ts:49`. |
| A11 | CI/CD, Docker, deploy V4.PL.0 | 117274; không số | tienpt 11-06; MinhHieu 07-08; thetvfxp | `29a48bb`, `bed72fd` [PL] | `Dockerfile`: `NODE_OPTIONS="--openssl-legacy-provider --dns-result-order=ipv4first"`. `azure-pipelines.phulong*.yml`: template `.80`. `docker-compose.phulong.job.yml`: thêm service `nodejs-phulong-digisign-job` (`VAULT_SECRET_PATH=phulongsit-digisign-job`). `docker-compose.phulong.yml:12`: đổi host Traefik thành `phulong.sharepoint.net.vn`. |
| A12 | Dependency và script | Task 116191 | thaihk 10-14 | `f05c607` [PL] | `package.json`: `@ngo/backend` 0.6.51; **xóa ~20 script** (rfav4, afotech*, ngosit*, thadicosit*, ...) và chỉ giữ `phulongsit`. Yêu cầu từ tool tạo tài khoản ký nội bộ. |
| A13 | Review PR bằng Claude, README | nhiều | TanDN; AI Docs-Sync Bot | `254d6e1`, `a9e5e1d` [=v3.0.2]; `56c608f`, `cb8892a` (pipeline claude) | `azure-pipelines.claude.yml` và xóa `scripts/claude_pr_review.py`: v3.0.2 đã làm y hệt (diff v3-PL trống). Các `[DOCS-SYNC]` chỉ sửa README/CLAUDE.md. |

Ghi chú: commit `4630e5a`/`2725e31` có đụng `e-form.controller.ts`, `request.controller.ts` nhưng sau đó bị gỡ (diff cuối V4.PL.0 so với merge-base không còn hai file này).

---

## B. THEO CODE: 22 FILE CONFLICT

Quy ước: "v3.0.2" = `git diff 4acff83 origin/v3.0.2 -- <file>`, "V4.PL.0" = `git diff 4acff83 origin/V4.PL.0 -- <file>`. Rủi ro: T = thấp, V = vừa, C = cao.

### B.1 Bảng tổng hợp

| # | File | Hàm/vùng conflict | V4.PL.0 làm gì | v3.0.2 làm gì (cùng vùng) | Loại trừ nhau? | Đề xuất giải | Rủi ro |
|---|---|---|---|---|---|---|---|
| 1 | `CLAUDE.md` | khối "Run background jobs" | Thay lệnh `yarn rfav4:rfa-jobs` bằng ghi chú `IS_DIGISIGN_JOB` | giữ `rfav4:rfa-jobs` + thêm `rfav4:rfa-jobs-sign` | Không (tài liệu) | Gộp: giữ lệnh yarn của v3.0.2, thêm ghi chú env của V4.PL.0 | T |
| 2 | `jobs/rfa-jobs/.../jobs/skip-task-overdue.ts` | `mainFunction` (nhánh tính `newDueDate`) | `26adee2`: thêm tham số `startDate`, đổi điều kiện thành `newDueDate <= now`, bỏ `+7h` | Bản **mới hơn** của cùng Bug 110363 (`76894aa`, `8cf04a5`, `d93a3da`): logging, `hoursSkip===0` skip ngay, vẫn `< now+7h`, `outcomeAfterSkip` mặc định APPROVED, `else if` rõ ràng | **Có** (cùng điều kiện, khác nhau `<= now` và `< now+7h`) | **Lấy v3.0.2 nguyên bản** (V4.PL.0 chỉ là bản cũ của cùng bug, git cherry xác nhận `26adee2` đã có tương đương). Không áp lại thay đổi V4.PL.0 | T |
| 3 | `.../overdue-mail/mail/mail.service.ts` | import đầu file | thêm `buildRfaEmailLink` | thêm `AppSettingService` (EMAIL_WHITELIST) | Không | Gộp hai import: `buildRfaEmailLink, EmailService, RequestEntity` và `AppSettingService, GroupService, UserService`. Nhớ sửa thêm `JobMailService.appLinkBaseUrl` đã có ở phần auto-merge | T |
| 4 | `libs/rfa/.../workflow-actions.controller.ts` | `startWorkflow` handler `:85-92` | #119647: cho `createdBy`/`requester`/`isSystemAdmin`, `throw` | Bug 111056 (`6e5ee43`): cho thêm `requester`, nhưng `return new C403Exception` (trả đối tượng, không throw) | Cùng ý, V4.PL.0 là superset | **Lấy V4.PL.0** (`isSystemAdmin` đã dùng ở v3.0.2 nên type có sẵn) | T |
| 5 | `count-sidebar.dal.ts` (2 hunk) | import; `getCountSidebar` | thêm `maxCount: environment.countSidebarMaxCount` vào 2 call `getTodo`/`getMyRequests` | Viết lại: lọc type, `uniqBy` theo chữ ký, `mapWithConcurrency` (4), `filterValuesOf` (có `requester` cho màn tài liệu mượn); import `ListingConfigEntity`, `ECM_URLS`, bỏ `BorrowDocumentFilterStatus` | Gộp được | Lấy v3.0.2 làm nền, **thêm `maxCount: environment.countSidebarMaxCount` vào 2 call trong `mapWithConcurrency`**, giữ `import { environment }` | V |
| 6 | `count-sidebar.service.ts` (2 hunk) | import; `getCountSidebar` | cache theo env TTL (mặc định 120s), `invalidateCache`, `invalidateSidebarCacheForUsers`, `forwardRef(RequestService)` | `static countSidebarInFlight` gộp request song song, TTL cứng 30s, `NJRS_REQUEST` từ `@ngo/backend`, thêm cache cho `getDocumentBorrowDashboard` | Không loại trừ nhưng có **race**: invalidate trong lúc in-flight đang tính, sau đó `set` ghi đè số cũ | Gộp: giữ in-flight của v3.0.2 + `invalidateCache` của V4.PL.0; TTL = `environment.countSidebarCacheTtl` (xem QĐ1); khi invalidate thì xóa luôn entry trong `countSidebarInFlight`; import: `forwardRef, Inject, Injectable, Optional` và `NJRS_REQUEST` từ `@ngo/backend` | V |
| 7 | `email.service.ts` | `parseBody`: khối `if (appUrl && (request \|\| task))` (:707) | `buildRfaEmailLink` + `APP_LINK_BASE_URL`; điều kiện `(appUrl \|\| appLinkBaseUrl)` | Bug 118389 (`rfaDetailPath.replace(/\/+$/, '')` bỏ `/` thừa) + `activeTabSuffix = comment ? '&activeTab=Exchange' : ''` gắn vào link VIE/ENG/title/code | **Có** (cùng các biến `linkVIE/linkENG/linkTitle/linkCode`) | Gộp: nâng `buildRfaEmailLink` nhận thêm `activeTabSuffix` và `.replace(/\/+$/,'')` cho `rfaDetailPath`; ở nhánh có `APP_LINK_BASE_URL` chưa xác minh FE route `/open/rfa/{id}` có hỗ trợ `activeTab=Exchange` (query param) | V |
| 8 | `integration.service.ts` | **cả file** (1 hunk lớn) | thêm `isStepHiddenFromApprovalHistory` (2 hàm lọc) | Task 112410 (`9ca9a65`) chuyển file từ CRLF sang LF + đổi import `NJRS_REQUEST`. Nội dung thực chỉ 1 dòng | Không (conflict do line-ending) | Lấy bản v3.0.2 (LF) rồi **áp tay 2 hunk lọc ẩn bước của V4.PL.0** (V4.PL.0 `integration.service.ts:241`) | T |
| 9 | `request-type.service.ts` | import | giữ `NJRS_REQUEST` từ `nj-request-scope` | Chuyển sang `@ngo/backend` | Có | **Lấy v3.0.2** (xóa dòng import `nj-request-scope`). Phần `checkExistExportTemplateName` đã có ở v3.0.2 (Bug 112993) | T |
| 10 | `request.dal.ts` | `getMyRequests` đoạn `countOnly` (~:1932) | `limitStage` trước `$facet` | Thay `$facet+$unwind` bằng `$count` (nhanh hơn) | Gộp được | `...limitStage, { $count: 'count' }`. **Phải đồng bộ cách đọc kết quả**: `count.count` thay vì `count.paginate.count` | V |
| 11 | `workflow-task.dal.ts` (2 hunk) | `getTodo` `countOnly` (2 nhánh: Upcoming và thường) | `limitStage` sau `$replaceRoot` | v3.0.2 bỏ `$replaceRoot`, dùng `$group {_id:'$request'}` + `$count`, trả `count.count` | Gộp được | Nhánh Upcoming: `$group` -> `...limitStage` -> `$count`; nhánh thường: `...limitStage` -> `$count`. Tuyệt đối không dùng lại `count.paginate.count` | V |
| 12 | `workflow-approve.service.ts` (2 hunk) | import; `approveWorkflow` khối `dataStatusDocuments` (`:987`) | V4.PL.0 (Bug 110184 `247da46`, đã có ở v3.0.2) gate theo `isStepCompleted`/percent | v3.0.2 mở rộng: `verifyBorrowTime` -> `CONFIRMED`, cùng gate, `else if` | Có nhưng v3.0.2 là superset | **Lấy v3.0.2** cho hunk `dataStatusDocuments`; import: `NJRS_REQUEST` (v3.0.2) **và** `I18nService` (V4.PL.0 cần cho `getAutoApproveByRequesterDescription`) | V |
| 13 | `workflow-loader.service.ts` | `resolveRuleApprovers`/lấy người xử lý theo field tùy chỉnh (`:524`) | Bug 110178 (đã có ở v3.0.2): cộng dồn `principalIds` | v3.0.2 mở rộng: `fieldNameCustom` nhiều đường dẫn phân cách `;` | Có nhưng v3.0.2 là superset | **Lấy v3.0.2** | T |
| 14 | `workflow-reject.service.ts` (2 hunk) | import; nhánh tạo task bước kế (`:387`) | thêm `statusRequestEn = nextData.statusEn` | bọc trong `if (nextData.returnToRequester) {...} else {...}` | Gộp được | Lấy cấu trúc v3.0.2 và **thêm** `statusRequestEn = nextData.statusEn \|\| ''` ở nhánh else; nhánh `returnToRequester` đặt `statusRequestEn = nextData.statusEn \|\| ''`. Import: `forwardRef` + `NJRS_REQUEST` | V |
| 15 | `workflow-return.service.ts` (2 hunk) | import; nhánh bước kế (`:450`) | thêm `statusRequestEn` | thêm `isReturnStepBeforeCurrent`, `returnToRequester` | Gộp được | Như #14 (giữ `isReturnStepBeforeCurrent` của v3.0.2, thêm `statusRequestEn`). **Chú ý**: v3.0.2 đã chuyển `statusRequest = nextData.status` vào nhánh else nên khối V4.PL.0 cũ bị trùng lặp phải xóa | V |
| 16 | `workflow-sendemail.service.ts` (3 hunk) | `sendMailToApproves` | thêm `invalidateSidebarCacheForUsers` ở đầu; `toUserLoginName = workEmail \|\| loginName` | v3.0.2: chữ ký mới `(tasks, rfa, sendChecker?, disableSendMail?) : Promise<string[]>`, Power Automate (`body`), `DISABLE_SEND_MAIL_BY_LOGIN_NAME`, `sentTaskUuids` | Gộp được nhưng **ngữ nghĩa `toUserLoginName` mâu thuẫn** với Power Automate | Lấy chữ ký v3.0.2, đặt khối `invalidateSidebarCacheForUsers` ở đầu hàm; `toUserLoginName`: giữ `loginName` của v3.0.2 (trường dùng cho PA) -> **chưa xác minh** PA có chấp nhận email, xem QĐ11 | V |
| 17 | `workflow-start.service.ts` | cuối `startWorkflow` (`:763`) | thay khối tự duyệt inline bằng `autoApproveTasksOfRequester`; `sendEmailAfterStartWorkflow(itemId)` | v3.0.2: `sendEmailAfterStartWorkflow(itemId, undefined, disableSendMail)`, giữ khối tự duyệt cũ | Có (tự duyệt) | Gộp: dùng dòng `sendEmailAfterStartWorkflow(itemId, undefined, disableSendMail)` của v3.0.2 + `await autoApproveTasksOfRequester(...)` của V4.PL.0, xóa khối inline | V |
| 18 | `workflow.service.ts` (2 hunk) | import; `updateStepJump` tính `status`/`nextStatus` (`:669`) | cấu trúc `if/else` có `statusEn`, `nextStatusEn` | thêm `actionType === 'request_to_update'` (`status_request_to_update`, `nextStatus = undefined`), `returnToRequester` | **Có**: V4.PL.0 viết lại đúng đoạn v3.0.2 thêm nhánh | Lấy cấu trúc V4.PL.0, **thêm nhánh `request_to_update`** (`status = jumpSetting?.status_request_to_update`, `statusEn = jumpSetting?.statusEn_request_to_update`, `nextStatus = undefined`); thêm `statusEn` vào kết quả `returnToRequester`; giữ import `STEP_JUMP_RETURN_REQUESTER`, `WorkflowOutcome`, `WorkflowStatus`, `RFAActivityLogType`; bỏ `endsWith` | C |
| 19 | `package.json` (2 hunk) | `scripts`, `dependencies` | purge script, `@ngo/backend` 0.6.51, giữ `nj-request-scope` | thêm script `dojisit`, `kdi:rfa-jobs`, `rfav4:rfa-jobs-sign`; `@ngo/backend` 0.7.81, `backend-entity` 0.2.28, xóa `nj-request-scope`, `express-http-context` | Có | Lấy toàn bộ v3.0.2; chỉ thêm script `phulongsit` của V4.PL.0 | V |
| 20 | `yarn.lock` (4 hunk) | lock | theo V4.PL.0 | theo v3.0.2 | Có | Bỏ cả hai, chạy lại `yarn install` sau khi giải `package.json` | T |
| 21 | `libs/rfa/README.md` | tài liệu | thêm mục V4.PL.0 | v3.0.2 có mục riêng | Không | Gộp tay (tài liệu) | T |
| 22 | `jobs/.../digi-sign/README.md` | add/add | file mới ở V4.PL.0 | file mới ở v3.0.2 | Không | Lấy v3.0.2, thêm đoạn V4.PL.0 nếu còn khác | T |

### B.2 Vùng conflict quan trọng, chi tiết

**B.2.1 `workflow.service.ts` `updateStepJump` (#18), mức C.**
- Cả hai bên cùng viết lại 1 đoạn gồm 2 biểu thức ternary (`status`, `nextStatus`).
- Nếu lấy nguyên bên V4.PL.0: mất hành động `request_to_update` -> khi yêu cầu bổ sung và nhảy bước, trạng thái `status_request_to_update` không được áp, `nextStatus` bị tính sai nhánh `else` (rơi vào `status_returned`). Chức năng Bug 115890 (v3.0.2 `74595a0`) vỡ.
- Nếu lấy nguyên bên v3.0.2: mất `statusEn`/`nextStatusEn`, các nơi V4.PL.0 gọi `nextData.statusEn` nhận `undefined` (không lỗi biên dịch vì kiểu union, nhưng EN rỗng).
- Cách gộp: xem bảng #18.

**B.2.2 `autoApproveWhenApproverIsRequester` (#12, #17).**
- V4.PL.0 (`f48eaf0`) xóa hoàn toàn logic cũ ở `approveWorkflow` (không còn đọc `AUTO_APPROVE_WHEN_APPROVER_IS_REQUESTER_DESCRIPTION`; chuyển sang i18n key `rfa-detail-auto-approve-approver-is-requester`) và ở `startWorkflow`.
- v3.0.2 vẫn giữ logic cũ (`workflow-approve.service.ts:355-377`, `workflow-start.service.ts:726-750` trên v3.0.2). Đã xác minh trên tree `868372c`: `workflow-approve.service.ts` không còn khối cũ (`let autoApproveWhenApproverIsRequester` không còn, auto-merge xóa sạch), nhưng `workflow-start.service.ts:766-790` vẫn còn **khối inline cũ của v3.0.2** nằm trong vùng conflict, người giải conflict phải xóa tay, nếu không tự duyệt sẽ chạy 2 lần (inline + `autoApproveTasksOfRequester`).
- Hệ quả khác với khách khác: mọi khách dùng setting bước này sẽ chuyển sang hành vi mới (tự duyệt cả bước kế và `restartWorkflow`, mô tả lấy từ i18n thay vì AppSetting).

**B.2.3 count-sidebar (#5, #6, #10, #11): ba logic cùng mục tiêu "nhanh" nhưng khác cơ chế.**
- V4.PL.0: cache TTL 120s có invalidation và giới hạn đếm (`$limit` 1000).
- v3.0.2: cache 30s, gộp request song song, bỏ query trùng, đếm bằng `$count`, giới hạn concurrency 4.
- Không loại trừ, cần gộp. Rủi ro: (a) `maxCount` mặc định 1000 làm **số đếm bị chặn ở 1000** với mọi khách (đổi hành vi), (b) kết quả `count.count` vs `count.paginate.count`, (c) race giữa invalidate và in-flight.

### B.3 Tệp git merge sạch nhưng cùng chức năng (xung đột ngầm)

| Chức năng | File auto-merge | Vấn đề |
|---|---|---|
| customStatusEn (A5) | `workflow-keep-decision.service.ts:263` (file có từ base 4acff83, cả V4.PL.0 lẫn v3.0.2 đều không sửa) | **Thiếu sót của chính V4.PL.0 (Task 116217)**, không phải do v3.0.2: `updateStepJump('keep-decision')` giờ trả `statusEn_keep_decision` nhưng service này chỉ ghi `customStatus` -> EN lạc hậu sau Bảo lưu. Cần vá khi merge |
| customStatusEn | `workflow-request-to-change.service.ts` nhánh nhảy bước mới của v3.0.2 (`jumpStepOnRequestToChange`, `customStatus: nextData.status`) | Không ghi `customStatusEn`. Cũng `notifyAfterRequestToChange` (v3.0.2) không bị ảnh hưởng |
| customStatusEn | `report.service.ts` (2 chỗ chọn `customStatus`), `digi-sign.service.ts` | Không chọn `customStatusEn`. Cần khi FE/báo cáo EN cần (**chưa xác minh** có hiển thị EN ở các báo cáo này) |
| customStatusEn | `hand-over.service.ts:433` | v3.0.2 đã có `customStatusEn: 1` trong projection (cạnh `customStatus: 1` ở :432) dù v3.0.2 **chưa có** field này trên `RequestEntity` (grep v3.0.2 chỉ ra đúng 1 dòng). Vô hại ở v3.0.2; sẽ có tác dụng thật sau khi `request.entity.ts` của V4.PL.0 vào. Nguồn gốc dòng này ở v3.0.2 (có thể từ commit `1bb6a61` merge doji) **chưa xác minh**; cần đối chiếu để `customStatusEn` của Doji và V4.PL.0 cùng ý nghĩa |
| Watermark vs chức danh (116209 x v3.0.2 `[jobTitle_last_approver]`) | `request.service.ts` `[rfa_final_approver]` (V4.PL.0, `:4834-4853`) và `[jobTitle_last_approver]` (v3.0.2 đổi thành `wfFinal?.completedBy?.user?.jobTitle`, ngay cạnh) | Auto-merge sạch (hai hunk cách nhau vài dòng). Khi quy trình có bước `isWatermarkApproverStep`, **họ tên** lấy theo bước watermark còn **chức danh** và `[department_last_approver]` vẫn theo người duyệt cuối -> watermark có thể ghép tên người này với chức danh người kia. Cần V4.PL.0 xác nhận nghiệp vụ |
| Xuất tờ trình ẩn field (v3.0.2 Task 110145/114261/115097) x A4 ngang (V4.PL.0) | `request.service.ts:~3349-3361` | v3.0.2 chèn khối `fieldsHidden`/`getHiddenInternalNames` trước `const layout`; V4.PL.0 chèn hằng `A4_LANDSCAPE_*` sát đó. Hai hunk độc lập, cùng tồn tại được (đã đọc diff hai bên) |
| reset eForm (A7) | `workflow-request-to-change.service.ts:182` + `updateStepJump :369` | v3.0.2 đã thêm nhánh `requestToChange` -> `jumpStepOnRequestToChange` -> `updateStepJump('request_to_update')`. Nếu nhảy ngược bước thì reset chạy ở `updateStepJump`; reset ở `requestToChange:182` chỉ cho nhánh không nhảy (`jumpSetting_request_to_update`). Có thể ghi activity log 2 lần khi hai cái cùng kích hoạt. **Chưa xác minh** bằng chạy thật |
| Tự duyệt trùng người trình | `workflow-approve.service.ts` (`resolveRuleApprovers`, `returnToRequester`, `handleChaneApprover(user)` của v3.0.2) | Cùng file, khác vùng nên merge sạch, nhưng nhánh `nextData.returnToRequester` mới của v3.0.2 nằm trước khối tạo task bước kế nơi V4.PL.0 đặt `nextStepAutoApprove` (`:636`). Cần kiểm tra thủ công `nextStepAutoApprove` chỉ set khi có tạo task |
| `handleAutoAddFile` (A6) | `workflow-approve.service.ts:742,778` | V4.PL.0 đổi chữ ký thành `(request, exportTemplates)`, đã sửa 2 call site trong cùng file. v3.0.2 không có call site khác. OK |
| Email theo workEmail | `workflow-cancel/reject/return/approve/workflow.service.ts` | V4.PL.0 đổi `loginName` -> `$or [loginName, workEmail]`. v3.0.2 không có thay đổi tương đương; merge sạch, chỉ lợi |
| `RequestEntity` và DTO | `request.entity.ts`, `request.validation.ts` | V4.PL.0 thêm `customStatusEn`. v3.0.2 không thêm field mới ở vùng này. Sạch |
| Dockerfile | `Dockerfile` | Cả hai cùng nâng node 24 (giống nhau); V4.PL.0 thêm `--dns-result-order=ipv4first`. Sạch |

---

## 1. TÍNH NĂNG V4.PL.0 THÊM (v3.0.2 chưa có, không đụng file nào của v3.0.2 hoặc merge sạch)

| Tính năng | Commit | Ghi chú |
|---|---|---|
| Thông báo người đã/đang duyệt khi từ chối (A8) | `6f6eae3` | Cần: template email `TASK_REJECT_PREVIOUS_APPROVERS` + bật cờ cấu hình `alertApprovedInAllStepsRejected` |
| Reset field eForm theo `toStepUuid` (A7) | `2725e31`... | Cần FE: cấu hình `config.toStepUuid` trên field eForm |
| Xuất tờ trình: chữ ký nhiều người, bảo lưu, watermark theo bước, landscape A4, merge field email người trình, ẩn bước khi in lịch sử (A6) | nhiều | Cần FE: cờ `isWatermarkApproverStep`, `hideStepWhenPrintApprovalHistory`, `exportTemplates` trên bước |
| Báo cáo KPI đảo cột | `31a6332` | Chỉ BE |
| Link email theo `APP_LINK_BASE_URL` (A2) | `faeb80b` | Xung đột email.service (QĐ2) |
| startWorkflow chống mồ côi (A3) | `b26ec8d`... | Đổi hành vi throw |
| Reset ngày nhận YCBSTT (115535) | `1ec460c` | **Net 0**, đã bị revert, không có trong V4.PL.0 |
| Đồng bộ DMS khi ký số (114741) | `c6813a6` | Merge sạch |
| Job update user handle dùng `nativeUpdate` và cần bật setting | `43afc87` | Merge sạch nhưng cần setting (mục 4) |
| Tìm user theo `workEmail` cho tự duyệt (Bug 111285) | `8dd4d61` | v3.0.2 chưa có, là bug fix v3.0.2 đang thiếu |
| Tối ưu `skipWhenDuplicate` (Bug 111257 + 931ebe7) | `9584780`, `931ebe7` | Merge sạch, v3.0.2 không đụng hàm này |
| Heartbeat RabbitMQ job | `b357ffa` | `app.module.ts:49` |
| Pipeline/docker Phú Long | `bed72fd` | Chỉ liên quan V4.PL.0 |

## 2. TÍNH NĂNG BỊ VÊNH

### 2.1 Conflict trực tiếp
Xem B.1: tự duyệt (A4), count-sidebar (A1), link email (A2), trạng thái song ngữ x step jump (A5 x Bug 115890 của v3.0.2), skip quá SLA (Bug 110363), quyền trình (A3 x Bug 111056), `sendMailToApproves` (A1/A4 x Power Automate Task 110765).

### 2.2 Conflict ngầm (git sạch)
1. **Xuất mẫu tự động (Task 116210)** đổi hành vi mặc định (`workflow.service.ts:1406`, `workflow-approve.service.ts:742,778`):
   - v3.0.2 (và base): bước có `autoAddFileExportEformWhenApproval` tự xuất **mọi mẫu khổ dọc** của loại yêu cầu, lọc thêm theo `exportConfigs`.
   - V4.PL.0: chỉ xuất `step.exportTemplates`; **rỗng = không xuất file nào** (`exportTemplates ?? []`, chỉ `logger.log`, không throw). Chú thích trong `libs/rfa/README.md` V4.PL.0 nói "không chọn = xuất tất cả" là mô tả cũ: commit `e560400` ("bỏ logic chọn tất cả các templates") đã xóa cờ `exportTemplatesAuto`, và `.plans/PLAN-116210.md` ghi "FE lưu đúng mẫu user chọn, không chọn thì rỗng". Tức FE bản V4.PL.0 phải gửi **danh sách mẫu tường minh**; BE xử lý rỗng = không xuất. Mất luôn lọc `exportConfigs`/chỉ-khổ-dọc.
   - Hệ quả: cấu hình sẵn của mọi khách (không chọn mẫu) sẽ im lặng ngừng tự xuất. Đây là thay đổi phá vỡ tương thích ngược.
2. **customStatusEn thiếu ở điểm ghi mới của v3.0.2** (xem B.3).
3. **`startWorkflow` giờ throw** khi lỗi trước khi cập nhật request. Caller khác: `request-integration.service.ts:307` (v3.0.2, `await ... startWorkflow(result.id,..., true)` cho phiếu mượn ECM) trước đây không bao giờ throw; nay có thể làm hỏng luồng tích hợp. **Chưa xác minh** các caller khác ngoài grep.
4. **`jobs/rfa-jobs` `UpdateUserHandleRequest`**: V4.PL.0 yêu cầu AppSetting `ENABLE_JOB_UPDATE_USER_HANDLE` bật, v3.0.2 đang chạy luôn (dòng kiểm tra bị comment). Merge sạch nhưng nếu setting trống thì job **ngừng**.
5. **Import `nj-request-scope`** còn sót ở một vài file do V4.PL.0 base cũ; build sẽ lỗi nếu bỏ dependency (QĐ7).
6. **Gửi mail theo `workEmail`** (A4, `getRejectPreviousApprovers`, `sendMailToApproves`) bỏ qua cờ `DISABLE_SEND_MAIL_BY_LOGIN_NAME` của v3.0.2 (Task 111840). `getRejectPreviousApprovers` dùng `u.workEmail || u.loginName` mà không xét cờ.

## 3. TÍNH NĂNG V4.PL.0 "BỚT"/LỆCH

### 3.1 V4.PL.0 chỉ cũ hơn (không cố ý xóa)
V4.PL.0 tách từ 4acff83 (05-15), v3.0.2 có 430 commit mới. Toàn bộ các tính năng sau **có ở v3.0.2 và không có ở V4.PL.0** (231 file đổi):
- Power Automate: phê duyệt qua email (Task 110765, 103205 bảo mật; `PowerAutomateAuth`, `SkipSessionCheck`).
- Bàn giao công việc (114056/114058/114059, 117551/117553/117595, 116879), xóa phiếu ở màn danh sách (110180), đổi người trình khi soạn thảo (110555).
- Báo cáo: IT Ticket (111417...), xuất excel dữ liệu lớn (111487, 112414), xác nhận công/KPI.
- Rule engine: chuyển bước `returnToRequester`, `request_to_update` nhảy bước (115890, 115859, 116246), chọn người theo vai trò (110408, 115616, 115634).
- Thông báo người duyệt bước sau khi submit (110396), `DISABLE_SEND_MAIL_BY_LOGIN_NAME` (111840), `EMAIL_WHITELIST` (112273).
- Tài liệu mượn/trả (109861, 109967, 110438, 113138, 113139), VPP, nhắc tạo phiếu (110903), `CONFIG_APPROVED_REQUEST`, `CONFIG_CREATE_RFA_FROM_RFA` (112583).
- Nền tảng: `@ngo/backend` 0.7.81, Mongo OIDC (`DefaultAzureCredential`, `patchMongoOidcForCosmosDb`), `cacheProviders`, redis fix (112151), tối ưu thông báo từ v3.5 (113262), index/slow query log (112340).
- Hạ tầng deploy cho khách khác: pico, demov4-en, thanhthanh200, template 54/55, AKS (không liên quan V4.PL.0).

### 3.2 V4.PL.0 cố ý xóa/đổi
| Hạng mục | Chi tiết | Ảnh hưởng tới v3.0.2 |
|---|---|---|
| Logic tự duyệt cũ | `f48eaf0` xóa inline | Xem B.2.2 |
| `WorkflowService.handleGetExportTemplates` | xóa (116210) | v3.0.2 không có caller nào khác ngoài `handleAutoAddFile` (đã kiểm tra `git grep`) |
| ~20 script `package.json` | `f05c607` xóa (rfav4, afotech, ngosit, thadicosit, ...) | **Làm hỏng workflow dev của các khách khác nếu không giữ v3.0.2** (QĐ7) |
| `scripts/claude_pr_review.py` | xóa | v3.0.2 cũng xóa. Không ảnh hưởng |
| Host Traefik `phulongsit-api.sharepoint.com.vn` -> `phulong.sharepoint.net.vn` | đổi host | Chỉ liên quan deploy V4.PL.0 |

`git diff --diff-filter=D --name-only origin/v3.0.2...origin/V4.PL.0` chỉ có đúng **`scripts/claude_pr_review.py`**. V4.PL.0 không xóa file nào v3.0.2 còn dùng. Kiểm tra file đổi tên/di chuyển: không có ở cả hai nhánh (`git diff -M --name-status`).

## 4. SETTING / CONFIG CẦN CÓ SAU KHI LÊN V4.PL.0

### 4.1 AppSetting (collection setting/config trong DB)
| Key | Nguồn | Cần làm |
|---|---|---|
| `APP_LINK_BASE_URL` | `consts/index.ts:164`; đọc ở `email.service.ts`, `overdue-mail.ts`, `notificationNeedToHandleMail.ts` | Tạo nếu muốn link `/open/rfa/{id}`; phải là HTTPS. Rỗng = link cũ |
| `MOBILE_APP_PROMOTION` | `consts/index.ts:165` | Khai báo enum nhưng **không có chỗ dùng** trong BE (chưa xác minh FE) |
| `ENABLE_JOB_UPDATE_USER_HANDLE` | `update-user-handle-request.ts:38` | **Phải bật = true** (job tắt nếu thiếu) |
| `JOB_UPDATE_USER_HANDLE_LIMIT_CREATE` | cùng job | Đã có từ trước |
| `AUTO_APPROVE_WHEN_APPROVER_IS_REQUESTER_DESCRIPTION` | `consts/index.ts:248` | Hết được đọc ở V4.PL.0 (thay bằng i18n); giữ nguyên nếu chạy theo v3.0.2 |
| `CONFIG_WIDTH_IMAGE_SIGN_IN_EXPORT_RFA` | `request.service.ts` | Đã có |
| `URL_CREATE_NOTIF_ECM_FROM_RFA`, `DISABLE_SEND_MAIL_BY_LOGIN_NAME`, `EMAIL_WHITELIST`, `CONFIG_APPROVED_REQUEST` | do v3.0.2 thêm | Không cần cho V4.PL.0 nhưng sẽ có tác dụng sau merge |
| CMC sign config `additionalWidth`, `additionalHeight`, `fontSize` | `digi-sign.service.ts:65-66, 344-345` | Cấu hình `configCMC` hiện có; thiếu = hệ số 1 |

### 4.2 Bản ghi dữ liệu (i18n, template, cấu hình quy trình)
| Hạng mục | Nguồn | Cần làm |
|---|---|---|
| I18n key `rfa-detail-auto-approve-approver-is-requester` (vi/en) | `workflow-approve.service.ts:1356` | Thêm vào collection i18n; thiếu thì dùng mặc định tiếng Việt trong code |
| Email template `TASK_REJECT_PREVIOUS_APPROVERS` | `consts/index.ts:905` | Tạo trong kho mẫu email workflow (entity `WorkflowEmailEntity`, tên collection chưa xác minh), nếu không thì mail không gửi (lỗi bị nuốt, chỉ log) |
| Cờ cấu hình `alertApprovedInAllStepsRejected`, `isWatermarkApproverStep`, `hideStepWhenPrintApprovalHistory`, `exportTemplates`, `customStatusEn`, `statusEn_*`, `toStepUuid` | `IJsonWorkflowConfig.ts`, `WorkflowStepConfig.ts`, `WorkflowConfig.ts`, `workflow.service.ts:71` | Lưu trong JSON cấu hình quy trình và eForm settings, **cần FE** (ngoài phạm vi core+rfa BE) |
| Entity `RequestEntity.customStatusEn` | `request.entity.ts` | Field mới trong Mongo, nullable, **không cần migration**; không có index |
| Activity log `reset-eform-field` | `consts/index.ts:1449` | FE cần nhãn hiển thị (chưa xác minh) |

### 4.3 Biến môi trường
| Biến | Nguồn | Mặc định | Ghi chú |
|---|---|---|---|
| `IS_DIGISIGN_JOB` (`YES`/trống) | `jobs/.../environments/index.ts:14`, `ecosystem.job.config.js:2,29` | trống | `YES` chỉ chạy `CreateCert` + `DigiSignService`; trống chạy toàn bộ job RFA. Pm2 name: `rfav2-digi-sign-jobs` / `rfav2-jobs` |
| `COUNT_SIDEBAR_CACHE_TTL` | `libs/rfa/src/environments/index.ts:4` | 120 (giây) | v3.0.2 cứng 30s |
| `COUNT_SIDEBAR_MAX_COUNT` | `libs/rfa/src/environments/index.ts:5` | 1000 | `0` = tắt giới hạn (`maxCount > 0` mới áp). Mặc định 1000 sẽ chặn số đếm |
| `VAULT_SECRET_PATH=phulongsit-digisign-job` | `.docker/docker-compose.phulong.job.yml:17` | - | Cần tạo path Vault mới cho job ký số V4.PL.0 |
| `NODE_OPTIONS` | `Dockerfile` | `--openssl-legacy-provider --dns-result-order=ipv4first` | |

### 4.4 Pipeline, Docker
| File | Nội dung |
|---|---|
| `.azure-pipelines/azure-pipelines.phulong.yml:12`, `.job.yml` | dùng `azure-pipelines.template.80.yml` / `.80.job.yml` (có ở v3.0.2, v3.0.2 đã bỏ 1 lần push harbor `6d1fbcc`) |
| `.docker/docker-compose.phulong.job.yml:5-18` | 2 container: `nodejs-phulong-rfa-job` (`phulongsit`), `nodejs-phulong-digisign-job` (`phulongsit-digisign-job`), image `backend-nodejs-rfa-job:phulong` |
| `.docker/docker-compose.phulong.yml:12` | host Traefik `phulong.sharepoint.net.vn` |
| `Dockerfile:1,14` | node 24 (v3.0.2 cũng đã 24) |

### 4.5 package.json / dependency
- Lấy `@ngo/backend` 0.7.81 và `@ngo/backend-entity` 0.2.28 của v3. **Chưa xác minh** package 0.7.81 export đủ những gì V4.PL.0 cần (`I18nService`, `ActivityLogService`: v3.0.2 đã dùng cả hai từ `@ngo/backend`, nên khả năng cao đủ).
- Thêm script `phulongsit` (`package.json` V4.PL.0 dòng cuối `scripts`).
- Không cần thư viện mới ở V4.PL.0: `@nestjs/cache-manager`, `cache-manager` đã có từ base.
- Chạy lại `yarn install` để sinh `yarn.lock`; **chưa chạy build/tsc** vì chỉ đọc.

### 4.6 Quyền (permission)
- API mới `POST /request-type/check-exist-export-template-name`: không có `@Permissions` (giống `check-exist-code`). v3.0.2 đã có sẵn (Bug 112993).
- V4.PL.0 không thêm `PermissionType` mới.

### 4.7 Cron/job
- Không thêm cron mới. Thay đổi tách job theo `IS_DIGISIGN_JOB` đã có ở v3.
- Job `SkipTaskOverDue`: lấy bản v3.0.2 (có log).
- Job `UpdateUserHandleRequest`: xem 4.1.

---

## QUYẾT ĐỊNH CẦN CHỐT

1. **Số đếm sidebar** (cache/giới hạn). Lựa chọn: (A) giữ v3.0.2 thuần (TTL 30s, in-flight), bỏ invalidation và `maxCount` của V4.PL.0; (B) gộp: v3.0.2 + `invalidateCache` V4.PL.0 + env TTL + `maxCount`. **Đề xuất B**, nhưng đặt mặc định `COUNT_SIDEBAR_CACHE_TTL=30` và `COUNT_SIDEBAR_MAX_COUNT=0` để không đổi hành vi các khách khác, và set 120/1000 qua env riêng cho PL. Xử lý race invalidate/in-flight.
2. **Link email**: (A) chỉ v3.0.2 (bỏ `APP_LINK_BASE_URL`); (B) gộp `buildRfaEmailLink` + `activeTab=Exchange` + bỏ `/` cuối. **Đề xuất B**; xác nhận FE có route `/open/rfa/{id}` trước khi bật `APP_LINK_BASE_URL`.
3. **Tự duyệt khi trùng người trình**: (A) giữ logic cũ v3.0.2; (B) lấy viết lại của V4.PL.0 cho mọi khách. **Đề xuất B**, thông báo các khách khác vì đổi hành vi (xử lý cả bước kế và trình lại, mô tả lấy từ i18n). Phải tạo i18n key.
4. **Tự xuất mẫu eForm khi duyệt (116210)**: (A) lấy V4.PL.0 nguyên bản (rỗng = không xuất); (B) gộp có fallback: nếu `step.exportTemplates` rỗng thì dùng logic cũ (`handleGetExportTemplates`, giữ lại hàm). **Đề xuất B**, tránh phá cấu hình sẵn có của khách khác.
5. **Trạng thái tùy chỉnh song ngữ (`customStatusEn`)**: (A) bỏ; (B) giữ V4.PL.0 và vá các điểm ghi do v3.0.2 thêm (`workflow-keep-decision.service.ts:263`, `jumpStepOnRequestToChange`, `returnToRequester`, `request_to_update`). **Đề xuất B**.
6. **`updateStepJump`** (conflict C): lấy cấu trúc V4.PL.0 + thêm nhánh `request_to_update` của v3.0.2 (xem B.2.1). Không có lựa chọn thay thế an toàn; cần test thủ công bước nhảy khi "yêu cầu bổ sung".
7. **`package.json`/dependency**: (A) lấy V4.PL.0 (0.6.51, giữ `nj-request-scope`); (B) lấy v3.0.2 + script `phulongsit`. **Đề xuất B** bắt buộc (nếu không PL-added code lệch API với core mới và mất ~20 script của v3.0.2). Regenerate `yarn.lock`, xóa nốt các `import 'nj-request-scope'` còn sót.
8. **`startWorkflow` throw khi lỗi (#119647)**: (A) lấy V4.PL.0 (throw, xóa task mồ côi); (B) giữ v3.0.2 (nuốt lỗi). **Đề xuất A**, nhưng rà soát caller `request-integration.service.ts:307` và các job gọi `startWorkflow`.
9. **Quyền trình `startWorkflow`**: V4.PL.0 (superset: `createdBy`/`requester`/`isSystemAdmin`, `throw`). **Lấy V4.PL.0**.
10. **`skip-task-overdue.ts`**: (A) v3.0.2, (B) PL. **Đề xuất A** (V4.PL.0 chỉ là bản cũ của Bug 110363). Cần xác nhận với nghiệp vụ V4.PL.0 rằng quy tắc `< now+7h` của v3.0.2 là đúng, vì V4.PL.0 từng đổi thành `<= now`.
11. **Email người duyệt: `workEmail` hay `loginName`** (`sendMailToApproves`, `getRejectPreviousApprovers`). Bằng chứng `.plans/fix-approver-email-vs-loginname.md` (V4.PL.0, `8dd4d61`): ở môi trường V4.PL.0 `loginName` là domain username, không phải email; Power Automate dùng `toUserLoginName` làm địa chỉ gửi và callback `approve-automate`/`reject-automate` gửi lại đúng giá trị đó làm `approverEmail`. Lựa chọn: (A) giữ `loginName` của v3.0.2; (B) `workEmail \|\| loginName` + tra user bằng `$or [loginName, workEmail]` của V4.PL.0 (2 chiều). **Đề xuất B** (A làm PA gửi mail tới username không phải email và callback tra sai). Thêm: `getRejectPreviousApprovers` và các chỗ fallback `loginName` phải tôn trọng cờ `DISABLE_SEND_MAIL_BY_LOGIN_NAME` của v3.
12. **Job `UpdateUserHandleRequest`**: (A) giữ luôn chạy như v3.0.2; (B) cần bật `ENABLE_JOB_UPDATE_USER_HANDLE` như PL. **Đề xuất B** và đặt setting = true trên môi trường V4.PL.0 (nếu không job tắt).
13. **`integration.service.ts` (CRLF/LF)**: lấy bản v3.0.2 (LF) và áp tay 2 hunk lọc bước ẩn. Không normalize EOL toàn repo trong lần merge này.
14. **Dockerfile `--dns-result-order=ipv4first`** và docker/pipeline V4.PL.0: **lấy V4.PL.0** (chỉ thêm, không ảnh hưởng khách khác ngoài NODE_OPTIONS; xác nhận có chấp nhận cho mọi môi trường). Tạo Vault path `phulongsit-digisign-job`.
15. **Bảo mật**: `azure-pipelines.claude.yml:52-53` có khóa plaintext ở cả hai nhánh. Đề xuất thu hồi khóa và chuyển sang variable group (ngoài phạm vi merge).
16. **Hunk lấy nguyên v3.0.2** (không cần bàn): `workflow-loader.service.ts`, `workflow-approve.service.ts` hunk `dataStatusDocuments`, `request-type.service.ts` import, `CLAUDE.md` (gộp tay), README (gộp tay).

### Cách xác minh còn thiếu
- Chưa chạy `tsc`/build/test (chỉ đọc). Cần build sau khi giải conflict, đặc biệt kiểu `nextData` (`statusEn` trên union `returnToRequester`), `forwardRef` import ở `workflow-skip.service.ts`, DI vòng `CountSidebarService` <-> `RequestService` <-> `Workflow*Service`.
- Chưa xác minh FE: route `/open/rfa/{id}`, màn cấu hình `exportTemplates`/`toStepUuid`/`customStatusEn`, nhãn activity log.
- Chưa xác minh Power Automate nhận `toUserLoginName` là loginName hay email.
