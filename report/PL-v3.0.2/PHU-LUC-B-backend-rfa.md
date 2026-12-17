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


---

# Cập nhật quét lại ngày 2026-12-17 (tip mới, xem mục 0 của `BAO-CAO-MERGE-PL-V3.0.2.md`)

> Phần dưới thay thế các số liệu và nhận định cũ ở phía trên khi có mâu thuẫn. Chỉ đọc, chưa build/test.

## RESCAN backend-rfa: 10 commit PL mới (`f89b8af..aebcf38`) lên `origin/v3.0.2` (`528faa7`)

Repo `D:/temp7/v4/backend-rfa`. Chỉ đọc (log/show/diff/merge-tree). Merge-base `4acff83ca5`. Tip PL `aebcf38` (2026-12-16). Tip v3.0.2 `528faa7` (2026-12-17). Số dòng `PL:` là dòng trong `aebcf38`, `v3:` là dòng trong `origin/v3.0.2`, `M:` là dòng trong cây merge-tree `a4af834` (có marker conflict).

### Tóm tắt

- 10 commit, 18 file, +1840/-326, tác giả `longh`, 2026-12-15..16, thuộc 5 ticket: #120044, #119952, #120214, #120252, #120248. Cộng thêm `.plans/PLAN-120044.md`.
- Đã soát khoảng 58 hàm/lớp/trường (bảng B). Không hàm nào chồng với code Doji (`updateReferrersAndNotify` v3:3072, `shareOutside` v3:6960, `currentHandler` v3:7967, `completedDate: null` ở `workflow-revoke.service.ts`): PL không đụng các vùng đó.
- Conflict hiện tại: **24 file** (báo cáo cũ 22). **2 file MỚI conflict do 10 commit này: `libs/rfa/src/services/request/request.service.ts` (2 vùng) và `jobs/rfa-jobs/src/app/services/digi-sign/digi-sign.service.ts` (2 vùng).** Tip v3.0.2 mới (`528faa7`) chỉ thêm hạ tầng rfa-platform (compose, pipeline, script), không thêm conflict. 3 file cũ trở nên nặng hơn: `integration.service.ts` (PL +683 dòng, nhưng bản chất vẫn là lệch CRLF/LF), `request-type.service.ts` (vẫn chỉ 1 dòng import), `package.json`.
- Rủi ro cao nhất:
  1. **Phụ thuộc build**: PL bump `@ngo/backend` 0.7.83 từ nhánh core-lib `V4.PL.0`. Nhánh đó KHÔNG chứa `origin/v3.0.2` của core-lib (0.7.81). v3.0.2 không có `signature-tick.ts` nên import `computeTickSignatureSizes`, `resolveTickDigiSignAccount`, `resolveTickSignatureAsset` sẽ lỗi biên dịch. Phải merge core-lib trước, publish phiên bản mới (> 0.7.83), rồi rfa mới dùng được. Không được dùng 0.7.83 của PL (mất tính năng v3) hay 0.7.81 (thiếu helper).
  2. **Hồi quy ngầm trong conflict `parseFooterTemplate`**: nếu lấy PL nguyên văn, `[jobTitle_last_approver]` quay về `last(approvers)?.jobTitle`, mất bản sửa `ad02fce` (#111178, v3.0.2, nhóm duyệt lấy nhầm chức danh thành viên cuối). Phải chép lại `wfFinal?.completedBy?.user?.jobTitle` vào helper (`M:5431`).
  3. **#120248 mở rộng break quyền**: `requestTypes` rỗng giờ khiến `addAndUpdateDelegation` break quyền trên TẤT CẢ phiếu của người ủy quyền (trước đó không phiếu nào). Đúng nghiệp vụ nhưng tải SharePoint lớn.
  4. **#120214 đổi payload gửi DMS cho mọi khách có `creatDms`** (mặc định thêm `transferMode`, `preRenderedFooter`), và `getDmsReceiverFields` tắt kiểm tra chứng chỉ TLS (`rejectUnauthorized: false`).
- QĐ mới đề xuất: N1..N5 ở mục D. Cập nhật QĐ 22/23 (phiên bản core-lib).

### A. Bảng commit (10 commit)

| Hash | Ngày | Ticket | Tác dụng | File | Tác động |
|---|---|---|---|---|---|
| `6748e5d` | 2026-12-15 | #120044 | Hỗ trợ `SIGNATURE_TICK_MODE` (dấu tích xanh thay ảnh chữ ký) ở xuất PDF/trang ký và job ký số nội bộ; tạo helper cục bộ `signature-tick.helper.ts` | `digi-sign.service.ts` (jobs), `request.service.ts`, `consts/index.ts`, `services/index.ts`, `request/index.ts`, `signature-tick.helper.ts` (mới) | Sau cờ AppSetting `SIGNATURE_TICK_MODE` (mặc định tắt). Có sửa lỗi `data:image/png;base64,undefined` ở `getBase64Signature` (không cờ) |
| `c819264` | 2026-12-16 | #120044 | Bỏ helper cục bộ, dùng helper chung từ `@ngo/backend@0.7.83`; sửa nhẹ `digi-sign` | cùng nhóm file + `package.json`, `yarn.lock`, `.plans/PLAN-120044.md` | Phụ thuộc core-lib mới (rủi ro #1) |
| `4762cb3` | 2026-12-15 | #119952 | Watermark nhiều bước, mẫu câu và nhãn trạng thái riêng theo bước, footer DMS dựng sẵn | `watermark-footer.helper.ts` (mới, 234 dòng), `request.service.ts` (+379), `integration.service.ts` (+11), `IJsonWorkflowConfig.ts`, `WorkflowStepConfig.ts` | Có đổi mặc định cho mọi khách (xem B) |
| `9ed9551` | 2026-12-15 | #120214 | DMS: người nhận (4 nguồn), người ký thực tế, quy tắc file đính kèm eForm/biến thể file | `integration.service.ts` (+701), `request-type.entity.ts`, `request-type.validation.ts`, `request-type.controller.ts`, `request-type.service.ts` | Opt-in theo loại tờ trình, nhưng payload gửi DMS đổi cho mọi khách có `creatDms` |
| `f6a707f` | 2026-12-15 | #120252 | Hạn chế tải tài liệu khi tờ trình Đã phê duyệt: cấu hình trên quy trình + `canDownloadRequestFiles` + cờ `canDownloadFiles` | `request.controller.ts`, `request.service.ts`, `workflow.entity.ts`, `IJsonWorkflowConfig.ts`, `WorkflowConfig.ts`, `workflow-expanded.service.ts`, `download-permission.util.ts` (mới) | Opt-in qua `restrictDownloadWhenCompleted`. Riêng `throw C403` mới đổi hành vi chung |
| `66dfb96` | 2026-12-15 | #120252 | Gộp util vào `RequestService`, xóa `download-permission.util.ts` | `request.service.ts` | Refactor |
| `60efd20` | 2026-12-15 | #120252 | Sửa populate `groups` khi kiểm `downloadAllowPrincipals` | `request.service.ts` | Sửa lỗi |
| `0a0026a` | 2026-12-15 | #120248 | Sửa kiểm tra ủy quyền khi `requestTypes` rỗng, và đk `requestTypes?.length` ở break quyền; thêm `workflow-delegation-query.helper.ts` | `workflow-delegation-setting.service.ts`, helper (mới) | Đổi hành vi mặc định (khách có ủy quyền không chọn loại phiếu) |
| `2b0007c` | 2026-12-15 | #120248 | Inline query vào service, xóa helper | `workflow-delegation-setting.service.ts` | Refactor |
| `ba8dd86` | 2026-12-15 | #120248 | Dùng `{ $eq: [] }` không `as any`, giới hạn cho `requestTypes` | `workflow-delegation-setting.service.ts` | Refactor |

Net `f89b8af..aebcf38`: 18 file; hai helper trung gian (`signature-tick.helper.ts`, `download-permission.util.ts`, `workflow-delegation-query.helper.ts`) đã bị xóa trong chính chuỗi commit, KHÔNG còn ở tip.

### B. Bảng theo hàm / lớp / trường

Ký hiệu: Cờ = có nằm sau cờ/opt-in không. Doji = chồng code Doji. Base = merge-base `4acff83ca5` đổi gì cùng vùng (đối chiếu `git diff 4acff83ca5 origin/v3.0.2`).

#### B1. `libs/rfa/src/services/request/request.service.ts`

| # | Hàm | PL làm gì (PL:dòng) | v3.0.2 (v3:dòng) | Base đổi gì cùng vùng | Mặc định đổi khách khác? | Cờ | Doji |
|---|---|---|---|---|---|---|---|
| 1 | `canDownloadRequestFiles` (MỚI) | PL:1209-1348. Tính quyền tải: chỉ chặn khi `status === Approved` và `wfConfig.restrictDownloadWhenCompleted`; cho phép requester, principal/nhóm, phòng ban (đọc lại DB để tránh cache AuthGuard, có cả phòng ban cha), người đã duyệt thủ công ở bước `downloadAllowSteps` | KHÔNG có | không | Không (trả `true` khi không bật) | `restrictDownloadWhenCompleted` | Không |
| 2 | `buildWatermarkFooterContext` (MỚI, private) | PL:5032. Gom logic cũ của `parseFooterTemplate` + `resolveWatermarkStepResult`; trả `placeholders` | KHÔNG | không | Có (xem hàng 4) | Không | Không |
| 3 | `buildPreRenderedFooterForDms` (MỚI) | PL:5122. Dựng footer1/footer2/textExport/requestTypeFooter/status/approvedText cho DMS; `catch` trả `undefined` | KHÔNG | không | Chỉ khi DMS gọi | Không | Không |
| 4 | `parseFooterTemplate` | PL:5170. Rút gọn thành `buildWatermarkFooterContext` + `extractRequestTypeFooterTemplate` + `replaceFooterPlaceholders` | v3:5042. Khác PL ở **một chỗ**: `[jobTitle_last_approver]` = `wfFinal?.completedBy?.user?.jobTitle` (`ad02fce`, #111178) | `ad02fce` (2026-06-04) chỉ có ở v3.0.2, KHÔNG có ở PL (đã kiểm `merge-base --is-ancestor`) | **Có**: (a) thay thế MỌI lần xuất hiện placeholder (cũ: chỉ lần đầu); (b) `[rfa_approved_date/time]` rỗng khi chưa có `approvalDate` (cũ: ngày giờ hiện tại); (c) `[current_user]`, `department` có `?.` an toàn | Không | Không |
| 5 | `exportEForm` | PL:3378. `rfaCompletedBy`/`rfaCompleted` lấy từ bước watermark khi Approved; `textFooter1` chọn mẫu bước > mẫu loại tờ trình > `FOOTER1`; `status` qua `resolveWatermarkStatusLabel('eform')`; thêm `footerRequestType` (`EXPORT_PDF_FOOTER_REQUEST_TYPE`) | v3:3509. 5 hunk của v3 (`6dbe73f` 114261, `2b2e38e` 114256, `1dd59a9` 115097, `855b62d` 110145, Doji merge) + `currentTask` (dùng cho `curStepUuid`, `M:3756,3838`) | 5 commit trên | **Có**: eForm export giờ áp footer theo loại tờ trình (trước chỉ `FOOTER1`); chỉ khi khách đã cấu hình `EXPORT_PDF_FOOTER_REQUEST_TYPE` | Không | Không (Doji merge chỉ đụng `createdNewRequestFromRequest`, `getAllDelegatedOfRequest`, `updateReferrers*`) |
| 6 | `createFilePDF` | PL:5193. Footer1/2, `textExport`, `requestTypeFooter`, nhãn trạng thái, `approvedText` dựng từ context; ảnh ký tick (`signatureTickMode`) ở nhánh `enableSignExport`/`enableSignApproved` | v3:5133 (không đổi vùng này theo base) | không | Nhãn: cũ `'Đã phê duyệt'`, mới `printStatusLabel` (mặc định vẫn `'Đã phê duyệt'`) nên không đổi; `requestTypeFooter` gửi `'.'` khi dùng mẫu bước | Tick sau `SIGNATURE_TICK_MODE`; footer bước sau `watermarkTemplate` | Không |
| 7 | `generateImageSign` | PL:4321. Nhánh tick: dùng 1 ảnh tick cho mọi người duyệt đã `completedBy`, thêm `requester` nếu `status != Draft`, bề rộng tối đa 48px | v3:4399 (không đổi) | không | Không | `SIGNATURE_TICK_MODE` | Không |
| 8 | `getBase64Signature` | PL:7388. Trả `undefined` (thay vì `data:image/png;base64,undefined`) khi không có ảnh | v3:7280 | không | **Có, không cờ** (sửa lỗi, vô hại) | Không | Không |
| 9 | `getExportDigitalSignedPage` | PL:7415. Tick: ảnh 48px thay ảnh ký tay; `signed` dời lên trước dùng | v3:7307 | không | Không | `SIGNATURE_TICK_MODE` | Không |
| 10 | Constructor `RequestService` | PL: `@Inject(forwardRef(() => IntegrationService))` | v3: không forwardRef | không | Không | Không | Không |

Conflict thực tế trong file: **2 vùng** (mục C).

#### B2. `libs/rfa/src/services/request/watermark-footer.helper.ts` (MỚI, PL:1-234, không có ở v3.0.2)

| # | Hàm | Việc làm | Ghi chú |
|---|---|---|---|
| 11 | `resolveWatermarkStepResult` (PL:62) | Chọn bước đã tick `isWatermarkApproverStep` ở **vòng lớn nhất toàn tờ trình**, chỉ task `APPROVED`, `!jobAction`, `!parentId`, có `completedBy`; lấy bước đứng sau cùng (`stepWorkflow`) | Đổi so với 116209 cũ: cũ lấy `.find` bước đầu tiên và vòng mới nhất CỦA bước đó, không loại `jobAction`. Cấu hình 1 bước tick: đa số trùng; khác khi bước đó chưa duyệt ở vòng hiện tại (mới: fallback người ở bước cuối; cũ: lấy vòng trước) và khi duyệt bằng job (`jobAction`) |
| 12 | `extractRequestTypeFooterTemplate` (PL:140) | Đọc JSON `EXPORT_PDF_FOOTER_REQUEST_TYPE` theo `requestType.code` | Không ném lỗi, trả `undefined` |
| 13 | `resolveFooterTemplates` (PL:165) | Thứ tự: mẫu bước (chỉ Approved) > mẫu loại tờ trình > `FOOTER1` | |
| 14 | `resolveWatermarkStatusLabel` (PL:199) | `print`: nhãn bước > mặc định `'Đã phê duyệt'`; `eform`: `customStatus` > nhãn bước > tên trạng thái | |
| 15 | `replaceFooterPlaceholders` (PL:225) | split/join, thay mọi lần xuất hiện | Nguồn thay đổi mặc định ở hàng 4 |

#### B3. `libs/rfa/src/services/integration/integration.service.ts` (+683)

| # | Hàm | PL làm gì (PL:dòng) | v3.0.2 | Base | Mặc định đổi | Cờ | Doji |
|---|---|---|---|---|---|---|---|
| 16 | `createDMSFromRFA` | PL:141. Chạy song song `findAll`; thêm `requestTypeService.findById` (các field `dms*`) và `workflowTasksService.findAll`; điều kiện đổi `dataEforms` thành `dataEforms?.length`; gọi `resolveDmsReceivers`, `buildPreRenderedFooterForDms`, `resolveDmsSigner`, `buildDmsExportFiles` | v3:51 (chỉ khác PL ở import `NJRS_REQUEST` và line-ending) | `9ca9a65` đổi CRLF thành LF | **Có**: mỗi lần đồng bộ thêm vài truy vấn + dựng footer; `dataEforms` rỗng giờ bỏ qua êm thay vì ném lỗi rồi `catch` | Chỉ khách có `creatDms` + `toDMS` | Không |
| 17 | `resolveDmsReceivers` (MỚI) | PL:317. 4 nguồn: người trình, người xử lý thực tế ở bước (vòng cuối, loại `NON_HUMAN_OUTCOMES`, `jobAction`), "luôn gửi cho", trường người trên eForm; lọc user/nhóm/phòng ban đã xóa | KHÔNG | không | Không (trả `undefined` nếu không có `dmsReceiverTargetField` + nguồn) | `dmsReceiver*` của request type | Không |
| 18 | `resolveDmsSigner` (MỚI) | PL:476. Người ký = người duyệt ở bước tick `isWatermarkApproverStep`, hoặc bước cuối | KHÔNG | không | Gửi thêm `dmsSigner` cho mọi khách | Không | Không. **Lệch nội bộ PL**: dùng `steps.find` (bước tick ĐẦU), còn helper footer chọn bước tick SAU CÙNG. Khi tick nhiều bước, người ký DMS khác người ghi trên watermark |
| 19 | `buildPreRenderedFooter` (MỚI) | PL:503. Ủy quyền cho `RequestService.buildPreRenderedFooterForDms` | KHÔNG | không | Không | Không | Không |
| 20 | `getEformAttachmentFieldKeys` (MỚI) | PL:507. Lấy các field `ATTACHMENT` từ `formTemplate.eFormSettings` | KHÔNG | không | Không | `hasNewFileConfig` | Không |
| 21 | `buildDmsExportFiles` (MỚI) | PL:532. Chưa cấu hình `dmsFileRules`/`dmsIncludeHistoryFile`: giữ hành vi cũ nhưng thêm `transferMode: 'RAW'` (file đã ký) hoặc `'PDF'`, `preRenderedFooter`. Có cấu hình: biến thể `ORIGINAL/SIGNED/APPROVAL_STAMP/APPROVAL_STAMP_HISTORY` (hậu tố `_goc`, `_kyso`, `_xacnhan`, `_xacnhan_lichsu`), file lịch sử `LichSuPheDuyet_<mã>.pdf`, khử trùng tên | KHÔNG | không | **Có**: payload mọi khách thêm `transferMode`, `preRenderedFooter`; DMS phải bỏ qua/hiểu field lạ | `dmsFileRules`, `dmsIncludeHistoryFile` | Không |
| 22 | `callAPICreateDMS` | PL:760. Thêm tham số `dmsReceivers`, `dmsSigner` vào body | v3:189 | không | Chỉ thêm khóa khi có giá trị | Không | Không |
| 23 | Helper/const cục bộ | `FILE_VARIANT_SUFFIX`, `CHILD_TASK_STATUSES`, `NON_HUMAN_OUTCOMES`, `toEntityId`, `appendFileSuffix`, `deduplicateExportFileNames`, `isAttachmentLike`, `extractAttachmentArray`, `DmsReceiversPayload`, `DmsPreRenderedFooter` (trùng tên interface với `watermark-footer.helper.ts`, nhưng khai báo riêng ở đây: PL:42-55, xuất ở 2 nơi) | KHÔNG | không | Không | Không | Không |
| 24 | Constructor | PL: thêm `DepartmentService`, `RequestTypeService`, `FormTemplateService`, `@Inject(forwardRef(() => RequestService)) RequestService` | v3 không | không | Vòng phụ thuộc `RequestService` <-> `IntegrationService` (đã `forwardRef` hai phía) | Không | Không |

#### B4. Request type: entity, validation, controller, service

| # | Hàm/trường | PL làm gì | v3.0.2 | Base | Mặc định | Cờ |
|---|---|---|---|---|---|---|
| 25 | `RequestTypeEntity` 7 trường: `dmsReceiverTargetField`, `dmsReceiverRequester`, `dmsReceiverSteps`, `dmsReceiverPrincipals`, `dmsReceiverEformField`, `dmsFileRules`, `dmsIncludeHistoryFile` (+ `DmsFileVariant`, `DmsFileRule`, `DmsReceiverPrincipalItem`) | `request-type.entity.ts` | KHÔNG có; v3 có thêm 23 dòng khác (trường Doji/khác) | khác trường | Không (nullable, không cần migrate) | Không |
| 26 | `createRequestTypeValidation`, `updateRequestTypeValidation` | Thêm `dmsConfigValidationFields` và `.custom(validateDmsIntegrationConfig)`: khi `creatDms` mà có nguồn người nhận thì bắt buộc `dmsReceiverTargetField`; cấm trùng `dmsFileRules.source`. Lỗi `helpers.error('any.custom', ...)` | v3 thêm 24 dòng validation khác (auto-merge sạch) | khác trường | Chặn lưu cấu hình sai (chỉ khi `creatDms`) | `creatDms` |
| 27 | `RequestTypeController.getDmsReceiverFields` (`GET /request-types/dms-receiver-fields`) | Đặt trước `/:id`; KHÔNG có `@Permissions` (giống `getById`) | không | không | Không | Không |
| 28 | `RequestTypeService.getDmsReceiverFields` | Suy URL `.../receiver-fields` từ `API_CREATE_DMS_FROM_RFA`; `axios.get` timeout 15s; **`rejectUnauthorized: false`** khi HTTPS; lỗi trả `[]` | KHÔNG | v3 thêm `checkExistExportTemplateName` (không chồng) | Không | Không |

#### B5. Cấu hình quy trình (JSON và lớp)

| # | Trường | PL làm gì | v3.0.2 | Mặc định |
|---|---|---|---|---|
| 29 | `IJsonWorkflowConfig`: `restrictDownloadWhenCompleted`, `downloadAllowRequester`, `downloadAllowSteps`, `downloadAllowPrincipals`, `downloadAllowDepartments` (`01.IJsonWorkflowConfig.ts`) | thêm 5 trường (#120252) | KHÔNG | tất cả `undefined` = không hạn chế |
| 30 | `WorkflowConfig` lớp: 5 trường + gán trong constructor + `toJson()` | `01.WorkflowConfig.ts` | KHÔNG (v3 thêm 8 dòng khác) | như trên |
| 31 | `IJsonWorkflowStepConfig` / `WorkflowStepConfig`: `watermarkTemplate`, `watermarkStatusText` (mới); `isWatermarkApproverStep` đổi ngữ nghĩa thành "có thể tick nhiều bước" | thêm trường, gán constructor, và **`toJson()` nay xuất `isWatermarkApproverStep`, `watermarkTemplate`, `watermarkStatusText`** (trước đó `isWatermarkApproverStep` không có trong `toJson()` nên bị rơi khi qua lớp) | KHÔNG (v3 sửa 15 dòng khác ở file này) | `undefined` = hành vi cũ. Comment cũ "mỗi quy trình chỉ 1 bước" lỗi thời, và `libs/rfa/README.md:188-194` cũng vậy |
| 32 | `WorkflowExpanded.canDownloadFiles?` (`workflow.entity.ts`) | thêm trường | KHÔNG | không |
| 33 | `WorkflowExpandedService.buildWorkflowExpanded` (`workflow-expanded.service.ts`, PL:598) | gọi `requestService.canDownloadRequestFiles(request, curUser, allTasksOfWorkflowDocs)` và trả `canDownloadFiles` | v3 sửa 140 dòng (Doji merge), auto-merge sạch với 3 dòng của PL. `findById` đã có `fields: ['requester','workflow','status',...]` nên đủ dữ liệu | Thêm 1 lần gọi/lần mở phiếu; trả `true` khi không bật |

#### B6. `libs/rfa/src/controllers/request/request.controller.ts` (#120252)

| # | Hàm | PL làm gì | Mặc định đổi |
|---|---|---|---|
| 34 | `POST /createPDFNode` (M:576) | sau `checkPermissionView` thêm `canDownloadRequestFiles` -> `403`; **`catch` nay `if (e instanceof C403Exception) throw e`** | **Có, không cờ**: trước đó mọi 403 (kể cả `checkPermissionView`) bị gói thành 500 `Unexpected`; nay trả 403 thật. FE nào đang bắt mã 500 để báo lỗi sẽ đổi hành vi |
| 35 | `GET /createPDFNodeMobile/:requestId` (M:626) | như trên | như trên |
| 36 | `POST /getExportDigitalSignedPage` (M:664) | như trên | như trên |

Khoảng hở (thông tin cho QĐ): gate chỉ phủ 3 endpoint trên và cờ `canDownloadFiles` cho FE. KHÔNG phủ `POST /export-e-form` (`request.controller.ts:452`), `/export-rfa-follow-document-template` (765), `/export-amvn` (782), các endpoint copy/clone/sync file (873, 895, 913, 1310) và việc tải thẳng file SharePoint. Hạn chế tải vì vậy là "ẩn ở FE + chặn một phần ở BE".

#### B7. `workflow-delegation-setting.service.ts` (#120248)

| # | Hàm | PL làm gì | v3.0.2 | Base | Mặc định |
|---|---|---|---|---|---|
| 37 | `checkIsDelegated` (PL:140) | Bỏ `$or` 2 nhánh; dùng `$and: [ {$or: [toDate null, toDate >= now]}, {$or: [requestTypes null, requestTypes {$eq: []}, requestTypes = id loại phiếu]} ]` | v3:139 giống base (chỉ khác import `NJRS_REQUEST`) | `9ca9a65` chỉ đổi import | **Có**: ủy quyền lưu `requestTypes: []` trước đây KHÔNG khớp (người được ủy quyền không xử lý được) nay khớp = áp dụng mọi loại phiếu. Khi task không có `requestType.id` vẫn khớp nhánh null/rỗng |
| 38 | `addAndUpdateDelegation` (PL:231) | `if (dataSource.requestTypes?.length)` thay `if (dataSource.requestTypes)` | v3:231 | không | **Có (rủi ro)**: `requestTypes` rỗng trước đây tạo `requestType: {$in: []}` (0 phiếu) nay không lọc loại phiếu: break quyền toàn bộ phiếu `viewers = originalPrincipal` có `siteContentUrl`. `dataSource.workflows` vẫn dạng truthy nên `[]` -> `$in: []` -> 0 phiếu (không nhất quán với `requestTypes`) |

#### B8. `jobs/rfa-jobs/.../digi-sign/digi-sign.service.ts` (#120044)

| # | Hàm | PL làm gì | v3.0.2 | Base | Mặc định | Cờ |
|---|---|---|---|---|---|---|
| 39 | Hàm xử lý job ký (trong `handle`, PL:136-330) | Đọc thêm `SIGNATURE_TICK_MODE`, `SIGNATURE_TICK_IMAGE_URL`, `SIGNATURE_INFO_IMG`; nhánh tick: `resolveTickDigiSignAccount`, `resolveTickSignatureAsset`, `computeTickSignatureSizes`; cho phép user không có ảnh ký; thiếu ảnh tick -> `jobFail` | v3: không | v3 đổi CMC `additionalWidth/Height`, `fontSize`, bỏ hệ số `0.685` trong `convertAsposeToSign` (diff base..v3 của file) | Thêm 3 lần đọc AppSetting mỗi job (không đổi kết quả khi tắt) | `SIGNATURE_TICK_MODE` |
| 40 | Khối CMC `convertAsposeToSign(cur, {...targetSize}, heightConfig)` (PL:~380) | `targetSize = tickSizes?.fullInfoSignatureSize \|\| sign?.fullInfoSignatureSize \|\| {420,120}` | v3 giữ `{...sign.fullInfoSignatureSize}` và nhân `additionalWidth/Height` | diff base..v3 của file | Mặc định khi không có `sign` và không tick: kích thước cố định 420x120 | tick |
| 41 | Khối tự xếp `page === 0` (PL:~690) | Tick: `calculateAutoGridPosition` (MỚI, lưới không chồng/tràn theo khổ trang thực); không tick: công thức cũ lùi vào nhánh `else` | v3: công thức cũ (chỉ khác thụt lề) | v3 chỉ reformat `existedWidth` | Không đổi khi tắt tick | tick |
| 42 | Gọi `signLoginNameCmc(account...)` -> `resolvedAccount` | giữ chữ ký hàm có `fontSize` của v3 | v3 có `fontSize: number = 12` | diff base..v3 của file | Không | Không |

#### B9. Khác

| # | Mục | Ghi chú |
|---|---|---|
| 43 | `package.json`: `@ngo/backend` `0.6.51` -> `0.7.83` | Xem C, QĐ 22/23. `@ngo/backend-entity` PL giữ `0.1.63`, v3.0.2 `0.2.28` |
| 44 | `yarn.lock` | 4 vùng conflict; sinh lại sau khi có core-lib mới |
| 45 | `.plans/PLAN-120044.md` | Tài liệu. Không conflict |

Không có thay đổi: `request.entity.ts`, DAL, workflow-approve/reject/return/start/sendemail (không có trong 18 file).

### C. Conflict (`git merge-tree --write-tree --name-only origin/v3.0.2 origin/V4.PL.0`)

Tree kết quả `a4af8347bb9eea1ac9c46dc957d2c8df834ab302`. 24 file conflict.

| # | File | Trạng thái so với báo cáo cũ |
|---|---|---|
| 1 | `CLAUDE.md` | cũ |
| 2 | `jobs/rfa-jobs/src/app/jobs/skip-task-overdue.ts` | cũ |
| 3 | `jobs/rfa-jobs/src/app/services/digi-sign/README.md` | cũ |
| 4 | **`jobs/rfa-jobs/src/app/services/digi-sign/digi-sign.service.ts`** | **MỚI** (#120044) |
| 5 | `jobs/rfa-jobs/src/app/services/overdue-mail/mail/mail.service.ts` | cũ |
| 6 | `libs/rfa/README.md` | cũ |
| 7 | `libs/rfa/src/controllers/workflow-actions/workflow-actions.controller.ts` | cũ |
| 8 | `libs/rfa/src/services/count-sidebar/count-sidebar.dal.ts` | cũ |
| 9 | `libs/rfa/src/services/count-sidebar/count-sidebar.service.ts` | cũ |
| 10 | `libs/rfa/src/services/email/email.service.ts` | cũ |
| 11 | `libs/rfa/src/services/integration/integration.service.ts` | cũ, nội dung PL đổi lớn (xem dưới) |
| 12 | `libs/rfa/src/services/request-type/request-type.service.ts` | cũ, vẫn chỉ 1 dòng import |
| 13 | `libs/rfa/src/services/request/request.dal.ts` | cũ |
| 14 | **`libs/rfa/src/services/request/request.service.ts`** | **MỚI** (#119952) |
| 15 | `libs/rfa/src/services/workflow-task/workflow-task.dal.ts` | cũ |
| 16-22 | `workflow-approve`, `workflow-loader`, `workflow-reject`, `workflow-return`, `workflow-sendemail`, `workflow-start`, `workflow.service.ts` | cũ |
| 23 | `package.json` | cũ, vùng phiên bản đổi (0.7.83) |
| 24 | `yarn.lock` | cũ |

Đối chiếu với `git merge-tree origin/v3.0.2 f89b8af` (PL cũ): đúng 22 file; hai file mới là hai file in đậm. Tip mới của v3.0.2 (`d94a1ab`..`528faa7`) chỉ thêm 6 file hạ tầng, không tạo conflict.

#### C1. `request.service.ts` (MỚI): 2 vùng

**Vùng 1** (`exportEForm`, M:3755-3775). v3.0.2 thêm khối `const currentTask = await this.taskService.findAll({ request: rfa.id, status: {$in:[IN_PROGRESS, PENDING]} }, {limit:1})` (dùng ở `curStepUuid: currentTask[0]?.uuid`, M:3838 và tính ẩn hiện theo `visibleByExpression`) cùng dòng `rfaCompletedBy` cũ. PL thay `rfaCompletedBy` bằng `rfaCompletedByDefault` + `rfaCompletedBy` theo bước watermark.
Cách giải: **giữ cả hai**. Giữ nguyên khối `currentTask` của v3.0.2, rồi dùng khối `rfaCompletedByDefault`/`rfaCompletedBy` của PL (bỏ dòng `rfaCompletedBy` cũ của v3). Hai khối độc lập (khác biến).

**Vùng 2** (`parseFooterTemplate`, M:5519-5551). v3.0.2 giữ khối `lastPDpm` + chuỗi `.replace(...)` cũ, trong đó `[jobTitle_last_approver]` dùng `wfFinal?.completedBy?.user?.jobTitle` (`ad02fce`). PL thay toàn bộ bằng `return replaceFooterPlaceholders(templateToRender, placeholders)`.
Cách giải: **lấy PL** (xóa cả khối v3) **và sửa `buildWatermarkFooterContext`**: đổi `'[jobTitle_last_approver]': last(approvers)?.jobTitle || ''` (M:5431) thành `wfFinal?.completedBy?.user?.jobTitle || ''`, kèm comment của `ad02fce`. Nếu bỏ sót sẽ hồi quy #111178 mà không có báo lỗi biên dịch. Kiểm: `wfFinal` đã khai báo trong helper (M:5411).

Auto-merge cần soát tay: `exportEForm` có 5 hunk v3 + 12 hunk PL, git trộn sạch. Dùng `grep "approverFinal\b|wfFinal|checkerTask"` sau merge: các biến này chỉ còn ở `buildWatermarkFooterContext` (M:5406-5445) và ở khối v3 trong vùng conflict sẽ bị xóa (M:5536-5547). Chưa biên dịch thử (chỉ đọc), nên cần `yarn build` sau khi giải.

#### C2. `digi-sign.service.ts` (MỚI): 2 vùng

**Vùng 1** (M:381-386, trong `convertAsposeToSign` map). v3.0.2: `const pos = this.convertAsposeToSign(cur, {...sign.fullInfoSignatureSize}, Number(heightConfig))`, rồi (ngoài vùng conflict, đã trộn) `return {...pos, width: pos.width*additionalWidth, height: ...}`. PL: dùng `targetSize`.
Giải: lấy dòng của PL (`targetSize`, `pos`); khối `return {...pos, width..., height...}` bên dưới là của v3 và đã nằm ngoài conflict nên giữ nguyên. Kết quả: kích thước CMC vẫn nhân `additionalWidth/Height` của v3.

**Vùng 2** (M:718-744, `existedWidth`/`existedHeight`). Hai bên chỉ khác thụt lề (PL bọc trong `else`). Giải: lấy bản PL (đã thụt vào trong `else`); đừng giữ bản v3 vì nằm ngoài `else` sẽ khai báo lại `col`/`row`.

Soát sau merge (M:327-332): các `sign.` không có `?.` chỉ còn nằm trong nhánh không tick (`else`), đúng.

#### C3. `integration.service.ts` (cũ, nay lớn hơn)

Conflict = 1 hunk bao cả file (M:1-1521) vì `9ca9a65` (v3) chuyển CRLF -> LF, còn PL vẫn CRLF. `git diff -w --ignore-cr-at-eol 4acff83ca5 origin/v3.0.2` chỉ có 2 dòng: thêm `NJRS_REQUEST` vào import `@ngo/backend`, xóa import `nj-request-scope`.
Cách giải: lấy toàn bộ file PL (`aebcf38`), **chuyển sang LF**, rồi áp đúng 2 dòng import của v3 (`NJRS_REQUEST` lấy từ `@ngo/backend`, bỏ `nj-request-scope`). Không còn phần "tay" nào khác của v3. Báo cáo cũ (vùng lọc `isStepHiddenFromApprovalHistory`) vẫn nằm trong file PL.

#### C4. `request-type.service.ts` (cũ)

1 vùng import (M:28-31): giữ bản v3 (không import `nj-request-scope`). Các import `Logger`, `axios`, `http`, `https` của PL đã trộn sạch, không trùng với import của v3.

#### C5. `package.json`, `yarn.lock`

`package.json`: lấy v3.0.2 (`@ngo/backend-entity` 0.2.28, script `rfa-platform`, `dojisit`...), **nhưng `@ngo/backend` phải là phiên bản core-lib đã merge** (QĐ 22). `yarn.lock`: bỏ cả hai, `yarn install` sinh lại sau khi publish.

#### C6. Auto-merge sạch nhưng cần UAT (không conflict, có thể sai chức năng)

- `request.controller.ts`: 4 chỗ PL thêm gate; v3 đã sửa 76 dòng (bỏ nhiều handler). Auto-merge sạch (M:576, 626, 664).
- `workflow-expanded.service.ts`: 3 dòng PL vào hàm do Doji merge sửa 140 dòng; sạch.
- `request-type.validation.ts`, `request-type.entity.ts`, `workflow-delegation-setting.service.ts`: sạch.

### D. Đối chiếu QĐ cũ và QĐ mới đề xuất

#### D1. QĐ cũ (`BAO-CAO-MERGE-PL-V3.0.2.md` mục 8)

| QĐ | Nội dung | 10 commit mới ảnh hưởng thế nào | Kết luận |
|---|---|---|---|
| 2 | `startWorkflow` throw (#119647), quyền trình | Không đụng `workflow-start.service.ts`, `workflow-actions.controller.ts` | Giữ nguyên đề xuất (a) |
| 3 | Tự xuất mẫu eForm khi duyệt (116210), fallback `handleGetExportTemplates` | Không đụng `handleAutoAddFile`/`handleGetExportTemplates`. #119952 chỉ đổi watermark. Nhưng `isWatermarkApproverStep` (116209) nay cho tick nhiều bước, ngữ nghĩa khác bản đã đánh giá ở mục 3 (T) cũ | QĐ 3 giữ (b). Cập nhật mô tả 116209/116833: `[rfa_final_approver]`, `[rfa_approved_date]` lấy bước tick SAU CÙNG đã duyệt ở vòng hiện tại (không còn "bước đầu tiên") |
| 20 | `/user/update-digi-sign` (core) | #120044 cho phép user không có ảnh ký vẫn ký số nội bộ khi bật tick, nhưng không thay đổi endpoint | Giữ (c); phần tick làm giảm nhu cầu upload ảnh |
| 21 | Ký số 119082 guard `firstDownloadStarted` | #120044 đổi `digi-sign.service.ts` ở job, không đổi guard (guard 119082 không nằm trong 18 file của đợt này) | Giữ (a). Thêm ca UAT: tick mode + VNPAY/CMC/nội bộ |
| 22 | Version package sau gộp | **Đổi**: PL đã bump `@ngo/backend` 0.7.83 từ core-lib riêng; v3.0.2 là 0.7.81; nhánh PL của core-lib không chứa v3.0.2 | Nâng yêu cầu: core-lib merged phải > 0.7.83, chứa cả v3.0.2 lẫn `signature-tick.ts`; rfa dùng đúng bản đó |
| 23 | `package.json` backend-rfa | Vùng conflict phiên bản đổi `0.6.51` -> `0.7.83` | Giữ (b), thay số phiên bản bằng bản core-lib merged |

#### D2. QĐ mới (5 mục)

| QĐ | Ticket | Lựa chọn | Đề xuất |
|---|---|---|---|
| N1 | #120252 hạn chế tải | (a) mang nguyên (opt-in, chỉ chặn 3 endpoint PDF/trang ký + cờ `canDownloadFiles`); (b) mang và mở rộng gate sang `/export-e-form`, `/export-rfa-follow-document-template`, `/export-amvn`, copy/sync file; (c) hoãn. Kèm: chấp nhận đổi 500 -> 403 ở 3 endpoint (hồi quy hành vi chung) hay bỏ dòng `if (e instanceof C403Exception) throw e` | **a** (không đổi gì cho khách chưa bật), ghi rõ với PL rằng đây KHÔNG phải ngăn tải tuyệt đối; hỏi PL có cần (b) không. Chấp nhận 403 (đúng hơn), báo FE rfa kiểm tra chỗ bắt 500. Phối hợp FE: cần cấu hình quy trình ở FE rfa và dùng `canDownloadFiles` (ngoài phạm vi, chỉ ghi nhận) |
| N2 | #120248 ủy quyền | (a) mang cả 2 sửa; (b) chỉ sửa `checkIsDelegated`, giữ nguyên `addAndUpdateDelegation` (`requestTypes` rỗng không break quyền hàng loạt) | **a**, nhưng kiểm trước 1 ca: ủy quyền không chọn loại phiếu của người có nhiều phiếu (tải break quyền trên SharePoint). Nếu nghiệp vụ không muốn "mọi phiếu" thì chọn (b) |
| N3 | #119952 watermark | (a) mang, chép lại `jobTitle` (C1); (b) mang + thống nhất `resolveDmsSigner` dùng cùng bước với helper; (c) mang nhưng cho các thay đổi mặc định chạy sau cờ | **a + b**. Chấp nhận 3 thay đổi mặc định (thay mọi placeholder; `[rfa_approved_date]` rỗng khi chưa có ngày; footer loại tờ trình áp cho eForm export) hoặc hỏi BA. Cập nhật `libs/rfa/README.md` và comment "chỉ 1 bước" |
| N4 | #120214 DMS | (a) mang (opt-in theo loại tờ trình); (b) mang nhưng không gửi `transferMode`/`preRenderedFooter`/`dmsSigner` khi loại tờ trình chưa cấu hình; (c) hoãn tới khi DMS PL sẵn sàng; thêm: bỏ `rejectUnauthorized:false` hoặc đặt sau env | **b** (giữ payload khách khác y nguyên) nếu sửa được ít; không thì **a** với xác nhận DMS bỏ qua field lạ. Sửa TLS: chỉ tắt kiểm tra chứng chỉ khi cấu hình tường minh. Phạm vi: DMS ngoài core+rfa, chỉ ghi nhận mức ảnh hưởng: DMS cần endpoint `receiver-fields` và xử lý `transferMode`, `variant`, `dmsReceivers`, `dmsSigner`. Cùng file có phần RFA (`integration.service.ts` nằm trong libs/rfa) nên phần gửi đi thuộc phạm vi merge |
| N5 | #120044 tick | (a) mang code, mặc định `SIGNATURE_TICK_MODE` tắt; (b) hoãn tới khi core-lib sẵn sàng | **a**, tiên quyết: core-lib merge + publish (mục D1 QĐ 22). UAT: tick + CMC/VNPAY/nội bộ, user chưa có ảnh ký, trang đầu/cuối, khổ A4 ngang, `page=0` nhiều người ký |

### Câu hỏi cần quyết

1. Core-lib: ai merge và publish phiên bản chung (> 0.7.83) trước khi merge backend-rfa? (Chặn build. Không có thì N5 và toàn bộ nhánh `digi-sign`/`request.service.ts` có tick không biên dịch được.)
2. N1: PL muốn hạn chế tải ở mức nào (chỉ ẩn nút + chặn 3 endpoint PDF, hay chặn tất cả endpoint xuất/copy file)? Có chấp nhận 403 thay cho 500 không?
3. N2: ủy quyền không chọn loại phiếu: nghiệp vụ muốn "mọi loại" (và break quyền mọi phiếu), hay "không phiếu nào" như trước ở phần đồng bộ?
4. N3: BA xác nhận 3 thay đổi mặc định ở `parseFooterTemplate`/`exportEForm`; PL có dùng tick nhiều bước không (nếu có thì thống nhất `resolveDmsSigner`)?
5. N4: DMS của PL có sẵn `receiver-fields` và chấp nhận payload mới chưa? Có đồng ý sửa `rejectUnauthorized:false` không?
6. `.plans/PLAN-120044.md` và README: lấy v3.0.2 và chạy lại bot docs-sync (như QĐ 32)?

## RESCAN backend-rfa (88 commit cũ của V4.PL.0) - đối chiếu phụ lục B cũ

Ngày quét: 2026-12-17. Chỉ đọc, không checkout/merge/commit/fetch/stash. Repo `D:/temp7/v4/backend-rfa`. PL = `origin/V4.PL.0` (tip `aebcf38`), v3.0.2 = `origin/v3.0.2` (tip `528faa7`), merge-base `4acff83`. Phạm vi so với cũ: 88 commit thường `git log --no-merges origin/v3.0.2..f89b8af`. 10 commit mới (`f89b8af..aebcf38`: #120044, #119952, #120214, #120252, #120248) chỉ ghi chú chéo. Không chạy `tsc`/test.

### 0. Tóm tắt đầu

- **Số liệu cũ đúng**: 88 commit thường; `git cherry origin/v3.0.2 f89b8af` = 77 `+` / 11 `-`, đúng 11 commit đã nêu. Tip mới: 98 commit thường (87 `+`, 11 `-`; 10 commit mới đều `+`). v3.0.2 từ `d94a1ab` lên `528faa7` chỉ thêm 6 file pipeline/docker `rfa-platform` và 3 dòng `package.json`, không đổi code, nên phân tích phía v3.0.2 không đổi.
- **Bảng A (88 commit)**: 33 commit còn nguyên 100% ở tip, 26 commit là tài liệu/plan/xóa file, số còn lại là refactor tự ghi đè trong cùng nhóm. Có **2 commit có mã bị viết lại bởi 10 commit mới nhưng hành vi vẫn còn và được mở rộng**: `e176af1` (116833) và `d4286f1` (116209), do #119952 chuyển watermark sang `watermark-footer.helper.ts` (chọn bước đứng sau cùng, nhiều bước); `f05c607` mất dòng `@ngo/backend` 0.6.51 (nay 0.7.83). `1ec460c`+`068c9f6` net 0. Cherry `+` nhưng nội dung đã có ở v3.0.2: `31a6332`, `cb8892a`, `56c608f`, `ebc17d7`, `b357ffa`.
- **Rủi ro cũ**: R1, R2 còn đúng nguyên. R7 cần chỉnh (thiếu `forwardRef` ở reject/return/start chứ không phải skip; `nextData.statusEn` khả năng cao không lỗi biên dịch). R3, R6 không thuộc backend-rfa; R5 thuộc backend-core và mô tả cũ lệch nhẹ.
- **Conflict**: 24 file (cũ 22), thêm `request.service.ts` và `digi-sign.service.ts` do commit mới. `integration.service.ts` nay mang 615 dòng thực của PL, cách giải cũ không còn dùng được.
- **Phát hiện mới đáng chú ý**: (1) lấy helper footer PL làm mất sửa `[jobTitle_last_approver]` của v3.0.2; (2) `customStatusEn` còn thiếu ở approve/skip nhánh `returnToRequester`; (3) tên hàm dedupe đúng là `removeDuplicateSteps`; QĐ 1 có 6 bản/4 công thức chứ không phải 4/3, kèm bảng ví dụ số liệu ở D.1; (4) DAL `countOnly` đổi `count.paginate.count` thành `count.count`: chèn `$limit` mà không đổi cách đọc thì sidebar về 0.
- **QĐ cũ**: không QĐ nào sai hẳn. QĐ 1 cần sửa mô tả; QĐ 2, 3, 7, 9, 10, 12, 16 đúng nhưng cần bổ sung; QĐ 11, 13, 14, 15 đúng nguyên; QĐ 4, 5, 6, 17, 18 không thuộc backend-rfa nên không kiểm được ở repo này (mục D).


### A. Bảng đầy đủ 88 commit (`git log --no-merges origin/v3.0.2..f89b8af`)

Cột cherry: `+` = chưa có bản tương đương ở v3.0.2 (tip `528faa7`), `-` = đã có (cùng patch-id). "Còn ở tip" = đếm dòng thêm của commit còn xuất hiện trong file ở `origin/V4.PL.0` (`aebcf38`), rồi đọc tay các ca lệch.

**Chạy lại `git cherry origin/v3.0.2 f89b8af`: 77 `+` / 11 `-`, đúng như báo cáo cũ.** Danh sách 11 `-` giống hệt (`63181fd a9e5e1d 3807957 247da46 4b6f849 26adee2 254d6e1 53f2b9c 147f11d 424bc3f a6b857c`). Chạy trên tip mới `git cherry origin/v3.0.2 origin/V4.PL.0`: 87 `+` / 11 `-` (98 commit thường, 10 commit mới đều `+`). v3.0.2 từ `d94a1ab` lên `528faa7` chỉ thêm 6 file pipeline/docker `rfa-platform` + 3 dòng `package.json` (không đụng code).

| # | Hash | Ngày | Ticket | Tác dụng | cherry | Có trong phụ lục B cũ | Còn đúng ở tip mới (`aebcf38`) |
|---|---|---|---|---|---|---|---|
| 1 | `91ec2dc` | 2026-12-15 | #119647 | `startWorkflow`: bỏ populate thừa, hard-delete workflow/task mồ côi khi lỗi (workflow-start.service.ts catch ~:760) | + | có | CÒN NGUYÊN (3/3 dòng thêm có ở tip) |
| 2 | `e03ea92` | 2026-12-15 | #119647 | refactor controller: bỏ double-cast createdBy/requester (workflow-actions.controller.ts:85-92) | + | có | Một phần (2/5): refactor tự-ghi-đè trong cùng #119647; hành vi cuối còn |
| 3 | `71ea264` | 2026-12-14 | #119011 | xóa file test `rfa-email-link.test.mjs` | + | có | n/a (tài liệu/xóa file) |
| 4 | `faeb80b` | 2026-12-14 | #119011 | link email RFA theo `APP_LINK_BASE_URL`: helper `buildRfaEmailLink` + email.service/overdue-mail/notificationNeedToHandleMail/mail.service | + | có | CÒN NGUYÊN (97/97 dòng thêm có ở tip) |
| 5 | `f75696d` | 2026-12-14 | #119647 | xóa file test `workflow-start.test.mjs` | + | có | n/a (tài liệu/xóa file) |
| 6 | `b26ec8d` | 2026-12-14 | #119647 | chống 201 giả: nhớ createdWorkflowId/createdTaskIds/requestStatusUpdated, `throw error`; controller cho createdBy/requester/isSystemAdmin | + | có | Hầu hết (19/25); phần controller sửa lại ở `e03ea92`/`91ec2dc` |
| 7 | `29a48bb` | 2026-11-06 | 117274 | Dockerfile: NODE_OPTIONS thêm `--dns-result-order=ipv4first` | + | có | CÒN NGUYÊN (3/3 dòng thêm có ở tip) |
| 8 | `a361265` | 2026-10-30 | DOCS-SYNC #37201 | chỉ sửa README | + | không (docs/plan) | n/a (tài liệu/xóa file) |
| 9 | `f48eaf0` | 2026-10-30 | 116901 | viết lại tự duyệt khi approver = requester: `autoApproveTasksOfRequester`, xóa khối inline ở start/approve | + | có | CÒN NGUYÊN (70/70 dòng thêm có ở tip) |
| 10 | `ddb2e4c` | 2026-10-27 | DOCS-SYNC #37067 | chỉ sửa README | + | không (docs/plan) | n/a (tài liệu/xóa file) |
| 11 | `e176af1` | 2026-10-27 | 116833 | watermark: `parseFooterTemplate` lấy `[rfa_approved_date/time]` theo bước cấu hình | + | có | HÀNH VI CÒN, mã đã chuyển: 0/9 dòng gốc (9/9 ở f89b8af) vì `4762cb3` (#119952) chuyển vào `resolveWatermarkStepResult` (`watermark-footer.helper.ts`); `[rfa_approved_date/time]` vẫn lấy `approvalDate` của bước watermark (`request.service.ts:5032-5110`). Khác: nhiều bước đánh dấu, chọn bước đứng sau cùng (BR-04), thêm lọc `!jobAction`, `!parentId`, vòng = max round (BR-02/03) |
| 12 | `d12c682` | 2026-10-23 | DOCS-SYNC #36926 | chỉ sửa README | + | không (docs/plan) | n/a (tài liệu/xóa file) |
| 13 | `931ebe7` | 2026-10-23 | (không số) PL-RFA | `removeDuplicateSteps`: bước tích skip mà trùng bước sau KHÔNG tích thì giữ nguyên bước (`hasConflictWithNonSkippable`) | + | có | CÒN NGUYÊN (5/5 dòng thêm có ở tip) |
| 14 | `4a94c9e` | 2026-10-16 | DOCS-SYNC #36710 | chỉ sửa README | + | không (docs/plan) | n/a (tài liệu/xóa file) |
| 15 | `e31fc65` | 2026-10-16 | 116210 | resolve comment (workflow.service.ts, 1 dòng) | + | có | CÒN NGUYÊN (1/1 dòng thêm có ở tip) |
| 16 | `e560400` | 2026-10-16 | 116210 | bỏ logic "chọn tất cả mẫu": xóa cờ `exportTemplatesAuto` khỏi IJson/StepConfig | + | có | n/a (tài liệu/xóa file) |
| 17 | `0c49317` | 2026-10-16 | 116210 | mẫu xuất theo bước (`exportTemplates`): `handleAutoAddFile(request, exportTemplates)`, xóa `handleGetExportTemplates` | + | có | Còn (12/18); `e560400` bỏ `exportTemplatesAuto` |
| 18 | `b547c5e` | 2026-10-15 | DOCS-SYNC #36671 | chỉ sửa README | + | không (docs/plan) | n/a (tài liệu/xóa file) |
| 19 | `a16449f` | 2026-10-15 | DOCS-SYNC #36675 | chỉ sửa README | + | không (docs/plan) | n/a (tài liệu/xóa file) |
| 20 | `5631962` | 2026-10-15 | DOCS-SYNC #36661 | chỉ sửa README | + | không (docs/plan) | n/a (tài liệu/xóa file) |
| 21 | `aad1b5e` | 2026-10-15 | (thetv) tờ trình | sửa comment: nhiều người ký (request.service.ts) | + | có | CÒN NGUYÊN (1/1 dòng thêm có ở tip) |
| 22 | `d5bbea7` | 2026-10-15 | (thetv) tờ trình | nhiều người ký: lấy họ tên từ `completedBy`, fallback approver | + | có | CÒN: `||` được `aad1b5e` đổi thành `??` (request.service.ts:4173 ở f89b8af) |
| 23 | `cbf715f` | 2026-10-15 | (thetv) tờ trình | `generateImageSign`: bước nhiều người duyệt hiện mỗi người 1 khối chữ ký (+201/-8) | + | có | GẦN ĐÚNG: 22/24. `4762cb3` sửa nhẹ |
| 24 | `c23673b` | 2026-10-15 | 116217 | trạng thái tùy chỉnh song ngữ `customStatusEn` + `statusEn_*`; `updateStepJump` trả statusEn/nextStatusEn; ghi ở approve/reject/return/skip/revoke/cancel/start/rtc | + | có | CÒN NGUYÊN (132/132 dòng thêm có ở tip) |
| 25 | `d4286f1` | 2026-10-15 | 116209 | `parseFooterTemplate`: watermark theo bước duyệt cấu hình (`isWatermarkApproverStep`, `[rfa_final_approver]`) | + | có | HÀNH VI CÒN VÀ MỞ RỘNG: 5/16 dòng gốc vì `4762cb3` (#119952) chuyển vào `watermark-footer.helper.ts` (BR-01 chỉ xét bước có `isWatermarkApproverStep`). Khác d4286f1: chọn bước đứng sau cùng thay vì `steps.find` bước đầu, tên nối ", ", thêm `!jobAction`/`!parentId`, round = max toàn tờ trình |
| 26 | `6e255d1` | 2026-10-14 | DOCS-SYNC #36621 | CLAUDE.md | + | không (docs/plan) | n/a (tài liệu/xóa file) |
| 27 | `f05c607` | 2026-10-14 | 116191 | package.json: purge ~20 script, `@ngo/backend` 0.6.51 | + | có | MỘT PHẦN: `@ngo/backend` 0.6.51 nâng 0.7.83 bởi `c819264` (#120044) |
| 28 | `0a0cde0` | 2026-10-06 | DOCS-SYNC #36387 | chỉ sửa README | + | không (docs/plan) | n/a (tài liệu/xóa file) |
| 29 | `6f6eae3` | 2026-10-06 | (không số) PL | cờ `alertApprovedInAllStepsRejected`, `getRejectPreviousApprovers`, template `TASK_REJECT_PREVIOUS_APPROVERS` | + | có | CÒN NGUYÊN (61/61 dòng thêm có ở tip) |
| 30 | `84e48c5` | 2026-09-29 | DOCS-SYNC #36189 | chỉ sửa README | + | không (docs/plan) | n/a (tài liệu/xóa file) |
| 31 | `068c9f6` | 2026-09-29 | 115535 | revert `1ec460c` | + | có | Còn (revert) |
| 32 | `f2f5f15` | 2026-09-29 | DOCS-SYNC #36174 | chỉ sửa README | + | không (docs/plan) | n/a (tài liệu/xóa file) |
| 33 | `1ec460c` | 2026-09-29 | 115535 | reset "Ngày nhận" khi YCBSTT (bị `068c9f6` revert, net 0) | + | có | NET 0: bị `068c9f6` hoàn tác |
| 34 | `5f8d46d` | 2026-09-24 | DOCS-SYNC #35992 | chỉ sửa README | + | không (docs/plan) | n/a (tài liệu/xóa file) |
| 35 | `1880c85` | 2026-09-24 | 115118 | `requestToChange`: kiểm tra điều kiện jump trước khi reset eForm | + | có | CÒN NGUYÊN (7/7 dòng thêm có ở tip) |
| 36 | `fcd5127` | 2026-09-24 | 115118 | cập nhật `resetMarkedFieldsForRequest` trong request-to-change | + | có | Còn 5/6 dòng |
| 37 | `69f399f` | 2026-09-24 | 115118 | start: bổ sung reset field | + | có | CÒN NGUYÊN (5/5 dòng thêm có ở tip) |
| 38 | `fa07a38` | 2026-09-24 | 115118 | `resetMarkedFieldsForRequest` dùng findOne | + | có | CÒN NGUYÊN (23/23 dòng thêm có ở tip) |
| 39 | `f10cb1b` | 2026-09-24 | 115118 | fix comment: thêm const + reset ở start/workflow.service | + | có | Còn (27/35) |
| 40 | `1968b8d` | 2026-09-24 | 115118 | sửa plan (.plans) | + | không (docs/plan) | n/a (tài liệu/xóa file) |
| 41 | `131a5c6` | 2026-09-24 | 115118 | fix comment: `EFormService.unsetDataEformFields` (atomic $unset) | + | có | Còn 18/20 dòng |
| 42 | `d1eaf3b` | 2026-09-23 | 115118 | sửa plan (.plans) | + | có | n/a (tài liệu/xóa file) |
| 43 | `4630e5a` | 2026-09-23 | 115118 | fix comment: gỡ phần controller e-form/request đã thêm ở `2725e31` | + | có | Còn 6/8 dòng |
| 44 | `2725e31` | 2026-09-23 | 115118 | reset field eForm theo `toStepUuid` (`resetMarkedFieldsForRequest`, `RESET_EFORM_FIELD`) | + | có | Một phần (21/80): controller e-form/request bị `4630e5a` gỡ; `workflow.service.ts` còn |
| 45 | `d7efb2f` | 2026-09-22 | (thetv) in lịch sử | cờ `hideStepWhenPrintApprovalHistory`: lọc ở `getExportDigitalSignedPage`, `getWorkflowHistoryTemplate` (request.service + integration.service) | + | có | CÒN NGUYÊN (22/22 dòng thêm có ở tip) |
| 46 | `059d944` | 2026-09-15 | DOCS-SYNC #35733 | chỉ sửa README | + | không (docs/plan) | n/a (tài liệu/xóa file) |
| 47 | `5749c45` | 2026-09-15 | 114741 | resolve comment: DMS đồng bộ khi quy trình có ký số (digi-sign.service.ts) | + | có | CÒN NGUYÊN (3/3 dòng thêm có ở tip) |
| 48 | `c6813a6` | 2026-09-15 | 114741 | digi-sign job: `handeCreateDmsAfterRequestCompletedAndSigned` đồng bộ DMS khi có ký số | + | có | Còn 7/8 dòng |
| 49 | `06030a8` | 2026-09-09 | DOCS-SYNC #35539 | chỉ sửa README | + | không (docs/plan) | n/a (tài liệu/xóa file) |
| 50 | `a6b857c` | 2026-07-30 | 112993 | API `POST request-type/check-exist-export-template-name` | - | có | CÒN NGUYÊN (40/40 dòng thêm có ở tip) |
| 51 | `91eb97f` | 2026-09-03 | (thetv) bảo lưu | sửa comment (request.service.ts) | + | có | CÒN NGUYÊN (8/8 dòng thêm có ở tip) |
| 52 | `f30db86` | 2026-09-03 | (thetv) bảo lưu | `generateFieldWorkflowTask`: hiển thị thông tin ký duyệt ở bước có nút Bảo lưu | + | có | Còn 11/12 dòng |
| 53 | `9fb3745` | 2026-09-03 | (thetv) bảo lưu | như trên (bản đầu, +179 dòng; `generateFieldWorkflowTask`, `convertDataWithStepAndLoginName`, `generateImageSign`) | + | có | Một phần (7/20): `f30db86`/`91eb97f` viết lại, kết quả cuối còn đủ |
| 54 | `20ecee0` | 2026-08-25 | DOCS-SYNC #35145 | chỉ sửa README | + | không (docs/plan) | n/a (tài liệu/xóa file) |
| 55 | `e688ffa` | 2026-08-25 | (thetv) A4 ngang | `exportEForm`: hằng `A4_LANDSCAPE_WIDTH/HEIGHT_MM` | + | có | CÒN NGUYÊN (6/6 dòng thêm có ở tip) |
| 56 | `7197735` | 2026-08-25 | (thetv) A4 ngang | `exportEForm`: gửi `pageWidth=297,pageHeight=210` khi landscape | + | có | Đã thay bởi hằng ở `e688ffa` (net đúng) |
| 57 | `b2f40b8` | 2026-08-05 | DOCS-SYNC #34438 | chỉ sửa README | + | không (docs/plan) | n/a (tài liệu/xóa file) |
| 58 | `30b1fdd` | 2026-08-05 | 112909 | `forwardRef` cho inject CountSidebarService + package.json | + | có | Còn; package.json: dòng version bị 0.7.83 thay |
| 59 | `567c0a2` | 2026-07-31 | DOCS-SYNC #34215 | chỉ sửa README | + | không (docs/plan) | n/a (tài liệu/xóa file) |
| 60 | `b223031` | 2026-07-31 | 112909 | resolve comment: gom invalidate cache vào 6 service workflow | + | có | CÒN NGUYÊN (12/12 dòng thêm có ở tip) |
| 61 | `0020808` | 2026-07-30 | 112909 | cập nhật PLAN (.plans) | + | có | n/a (tài liệu/xóa file) |
| 62 | `ec1e758` | 2026-07-30 | 112909 | invalidate cache count-sidebar sau approve/reject/return/skip | + | có | Một phần (27/43): `b223031` gom lại, kết quả còn |
| 63 | `86c71c1` | 2026-07-29 | DOCS-SYNC | CLAUDE.md | + | không (docs/plan) | n/a (tài liệu/xóa file) |
| 64 | `cb8892a` | 2026-07-29 | (TanDN) | pipeline claude review | + | có | CÒN NGUYÊN (3/3 dòng thêm có ở tip) ; cherry `+` nhưng nội dung đã có ở v3.0.2 (3/3 dòng) |
| 65 | `f8d328b` | 2026-07-28 | 112909 | cache count-sidebar TTL env + `invalidateCache` + gọi ở start/sendMailToApproves | + | có | Còn 30/33 dòng |
| 66 | `a78bcc8` | 2026-07-20 | 112652 | merge field `{uuid}_completedBy` ở `generateFieldWorkflowTask` | + | có | CÒN (đổi hình thức): dòng gốc nằm trong `assignApprovalFields` do `9fb3745`; key `{uuid}_completedBy` vẫn có ở tip (request.service.ts:4185) |
| 67 | `bed72fd` | 2026-07-08 | (MinhHieu) | pipeline/docker Phú Long (job ký số, host Traefik) | + | có | CÒN NGUYÊN (12/12 dòng thêm có ở tip) |
| 68 | `ebc17d7` | 2026-07-03 | (thetvfxp) | ecosystem.job.config.js thêm env thiếu | + | có | CÒN NGUYÊN (1/1 dòng thêm có ở tip) ; cherry `+` nhưng đã có ở v3.0.2 (1/1 dòng) |
| 69 | `52aa50d` | 2026-07-03 | DOCS-SYNC #33156 | CLAUDE.md | + | không (docs/plan) | n/a (tài liệu/xóa file) |
| 70 | `b357ffa` | 2026-07-03 | (thetvfxp) | tách job ký số/rfa theo `IS_DIGISIGN_JOB`, heartbeat RabbitMQ | + | có | CÒN NGUYÊN (13/13 dòng thêm có ở tip) ; cherry `+` nhưng nội dung đã có đủ ở v3.0.2 (13/13 dòng, kể cả heartbeat ở `app.module.ts:49` có ở cả hai nhánh) |
| 71 | `8dd4d61` | 2026-06-19 | 111285 | tìm user theo `$or [loginName, workEmail]`, mail theo workEmail | + | có | CÒN NGUYÊN (8/8 dòng thêm có ở tip) |
| 72 | `adeb6c9` | 2026-06-18 | 111658 | `exportEForm`: merge field `rfaRequesterEmail` cho template export | + | có | CÒN NGUYÊN (1/1 dòng thêm có ở tip) |
| 73 | `9584780` | 2026-06-09 | 111257 | `removeDuplicateSteps`: `seen` = mọi bước sau (không chỉ bước tích) | + | có | CÒN NGUYÊN (1/1 dòng thêm có ở tip) |
| 74 | `31a6332` | 2026-05-26 | (thetvfxp) KPI | hoán đổi cột "Tháng đánh giá"/"Mã nhân viên" báo cáo KPI | + | có | CÒN NGUYÊN (1/1 dòng thêm có ở tip) ; cherry `+` nhưng v3.0.2 đã có cùng thứ tự cột (kpi-evaluation-report.service.ts:167-168): net 0 khi merge |
| 75 | `424bc3f` | 2026-05-21 | 110551 | ký số CMC: kích thước thông tin chữ ký (digi-sign.service.ts) | - | có | CÒN NGUYÊN (1/1 dòng thêm có ở tip) |
| 76 | `147f11d` | 2026-05-21 | 110554 | ký số CMC: ảnh chữ ký lệch thông tin ký | - | có | GẦN ĐÚNG: 4/5; `digi-sign.service.ts` bị #120044 viết lại 1 dòng |
| 77 | `53f2b9c` | 2026-05-23 | (haihm) | CMC: update fontsize | - | có | CÒN NGUYÊN (11/11 dòng thêm có ở tip) |
| 78 | `56c608f` | 2026-05-20 | (TanDN) | pipeline claude | + | có | CÒN NGUYÊN (1/1 dòng thêm có ở tip) ; cherry `+` nhưng nội dung đã có ở v3.0.2 (1/1 dòng) |
| 79 | `254d6e1` | 2026-05-20 | (TanDN) | review PR: sửa pipeline, xóa scripts/claude_pr_review.py | - | có | Còn 16/18 dòng |
| 80 | `26adee2` | 2026-05-16 | 110363 | job skip-task-overdue quá SLA: `startDate`, `newDueDate <= now` | - | có | CÒN NGUYÊN (3/3 dòng thêm có ở tip) |
| 81 | `716b4a2` | 2026-05-15 | (TanDN) count-sidebar | tối ưu count-sidebar: env TTL/MAX, `$limit` trước `$facet`, cache | + | có | Còn 29/31 dòng |
| 82 | `4b6f849` | 2026-05-15 | (merge) | commit rỗng/merge v2.0.1 (không đổi file) | - | có | n/a (tài liệu/xóa file) |
| 83 | `247da46` | 2026-05-15 | 110184 | approveWorkflow: gate `dataStatusDocuments` theo isStepCompleted/percent | - | có | CÒN NGUYÊN (7/7 dòng thêm có ở tip) |
| 84 | `def5fbd` | 2026-05-15 | 110034 | update-user-handle-request: thêm `await` | + | có | CÒN NGUYÊN (1/1 dòng thêm có ở tip) |
| 85 | `3807957` | 2026-05-14 | 110178 | loader: cộng dồn principalIds (bản 2) | - | có | CÒN NGUYÊN (5/5 dòng thêm có ở tip) |
| 86 | `a9e5e1d` | 2026-05-14 | (TanDN) | claude_pr_review.py (bị `254d6e1` xóa) | - | có | Script đã bị `254d6e1` xóa (cũng đã xóa ở v3.0.2) |
| 87 | `63181fd` | 2026-05-13 | 110178 | loader: cộng dồn principalIds (bản 1, bị `3807957` ghi đè) | - | có | Bị `3807957` thay (cùng file), giá trị cuối là bản 3807957 |
| 88 | `43afc87` | 2026-05-09 | 110034 | job update-user-handle: bật `ENABLE_JOB_UPDATE_USER_HANDLE`, `nativeUpdate` | + | có | Còn 8/9 dòng |

### B. Theo hàm

Phương pháp: với mỗi file code PL đổi từ merge-base (`git diff 4acff83 f89b8af`) ghép hunk với hàm bao quanh (script đọc file thật), so với hunk của v3.0.2 (`git diff 4acff83 origin/v3.0.2`) trên cùng file. Dòng PL ghi theo tip `aebcf38` (với `workflow-*.service.ts` tip = f89b8af vì 10 commit mới không đụng nhóm này, trừ `workflow-expanded.service.ts`). Dòng v3 theo `528faa7`. Không chạy `tsc`/test (chỉ đọc), nên mục "build" chỉ là suy luận tĩnh.

#### B.0 Rà lại các RỦI RO của báo cáo cũ (mục 6)

| R | Nội dung | Thuộc repo | Còn đúng ở tip mới? | Bằng chứng |
|---|---|---|---|---|
| R1 | Tự xuất mẫu eForm (116210) ngừng với cấu hình sẵn có | backend-rfa | **CÒN ĐÚNG, không đổi** | PL `workflow.service.ts:1406-1410`: `handleAutoAddFile(requestData, exportTemplates)`, nếu rỗng chỉ `logger.log`, không `return`, vòng `exportTemplates.map` (`:1507`) chạy 0 lần, không file nào sinh ra. Caller: `workflow-approve.service.ts:707-708` (`listStep.find(...)?.exportTemplates ?? []`) và `:725` (`currentStep.exportTemplates ?? []`). v3.0.2: `handleGetExportTemplates` `workflow.service.ts:1429-1444` (lọc `endsWith('/portrait')` + `exportConfigs`), caller `workflow-approve.service.ts:742,778`. Còn thêm: `libs/rfa/README.md` PL dòng 258 ghi "để trống = xuất tất cả mẫu" nhưng dòng 264 và code ghi ngược lại (rỗng = không xuất): README tự mâu thuẫn. Hai caller duy nhất, không có caller khác ở cả hai nhánh. 10 commit mới không đụng. |
| R2 | `updateStepJump` conflict | backend-rfa | **CÒN ĐÚNG**, kèm bổ sung (xem B.2) | merge-tree mới (`a4af834`): conflict ở `workflow.service.ts` dòng 39-57 (import) và 669-721 (`status`/`nextStatus`). PL `:189` / v3 `:181`. v3 thêm `request_to_update` ở chữ ký (`:182`), `valueCheck = stepUuid` (`:297-299`), `status_request_to_update` (`:623-624`), `nextStatus = undefined` (`:637-639`). PL viết lại thành if/else có `statusEn`, không có nhánh `request_to_update` nên rơi vào `else` (`status_returned`), PL `:638-640`, `:658-662`. |
| R3 | Ký số 119082 (modal `firstDownloadStarted`) | **frontend** (UpdatePositionDigitalSignModal) | Không thuộc backend-rfa | `git grep firstDownloadStarted` trong backend-rfa: 0 kết quả. Ở backend-rfa chỉ có `jobs/rfa-jobs/.../digi-sign.service.ts` (xem B.7), không có guard này. Rủi ro do agent frontend kiểm. |
| R5 | `/user/update-digi-sign` gỡ `@Permissions(ManageUser)` | **backend-core** | Cần ĐIỀU CHỈNH mô tả (đọc nhanh backend-core, không phải phạm vi chính) | `backend-core/libs/00.core/src/controllers/user/user.controller.ts:465-483` (PL): không còn decorator nhưng có check inline `canAccessAny([ManageUser]) \|\| allowManageSignature` (`:476`) và ép `updateUserId = currentUser.dbUser.id` khi không phải ManageUser (`:481`); thêm bởi `8700958` (thetv, 2026-10-23). v3.0.2 `:461-462` còn `@Permissions(ManageUser)`. `dataDelete` vẫn không kiểm chủ sở hữu (chưa đọc `userService.updateDigiSignatures`, nằm ở backend-core-lib). Mô tả cũ "không kiểm chủ sở hữu" chỉ đúng với `dataDelete`, không đúng với `updateUserId`. |
| R6 | Chữ ký INTERNAL cũ mất (cờ `active`) | backend-core / FE | Không thuộc backend-rfa | backend-rfa không có `digi-sign-accounts`/`INTERNAL active` (grep 0 kết quả trong `libs jobs`). |
| R7 | Build: kiểu `nextData`, `forwardRef` ở `workflow-skip.service.ts`, DI vòng | backend-rfa | **Còn là rủi ro, nhưng cần chỉnh 2 ý** (xem dưới) | Chưa chạy `tsc`. |

**R7 chi tiết (đọc tĩnh):**
1. **Kiểu `nextData.statusEn`**: khả năng cao KHÔNG lỗi. `updateStepJump` không khai báo kiểu trả về; các `return { ... }` là object literal nên TS chuẩn hóa union, thuộc tính vắng thành `?: undefined`. Sau merge các nhánh trả về: `returnToRequester` (v3 `:307-314`, không có `statusEn`), END_PROCESS (PL `:346-354` có `statusEn`, `nextStatusEn`; v3 `:353` không), cuối hàm (PL `:677`). Rủi ro thật không phải biên dịch mà là EN bị cũ (xem B.2).
2. **`forwardRef` ở `workflow-skip.service.ts`**: ý cũ SAI một phần. v3.0.2 `workflow-skip.service.ts:3` đã `import { forwardRef, Inject, ... }` sẵn, nên file này không lỗi import. File thực sự thiếu `forwardRef` ở v3.0.2 là `workflow-reject.service.ts:3`, `workflow-return.service.ts:3`, `workflow-start.service.ts:3` (v3 chỉ `Inject, Injectable, Logger`); PL thêm ở cùng dòng 3 nên đó là hunk import conflict, nếu giải bằng cách lấy dòng của v3 thì `@Inject(forwardRef(() => CountSidebarService))` (reject `:44`, return `:52`, start `:110`) lỗi `Cannot find name 'forwardRef'`. `workflow-approve.service.ts:3` và `workflow-sendemail.service.ts:3` đã có sẵn ở cả hai.
3. **DI vòng**: v3.0.2 `CountSidebarService` (`count-sidebar.service.ts:22`) inject `RequestService` thường; PL đổi `@Inject(forwardRef(() => RequestService))` (`:23`) và 6 service workflow (`approve :93`, `reject :44`, `return :52`, `sendemail :81`, `skip :47`, `start :110`) inject `CountSidebarService` bằng `forwardRef`. v3.0.2 `RequestService` lại thêm `@Inject(forwardRef(() => WorkflowService))` (`request.service.ts:284` v3), PL không có. Vòng có thể có: `WorkflowXService -> CountSidebarService -> RequestService -> WorkflowService`. `WorkflowService` không inject `CountSidebarService` nên về lý thuyết không thành vòng kín, nhưng chỉ chạy Nest bootstrap mới chắc. Nếu bên giải conflict giữ constructor của v3 cho `CountSidebarService` (không forwardRef) thì lỗi "Nest can't resolve dependencies" lúc khởi động, không phải lúc build.

R4 (lệch version `@ngo/*`) và R8 (khóa API trong pipeline): xem B.8 và Phát hiện bổ sung ở cuối.

#### B.1 `workflow-start.service.ts` (PL 163-1100; v3 170-1105)

| Hàm/trường | PL làm gì (commit) | v3.0.2 tip hiện tại | Conflict |
|---|---|---|---|
| `startWorkflow` (`:163` / `:170`) khai báo `createdWorkflowId`, `createdTaskIds`, `requestStatusUpdated` | `b26ec8d`, `91ec2dc`: ghi nhớ id vừa tạo; ở `catch` (PL `~:752-760`) nếu `!requestStatusUpdated` thì `Promise.allSettled([wflTaskService.delete, wfService.delete])` rồi `throw error`. Nếu đã cập nhật request thì vẫn nuốt lỗi | catch chỉ `console.error`, không throw | Không (hunk riêng), nhưng đổi hành vi, xem QĐ2 |
| `startWorkflow` đoạn cuối (PL `:737-748`, v3 `:726-757`) | `f48eaf0`: xóa khối tự duyệt inline, gọi `wfApproveService.autoApproveTasksOfRequester(itemId, newTasks.map(id), listStep[0])`; `sendEmailAfterStartWorkflow(itemId)` | giữ khối inline (đọc `AUTO_APPROVE_WHEN_APPROVER_IS_REQUESTER_DESCRIPTION`), `sendEmailAfterStartWorkflow(itemId, undefined, disableSendMail)` | **CONFLICT** (merge-tree) |
| `startWorkflow` `resetMarkedFieldsForRequest(... unconditional: true, triggerAction: 'start-workflow')` (PL `:331-337`) | `2725e31`..`131a5c6` (115118) | không có | Không |
| `startWorkflow` invalidate cache (PL `:461-479`) | `f8d328b`, `ec1e758`: `countSidebarService.invalidateSidebarCacheForUsers(người trình + approver bước 1)` | không có CountSidebarService | Không (nhưng cần constructor + import `forwardRef`) |
| `startWorkflow` `customStatusEn` (PL `:507`, `:519`) | `c23673b` | không có | Không |
| `removeDuplicateSteps` (PL `:760-795` / v3 `:771-806`) | `9584780` (`seen` = mọi bước sau), `931ebe7` (`hasConflictWithNonSkippable`) | y hệt merge-base: `seen` chỉ gồm bước sau có tích `skipWhenDuplicate`, bước tích hết người thì bỏ | Không (v3 không đổi hàm) nên git lấy bản PL. Tên hàm trong phụ lục B cũ (A4) ghi `getListStepWithSkipDuplicate:765-790` là SAI, đúng là `removeDuplicateSteps` |
| `restartWorkflow` (PL `:800` / v3 `:805`) | reset field (`:876-883`), `customStatusEn: ''` (`:1021`), cuối hàm gọi `autoApproveTasksOfRequester(...)` và `return autoApproveResult \|\| resultReq` (`:1090-1096`) | không có | Không |
| constructor (PL `:110-111`) | thêm `countSidebarService` forwardRef | không | Phụ thuộc import `forwardRef` (B.0 R7) |

#### B.2 `workflow.service.ts` (PL `updateStepJump :189` / v3 `:181`)

| Hàm | PL | v3.0.2 | Conflict / ghi chú |
|---|---|---|---|
| `updateStepJump` chữ ký | `actionType` không có `request_to_update` | thêm `'request_to_update'` (`:182`) | auto-merge lấy v3 (PL không đổi dòng này) |
| `updateStepJump` tìm user theo `approverEmail` (PL `:200`) | `$or [loginName, workEmail]` (`8dd4d61`) | `{ loginName }` (`:192`) | Không |
| `updateStepJump` nhánh reset eForm khi nhảy ngược (PL `:358-377`) | `resetMarkedFieldsForRequest(... targetStepOrdinal, triggerAction: actionType)` | không có | Không |
| `updateStepJump` trả về END_PROCESS (PL `:346-354`) | có `statusEn`, `nextStatusEn` | v3 `:353` không | Không (PL đổi, v3 không) |
| `updateStepJump` `returnToRequester` (v3 `:303-314`) | không có (PL base cũ) | trả `{nextStep: undefined, nextRound, status: requesterStatus, nextStatus: undefined, returnToRequester: true}` | **Conflict ngầm**: không có `statusEn`, các caller PL (reject/return xử lý tay) đặt `statusRequestEn` từ `nextData.statusEn` = `undefined` |
| `updateStepJump` tính `status`/`nextStatus` (PL `:596-662`; conflict merge-tree 669-721) | if/else có `statusEn`/`nextStatusEn` | ternary có nhánh `request_to_update` (`:623-624`, `:637-639`) | **CONFLICT mức C**, xem R2 B.0. Lấy PL + thêm nhánh `request_to_update` |
| `handleAutoAddFile` (PL `:1406` / v3 `:1447`) | đổi chữ ký nhận `exportTemplates` | `(requestData)` + `handleGetExportTemplates` (`:1429`) | Không báo conflict, đổi hành vi (R1) |
| `handleGetExportTemplates` | xóa (`0c49317`) | còn (`:1429-1444`) | git xóa (PL xóa, v3 không sửa). QĐ3 phương án (b) phải khôi phục hàm này |
| `resetMarkedFieldsForRequest` (PL `:1825`) | mới (115118) | không có | Không. Dùng `EFormService.unsetDataEformFields` (PL `e-form.service.ts:38`) |
| `returnRequestToRequester` (v3 `:659`) | không có | mới (115859) | Hàm mới của v3, caller (approve `:485`, skip `:136`, keep-decision `:184`, reject `:376`, return `:432`) không có `statusEn` |

#### B.3 `workflow-approve.service.ts` (PL `approveWorkflow :141` / v3 `:144`)

| Hàm/vùng | PL | v3.0.2 | Conflict |
|---|---|---|---|
| import, constructor | `I18nService`, `CountSidebarService` (forwardRef `:93`, `i18nService :95`) | v3 `NJRS_REQUEST` từ `@ngo/backend` | **CONFLICT** import (merge-tree dòng 10-14) |
| `approveWorkflow` thêm tham số cuối `autoApproveByRequester` (`:160`) | thêm | v3 dừng ở `disableSendMail` (`:162`) | Không. Tham số cuối nên mọi caller cũ không vỡ. v3 có thêm caller `workflow-actions.controller.ts:491`, `workflow-start.service.ts:746` (khối inline, sẽ bị xóa) |
| khối tự duyệt inline (v3 `:355-377`, outcome `:443`) | xóa; outcome = `autoApproveByRequester ? AUTO_APPROVED : APPROVED` (`:412`) | còn | Auto-merge xóa sạch (đã kiểm tra trong cây `a4af834`: không còn `let autoApproveWhenApproverIsRequester`) |
| `nextStepAutoApprove` (PL `:635-637`, dùng `:1099-1107`) | tự duyệt bước kế | không | Không. Phải đảm bảo chỉ set khi có tạo task (PL đặt trong nhánh tạo `newTasks`, đúng) |
| `dataStatusDocuments` (PL `:928-937`; merge-tree 987-1012) | gate theo `isStepCompleted`/percent (`247da46`, cherry `-` đã có ở v3) | v3 mở rộng thêm `verifyBorrowTime -> CONFIRMED` | **CONFLICT**, lấy v3 |
| `handleAutoAddFile` call (PL `:707-708`, `:725`) | truyền `exportTemplates` | v3 `:742`, `:778` gọi 1 tham số | Git không báo (khác dòng), nhưng R1 |
| `autoApproveTasksOfRequester` (PL `:1285`), `getAutoApproveByRequesterDescription` (`:1352`) | mới. Điều kiện: bước bật `autoApproveWhenApproverIsRequester`, chỉ task có approver là User = requester; KHÔNG còn điều kiện cũ "bước chỉ có 1 approver" (v3 `:360-363` đòi `allApproverInCurrStep.length === 1`). Mô tả lấy i18n key `rfa-detail-auto-approve-approver-is-requester` (thiếu thì mặc định `'Tự động phê duyệt do người phê duyệt trùng với người trình'`), không đọc AppSetting `AUTO_APPROVE_WHEN_APPROVER_IS_REQUESTER_DESCRIPTION` nữa | v3 đọc AppSetting | Hàm mới, không conflict. Khác biệt nghiệp vụ so với v3 nằm ở điều kiện số approver |
| `statusRequestEn` (PL `:277`, `:463`, `:749`) | từ `nextData.statusEn` | không có | Auto-merge nhưng thiếu ở nhánh `returnToRequester` (v3 `:485-487`): `statusRequest = nextData.status` nhưng EN giữ giá trị cũ (merge-tree `:483-490`) |

#### B.4 `workflow-reject.service.ts`, `workflow-return.service.ts`, `workflow-skip.service.ts`, `workflow-keep-decision.service.ts`

| File/hàm | PL | v3.0.2 | Conflict |
|---|---|---|---|
| `rejectWorkflow` (PL `:48` / v3 `:51`) nhánh tạo task bước kế (PL `:382`; v3 bọc `if (nextData.returnToRequester) {...} else {...}` `:376`) | `statusRequestEn = nextData.statusEn` | cấu trúc có `returnToRequester` | **CONFLICT** (2 hunk: import + `:375`). Gộp: giữ cấu trúc v3, thêm EN ở cả 2 nhánh |
| `returnWorkflow` (PL `:56` / v3 `:60`) | như trên; thêm `isReturnStepBeforeCurrent` ở v3 (`:443`) | | **CONFLICT** (import + `:443`) |
| `skipWorkflow` (PL `:51` / v3 `:48`) | `statusRequestEn` (`:84`, `:143`, `:197`), invalidate cache (`:326-331`) | có nhánh `returnToRequester` (`:136-138`) | Auto-merge sạch, nhưng nhánh `returnToRequester` không đặt `statusRequestEn` (merge-tree `skip :141`) |
| `keepDecisionWorkflow` (`workflow-keep-decision.service.ts`) | KHÔNG sửa file này ở PL | v3 ghi `customStatus` ở `:263` (`...(statusRequest ? { customStatus: statusRequest } : {})`), có `returnToRequester` `:184` | Không conflict; **thiếu `customStatusEn`** (do PL không đụng file). Cần vá tay |
| `workflow-request-to-change.service.ts` `requestToChange` (PL `:56` / v3 `:88`) | `customStatusEn` (`:295`, `:548`), reset eForm khi có `stepJumUuid` (`:178-190`), commit `1ec460c`+`068c9f6` net 0 | `jumpStepOnRequestToChange` (v3 `:503`, ghi `customStatus: nextData.status` ở `:629`), nhánh rule (`:189-240`) | Không conflict; v3 `:629` thiếu `customStatusEn`. Ngữ nghĩa `stepJumUuid` khác nhau: PL coi `jumpSetting_request_to_update` là đích nhảy để reset eForm, v3 (`workflow.service.ts:298`) ghi chú đó là "chọn người nhận" không phải nhảy bước. Có thể reset eForm sai bước, **chưa xác minh** bằng chạy |
| `workflow-revoke.service.ts`, `workflow-cancel.service.ts` | `customStatusEn` (`revoke :132`; `cancel :576, :1008, :1236`), `$or [loginName, workEmail]` ở cancel | không đổi cùng vùng | Sạch |

#### B.5 `workflow-sendemail.service.ts` (PL `sendMailToApproves :129` / v3 `:126`)

| Hàm | PL | v3.0.2 | Conflict |
|---|---|---|---|
| `sendMailToApproves` | thêm `invalidateSidebarCacheForUsers` ở đầu hàm (`:129-147`), `toUserLoginName = workEmail \|\| loginName` (`:186`, `:207`) | chữ ký `(tasks, rfa, sendChecker?, disableSendMail?) : Promise<string[]>`, Power Automate, `DISABLE_SEND_MAIL_BY_LOGIN_NAME`, early return (`:146-153`) | **CONFLICT** 3 hunk. Invalidate phải đặt TRƯỚC early return của v3 |
| `sendMailAfterWfAction` (PL `:288`) | `previousApprovers`, gửi `TASK_REJECT_PREVIOUS_APPROVERS` (`:487-523`) | v3 `:444` | Sạch |
| `getRejectPreviousApprovers` (PL `:1114`) | mới (`6f6eae3`): gom approver các bước `step <= task.step` cùng round, trừ người từ chối; email `u.workEmail \|\| u.loginName` KHÔNG xét `DISABLE_SEND_MAIL_BY_LOGIN_NAME` | v3 không có | Hàm mới; mâu thuẫn ngầm với cờ của v3 (xem C) |

#### B.6 `request.service.ts` (tip PL / v3)

| Hàm | PL | v3.0.2 | Conflict |
|---|---|---|---|
| `exportEForm` (PL `:3378` / v3 `:3509`) | `A4_LANDSCAPE_WIDTH_MM/HEIGHT_MM` (`7197735`, `e688ffa`), `rfaRequesterEmail` (`adeb6c9`) | ẩn field (`fieldsHidden`, Task 110145/114261/115097) | Auto-merge sạch (v3 hunk ở `:3588-3672`, PL ở `:3359-3439` base) |
| `generateFieldWorkflowTask` (PL `:4166` / v3 `:4277`) | `assignApprovalFields`, thêm `{uuid}_completedBy`, nhánh bảo lưu (`9fb3745`, `f30db86`, `a78bcc8`) | v3 không đổi cùng hàm (chỉ `_approverJobTitle/_completedDate/_noteApprove`) | Sạch |
| `generateImageSign` (PL `:4321`) | nhiều người ký (`cbf715f`, `d5bbea7`, `aad1b5e`) | không đổi | Sạch |
| `convertDataWithStepAndLoginName` (PL `:4222`) | thêm field `_completedBy` bảo lưu | không đổi | Sạch |
| `parseFooterTemplate` (PL `:5170` / v3 `:5042`) | `116209`/`116833` cũ (trong f89b8af) rồi bị #119952 thay bằng `buildWatermarkFooterContext (:5032)` + `replaceFooterPlaceholders` | v3 đổi `[jobTitle_last_approver]` thành `wfFinal?.completedBy?.user?.jobTitle` (merge-tree `:5519`) | **CONFLICT mới** (do 10 commit mới). Xem C |
| `getExportDigitalSignedPage` (PL `:7415`), `getWorkflowHistoryTemplate` (PL `:7703`) | `hideStepWhenPrintApprovalHistory` (`d7efb2f`) | không đổi | Sạch |
| `createdNewRequestFromRequest` (PL `:868` / v3 `:942`) | thêm `'customStatusEn'` vào danh sách field | v3 đổi nhiều (các hunk `:1056-1223`) | Sạch |

#### B.7 count-sidebar, email, job, DAL

| File/hàm | PL | v3.0.2 | Conflict |
|---|---|---|---|
| `count-sidebar.service.ts` `getCountSidebar`, `invalidateCache`, `invalidateSidebarCacheForUsers` (PL `:59-85`) | cache TTL `environment.countSidebarCacheTtl` (mặc định 120), xóa cache theo user | `static countSidebarInFlight` gộp lượt đếm song song, TTL cứng 30s (`:52-80`), có cache `getDocumentBorrowDashboard` | **CONFLICT** (import + constructor + hàm). Race: `invalidate` lúc in-flight chưa xong thì `set` ghi đè số cũ |
| `count-sidebar.dal.ts` `getCountSidebar` | `maxCount: environment.countSidebarMaxCount` ở 2 call (PL `:67`, `:78`) | viết lại với `mapWithConcurrency`, `uniqBy`, `filterValuesOf` | **CONFLICT** |
| `request.dal.ts` countOnly (PL `:1841-1853`) | `limitStage` trước `$facet` | `{ $count: 'count' }` và `count.count` (v3 `:1934-1936`) | **CONFLICT**. Phải dùng `count.count`; PL còn `count.paginate.count` (`:1853`) |
| `workflow-task.dal.ts` `getTodo` countOnly (PL `:3469`, `:3489`) | `limitStage` | bỏ `$replaceRoot`, `$group`+`$count`, `count.count` (v3 `:3471`, `:3490`, `:3493`) | **CONFLICT** (2 hunk) |
| `environments/index.ts` (libs/rfa) | thêm `countSidebarCacheTtl` (120), `countSidebarMaxCount` (1000) | không có | Sạch. `maxCount` 1000 chặn số đếm ở 1000 với mọi khách |
| `email.service.ts` `parseBody` (merge-tree `:707-734`) | `buildRfaEmailLink`, `APP_LINK_BASE_URL` | `rfaDetailPath.replace(/\/+$/,'')`, `activeTabSuffix` (`&activeTab=Exchange`) cho `linkVIE/linkENG/linkTitle/linkCode` | **CONFLICT**. PL helper không có `activeTabSuffix` |
| `rfa-email-link.helper.ts` | mới | không | Sạch. Sửa `jobs/.../overdue-mail/mail/mail.service.ts` import conflict |
| `jobs/.../skip-task-overdue.ts` `mainFunction` (PL `:74-80`) | `26adee2` `<= now`, `getDuedateFromUser(..., t.dueDate)` startDate | v3 `hoursSkip===0` skip ngay, `< now+7h` (`:86-97`) | **CONFLICT**, lấy v3 (cherry `-`) |
| `jobs/.../update-user-handle-request.ts` `run` (`:38`) | `43afc87` bật `ENABLE_JOB_UPDATE_USER_HANDLE`, `nativeUpdate` | cùng file v3: dòng kiểm tra bị comment | Không báo conflict (v3 không sửa file này) |
| `jobs/.../digi-sign.service.ts` `handeCreateDmsAfterRequestCompletedAndSigned` (PL `:1001`, `:1059-1072`) | `await updateOne({dmsId})` + log, chỉ lưu khi có `dmsId` (`c6813a6`, `5749c45`) | hàm có sẵn `:914` bản cũ `updateOne` không await | Sạch ở hunk này. File vào danh sách conflict do #120044 (C) |

#### B.8 Package, pipeline, cấu hình

| Hạng mục | PL | v3.0.2 | Ghi chú |
|---|---|---|---|
| `package.json` | `f05c607`: xóa ~20 script, `@ngo/backend` 0.6.51 (đến `c819264` nâng 0.7.83); giữ `nj-request-scope` | `@ngo/backend` 0.7.81, `@ngo/backend-entity` 0.2.28, bỏ `nj-request-scope`, thêm 3 script `rfa-platform` | **CONFLICT**. Mới: PL nâng 0.7.83 > v3 0.7.81. Chọn nhánh nào cho `@ngo/backend` là QĐ mới |
| `Dockerfile`, `docker-compose.phulong*.yml`, `azure-pipelines.phulong*.yml` | `29a48bb`, `bed72fd` | không đụng | Sạch |
| `ecosystem.job.config.js`, `jobs/index.ts`, `services/index.ts`, `environments/index.ts` (job) | `IS_DIGISIGN_JOB` (`b357ffa`, `ebc17d7`) | v3 `9591bab` nội dung tương đương | Sạch |
| `azure-pipelines.claude.yml` | `cb8892a`, `56c608f`, `254d6e1` | đã có tương đương | Có khóa API viết cứng ở cả 2 nhánh, KHÔNG chép vào báo cáo |


### C. Conflict và conflict ngầm

#### C.1 Danh sách conflict chạy lại (`git merge-tree --write-tree origin/v3.0.2 origin/V4.PL.0`, cây kết quả `a4af834`)

**24 file conflict (cũ: 22).** Thêm 2 file so với phụ lục B cũ, đều do 10 commit mới:
- `libs/rfa/src/services/request/request.service.ts`: 2 hunk (cây `a4af834` dòng 3755-3775 vùng `rfaCompletedBy`; dòng 5519-5551 vùng `parseFooterTemplate`).
- `jobs/rfa-jobs/src/app/services/digi-sign/digi-sign.service.ts`: 2 hunk (dòng 381-386 `targetSize` vs `sign.fullInfoSignatureSize`; dòng 718-744 thụt lề khối `existed`/`col`).

22 file còn lại giữ nguyên danh sách cũ (CLAUDE.md, skip-task-overdue, digi-sign README, mail.service, libs/rfa README, workflow-actions.controller, count-sidebar.dal/service, email.service, integration.service, request-type.service, request.dal, workflow-task.dal, workflow-approve/loader/reject/return/sendemail/start/workflow.service, package.json, yarn.lock).

#### C.2 Ghi chú chéo: file trong 22 conflict cũ bị 10 commit mới (`f89b8af..aebcf38`) ảnh hưởng thêm

Phần giải tay do agent khác lo. Ở đây chỉ ghi tác động lên phân tích cũ.

| File | Tác động của commit mới | Hệ quả lên phân tích cũ |
|---|---|---|
| `integration.service.ts` | PL tăng từ ~29 dòng đổi (so merge-base) lên 615 dòng thêm / 33 xóa (`git diff -w`): #119952, #120214 (DMS) | Cách giải cũ "lấy v3.0.2 (LF) rồi áp tay 2 hunk lọc ẩn bước" **không còn thực tế**. v3.0.2 chỉ khác merge-base 1 dòng thật (còn lại là đổi CRLF sang LF, 468 dòng); PL vẫn CRLF. Phải dùng `diff -w` để lấy phần thực của PL (~615 dòng), xử lý riêng EOL |
| `request-type.service.ts` | +25 dòng (#119952/#120214) | Hunk import vẫn như cũ; thêm phần cần xem tay |
| `package.json`, `yarn.lock` | `@ngo/backend` 0.6.51 -> 0.7.83 (`c819264`) | v3.0.2 là 0.7.81. QĐ cũ "lấy dependency v3.0.2" phải xét lại: PL cao hơn v3 hai bản vá |
| `request.service.ts` | thành file conflict mới | `parseFooterTemplate` bị thay bằng `buildWatermarkFooterContext` (`:5032`) + `watermark-footer.helper.ts` (file mới, 234 dòng). v3.0.2 sửa `[jobTitle_last_approver]` ngay trong hàm cũ |
| `digi-sign.service.ts` | thành file conflict mới | `sign`: `tickSizes` (#120044). Các commit cũ 114741/110551/110554/fontsize không dính |
| `workflow-expanded.service.ts` | thêm `canDownloadFiles` | Sạch, không nằm trong conflict |

#### C.3 "Conflict ngầm" mới phát hiện khi quét lại (git không báo)

1. **`[jobTitle_last_approver]` bị hoàn nguyên khi lấy bản PL của `parseFooterTemplate`.** v3.0.2 (`request.service.ts:5117`, trong `parseFooterTemplate` `:5042`) dùng `wfFinal?.completedBy?.user?.jobTitle` kèm chú thích "lấy chức danh của người thực sự duyệt, không dùng last(approvers) vì nhóm sẽ bị lấy nhầm member cuối". PL tip dựng `placeholders` trong `buildWatermarkFooterContext` (`request.service.ts:5032`), `request.service.ts:5098`: `'[jobTitle_last_approver]': last(approvers)?.jobTitle || ''`. Nếu giải conflict "lấy PL" (`replaceFooterPlaceholders(templateToRender, placeholders)`), mất sửa lỗi của v3.0.2. Ngoài ra `[department_last_approver]`, `[pdepartment_last_approver]`, `[pnl_last_approver]` ở helper PL vẫn theo `last(approvers)`, đúng như v3.0.2 cũ nhưng không khớp với người duyệt thực sự khi bước dùng watermark (rủi ro ghép tên người này với chức danh người khác, đã nêu ở phụ lục B cũ B.3, nay nặng hơn vì code đã chuyển vào helper).
2. **EN bị cũ ở các điểm ghi `customStatus` do v3.0.2 thêm** (bổ sung cho B.3 cũ): `workflow-approve.service.ts` nhánh `returnToRequester` (v3 `:485-487`; cây `a4af834` `:483`), `workflow-skip.service.ts` (v3 `:136-138`; cây `:141`), `workflow-keep-decision.service.ts:184-186` và `:263`, `workflow-request-to-change.service.ts:629` (`jumpStepOnRequestToChange`). Nguyên nhân gốc: `updateStepJump` nhánh `returnToRequester` (v3 `workflow.service.ts:303-314`) không trả `statusEn`. Hai điểm approve/skip trước đây phụ lục B cũ KHÔNG liệt kê (chỉ nêu keep-decision, rtc, report).
3. **Hàm `report.service.ts` (v3 `:797`, `:2527`)** chọn `'customStatus'` mà không có `'customStatusEn'`; PL không đụng file này. Chỉ có 4 report được PL thêm EN (`fa/rfa/rfc-control-sheet`, `request-status-report`). QĐ16 (export Excel async của v3.0.2) nên xét kèm.
4. **`startWorkflow` throw** + caller thật: `request-integration.service.ts` PL `:296` / v3 `:307` (`await startWorkflow(result.id, undefined, undefined, undefined, currentUser, true)`) không có `try/catch` quanh dòng này; hàm cha `createRfaIntegration` (PL `:109`, v3 `:120`) gọi từ `@Job() POST /create-rfa-integration` (v3 `request.controller.ts:1400-1425`). Nếu `startWorkflow` throw, `callWebhooks` (dòng sau) KHÔNG chạy, ECM không nhận callback. Caller khác duy nhất: `workflow-actions.controller.ts` PL `:91` / v3 `:96`. Không có job nào gọi `startWorkflow`. Kết luận cũ ("rà soát `request-integration.service.ts:307`") đúng, số dòng v3 đúng, đã xác minh đủ caller.
5. **Controller `workflowStart` PL không còn fallback `|| request.createdBy`** (v3 `:91-92` còn, và v3 dùng `return new C403Exception` ở `:94`, nghĩa là trả đối tượng chứ không throw; PL `:88-89` đã `throw`): PL commit `91ec2dc` ("drop unnecessary populate") và `e03ea92` (bỏ double-cast) bỏ nhánh này, so sánh `curUserId !== request?.createdBy?.id`. Nếu `findById(..., { fields: ['createdBy','requester'] })` trả khóa thô (chuỗi) thay vì reference thì người tạo hợp lệ cũng bị 403. Chưa xác minh bằng chạy; PL đã tự dùng, nên khả năng thấp.
6. **`getRejectPreviousApprovers` (PL `:1114`)** và `sendMailToApproves` (PL `:186`, `:207`) dùng `workEmail || loginName`, bỏ qua `DISABLE_SEND_MAIL_BY_LOGIN_NAME`. v3.0.2 dùng mẫu `workEmail || (blockLoginNameFallback ? '' : loginName)` (`email.service.ts:1409`, `:1450`). Xác nhận mục 2.2.6 cũ.
7. **Lệch ngữ nghĩa `jumpSetting_request_to_update`**: PL `workflow-request-to-change.service.ts:157, :178-190` coi là đích nhảy để reset eForm; v3.0.2 `workflow.service.ts:298` ghi chú "cũ là chọn người nhận, không phải nhảy bước". Sau merge có thể reset eForm sai (chưa xác minh bằng chạy).
8. **DAL `countOnly`**: PL giữ `{$facet: {paginate: ...}}` + `count.paginate.count` (`request.dal.ts:1850-1853`, `workflow-task.dal.ts:3469-3493`), v3.0.2 đổi `$count` + `count.count` (`request.dal.ts:1934-1936`, `workflow-task.dal.ts:3471-3493`). Nếu chỉ chèn `...limitStage` mà giữ phần đọc `count.paginate.count`, số đếm sidebar về 0 mà không báo lỗi.
9. **`DI`**: xem B.0 R7.

#### C.4 Hàm gọi hàm bị PL đổi chữ ký / hành vi

| Hàm PL đổi | Thay đổi | Caller ở v3.0.2 | Kết luận |
|---|---|---|---|
| `WorkflowService.handleAutoAddFile` | `(request)` -> `(request, exportTemplates)` | chỉ `workflow-approve.service.ts:742,778` (git grep toàn `libs jobs`) | An toàn, 2 caller đều nằm trong file PL cũng sửa (không conflict). R1 là rủi ro hành vi, không phải biên dịch |
| `WorkflowService.handleGetExportTemplates` | xóa | chỉ `handleAutoAddFile` (v3 `:1449`) | An toàn nếu giữ cả hai; QĐ3 (b) cần khôi phục |
| `WorkflowApproveService.approveWorkflow` | thêm tham số thứ 19 `autoApproveByRequester` | v3 có 7 caller (controller `:213,:445,:491`, job `skip-task-overdue.ts:128`, `request-sign-vnpay.service.ts:557`, `workflow-approve:735`, `workflow-start:746`) | An toàn (tham số cuối, tùy chọn). Khối ở `workflow-start:746` sẽ bị xóa theo QĐ10 |
| `WorkflowService.updateStepJump` | thêm `statusEn`, `nextStatusEn` ở kết quả; v3 thêm `request_to_update`, `returnToRequester` | v3-only: `jumpStepOnRequestToChange` (`workflow-request-to-change.service.ts:527`), keep-decision (`:176`) | Không lỗi biên dịch, EN cũ (C.3.2) |
| `WorkflowSendEmailService.sendMailToApproves` | v3 đổi thành `(tasks, rfa, sendChecker?, disableSendMail?) : Promise<string[]>` | PL không thêm caller mới | An toàn; chỉ cần giữ thứ tự: invalidate trước early return |
| `WorkflowStartService.startWorkflow` | bắt đầu `throw` khi lỗi trước `requestStatusUpdated` | controller, `request-integration.service.ts` | C.3.4 |
| `WorkflowStartService.restartWorkflow` | trả `autoApproveResult \|\| resultReq` | controller `:336` (PL) / `:353` (v3) trả thẳng cho client | Kiểu cùng `RequestEntity`, an toàn |
| `RequestDAL.getMyRequests`, `WorkflowTaskDAL.getTodo` (`countOnly`) | thêm `maxCount` payload | `CountSidebarDal` (PL `:67`, `:78`) | C.3.8 |
| `CountSidebarService` constructor | `forwardRef(RequestService)` | `CountSidebarDal` nhận `requestService` (cả hai nhánh `:44-50`) | B.0 R7 |
| `EmailService.parseBody` | link qua `buildRfaEmailLink` | nhiều caller (job overdue mail, notification, workflow email) | Cùng chữ ký, khác nội dung link; mất `activeTabSuffix` nếu lấy PL (C bảng B.7) |
| `WorkflowRequestToChangeService.requestToChange` | thêm reset eForm (PL `:178-190`) | v3 có nhánh rule/jump mới (`:189-240`) | C.3.7 |


### D. Đối chiếu các QĐ cũ (mục 8 `BAO-CAO-MERGE-PL-V3.0.2.md`) với code backend-rfa tip mới

Kết luận ngắn: **không có QĐ nào sai hẳn**. Cần sửa mô tả: QĐ 1 (số bản cài đặt/công thức, phạm vi `.some`). Đúng nhưng cần bổ sung dữ kiện: QĐ 2, 3, 7, 9, 10, 12, 16 (phần BE). Đúng nguyên: QĐ 11, 13, 14, 15. Không thuộc backend-rfa nên không kiểm được ở repo này: QĐ 4, 5, 6, 17, 18 (và phần FE/core của QĐ 16). QĐ 23 ngoài danh sách yêu cầu: không có hàng ở bảng, nhưng bị C.2 tác động (`@ngo/backend` PL nay 0.7.83).

| QĐ | Chức năng | Phạm vi backend-rfa | Kết quả đối chiếu | Bằng chứng |
|---|---|---|---|---|
| 1 | Dedupe "Bỏ qua nếu trùng" | Có (BE) | **Cần sửa mô tả**, xem D.1 | `workflow-start.service.ts` PL `:760-795`, v3 `:771-806` |
| 2 | `startWorkflow` throw + quyền trình | Có | **Đúng**, bổ sung 3 ý | (1) throw chỉ khi `!requestStatusUpdated` (PL `:752-756`), nếu đã cập nhật request vẫn nuốt lỗi; (2) chỉ 2 caller (C.3.4); (3) controller PL bỏ fallback `|| request.createdBy`, v3 dùng `return new C403Exception(...)` (không throw): việc chạy `startWorkflow` vẫn bị chặn nhưng phản hồi là HTTP 2xx kèm đối tượng lỗi thay vì 403. Lấy PL vẫn là đề xuất đúng |
| 3 | Tự xuất mẫu eForm (116210) | Có | **Đúng**, bổ sung | R1 ở B.0. Phương án (b) cần: giữ lại `handleGetExportTemplates` (v3 `workflow.service.ts:1429-1444`), và quyết định hành vi khi `step.exportTemplates` rỗng ở 2 caller `workflow-approve.service.ts:707-708`, `:725`. Lưu ý README PL (`libs/rfa/README.md:258`) mô tả sai ("để trống = xuất tất cả") so với code: FE PL có thể đang dựa vào mô tả đó |
| 4 | Khối `wfStageEdit` | Không (FE) | Không kiểm | grep backend-rfa 0 kết quả |
| 5 | Toán tử `CONTAIN` and/or | Không (chỉ có enum `CONTAIN`, `NOT_CONTAIN` ở `02.WorkflowStepConfig.ts:124-125`, không có logic đánh giá) | Không kiểm | Logic đánh giá ở FE/core |
| 6 | `ENABLE_ACTIVITY_REQUEST_TEXT` | Không | Không kiểm | grep 0 kết quả trong `libs jobs` |
| 7 | Count sidebar | Có | **Đúng**, bổ sung 2 điều kiện | (a) `COUNT_SIDEBAR_CACHE_TTL=0` ở PL tắt cache (`count-sidebar.service.ts:73`: `ttl > 0 && ...`); khi gộp phải giữ nhánh "không cache" của v3 (`!userId \|\| !cacheManager`); (b) race invalidate/in-flight (C bảng B.7). Mặc định PL 120s/1000 (`environments/index.ts:4-5`); đề xuất giữ mặc định 30/0 cho khách khác vẫn đúng |
| 9 | Link email | Có | **Đúng**, bổ sung | v3 `email.service.ts` còn `activeTabSuffix`, `.replace(/\/+$/,'')` (cây `a4af834` `:707-720`); helper PL `rfa-email-link.helper.ts` (39 dòng) không có |
| 10 | Tự duyệt khi trùng người trình | Có | **Đúng**, bổ sung khác biệt hành vi | PL bỏ điều kiện "bước chỉ có đúng 1 approver" (v3 `workflow-approve.service.ts:360-363` `allApproverInCurrStep.length === 1`); PL duyệt mọi task có approver là User trùng requester (`autoApproveTasksOfRequester` `:1290-1307`). Khác với v3: bước có 2 approver trong đó 1 người là requester, v3 KHÔNG tự duyệt, PL tự duyệt task của requester (bước vẫn chờ người kia). Email gửi đi cho `autoApproveTasksOfRequester` là `requester.loginName \|\| workEmail` (`:1299`), ngược thứ tự ưu tiên với `sendMailToApproves` (`workEmail \|\| loginName`) |
| 11 | `workEmail` vs `loginName` | Có | **Đúng** | C.3.6 |
| 12 | `customStatusEn` ở điểm ghi mới của v3 (N2) | Có | **Cần bổ sung danh sách** (từ ~4 chỗ BE lên 6 chỗ) | C.3.2: approve `:485`, skip `:136`, keep-decision `:184`/`:263`, rtc `:629`, và `updateStepJump` `returnToRequester` (v3 `:303-314`) |
| 13 | Job `UpdateUserHandleRequest` | Có | **Đúng** | PL `update-user-handle-request.ts:38-39` có `if (!enable) return;`, v3 `:38-39` đã comment cả hai dòng (nên chạy vô điều kiện) và dùng `requestService.updateOne` (`:110`) thay vì `em.nativeUpdate` của PL (`:110`) |
| 14 | Thông báo khi Từ chối | Có | **Đúng** | `workflow-sendemail.service.ts:484-523` cần cả `allowNotifyPeopleOrGroupRejected` và `alertApprovedInAllStepsRejected`; template `TASK_REJECT_PREVIOUS_APPROVERS` (`consts/index.ts:905`) không có seed trong code, lỗi gửi bị nuốt (`:520`) |
| 15 | `skip-task-overdue.ts` | Có | **Đúng** | PL `:80` `<= now`; v3 `:96-97` `< now+7h`, `hoursSkip===0` skip ngay (`:88`). Cả hai đã truyền `t.dueDate` làm điểm bắt đầu |
| 16 | Export Excel báo cáo | Một phần | **Cần bổ sung** | v3 `report.service.ts:797,2527` chỉ chọn `customStatus`; PL không sửa file này (C.3.3) |
| 17 | Chữ ký nội bộ `active` | Không | Không kiểm | grep 0 kết quả |
| 18 | `missingDepartments` | Không | Không kiểm | grep 0 kết quả |

#### D.1 QĐ 1 chi tiết: dedupe "Bỏ qua nếu trùng người duyệt" (`removeDuplicateSteps`)

**Sửa mô tả cũ.** (1) Tên hàm là `removeDuplicateSteps` (PL `workflow-start.service.ts:760`, v3 `:771`), không phải `getListStepWithSkipDuplicate` như phụ lục B cũ. (2) Số bản cài đặt: theo `LOG-CHI-TIET` V9 là **6 bản, 4 công thức** (FE 4 bản + BE 2 bản), còn mục QĐ 1 của báo cáo ghi "4 bản, 3 công thức" là số cũ chưa đính chính. Riêng backend-rfa có **2 bản cuối cùng** (v3.0.2 và PL) và 1 bản trung gian trong lịch sử PL. (3) Phần "(c) ... nếu trùng với bước sau không tích thì giữ nguyên bước" chưa nói rõ: điều kiện là `approvers.some(a => nonSkippableLaterApprovers.has(a))` (PL `:773-777`), chỉ cần **một** approver trùng là giữ **nguyên cả bước**, kể cả các approver khác trong bước trùng với bước sau CÓ tích.

**Ba công thức ở backend-rfa** (duyệt từ bước cuối lên đầu; `acc` = các bước sau đã xử lý; bước chỉ bị xét nếu tích `skipWhenDuplicate`):
- **F1** (BE v3.0.2 = merge-base): `seen` = approver của các bước sau **có tích**. Bước tích mà hết người thì bị bỏ (kể cả approver rỗng ngay từ đầu).
- **F2** (PL `9584780` Bug 111257, bản trung gian; cũng là công thức của FE v3.0.2 theo LOG V9): `seen` = approver của **mọi** bước sau.
- **F3** (BE PL hiện tại, `931ebe7`): F2 + nếu một approver của bước trùng với approver của bước sau **không tích** thì giữ nguyên cả bước.
Quan hệ: F3 = F1 khi bước không có approver chung với bước sau không tích; F3 khác F1 chỉ khi có xung đột, khi đó F3 giữ nguyên bước, còn F1 vẫn có thể bỏ/rút gọn theo bước sau có tích.

**Ví dụ số liệu** (đã chạy mô phỏng trong Node đúng theo mã hai nhánh; "t" = tích skipWhenDuplicate, "k" = không tích; B1 người A không tích):

| Ví dụ | Cấu hình các bước | F1 (BE v3.0.2) | F2 (FE v3.0.2) | F3 (BE PL) |
|---|---|---|---|---|
| VD1 | B2(t){X}, B3(k){X} | B1 -> B2{X} -> B3{X} (X duyệt 2 lần) | B1 -> B3{X} | B1 -> B2{X} -> B3{X} |
| VD2 | B2(t){X,Y}, B3(k){X}, B4(t){Y} | B1 -> B2{X} -> B3{X} -> B4{Y} | B1 -> B3{X} -> B4{Y} | B1 -> B2{X,Y} -> B3{X} -> B4{Y} |
| VD3 | B2(t){} rỗng, B3{B} | B1 -> B3{B} (bỏ B2) | B1 -> B2{} -> B3{B} (FE giữ) | B1 -> B3{B} |
| VD4 | B1(t){X}, B2(t){X}, B3(k){Z} | B2{X} -> B3{Z} | B2{X} -> B3{Z} | B2{X} -> B3{Z} |
| VD5 | B2(t){X}, B3(t){Y}, B4(k){X} | B1 -> B2{X} -> B3{Y} -> B4{X} | B1 -> B3{Y} -> B4{X} | B1 -> B2{X} -> B3{Y} -> B4{X} |
| VD6 | B2(t){X,Y}, B3(k){Y} | B1 -> B2{X,Y} -> B3{Y} | B1 -> B2{X} -> B3{Y} | B1 -> B2{X,Y} -> B3{Y} |
| VD7 | B2(t){X}, B3(t){X}, B4(k){X} | B1 -> B3{X} -> B4{X} (X duyệt 2 lần) | B1 -> B4{X} (X duyệt 1 lần) | B1 -> B2{X} -> B3{X} -> B4{X} (X duyệt 3 lần) |

(Cột F2 là kết quả của FE `workflow-rule-service.ts:1273` v3.0.2 với bước rỗng được giữ nguyên, theo LOG V9; không kiểm lại code FE ở lượt này. FE PL dùng F1 nhưng giữ bước rỗng: kết quả VD3 là `B1 -> B2{} -> B3{B}`.)

**Đọc ví dụ để chọn:**
- Người dùng muốn "đã duyệt ở bước sau thì không phải duyệt lại ở bước trước" (tinh thần Bug 111257 của AFT, FE v3.0.2): chọn F2. Hệ quả: VD1/VD2/VD7 X chỉ duyệt 1 lần, nhưng bước tích sẽ bị bỏ dù bước sau KHÔNG tích (Bug 114517 "Mất bước khi trình phê duyệt" và `931ebe7` của PL phản ánh đúng lỗi này).
- Người dùng muốn "chỉ dedupe trong chuỗi các bước đều tích" (FE PL, BE v3.0.2): chọn F1. Hệ quả: VD1, VD2, VD7 X duyệt 2 lần, không bao giờ mất bước vì bước sau không tích.
- BE PL (F3) là điểm giữa nhưng thô: VD7 X duyệt 3 lần (2 bước tích trùng đều được giữ lại vì cùng đụng bước k), VD2 giữ nguyên cả bước kể cả Y đã trùng bước tích sau.

**Nếu không ai can thiệp (mặc định của git):** BE chạy F3, vì v3.0.2 không sửa `removeDuplicateSteps` nên git lấy bản PL; còn FE `workflow-rule-service.ts` tự lấy F2 của v3.0.2 mà không báo conflict (theo LOG V9). Kết quả: preview FE và BE thật lệch nhau (VD1, VD2, VD7: FE bỏ B2, BE giữ B2). Vì vậy QĐ 1 bắt buộc phải chọn, không có giá trị mặc định an toàn.

**Đề xuất cũ (b = F1 cho cả FE/BE)** vẫn nhất quán với FE PL nhưng làm mất cả hai sửa đổi BE của PL (`9584780` và `931ebe7`, tức BE PL chạy F3 hiện tại). Nếu chọn F1, BE v3.0.2 giữ nguyên hàm (bỏ cả 2 thay đổi PL) và chỉ thêm guard `approvers.length > 0` nếu muốn BE giống FE ở VD3. Điểm cần người dùng quyết: VD3 (bước tích có approver rỗng) BE bỏ bước (cả 2 nhánh), FE giữ bước; hai bên lệch nhau ở cả v3.0.2 lẫn PL.


### Phát hiện sai lệch so với báo cáo cũ

Mức: **S** = sai dữ kiện cần sửa báo cáo; **B** = bổ sung/đổi mức độ; **M** = mới do 10 commit mới.

| # | Mức | Báo cáo cũ nói | Thực tế khi quét lại | Bằng chứng |
|---|---|---|---|---|
| 1 | S | Phụ lục B A4: `9584780`, `931ebe7` sửa `getListStepWithSkipDuplicate` `:765-790` | Hàm tên `removeDuplicateSteps` (PL `:760`, v3 `:771`) | `git grep removeDuplicateSteps`; không có `getListStepWithSkipDuplicate` ở cả hai nhánh |
| 2 | S | QĐ 1: "4 bản cài đặt, 3 công thức" | 6 bản, 4 công thức (theo `LOG-CHI-TIET` V9); riêng backend-rfa 2 bản cuối + 1 bản trung gian `9584780`. `.some` giữ nguyên **cả bước** nếu trùng bất kỳ 1 người | D.1 |
| 3 | S | Mục "Tính năng PL thêm": "Báo cáo KPI đảo cột `31a6332`, chỉ BE" | v3.0.2 đã có cùng thứ tự cột: net 0. Cũng `cb8892a`, `56c608f` (pipeline claude), `ebc17d7`, `b357ffa`: cherry `+` nhưng nội dung đã có ở v3 | `kpi-evaluation-report.service.ts:167-168` ở cả hai nhánh; bảng A |
| 4 | S | R7: `forwardRef` thiếu ở `workflow-skip.service.ts` | `workflow-skip.service.ts:3` v3.0.2 đã import `forwardRef`. Thiếu thật ở `workflow-reject.service.ts:3`, `workflow-return.service.ts:3`, `workflow-start.service.ts:3` (hunk import conflict) | B.0 R7 |
| 5 | S | Số conflict 22 | 24 (thêm `request.service.ts`, `digi-sign.service.ts`) | C.1 |
| 6 | M | `request.service.ts` auto-merge sạch (watermark `[rfa_final_approver]` x `[jobTitle_last_approver]`, nằm ở B.3 phụ lục cũ) | Hunk `parseFooterTemplate` giờ là conflict thật; `[jobTitle_last_approver]` của v3.0.2 sẽ bị hoàn nguyên nếu lấy helper PL (`:5098`) | C.3.1 |
| 7 | M | `integration.service.ts`: "lấy v3 rồi áp tay 2 hunk" | PL sau 10 commit đã thêm 615 dòng thực; không còn áp tay 2 hunk | C.2 |
| 8 | M | PL `@ngo/backend` 0.6.51 | tip PL là 0.7.83 (`c819264`), cao hơn v3.0.2 (0.7.81) | `package.json`; C.2 |
| 9 | M | Commit `e176af1` (116833), `d4286f1` (116209) là logic watermark trong `parseFooterTemplate` | Tính năng CÒN và được mở rộng: #119952 (`4762cb3`) chuyển sang `resolveWatermarkStepResult` (`watermark-footer.helper.ts`, BR-01..06). Chỉ số dòng còn (0/9 và 5/16) thấp vì mã bị viết lại. Khác hành vi so với `d4286f1`: chọn bước đánh dấu đứng SAU CÙNG (cũ: bước đầu tiên `steps.find`), loại lượt có `jobAction` và task con, vòng = max round toàn tờ trình, tên nhiều người nối ", ". Mô tả A6 cũ của hai commit này đúng cho `f89b8af`, cần cập nhật theo helper | bảng A dòng 11, 25; `watermark-footer.helper.ts` |
| 10 | B | B.3: `customStatusEn` thiếu ở keep-decision, `jumpStepOnRequestToChange`, report, digi-sign | Còn thiếu thêm ở `workflow-approve.service.ts` nhánh `returnToRequester` (v3 `:485-487`) và `workflow-skip.service.ts` (v3 `:136-138`): các nhánh do v3 thêm, auto-merge nhưng không đặt `statusRequestEn`; gốc ở `updateStepJump` `returnToRequester` không trả `statusEn` (v3 `workflow.service.ts:303-314`) | C.3.2 |
| 11 | B | `startWorkflow` throw: "chưa xác minh các caller khác" | Đã xác minh: chỉ 2 caller (controller, `request-integration.service.ts`), không có job. Caller thứ 2 không có try/catch, và webhook sau đó bị bỏ qua khi lỗi | C.3.4 |
| 12 | B | R5: `/user/update-digi-sign` "không kiểm chủ sở hữu" | Ở backend-core tip PL: có check inline (`ManageUser` hoặc `allowManageSignature`) và ép `updateUserId = currentUser.dbUser.id` với người không phải ManageUser; chỉ `dataDelete` chưa kiểm (chưa đọc service). Thuộc backend-core, không thuộc phạm vi repo này | B.0 R5 |
| 13 | B | R3, R6 xếp vào rủi ro chung | Không có trong backend-rfa (FE / backend-core) | B.0 |
| 14 | B | QĐ 7: giữ nhánh cache của v3 | Thêm: `COUNT_SIDEBAR_CACHE_TTL=0` của PL tắt cache; DAL `countOnly` đọc `count.count` (v3) vs `count.paginate.count` (PL): chỉ chèn `limitStage` mà không đổi phần đọc thì số đếm về 0 | C.3.8 |
| 15 | B | QĐ 10: tự duyệt | Khác biệt hành vi: v3 chỉ tự duyệt khi bước đúng 1 approver; PL tự duyệt mọi task của requester trong bước có nhiều approver | D bảng QĐ 10 |
| 16 | B | A5 ghi `jumpSetting_request_to_update` chung | PL coi là đích nhảy để reset eForm, v3 ghi chú là "chọn người nhận", ngữ nghĩa khác nhau | C.3.7 |
| 17 | B | Controller `workflowStart` "lấy PL" | PL bỏ fallback `|| request.createdBy` mà v3 còn; v3 `return new C403Exception` (HTTP 2xx kèm đối tượng lỗi, không throw) | C.3.5 |
| 18 | B | README PL | `libs/rfa/README.md:258` ghi "để trống = xuất tất cả mẫu" nhưng `:264` và code ghi rỗng = không xuất | B.0 R1 |
| 19 | S | A10 phụ lục cũ: `app.module.ts` khác vì "V4.PL.0 có heartbeat RabbitMQ" | Heartbeat có ở cả hai nhánh (`app.module.ts:49`, v3 còn dòng `:89`); `b357ffa` tương đương hoàn toàn | `git show` hai nhánh |

Các điểm kiểm lại và KHÔNG đổi: số 88 / 77 / 11 và danh sách 11 commit `-`; R1; R2; QĐ 2, 3, 7, 9, 11, 13, 14, 15.


### Câu hỏi cần quyết

Chỉ những điểm không tự quyết được từ code. Các QĐ cũ không đổi thì xem mục D.

1. **QĐ 1 (dedupe)**: chọn công thức nào cho BE (và FE)? F1 (chỉ bước tích, như BE v3.0.2 và FE PL), F2 (mọi bước sau, như FE v3.0.2), hay F3 (BE PL hiện tại)? Ba ví dụ phân biệt nhất: VD1 (B2 tích {X}, B3 không tích {X}), VD2, VD7 trong D.1. Kèm: bước tích có approver rỗng (VD3) có bỏ hay giữ (BE hiện bỏ, FE hiện giữ)?
2. **Footer watermark sau #119952**: khi giải conflict `parseFooterTemplate`, `[jobTitle_last_approver]` lấy theo người duyệt thực sự (`wfFinal?.completedBy?.user?.jobTitle`, v3.0.2) hay `last(approvers)` (helper PL)? Và `[department_last_approver]` / `[pdepartment_last_approver]` / `[pnl_last_approver]` theo ai khi bước dùng watermark?
3. **`@ngo/backend`**: lấy 0.7.81 (v3.0.2) hay 0.7.83 (PL tip, `c819264` dùng helper tick dùng chung cho #120044)? Nếu code #120044 gọi helper chỉ có từ 0.7.83 thì phải 0.7.83.
4. **`integration.service.ts`**: chấp nhận bản PL làm gốc (CRLF) rồi áp phần thay đổi của v3.0.2 (chỉ 1 dòng thực), thay vì ngược lại như kế hoạch cũ?
5. **`customStatusEn`**: vá cả 6 điểm ở D (QĐ 12) trong PR merge, hay chỉ vá keep-decision/rtc như dự kiến cũ? Riêng `updateStepJump` nhánh `returnToRequester` có cần trả `statusEn` (tức `customStatusEn` của rule) không?
6. **Tự duyệt (QĐ 10)**: bước có nhiều approver, trong đó 1 người trùng requester: chấp nhận PL (tự duyệt task của requester, bước vẫn chờ người còn lại) cho mọi khách, hay giữ ràng buộc "bước chỉ có 1 approver" của v3.0.2?
7. **Tự xuất mẫu (QĐ 3)**: nếu chọn (b) fallback, khi `step.exportTemplates` rỗng thì dùng lại điều kiện cũ (chỉ khổ dọc, lọc `exportConfigs`) hay xuất tất cả mẫu như README PL tuyên bố? README PL và code PL đang nói ngược nhau.
8. **`request-integration.service.ts`**: cho phép `startWorkflow` throw làm hỏng luồng ECM (webhook không được gọi) hay bọc `try/catch` ở `:307` (v3) để vẫn gọi `callWebhooks`?
9. **`jumpSetting_request_to_update`**: reset eForm theo `toStepUuid` (PL `:178-190`) có áp cho giá trị này không, vì v3.0.2 dùng nó làm "người nhận" chứ không phải bước đích? Cần hỏi tác giả 115118 (tienpt).

