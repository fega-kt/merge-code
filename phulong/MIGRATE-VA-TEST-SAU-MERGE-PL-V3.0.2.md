# Phú Long lên v3.0.2: cần migrate gì, cần test gì

Viết cho: người triển khai và người test sau khi merge `V4.PL.0` vào `v3.0.2`. Ngày lập: 2026-12-18.

Dựa trên bản merge **chưa commit** ở `D:\temp7\_work\<repo>` và 45 QĐ đã chốt trong `CHOT-QUYET-DINH-PL.xlsx`. Mọi nhận định về hành vi là suy từ đọc code, **chưa chạy thử**.

**Ngoài phạm vi bản merge này (đã bỏ):** Task #119011 (link `/open/rfa/{id}`, `APP_LINK_BASE_URL`, `MobileAppPromotion`) và #120214 (đồng bộ DMS, phần "DMS footer" của #119952). Không cần cấu hình hay test các mục đó.

---

## A. Migrate và cấu hình

### A.1 Dữ liệu (Mongo)

| # | Việc | Khi nào | Ghi chú |
|---|---|---|---|
| M1 | Chữ ký nội bộ cũ: đặt `active: true` cho `digi-sign-accounts` loại INTERNAL (QĐ 17) | **Sau khi merge, trước khi cho người dùng ký** | Từ bản merge, `validSigns` chỉ lấy tài khoản `active`. Không migrate thì chữ ký nội bộ cũ biến mất khỏi danh sách. Gợi ý: `db['digi-sign-accounts'].updateMany({ type: 'internal', deleted: { $ne: true }, active: { $ne: true } }, { $set: { active: true } })`. Chạy thử `count` trước và sao lưu |
| M2 | Người cần tự tải ảnh chữ ký: `users.allowManageSignature = true` | Trước UAT chữ ký | Không đặt thì người dùng thường nhận 403 ở `/user/update-digi-sign` |
| M3 | Seed email template `TASK_REJECT_PREVIOUS_APPROVERS` | Trước khi bật Từ chối | Thiếu template thì mail không gửi và lỗi chỉ ghi log (QĐ 14) |
| M4 | Cấu hình eForm theo bước (`defaultValueInstep`, `toStepUuid`) của template thật "Đề nghị đi công tác" | Trước test 115118 | id/uuid trong plan 115118 là của template "Mai test", không dùng được |
| M5 | Dữ liệu entity: không cần migrate | – | `customStatusEn` là cột nullable ở `RequestEntity` (backend-rfa), không cần backfill |

### A.2 AppSetting (DB)

| Key | Giá trị đề xuất | Tác dụng |
|---|---|---|
| `ENABLE_JOB_UPDATE_USER_HANDLE` | `true` | Thiếu thì job UpdateUserHandleRequest ngừng (QĐ 13) |
| `SKIP_TASK_OVERDUE_OFFSET_HOURS` | `0` (mặc định) hoặc `7` | **Mới (QĐ 15).** 0 = hành vi Phú Long (`<= bây giờ`). 7 = giữ hành vi cũ của v3.0.2. Khách khác dùng chung bản code phải đặt 7 nếu muốn giữ +7 giờ |
| `ENABLE_ACTIVITY_REQUEST_TEXT` | `true` nếu muốn giữ chữ "tờ trình" | Mặc định tắt (QĐ 6) |
| `HIDE_WORKFLOW_GENERAL_TAB` | tùy | Ẩn tab "Thiết lập chung" của quy trình |
| `SIGNATURE_TICK_MODE` | mặc định tắt | Bật thì dùng ảnh tick xanh khi ký (#120044) |
| `SIGNATURE_TICK_IMAGE_URL` | đường dẫn ảnh tick | Chỉ cần khi bật `SIGNATURE_TICK_MODE` |
| `SIGNATURE_IMAGE_TYPE_SIGN_INTERNAL`, `ENABLE_INTERNAL_DEPARTMENT_ACCOUNT`, `ENCRYPT_URL_DIGI_SIGN_PDF` | kiểm giá trị trên DB Phú Long | Ảnh hưởng ký nội bộ và tạo tài khoản kiêm nhiệm |
| `DISABLE_DOWNLOAD_FILE` | tùy | Dùng cho hạn chế tải khi phiếu đã duyệt (#120252) |
| `COUNT_SIDEBAR_CACHE_TTL` (env) | mặc định 30 | QĐ 7: Phú Long từng đặt 120 |
| `COUNT_SIDEBAR_MAX_COUNT` (env) | mặc định 0 (tắt) | QĐ 7: Phú Long từng đặt 1000 |
| Key v3.0.2 mới có hiệu lực sau merge | kiểm giá trị | `DISABLE_SEND_MAIL_BY_LOGIN_NAME`, `EMAIL_WHITELIST`, `URL_CREATE_NOTIF_ECM_FROM_RFA`, `CONFIG_APPROVED_REQUEST` |

### A.3 i18n và cờ cấu hình

- i18n (đều có mặc định tiếng Việt, cần seed bản EN): `rfa-detail-auto-approve-approver-is-requester`, `rfa-setting-custom-status-en*`, `-request-status-en`, `-alert-all-approver-step`, `-export-templates*`, `-hide-step-print-approval-history`, `-watermark-approver-step`, `rfa-detail-file-name-required`, `-load-pdf-sign-fail`, `-activity-request`, `RFA_DETAIL-paste-date-block-violated`.
- Cờ trong JSON quy trình/bước (FE tự cấu hình): `alertApprovedInAllStepsRejected`, `isWatermarkApproverStep` (mỗi quy trình chỉ 1 bước), `hideStepWhenPrintApprovalHistory`, `exportTemplates`, `customStatusEn`, `statusEn_*`, `toStepUuid`, `defaultValueInstep`.
- Activity log mới `reset-eform-field`: kiểm FE có nhãn hiển thị.

### A.4 Triển khai và hạ tầng

1. **Thứ tự publish (bạn làm):** core-lib (`@ngo/backend`) → backend-core, backend-rfa; frontend-core (`@ngo/core`) → frontend-rfa, frontend-admin. Hiện chưa bump version: `@ngo/backend` giữ 0.7.81, `@ngo/core` giữ 2.4.19 (QĐ 22/23/38 bỏ qua). Nếu core-lib đã đổi code (có) thì bản publish phải khác số cũ, nếu không backend-rfa sẽ dùng bản cũ thiếu code mới. Cần chốt số version trước khi publish.
2. `@ngo/backend` phải trỏ `@ngo/backend-entity` 0.2.28 (bản v3.0.2), không phải 0.1.68 của Phú Long.
3. Dockerfile backend-core: giữ bản v3.0.2 (vips, g++) và thêm `--dns-result-order=ipv4first` (QĐ 24).
4. Job ký số riêng: biến `IS_DIGISIGN_JOB`, path Vault `VAULT_SECRET_PATH=phulongsit-digisign-job` (tạo mới).
5. Khóa API viết cứng trong `.azure-pipelines/azure-pipelines.claude.yml` (cả hai nhánh): thu hồi, chuyển sang variable group (QĐ 30). Không chép giá trị vào tài liệu.

---

## B. Test

### B.1 Hồi quy trước (bằng RFA-V4)

1. Trỏ RFA-V4 sang bản merge (cần bạn đồng ý, nhánh `chore/pl-merge-test`).
2. Chạy lại bộ E2E: `npm run e2e:run -- --no-interactive`.
3. **Mốc so sánh trên v3.0.2: 59 pass, 1 fail có sẵn** (FL-11-S11, #119798). Kết quả sau merge không được kém hơn mốc này. Có thêm lỗi là do merge, trừ khi đã có tên trong 10 lỗi đã biết của sổ cái.

### B.2 Cần test tay hoặc viết spec mới (theo mức rủi ro)

**Cao**

| # | Tính năng | Ca cần test | Kỳ vọng |
|---|---|---|---|
| T1 | Chữ ký nội bộ (112014, 116794) | (a) Người dùng thường có `allowManageSignature` tự đổi và xóa ảnh của mình; (b) Gửi `signatureUrl` của người khác để xóa; (c) Sau M1, người có chữ ký nội bộ cũ mở màn ký | (a) chạy được; (b) file người khác **không** bị đưa vào thùng rác; (c) chữ ký hiện. Không migrate M1 thì (c) mất chữ ký |
| T1b | Tạo tài khoản ký kiêm nhiệm (N11) | User có tài khoản chính và thiếu một tài khoản phòng ban kiêm nhiệm, bật `ENABLE_INTERNAL_DEPARTMENT_ACCOUNT` | Tạo được, không báo "Người dùng đã tạo tài khoản ký số". Điều kiện đã trả về `=== 0` của v3.0.2 |
| T2 | Ký số 119082 (VNPAY, CMC, nội bộ) | Ký đủ 3 loại; mở nhiều lần cùng một phiếu | Không bị chặn ký sai; `validSigns` đúng ca không tìm thấy user (QĐ 19) |
| T3 | Tự xuất mẫu eForm khi duyệt (116210) | Quy trình có `exportTemplates` rỗng và không rỗng | Hành vi Phú Long (QĐ 3): rỗng = không xuất. Kiểm khách đang dựa vào xuất tự động mọi mẫu |
| T4 | Bước nhảy / yêu cầu bổ sung (`updateStepJump`) | Quy trình có `returnToRequester` và `request_to_update` | Nhảy đúng bước, `statusEn` đúng ở mọi nhánh |
| T5 | Tự duyệt khi người duyệt trùng người trình (116901, V1) | Quy trình 2 bước, bước 1 là người trình; có và không có `skipWhenDuplicate` | Theo code Phú Long (QĐ 10); chú ý tìm user bằng `workEmail \|\| loginName` (QĐ 11) |
| T6 | `startWorkflow` throw khi lỗi (QĐ 2) | Trình phiếu khi workflow lỗi; webhook ECM | Báo lỗi, không nuốt. Caller ECM không có try/catch, lỗi có thể làm bỏ webhook |
| T7 | Job `skip-task-overdue` (QĐ 15) | Task quá hạn với key = 0 và key = 7 | 0: bỏ qua khi hạn mới `<= bây giờ`; 7: cộng thêm 7 giờ |

**Trung bình**

| # | Tính năng | Ca cần test |
|---|---|---|
| T8 | `customStatusEn` (116217, 116469) | Phiếu song ngữ: duyệt, từ chối, trả về, bỏ qua; kiểm các màn gọi `getCustomStatusText()`, cả 4 chỗ v3.0.2 mới (QĐ 12) |
| T9 | Watermark nhiều bước + nhãn trạng thái (#119952, 116209) | Xuất tờ trình có `isWatermarkApproverStep`; chữ ký nhiều người; landscape A4; `[jobTitle_last_approver]` ra chức danh người duyệt cuối |
| T10 | Hạn chế tải khi phiếu đã duyệt (#120252) | Người được phép và người bị chặn tải; kiểm `createPDFNode`, `export-digital-signed-page` trả 403. Chú ý `/export-e-form`, `/export-amvn` **không** bị chặn |
| T11 | Ủy quyền khi `requestTypes` rỗng (#120248) | Ủy quyền không chọn loại phiếu: quyền áp cho **toàn bộ** phiếu của người ủy quyền |
| T12 | Tick xanh (#120044) | Mặc định tắt: ký bình thường. Bật: ảnh tick hiện; ảnh lớn tới 2 MB không làm chậm hay vỡ |
| T13 | eForm giá trị mặc định theo bước (115118) | Chuyển bước thì field reset đúng theo `toStepUuid`; activity log `reset-eform-field` có nhãn |
| T14 | Thông báo Từ chối cho người đã duyệt (115776) | Từ chối ở bước 3: người bước 1, 2 nhận mail (cần M3) |
| T15 | Bảng eForm (`Json.tsx`, 112807) | Bảng JSON có `requiredByExpression`: Lưu và Trình vẫn kiểm bắt buộc đúng; dấu `*` chỉ xét rule đầu tiên (QĐ 43) |
| T16 | Số đếm sidebar (QĐ 7) | Số đếm khớp danh sách; không về 0; cache hết hạn sau TTL |
| T17 | Export Excel báo cáo (QĐ 16), user (112754, QĐ 42) | Báo cáo theo server-async; Excel user có giờ dạng `DD/MM/YYYY HH:mm` |
| T18 | Ẩn tab "Thiết lập chung" (111625, QĐ 29) | Bật `HIDE_WORKFLOW_GENERAL_TAB`: tab ẩn, thanh lỗi đỏ vẫn hiện |
| T19 | In lịch sử phê duyệt ẩn bước (114915) | Bước có `hideStepWhenPrintApprovalHistory` không xuất hiện khi in |
| T20 | Job UpdateUserHandleRequest (QĐ 13) | `ENABLE_JOB_UPDATE_USER_HANDLE` bật thì chạy; tắt thì ngừng |
| T21 | PeoplePicker recent (QĐ 25), loại yêu cầu giữ giá trị cũ (111665, 111667) | Chọn người, lưu loại yêu cầu không gửi field |

### B.3 Việc tôi tự thêm hoặc sửa ngoài code Phú Long (cần soi kỹ)

| Thay đổi | Ở đâu | Cần kiểm |
|---|---|---|
| Kiểm đường dẫn chữ ký (`isOwnSignatureFile`) | `user.service.ts` (core-lib), `updateDigiSignatures` | Người dùng thường đổi ảnh vẫn chạy; dữ liệu cũ lưu `signatureUrl` khác dạng có thể làm file thừa trong SharePoint (không lỗi) |
| Key `SKIP_TASK_OVERDUE_OFFSET_HOURS` | `skip-task-overdue.ts`, `consts/index.ts` (backend-rfa) | Mục T7; chưa compile riêng, chỉ tsc `apps/api` qua |
| Điều kiện `missingDepartments.length === 0` | `digi-sign-account.service.ts:418` | Mục T1b |
| Xóa import trùng | `00.RFADetail.tsx` (frontend-rfa) | Trang chi tiết phiếu mở được; Vite không báo lỗi |
| Bỏ phần DMS khỏi #119952 và #120214 | backend-rfa, frontend-rfa | Loại yêu cầu và tab tích hợp không còn trường DMS mới; không lỗi import |
| Bỏ #119011 | backend-rfa, frontend-core, frontend-rfa | Mail dùng link web cũ; app không có popup mobile |

### B.4 Việc kiểm kỹ thuật

- `tsc` hoặc build: core-lib đã build qua; `apps/api` của backend-rfa `tsc` 0 lỗi (trước bỏ #119011); **chưa chạy** `rfa-jobs`, backend-core, frontend-core, frontend-rfa, frontend-admin. Còn có thể còn import hoặc khai báo trùng như lỗi `00.RFADetail.tsx` vừa gặp.
- Chạy `drift.mjs`, `/srs-gap`, `test:matrix` của RFA-V4 sau khi E2E xanh.

---

## C. Thứ tự đề xuất

1. Hoàn tất `tsc` và build cả 6 repo, sửa lỗi merge.
2. Chạy E2E RFA-V4, so với mốc 59 pass / 1 fail.
3. Chạy M2 đến M5 và A.2 trên môi trường test.
4. Test tay nhóm **Cao** (T1 đến T7), rồi **Trung bình**.
5. Chốt version package, publish theo thứ tự ở A.4.
6. Trước go-live: M1 (migrate chữ ký nội bộ), thu hồi khóa API, kiểm lại cấu hình.

Cần bạn quyết trước go-live: số version publish; có đặt `SKIP_TASK_OVERDUE_OFFSET_HOURS=7` cho khách khác dùng chung bản code không; có chấp nhận `/export-e-form` và `/export-amvn` chưa bị hạn chế tải (T10) không.
