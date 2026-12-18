# Báo cáo merge Phú Long (V4.PL.0) lên v3.0.2

Viết cho: nhóm kỹ thuật + PM chốt phạm vi merge. Ngày đo: 2026-12-15. **Đã merge ngày 2026-12-18 (staged, chưa commit): xem mục 0.0.** Các mục 0.1 đến 11 là phân tích trước merge.

- Bản chuẩn: `origin/v3.0.2` (trùng commit v3.0.1) trong 7 repo `D:/temp7/v4`.
- Bản Phú Long (V4.PL.0): `origin/V4.PL.0`. **SHA đã ghim và số liệu mới nhất ở mục 0** (đo lại 2026-12-17).
- Phạm vi: core + rfa (am/dms/tvtl/dataroom/intranet bỏ).
- Cách so: (A) theo commit (`git log v3.0.2..V4.PL.0`, đọc diff từng commit) và (B) theo code (từng hàm/logic ở file V4.PL.0 đổi; với file conflict so thêm phần v3.0.2 đã đổi cùng vùng kể từ merge-base). Dùng `git cherry` / `merge-tree` để biết "V4.PL.0 thực sự thêm gì lên trên v3.0.2".
- Chi tiết từng hàm, từng vùng conflict: phụ lục A (core), B (backend-rfa), C (frontend-rfa) trong [report/PL-v3.0.2/](../report/PL-v3.0.2/).
- Chưa chạy build/tsc/test sau merge (xem mục 0.0). Mọi mục ghi "chưa xác minh" là suy từ đọc code.

---

## 0.0 Kết quả merge ngày 2026-12-18 (đọc đầu tiên)

**Trạng thái:** đã merge `origin/V4.PL.0` vào `origin/v3.0.2` ở 6 repo (backend-core-entity không có gì để merge). Mọi thay đổi nằm ở **dạng staged, chưa commit**, trong worktree `D:\temp7\_work\<repo>` (nhánh `merge/V4.PL.0-into-v3.0.2`, HEAD vẫn ở đầu `v3.0.2`). Không còn file xung đột, không còn conflict marker. Chưa push, chưa publish npm.

| Repo | File đổi (staged) | +/- dòng |
|---|---|---|
| backend-core-lib | 9 | +630 / -144 |
| backend-core | 4 | +26 / -4 |
| frontend-core | 17 | +1347 / -22 |
| backend-rfa | 64 | +3378 / -433 |
| frontend-rfa | 92 | +3506 / -1428 |
| frontend-admin | 6 | +49 / -16 |

**Chưa làm (sẽ làm sau):** build/tsc, chạy E2E bằng RFA-V4 sau merge, UAT các mục thủ công, query migrate chữ ký nội bộ (QĐ 17), commit/push (chờ bạn review).
- tsc đã chạy riêng core-lib (qua). backend-rfa từng báo 23 lỗi: 10 lỗi cần core-lib đã merge, 13 lỗi còn lại có vẻ có sẵn ở v3.0.2 (chưa chạy tsc trên v3.0.2 để xác nhận). Sau các sửa đổi gần đây chưa chạy lại; frontend-rfa/admin/core chưa kiểm.
- Baseline E2E trên v3.0.2 (RFA-V4): 59 pass, 1 fail có sẵn (FL-11-S11, #119798).

### Kết quả chốt 45 QĐ (cột CHỐT / Ghi chú trong `CHOT-QUYET-DINH-PL.xlsx` là bản cuối)

| QĐ | Đã áp dụng trong bản merge |
|---|---|
| 1, 3, 6, 8, 10, 19, 26, 42, 43, 45 | Lấy code Phú Long |
| 2 | Code PL: `startWorkflow` throw khi lỗi (`workflow-actions.controller`) |
| 4 | Giữ v3.0.2 và khôi phục 3 hunk `wfStageEdit` trong `00.RFADetail.tsx` |
| 5 | Giữ v3.0.2: CONTAIN dùng `or` (Bug 110942, 2026-05-28, chỉ có ở v3.0.2; PL chỉ có bản `and` cũ hơn là Bug 110362) |
| 7 | (b) gộp count sidebar; mặc định `COUNT_SIDEBAR_CACHE_TTL`=30, `COUNT_SIDEBAR_MAX_COUNT`=0 |
| 9, 27, 45 | **Không mang Task #119011** (đổi ý ngày 2026-12-18, thay các QĐ 9/27/45 đã chốt trước đó): bỏ `APP_LINK_BASE_URL`, link `/open/rfa/{id}`, `buildRfaEmailLink`, `MobileAppPromotion` và enum `MOBILE_APP_PROMOTION`. backend-rfa (email.service, 2 job mail, helper), frontend-core (component, enum, i18n ns) và `App.tsx` của frontend-rfa đã trả về v3.0.2. Email vẫn dùng link web cũ |
| 11 | (b) `workEmail \|\| loginName` ở `workflow-sendemail.service` |
| 12, 14, 16, 25 | (a) |
| 13 | (b) job cần `ENABLE_JOB_UPDATE_USER_HANDLE` |
| 15 | Job `skip-task-overdue`: thêm AppSetting `SKIP_TASK_OVERDUE_OFFSET_HOURS`, mặc định 0 (= code PL `<= now`). Muốn giữ hành vi cũ +7h của v3.0.2 thì đặt 7. **Khách khác mất mức +7h cũ nếu không đặt key** |
| 17 | Chỉ merge code `active` của core-lib. Migrate `digi-sign-accounts` INTERNAL cũ bằng query **sau merge** |
| 18 | Không làm gì (khách tự nâng Mongo) |
| 20, 40 | Giữ logic PL (commit `8700958`, 2026-10-23): `ManageUser \|\| allowManageSignature`; người không có `ManageUser` bị ép `updateUserId` = id của chính mình. **Thêm một bước kiểm ngoài PL** ở `user.service.ts` (`updateDigiSignatures`): `recycle()` (cả `digiUserData` lẫn `dataDelete`) và `files.add` chỉ thao tác với file nằm trong `UserSignatures/{updateUserId}`. Đã tsc qua, chưa test chạy thật |
| 24 | Dockerfile v3.0.2 (vips, g++) + `--dns-result-order=ipv4first` |
| 33, 34, 35 | Mang (#120044, #120252, #120248) |
| 36 | Mang #119952 watermark nhiều bước; `[jobTitle_last_approver]` dùng `wfFinal?.completedBy?.user?.jobTitle`; **bỏ phần "DMS footer"** (`buildPreRenderedFooterForDms`, `DmsPreRenderedFooter`) |
| 37 | **Không mang #120214 (DMS)**: BE (request-type controller/validation/entity/service, `integration.service.ts`) và FE (`request-type.ts`, `07.IntergarionTab.tsx`, hunk trong `01.RequestTypeDetail.tsx`) về v3.0.2 |
| 22, 23, 28, 30, 32, 38, 44 | Bỏ qua. `@ngo/backend` giữ 0.7.81, `@ngo/core` giữ 2.4.19; người publish npm là bạn |

Khác với đề xuất cũ ở mục 0.7: QĐ 37 không mang, QĐ 38 không bump version, QĐ 40 giữ code PL, QĐ 45 không cần thêm route FE.

---

## 0. Cập nhật ngày 2026-12-17 (đọc mục này trước)

Mục 2 và mục 8 bên dưới đo ngày 2026-12-15, **một phần đã cũ**; số liệu và QĐ mới nằm ở mục 0. Quét lại FULL 7 repo theo từng commit và từng hàm; chi tiết ở các phụ lục A, B, C (phần "Cập nhật quét lại ngày 2026-12-17" cuối mỗi file). Số file conflict đã đối chiếu độc lập bằng `git merge-tree`. **Chưa build, chưa chạy test, chưa kiểm registry npm**; nhận định hành vi là từ đọc code, chưa chạy thử.

### 0.1 Ghim commit

> **Đính chính:** `git fetch origin` trơn **không** cập nhật `origin/V4.PL.0` và `origin/v3.0.2` ở các repo này (refspec fetch chỉ có `v2.0.16`), nên lần kiểm đầu trong ngày kết luận sai "không có commit mới". Dùng lệnh ở cuối mục này. Khi merge, dùng đúng SHA bên dưới, không dùng tên nhánh. Chưa tạo tag hay nhánh trên Azure DevOps.


| Repo | `V4.PL.0` (SHA đầy đủ) | `v3.0.2` (SHA đầy đủ) |
|---|---|---|
| backend-core-entity | `800be08694dcbd765963e3514c6638375c3d6ec3` | `208dbd31c3c5a6b1f25b290485318118829b4ffc` |
| backend-core-lib | `37ad6fb73b11441d326cc9d69207914074507ac7` | `9f7d3db3d109c8ee04a9aa9cfa2e2d91ec366f11` |
| backend-core | `9e85226e8adf30897cb89103f4bac0d04467eb1f` | `01fcc5c7d0a5bdecaab82dddfb7ea81360837319` |
| frontend-core | `32bffa98231de87b800e0489fd10c62ed8edbcf2` | `8b3b26070e18bbcd4f380dff92d5835ca189dbdc` |
| backend-rfa | `aebcf38bb83d8e53b744586f6fac9fe685e10aa7` | `528faa7ae9cc22d8daa3aee590ec3aa1dc27ef48` |
| frontend-rfa | `8dff5132dc5803648de90381ac4492aab66e48b8` | `758e4c190cc7d3bd12a6e3d5775fdc1196ecc8a3` |
| frontend-admin | `95364a3b90ac3c4f5da0cf1010d16dd91019d7fe` | `fd38c1b6ab8123925a270627d3598f0a99558e1f` |

#### Khoảng cách giữa hai nhánh (bỏ merge commit)

| Repo | Merge-base | Chỉ có ở V4.PL.0 | Chưa có ở v3.0.2 (`git cherry`) | Chỉ có ở v3.0.2 |
|---|---|---|---|---|
| backend-core-entity | `800be08694` | 0 | 0 | 83 |
| backend-core-lib | `b57c0cfee0` | 13 | 12 | 400 |
| backend-core | `049fd2b7a1` | 9 | 9 | 301 |
| frontend-core | `ec6b1cf72f` | 28 | 26 | 575 |
| backend-rfa | `4acff83ca5` | 98 | 87 | 290 |
| frontend-rfa | `a7f903af8a` | 91 | 84 | 495 |
| frontend-admin | `b264d57ad8` | 2 | 2 | 71 |

```
git fetch origin V4.PL.0:refs/remotes/origin/V4.PL.0 v3.0.2:refs/remotes/origin/v3.0.2
git ls-remote origin refs/heads/V4.PL.0 refs/heads/v3.0.2
```

### 0.2 Số liệu theo repo (tip mới)

| Repo | Commit PL-only (không merge) | Chưa có ở v3.0.2 | File conflict | So với báo cáo cũ |
|---|---|---|---|---|
| backend-core-entity | 0 | 0 | 0 | không đổi |
| backend-core-lib | 13 | 12 | 3 | số commit +5 (#120044), conflict không đổi |
| backend-core | 9 | 9 | 3 | +2 commit, trong đó `9229150` bị `17fce3d` xóa lại (net 0) |
| frontend-core | 28 | 26 | 6 | không đổi |
| backend-rfa | 98 | 87 | **24** | cũ 22: thêm `request.service.ts`, `digi-sign.service.ts` |
| frontend-rfa | 91 (83 cũ + 8 mới) | 84 | **22** | cũ 19: thêm `request-type.ts`, `05.FormGenerators.tsx`, `UpdatePositionDigitalSignModal.tsx`; thêm hunk ở `00.RFADetail.tsx`, `01.RequestTypeDetail.tsx`, `02.WorkflowTemplateDetail.tsx` |
| frontend-admin | 2 | 2 | 0 | không đổi |
| **Tổng** | | | **58 file** (cũ 53) | |

`v3.0.2` đã tiến thêm nhưng **chỉ hạ tầng** (pipeline, docker-compose, env `rfa-platform`, script serve; ticket #120198) nên không thêm conflict logic.

### 0.3 Commit mới của Phú Long sau 2026-12-15

| Ticket | Nội dung | Repo | Nhận định |
|---|---|---|---|
| #120044 | `SIGNATURE_TICK_MODE`: tick xanh khi ký | core-lib, core, backend-rfa, frontend-rfa | Mặc định tắt. Ảnh lấy từ AppSetting `SIGNATURE_TICK_IMAGE_URL`; không còn `signature-tick.png` hay base64 cứng ở tip. Bật thì `signatures.signatureUrl` có thể chứa data URI tới 2 MB |
| #120252 | Hạn chế tải tài liệu khi phiếu đã duyệt | backend-rfa, frontend-rfa | FE phụ thuộc `workflow.canDownloadFiles` do BE trả về |
| #120248 | Sửa kiểm tra ủy quyền khi `requestTypes` rỗng | backend-rfa | `requestTypes` rỗng giờ break quyền **toàn bộ** phiếu của người ủy quyền (trước: không phiếu nào) |
| #119952 | Watermark nhiều bước + nhãn trạng thái | backend-rfa, frontend-rfa | Kéo theo 116209 (`isWatermarkApproverStep`, chưa có ở v3.0.2) |
| #120214 | DMS: người nhận, người ký thực tế, file đính kèm eForm | backend-rfa, frontend-rfa | Thuộc đồng bộ DMS (ngoài phạm vi core + rfa) nhưng cùng file với phần RFA |

Không hàm nào trong các commit mới chồng với code Doji đã nằm trong v3.0.2.

### 0.4 Rủi ro cao nhất (theo thứ tự nên xem)

1. **Bảo mật, `/user/update-digi-sign` (backend-core, `user.controller.ts:462`).** *Đã đọc lại 2026-12-18, mô tả cũ quá nặng.* Bản PL ép `updateUserId` = id người gọi nếu không có `ManageUser`, nên không chiếm được chữ ký của người khác. Lỗ hổng còn lại là đường dẫn file (`signatureUrl`, `fullInfoSignatureUrl`) do client gửi vào `recycle()` và `files.add`. Đã bịt ở bản merge (xem QĐ 20/40 trong mục 0.0).
2. **Build phụ thuộc thứ tự publish.** Phú Long đã publish `@ngo/backend@0.7.83` từ nhánh của họ (dependency cũ: entity 0.1.68, `nj-request-scope`); `v3.0.2` đang 0.7.81. Sau merge nội dung khác hẳn nên phải publish bản mới (đề xuất 0.7.84) và pin cùng lúc ở backend-core, backend-rfa. backend-rfa PL import 3 hàm tick từ core-lib nên core-lib publish trước. `@ngo/core` 2.4.20 của PL thiếu phần Doji, cần 2.4.21.
3. **Hồi quy ngầm ở `parseFooterTemplate`.** Lấy nguyên helper footer của PL thì `[jobTitle_last_approver]` mất bản sửa `ad02fce` (#111178) của v3.0.2 (`request.service.ts:5098`). Phải chép lại `wfFinal?.completedBy?.user?.jobTitle`.
4. **`Json.tsx` 112807 (frontend-core).** Lấy nguyên bản PL thì rule `requiredByExpression` của bảng JSON dùng `formData` lúc mount, có thể mất kiểm tra bắt buộc khi Lưu/Trình. Giải theo QĐ 8(b).
5. **#120252 chỉ chặn một phần và đổi mã lỗi cho mọi khách.** Lỗi 403 ở `createPDFNode`, `createPDFNodeMobile`, `getExportDigitalSignedPage` giờ trả 403 thật thay vì 500. Không phủ `/export-e-form`, `/export-amvn` và các endpoint copy file. FE thiếu BE mà bật cờ thì chặn cả người được phép.
6. **#120214 DMS:** payload gửi DMS đổi cho mọi khách có `creatDms` (thêm `transferMode`, `preRenderedFooter`); `getDmsReceiverFields` có `rejectUnauthorized:false` (tắt kiểm chứng chỉ TLS).
7. **`UpdatePositionDigitalSignModal`** chồng với Bug 117428 của v3.0.2: phần tính kích thước chữ ký lấy bản v3.0.2.
8. **Số đếm sidebar về 0:** DAL đổi `count.paginate.count` thành `count.count`; chèn `$limit` mà không đổi cách đọc thì số đếm sidebar về 0.
9. **`startWorkflow` có 2 caller;** caller ECM không có try/catch nên webhook bị bỏ qua khi lỗi (liên quan QĐ 2).
10. **Điều kiện `missingDepartments.length` (N11)** của PL đảo ý, chặn tạo tài khoản kiêm nhiệm: giữ `=== 0` (QĐ 18).

### 0.5 Sai lệch so với báo cáo cũ

| Mục | Báo cáo cũ | Thực tế sau quét lại |
|---|---|---|
| Bug 111620 (search race) | "đã có ở v3.0.2" | **Chưa có** |
| QĐ 29 banner lỗi khi ẩn tab Thiết lập chung | nói quá | Thanh đỏ trên cùng vẫn hiện, chỉ phần "Xem chi tiết" nằm trong tab bị ẩn |
| 119082 "chặn ký mọi lần mở" (R3) | Cao | Giả thuyết không đứng vững (React 17 render đồng bộ), hạ xuống Trung bình |
| QĐ 9 route `/open/rfa/{id}` | điều kiện "xác nhận FE có route" | FE không có route này ở cả hai nhánh, **và không cần**: đây là link mobile (Task #119011), chốt 2026-12-18 |
| QĐ 19 fallback chữ ký | `userIds` rỗng | Ca khác biệt thật là `userIds` có nhưng không tìm thấy user |
| R7 | `forwardRef`, `nextData` | `forwardRef` thiếu ở reject/return/start (skip đã có); `nextData.statusEn` khả năng cao không lỗi biên dịch |
| R3, R6 | thuộc backend-rfa | Không thuộc backend-rfa; R5 thuộc backend-core |
| QĐ 22, R4 (version) | giữ v3.0.2 hoặc bump theo 2.4.21 | Bị thay: `@ngo/backend` phải là bản mới sau merge |
| Số 130 commit frontend-rfa | 130 | Gồm 47 merge commit; thực 83 (nay 91) |
| `eb5d46cc` (`wfStageEdit`) | — | Có 3 hunk im lặng (git không báo) |
| `customStatusEn` | — | Sót thêm ở approve và skip nhánh `returnToRequester` (4 chỗ) |

Các QĐ cũ 11, 13, 14, 15 giữ nguyên; 1, 2, 3, 7, 9, 10, 12, 16 cần bổ sung mô tả; 4, 5, 6, 17, 18 không thuộc backend-rfa.

### 0.6 QĐ 1 (dedupe "Bỏ qua nếu trùng"): cần bạn chọn

Hàm `removeDuplicateSteps` duyệt các bước từ dưới lên; bước nào có tích `skipWhenDuplicate` thì bỏ người duyệt đã xuất hiện ở bước sau, hết người thì bỏ cả bước. Có 4 công thức, khác nhau ở chỗ **bước sau nào được tính là "đã xuất hiện"** (đã đọc lại code FE ở cả hai nhánh ngày 2026-12-17):
- **F1** = chỉ tính bước sau **có tích**: BE `v3.0.2` (`workflow-start.service.ts:771`) và FE Phú Long (`commons/misc/workflow-step.ts` và `workflow-rule-service.ts:847`, dòng `seen` có `.filter(s => s.skipWhenDuplicate)`).
- **F2** = tính **mọi** bước sau: FE `v3.0.2` (`workflow-rule-service.ts:1273`, dòng `acc.flatMap(...)` không lọc).
- **F3** = BE Phú Long: tính mọi bước sau, nhưng nếu trùng bước sau không tích thì giữ nguyên bước.
- Hệ quả: ngay trong `v3.0.2`, FE (xem trước, F2) và BE (chạy thật, F1) đã tính khác nhau; trong Phú Long FE là F1 còn BE là F3, cũng lệch nhau. Dù chọn phương án nào cũng phải áp cho cả FE và BE để thống nhất.

Báo cáo cũ (mục 8) đề xuất (b) = F1 áp thống nhất cho FE `workflow-step.ts`, FE `workflow-rule-service.ts:1273`, BE `workflow-start.service.ts`. Đề xuất này khớp với kết quả đọc lại code. Ví dụ số K1 đến K7 (mô phỏng bằng Node, chưa chạy hệ thống thật) ở phụ lục B (mục D.1 phần cập nhật) và phụ lục C (mục D phần cập nhật).

### 0.7 QĐ mới đề xuất (nối tiếp 32 QĐ; chưa duyệt)

Các agent đánh số trùng nhau, nên đây là bản gộp đánh số lại.

| QĐ | Chủ đề | Đề xuất |
|---|---|---|
| 33 | #120044 `SIGNATURE_TICK_MODE` | Mang, mặc định tắt; thêm `SIGNATURE_TICK_MODE`, `SIGNATURE_TICK_IMAGE_URL` vào checklist; tiên quyết core-lib mới; test data URI 2 MB |
| 34 | #120252 hạn chế tải | Mang FE + BE cùng đợt, ghi rõ chỉ chặn một phần; test người được phép; khách bật `HIDE_WORKFLOW_GENERAL_TAB` sẽ không cấu hình được |
| 35 | #120248 ủy quyền | Mang; test trước một ca ủy quyền không chọn loại phiếu |
| 36 | #119952 watermark nhiều bước | Mang cùng 116209; chép lại `jobTitle_last_approver`; thống nhất `resolveDmsSigner` với watermark |
| 37 | #120214 DMS | Mang UI + BE, UI chỉ hiện khi tick `creatDms`; giữ payload cũ cho khách khác; sửa `rejectUnauthorized:false` |
| 38 | Version package | Thay QĐ 22: publish `@ngo/backend` bản mới (đề xuất 0.7.84, cần kiểm registry), `@ngo/core` 2.4.21; pin đồng bộ backend-core, backend-rfa, frontend-rfa, frontend-admin |
| 39 | `UpdatePositionDigitalSignModal` | Giải theo v3.0.2 (Bug 117428) |
| 40 | `/user/update-digi-sign` | Thay QĐ 20: giữ `@Permissions(ManageUser)` + kiểm chủ sở hữu (`dataDelete`/`digiUserData`) |
| 41 | Fallback `validSigns` | Siết theo ca thật (QĐ 19 chỉnh): trả mảng rỗng khi không tìm thấy user |
| 42 | Định dạng ngày Excel user `DD/MM/YYYY HH:mm` (112754) | Đổi cho mọi khách: cần báo trước |
| 43 | Dấu `*` bảng JSON chỉ xét rule đầu tiên (112807) | Chấp nhận hoặc nâng cấp trong bản gộp QĐ 8(b) |
| 44 | Script `build` core-lib | Rà lại khi publish bản mới |
| 45 | Route `/open/rfa/{id}` | ~~Thêm vào FE~~ **Không cần**: link mobile, chốt lấy PL (2026-12-18) |

### 0.8 Điều kiện trước khi merge

1. Chốt QĐ 1 và duyệt các QĐ 33 đến 45; các QĐ cũ 1 đến 32 vẫn chờ duyệt.
2. Kiểm registry npm: `@ngo/backend` 0.7.83 và `@ngo/core` 2.4.20 đã publish chưa; bản kế tiếp còn trống không.
3. Có khóa API viết cứng trong `.azure-pipelines/azure-pipelines.claude.yml` ở nhiều repo (cả hai nhánh): thu hồi và chuyển sang variable group (QĐ 30). Không chép giá trị vào tài liệu.
4. Thứ tự merge không đổi: core-lib, backend-core (publish `@ngo/backend`), frontend-core (publish `@ngo/core` 2.4.21), backend-rfa, frontend-rfa, frontend-admin.

---

## 1. Kết luận nhanh

1. V4.PL.0 **cũ hơn** v3.0.2 (tách nhánh tháng 4-6/2026; v3.0.2 hơn 100-860 commit mỗi repo). Phần lớn "V4.PL.0 thiếu" chỉ là V4.PL.0 chưa có tính năng của v3.0.2, **không phải V4.PL.0 cố ý xóa**. V4.PL.0 chỉ xóa đúng 1 file (`scripts/claude_pr_review.py`, v3.0.2 cũng xóa).
2. Nhiều bug-fix của V4.PL.0 **đã có sẵn trong v3.0.2** (cherry-pick giống hệt), nên không phải mang sang: 112754 (BE), 112993, 110363, 111187, 113635, 114791, 111837, 118749, 119058, 111620, phần lớn 110362/112629, phần recent của PeoplePicker.
3. Net thực sự V4.PL.0 thêm lên v3.0.2: core-lib 7 file, backend-core 5 file, frontend-core 21 file, frontend-admin 6 file, backend-rfa ~77 commit riêng, frontend-rfa ~98 file. backend-core-entity: không có gì.
4. Conflict git: 3 + 3 + 6 + 0 + 22 + 19 = **53 file**, nhưng chỉ khoảng **15 file có xung đột logic thật**; còn lại là version, `yarn.lock`, README/CLAUDE.md do bot, format.
5. **Rủi ro cao** (git không báo hoặc báo mà khó giải): xem mục 6. Nổi bật: tự xuất mẫu eForm (116210) đổi hành vi mặc định; `updateStepJump`; ký số 119082; lệch version `@ngo/*`; `/user/update-digi-sign` mở quyền.
6. **Thứ tự bắt buộc**: core-lib → backend-core → (publish `@ngo/backend`) → backend-rfa; frontend-core (publish `@ngo/core` ≥ 2.4.21) → frontend-rfa / frontend-admin. FE V4.PL.0 cần core mới; BE V4.PL.0 cần core-lib mới.

---

## 2. Số liệu theo repo (đo 2026-12-15, **đã cũ**, xem mục 0.2)

| Repo | Commit V4.PL.0 (không merge) | Net lên v3.0.2 | Conflict | Ghi chú |
|---|---|---|---|---|
| backend-core-entity | 0 | 0 | 0 | tip V4.PL.0 là tổ tiên v3.0.2 |
| backend-core-lib | 8 | 7 file, +286/-148 | 3: README, `digi-sign-account.service.ts`, package.json | chữ ký nội bộ + ký số |
| backend-core | 7 | 5 file, +40/-3 | 3: Dockerfile, package.json, yarn.lock | quyền upload chữ ký, compose phulong |
| frontend-core | 28 | 21 file, +1447/-13 | 6 (CLAUDE.md, package.json, Json.tsx, NativeCell.tsx, PeoplePicker.tsx, prepare-settings.ts) | eForm, MobileAppPromotion |
| frontend-admin | 2 | 6 file, +49/-16 | 0 | env/compose/pipeline V4.PL.0, export excel user |
| backend-rfa | 88 (77 chưa có ở v3.0.2, 11 đã có) | ~77 file | 22 | workflow, email, count-sidebar, export |
| frontend-rfa | 130 (18 nhóm) | 98 file | 19 (~11 logic thật) | customStatusEn, dedupe, ký số, quy trình |

---

## 3. Tính năng V4.PL.0 THÊM (mang sang được, phần lớn merge sạch)

| # | Tính năng | Bug/Task | Repo | Điều kiện đi kèm |
|---|---|---|---|---|
| T1 | Chữ ký nội bộ: lấy `validSigns`, tạo account ký số nội bộ kiêm nhiệm; user có `allowManageSignature` tự tải ảnh chữ ký (`/user/update-digi-sign`) | 112014, 116794, upload ảnh chữ ký | core-lib, backend-core | `users.allowManageSignature=true`; script set `active:true` cho account INTERNAL cũ (QĐ 2) |
| T2 | Trạng thái tùy chỉnh song ngữ `customStatusEn` + `statusEn_*` ở step jump; ~25 màn dùng `getCustomStatusText()` | 116217, 116469 | backend-rfa, frontend-rfa | cần vá thêm 4+ chỗ v3.0.2 mới (QĐ 12) |
| T3 | Tự xuất mẫu eForm khi duyệt, chọn mẫu theo bước (`exportTemplates`) | 116210 | BE + FE rfa | đổi hành vi mặc định, xem R1 |
| T4 | Watermark xuất tờ trình lấy theo bước cấu hình (`isWatermarkApproverStep`), chữ ký nhiều người, landscape A4, bảo lưu | 116209, 116833 | BE + FE rfa | cờ trên bước |
| T5 | In lịch sử phê duyệt ẩn bước chuyên viên (`hideStepWhenPrintApprovalHistory`) | (không số) | BE + FE rfa | cờ trên bước |
| T6 | eForm: giá trị mặc định theo bước (`defaultValueInstep`), reset field theo `toStepUuid` | 115118 | core + BE + FE rfa | phải mang cả 3 repo cùng lúc; cấu hình `eFormSettings` template thật của V4.PL.0 |
| T7 | Thông báo người đã/đang duyệt khi Từ chối (`alertApprovedInAllStepsRejected`) | (không số) | BE + FE rfa | email template `TASK_REJECT_PREVIOUS_APPROVERS` |
| T8 | Ẩn người duyệt/bước không có task trong sơ đồ quy trình | 115777 | FE rfa | – |
| T9 | Ẩn tab "Thiết lập chung" của quy trình | 111625 | FE rfa | AppSetting `HIDE_WORKFLOW_GENERAL_TAB` |
| T10 | Link email `/open/rfa/{id}` theo `APP_LINK_BASE_URL` | – | BE rfa | HTTPS; FE phải có route đó |
| T11 | MobileAppPromotion (popup/banner mở app mobile) | 119011 | core, FE rfa | AppSetting `MOBILE_APP_PROMOTION`, env `VITE_FX_MOBILE`, `VITE_FX_OFFICE_ADDIN` |
| T12 | Bảng eForm: chặn race attachment, `minWidth` cột, dấu `*` bắt buộc, validate nhận biến `value` | 112608, 112788, 112807 | frontend-core | Json.tsx cần gộp tay (QĐ 8) |
| T13 | Đồng bộ DMS khi ký số; tìm user theo `workEmail` cho tự duyệt (v3.0.2 đang thiếu fix này); tối ưu `skipWhenDuplicate`; heartbeat RabbitMQ job | 114741, 111285, 111257 | backend-rfa | xem QĐ 11 về `workEmail` |
| T14 | Loại yêu cầu: giữ giá trị cũ khi form không gửi (`onlySharedWith`,...) | 111665, 111667 | FE rfa | – |
| T15 | Export excel danh sách user có giờ + cột `modified`; Excel danh sách yêu cầu thêm cột ngày | 112754 (FE), 115392 | frontend-admin, FE rfa | – |
| T16 | Dựng môi trường Phú Long: compose/pipeline/env phulongsit + phulonguat; Dockerfile `ipv4first`; job ký số riêng | 117274 | backend-core, backend-rfa, frontend-admin, FE rfa | mục 5 |

Đã bị revert, **không có** trong V4.PL.0: 115535 (reset "Ngày nhận" khi YCBSTT; commit `1ec460c` bị `068c9f6` hoàn tác). Plan 115118 vẫn nhắc, đừng tin.

---

## 4. Tính năng VÊNH (cả hai bên cùng sửa 1 chức năng)

### 4.1 Conflict trực tiếp, cần giải

| # | Chức năng | V4.PL.0 làm gì | v3.0.2 làm gì | Đề xuất giải | Rủi ro |
|---|---|---|---|---|---|
| V1 | Tự duyệt khi người duyệt trùng người trình (`workflow-start/approve`) | viết lại, xử lý cả bước kế và trình lại, mô tả từ i18n | giữ inline cũ | lấy V4.PL.0; **xóa tay** khối tự duyệt inline cũ còn sót ở `workflow-start.service.ts` | TB; đổi hành vi mọi khách |
| V2 | Count sidebar (cache/giới hạn) | TTL env 120s, `COUNT_SIDEBAR_MAX_COUNT=1000`, `invalidateCache` | cứng 30s, in-flight | gộp: v3.0.2 + invalidate + env, mặc định TTL 30 và maxCount 0; V4.PL.0 set 120/1000 qua env | TB; race invalidate/in-flight |
| V3 | Link email | `buildRfaEmailLink`, `APP_LINK_BASE_URL`, `activeTab=Exchange` | link cũ | gộp (QĐ 2 phụ lục B) | Thấp |
| V4 | `updateStepJump` + trạng thái song ngữ x step jump | cấu trúc `statusEn` | nhánh `request_to_update` (Bug 115890) | lấy cấu trúc V4.PL.0 + thêm nhánh v3.0.2 | **Cao** (conflict logic thật duy nhất của BE khó) |
| V5 | `sendMailToApproves` / `getRejectPreviousApprovers` | `workEmail \|\| loginName`, tra user 2 chiều | `loginName`, cờ `DISABLE_SEND_MAIL_BY_LOGIN_NAME`, Power Automate | `workEmail \|\| loginName` + tôn trọng cờ của v3.0.2 | TB |
| V6 | Job tự bỏ qua bước khi quá hạn SLA (`jobs/rfa-jobs/src/app/jobs/skip-task-overdue.ts`, hàm `mainFunction`; Bug 110363 của hadh) | Commit `26adee2` (2026-05-16), bản đầu của 110363, đổi 3 chỗ:<br>(1) `await this.mainFunction()` (trước đó không await).<br>(2) Truyền `t.dueDate` làm mốc để tính hạn mới (cộng `hoursSkip` giờ làm việc tính từ hạn của task, thay vì từ lúc job chạy).<br>(3) Điều kiện bỏ qua đổi từ `hạn mới < now + 7 giờ` thành `hạn mới <= now` (bỏ phần cộng 7 giờ).<br>Khối trả lại / từ chối / duyệt giữ nguyên như bản gốc. | Có đủ (1) và (2) giống V4.PL.0, cộng thêm 2 commit sau của cùng tác giả (`8cf04a5` 2026-05-20, `d93a3da` 2026-05-21):<br>(a) Giữ điều kiện `hạn mới < now + 7 giờ` (không dùng `<= now`).<br>(b) `hoursSkip = 0` nghĩa là bỏ qua ngay khi quá hạn (trước đó bước đặt 0 giờ không bao giờ tự bỏ qua).<br>(c) Sửa lỗi: trước đây sau khi trả lại hoặc từ chối, code vẫn chạy tiếp lệnh duyệt; nay tách if / else-if / else.<br>(d) Thêm log và ghi lỗi rõ ràng. | Lấy nguyên file `v3.0.2`. Mọi thay đổi (1)(2) của V4.PL.0 đã có sẵn ở `v3.0.2`; V4.PL.0 chỉ khác ở điều kiện `<= now`, mà chính tác giả đã đổi lại ở các commit sau.<br>Cần hỏi nghiệp vụ V4.PL.0: bước quá hạn được bỏ qua đúng giờ hay được phép sớm tới 7 giờ (chưa xác minh `+7h` là bù múi giờ hay cố ý). | Thấp. Hệ quả khi lấy `v3.0.2`: job bỏ qua bước sớm hơn tối đa 7 giờ so với V4.PL.0 hiện tại (nếu `+7h` là bù múi giờ thì thực tế lại là đúng giờ). |
| V7 | Quyền trình `startWorkflow` | superset (`createdBy`/`requester`/`isSystemAdmin`), throw | Bug 111056 | lấy V4.PL.0 | Thấp |
| V8 | `digi-sign-account.service.ts` (core-lib) | `validSigns`, `compact`, nhập `nj-request-scope` | import `NJRS_REQUEST` từ core-shared | import v3.0.2 + `compact` của V4.PL.0 | Thấp nếu làm đúng; build lỗi nếu lấy import V4.PL.0 |
| V9 | Dedupe "Bỏ qua nếu trùng người duyệt" (hàm `removeDuplicateSteps`): **4 bản cài đặt, 3 công thức khác nhau**. Duyệt các bước từ dưới lên, mỗi bước có tích `skipWhenDuplicate` thì bỏ người duyệt đã xuất hiện ở bước sau; hết người thì bỏ cả bước. Khác nhau ở chỗ "bước sau" nào được tính là đã xuất hiện | **FE `V4.PL.0`** (`commons/misc/workflow-step.ts`): chỉ tính người duyệt của các bước sau **có tích** `skipWhenDuplicate`; bước sau không tích thì không tính; chỉ bỏ bước nếu bước đó có người duyệt (rỗng thì giữ); không sửa object gốc.<br>**BE `V4.PL.0`** (`workflow-start.service.ts:760`, commit `931ebe7`): tính người duyệt của **mọi** bước sau; nhưng nếu người duyệt của bước đang xét trùng với người duyệt của một bước sau **không tích** thì giữ nguyên cả bước, không bỏ ai; bước rỗng người thì bị bỏ. | **FE `v3.0.2`** (`workflow-rule-service.ts:1273`): tính người duyệt của **mọi** bước sau (kể cả bước không tích); bước có người duyệt mà bị loại hết thì bỏ; bước rỗng người thì giữ; sửa trực tiếp object gốc (mutate).<br>**BE `v3.0.2`** (`workflow-start.service.ts:771`): giống FE `V4.PL.0` (chỉ tính bước sau có tích), nhưng bước rỗng người cũng bị bỏ.<br>=> ngay trong `v3.0.2`, FE (xem trước) và BE (chạy thật) đã tính khác nhau. | Ví dụ minh họa:<br>(1) Bước 2 tích bỏ-qua, người duyệt X; bước 3 không tích, cũng X. FE `v3.0.2`: bỏ bước 2. FE `V4.PL.0`, BE `v3.0.2`, BE `V4.PL.0`: giữ bước 2 (X duyệt 2 lần).<br>(2) Bước 2 tích, {X,Y}; bước 3 không tích, {X}; bước 4 tích, {Y}. FE `v3.0.2`: bỏ bước 2. FE `V4.PL.0` và BE `v3.0.2`: bước 2 còn {X}. BE `V4.PL.0`: giữ nguyên {X,Y}.<br>(3) Bước tích mà không có người duyệt: FE giữ, BE bỏ.<br>Đề xuất: chốt một công thức nghiệp vụ rồi áp cho cả 4 nơi (QĐ 1); nghiêng về công thức FE `V4.PL.0` + `approvers.length>0` (khớp BE `v3.0.2`), vì "X duyệt ở bước không-tích thì bước tích trước đó vẫn phải giữ" là ý của fix 114517 | **Cao** về nghiệp vụ |
| V10 | `wfStageEdit`/`canEditStage`/`isDraftRound` trong `RFADetail` (commit `eb5d46cc`) | bỏ khối | giữ `WorkflowStage` + `draftRoundRender` | giữ v3.0.2 và **hoàn nguyên tay 3 hunk** git merge im lặng (QĐ 4) | Cao nếu quên |
| V11 | `CONTAIN` PEOPLE nhiều (`condition-func.ts`) | `and` (giữ base) | `or` | lấy v3.0.2; **báo V4.PL.0**: quy tắc "chứa nhiều người" cũ đổi nghĩa từ "tất cả" sang "bất kỳ" | TB (nghiệp vụ) |
| V12 | Export Excel báo cáo Arising/FaControl | client | server async | lấy v3.0.2 | Thấp |
| V13 | Thông báo khi Từ chối | thêm cho người đã duyệt | thông báo riêng của v3.0.2 | giữ cả hai (không loại trừ), coi chừng trùng mail | Thấp |
| V14 | `Json.tsx` / `PeoplePicker` / `prepare-settings` (frontend-core) | hoist `fieldRules`; recent theo type; thêm 2 key | v3.0.2 có `convertRecentToType`, cờ `ENABLE_PEOPLEPICKER_RECENT_CACHE` | Json gộp (QĐ 8), PeoplePicker lấy v3.0.2, prepare-settings gộp 2 key | TB (Json) |
| V15 | `Dockerfile` backend-core | `--dns-result-order=ipv4first` | node 24, `vips`, `g++` cho `sharp` | nền v3.0.2 + thêm ipv4first | Thấp |
| V16 | Thanh trạng thái ký số `UpdatePositionDigitalSignModal` (119082) | viết lại `show()` với guard `firstDownloadStarted` | khác (VNPAY, `UpdatePositionDocumentSign` local) | git merge sạch nhưng **cần test**; đề xuất bỏ guard | **Cao** (có thể chặn ký mọi lần mở; chưa chạy thật) |

### 4.2 Conflict ngầm (git KHÔNG báo)

| # | Vấn đề | Ở đâu | Hậu quả |
|---|---|---|---|
| N1 | Tự xuất mẫu eForm (116210): V4.PL.0 `exportTemplates ?? []`; rỗng = không xuất. v3.0.2: xuất mọi mẫu khổ dọc, lọc theo `exportConfigs` | `workflow.service.ts:1406`, `workflow-approve.service.ts:742,778` | cấu hình sẵn của mọi khách (không chọn mẫu) **im lặng ngừng tự xuất** |
| N2 | `customStatusEn` thiếu ở điểm ghi mới của v3.0.2 | BE `workflow-keep-decision.service.ts:263`, nhánh `requestToChange`, `returnToRequester`; FE `RFAList.tsx:2051`, `ExportExcelButton.tsx:329`, `ITTicketReport.tsx:240,309`, `TabHandoverInformation.tsx:121` | bản EN hiện trạng thái tiếng Việt |
| N3 | `startWorkflow` (#119647) nay `throw` khi lỗi | caller `request-integration.service.ts:307` (phiếu mượn ECM) trước chưa từng gặp throw | luồng tích hợp có thể vỡ |
| N4 | Job `UpdateUserHandleRequest` cần AppSetting `ENABLE_JOB_UPDATE_USER_HANDLE`; v3.0.2 chạy luôn | `update-user-handle-request.ts:38` | thiếu setting thì job **ngừng** |
| N5 | Sidebar bị chặn `COUNT_SIDEBAR_MAX_COUNT=1000` mặc định | `libs/rfa/src/environments/index.ts:5` | số đếm bị cắt |
| N6 | `nj-request-scope` còn import sót (v3.0.2 đã gỡ) | vài file backend-rfa | build lỗi sau khi bỏ dependency |
| N7 | `workflow-rule-service.ts` giữ `acc.flatMap` (v3.0.2) trong khi `misc/workflow-step.ts` (V4.PL.0) đã đổi | FE rfa | hai nơi tính khác nhau |
| N8 | `removeDuplicateSteps` khai báo trùng trong `RFADetail` | FE rfa | lỗi/ghi đè |
| N9 | Email theo `workEmail` bỏ qua cờ `DISABLE_SEND_MAIL_BY_LOGIN_NAME` | `getRejectPreviousApprovers` | cờ bị phớt lờ |
| N10 | `validSigns` chỉ lấy account `active:true`, `active` nullable | core-lib | **chữ ký INTERNAL cũ biến mất** nếu không có script dữ liệu |
| N11 | `missingDepartments.length === 0` → `.length` (V4.PL.0) | `digi-sign-account.service.ts:260` | nghi **đảo điều kiện**, có thể chặn tạo account kiêm nhiệm (cần tác giả commit `6967757` xác nhận) |
| N12 | `Json.tsx` hoist `fieldRules` bằng `useMemo([fieldConfig.rules])` | frontend-core | `requiredByExpression` dùng formData cũ khi validate |
| N13 | `/user/update-digi-sign`: gỡ `@Permissions`, kiểm `allowManageSignature`, nhưng `updateDigiSignatures` không kiểm chủ sở hữu theo `item.id`/`dataDelete` | backend-core-lib `user.service.ts:1742+` | người có `allowManageSignature` có thể sửa/xóa chữ ký người khác (suy từ đọc code, chưa chạy thử) |

---

## 5. Tính năng V4.PL.0 "BỚT" / LỆCH

### 5.1 Chỉ là V4.PL.0 cũ hơn (v3.0.2 có, V4.PL.0 chưa có). Không mất gì, nhưng V4.PL.0 **sẽ có thêm** sau merge, cần UAT lại

- Power Automate phê duyệt qua email (110765, 103205).
- Bàn giao công việc (114056/8/9, 117551/3, 117595, 116879), xóa phiếu ở danh sách (110180), đổi người trình khi soạn (110555).
- Báo cáo IT Ticket, xuất excel dữ liệu lớn (111487, 112414), xác nhận công/KPI.
- Rule engine: `returnToRequester`, `request_to_update` nhảy bước (115890, 115859, 116246), chọn người theo vai trò (110408, 115616, 115634).
- Thông báo người duyệt bước sau (110396), `DISABLE_SEND_MAIL_BY_LOGIN_NAME` (111840), `EMAIL_WHITELIST` (112273).
- Mượn/trả tài liệu, VPP, nhắc tạo phiếu, `CONFIG_APPROVED_REQUEST`, `CONFIG_CREATE_RFA_FROM_RFA`.
- Nền tảng: `@ngo/backend` 0.7.81, Mongo OIDC, `cacheProviders`, redis fix, index/slow-query log.
- FE rfa v3.0.2: `virtualizedtableforantd4`, `vite-plugin-compression`, field-security lịch sử, VNPAY countdown.

### 5.2 V4.PL.0 cố ý xóa/đổi

| Hạng mục | Chi tiết | Xử lý |
|---|---|---|
| `WorkflowService.handleGetExportTemplates` | V4.PL.0 xóa (116210); v3.0.2 không có caller khác | giữ lại nếu chọn fallback N1 |
| ~20 script `package.json` (rfav4, afotech, ngosit, thadicosit...) | commit `f05c607` | **giữ script của v3.0.2**, chỉ thêm `phulongsit` |
| Logic tự duyệt inline cũ | `f48eaf0` | xem V1 |
| `VITE_USE_CUSTOM_PDF_VIEWER` | V4.PL.0 bỏ ở env phulongsit và phulonguat | xác nhận cố ý (đổi trình xem PDF) |
| `ENABLE_ACTIVITY_REQUEST_TEXT` | mặc định tắt, nhãn lịch sử bỏ chữ "tờ trình"; v3.0.2 luôn nối | đổi hành vi mọi khách nếu giữ mặc định V4.PL.0 (QĐ 6) |

---

## 6. Rủi ro cần xử lý trước khi merge

| # | Rủi ro | Mức | Hành động |
|---|---|---|---|
| R1 | N1: tự xuất mẫu eForm ngừng | Cao | chọn QĐ 3 (có fallback) |
| R2 | V4 `updateStepJump` | Cao | giải tay, test bước nhảy "yêu cầu bổ sung" |
| R3 | V16 ký số 119082 | Cao | test ký VNPAY/CMC/nội bộ; bỏ guard |
| R4 | Lệch version `@ngo/*`: V4.PL.0 core-lib 0.7.50 / entity 0.1.68 / `@ngo/core` 2.4.20 / backend-rfa pin 0.6.51; v3.0.2 core-lib 0.7.81 / entity 0.2.28 / core 2.4.19 | Cao | lấy dependency v3.0.2, bump + publish bản mới sau khi gộp, regenerate `yarn.lock` bằng `yarn install` (không gộp tay) |
| R5 | N13 quyền `/user/update-digi-sign` | Cao (bảo mật) | giữ `@Permissions(ManageUser)` cho tới khi thêm lọc chủ sở hữu |
| R6 | N10 chữ ký INTERNAL cũ mất | Cao | script migrate `active:true` trước khi bật |
| R7 | Build chưa chạy | Cao | `tsc` sau mỗi repo; chú ý kiểu `nextData` (`statusEn` trên union `returnToRequester`), `forwardRef` ở `workflow-skip.service.ts`, DI vòng `CountSidebarService` <-> `RequestService` <-> `Workflow*Service` |
| R8 | **Khóa API (Anthropic) và PAT viết cứng trong `.azure-pipelines/azure-pipelines.claude.yml`**, có ở cả v3.0.2 và V4.PL.0, nhiều repo (backend-rfa dòng 52-53, frontend-rfa dòng 52) | Cao (bảo mật) | thu hồi khóa, chuyển sang variable group. Không chép khóa vào báo cáo |

---

## 7. Setting / config cần có sau khi V4.PL.0 lên

### 7.1 AppSetting (DB)

| Key | Cần làm | Nguồn |
|---|---|---|
| `ENABLE_JOB_UPDATE_USER_HANDLE` | **bật `true`** (nếu thiếu, job ngừng) | BE rfa |
| ~~`APP_LINK_BASE_URL`~~ | **Không còn** (bỏ #119011 ngày 2026-12-18) | — |
| `SKIP_TASK_OVERDUE_OFFSET_HOURS` | **Mới (QĐ 15).** Số giờ lệch của job skip-task-overdue; mặc định 0; đặt 7 để giữ hành vi cũ của v3.0.2 | BE rfa jobs |
| ~~`MOBILE_APP_PROMOTION`~~ | **Không còn** (bỏ #119011) | — |
| `HIDE_WORKFLOW_GENERAL_TAB` | bật nếu muốn ẩn tab | FE rfa |
| `ENABLE_ACTIVITY_REQUEST_TEXT` | mặc định tắt; **bật để giữ chữ "tờ trình"** | FE rfa |
| `ENABLE_PEOPLEPICKER_RECENT_CACHE` | bật nếu V4.PL.0 cần giữ hành vi recent cũ | frontend-core (v3.0.2) |
| `SIGNATURE_IMAGE_TYPE_SIGN_INTERNAL`, `ENABLE_INTERNAL_DEPARTMENT_ACCOUNT`, `ENCRYPT_URL_DIGI_SIGN_PDF` | kiểm giá trị trên DB V4.PL.0 (chưa xác minh) | core-lib |
| `DISABLE_SEND_MAIL_BY_LOGIN_NAME`, `EMAIL_WHITELIST`, `URL_CREATE_NOTIF_ECM_FROM_RFA`, `CONFIG_APPROVED_REQUEST` | do v3.0.2 thêm, có hiệu lực sau merge | BE rfa |
| `AUTO_APPROVE_WHEN_APPROVER_IS_REQUESTER_DESCRIPTION` | V4.PL.0 không còn đọc (thay bằng i18n) | BE rfa |
| cấu hình CMC `additionalWidth/Height/fontSize` | thiếu = hệ số 1 | BE rfa |

### 7.2 Dữ liệu cấu hình (không phải env)

- Email template `TASK_REJECT_PREVIOUS_APPROVERS`: tạo, nếu không mail không gửi (lỗi bị nuốt, chỉ log).
- i18n key mới (đều có default tiếng Việt, cần seed bản EN): `rfa-detail-auto-approve-approver-is-requester`, `rfa-setting-custom-status-en*`, `-request-status-en`, `-alert-all-approver-step`, `-export-templates*`, `-hide-step-print-approval-history`, `-watermark-approver-step`, `rfa-detail-file-name-required`, `-load-pdf-sign-fail`, `-activity-request`, `RFA_DETAIL-paste-date-block-violated`, namespace `mobileAppPromotion`.
- Cờ trong JSON quy trình/bước (FE cấu hình): `alertApprovedInAllStepsRejected`, `isWatermarkApproverStep` (mỗi quy trình chỉ 1 bước), `hideStepWhenPrintApprovalHistory`, `exportTemplates`, `customStatusEn`, `statusEn_*`, `toStepUuid`, `defaultValueInstep`.
- Dữ liệu user: `users.allowManageSignature=true` cho người cần tự tải ảnh chữ ký.
- Migrate: set `active:true` cho `digi-sign-accounts` INTERNAL cũ (R6).
- Mongo/eForm 115118: id/uuid trong PLAN-115118 là của template "Mai test"; cần id thật của template "Đề nghị đi công tác" của V4.PL.0 (`ngay_nhan`, `disableWhenCloneRequest`).
- Entity: 0.1.68 → 0.2.28 kéo theo collection/index mới (azureObjectId unique partial, file-cache, email-notification-log, notification-user-state, user-manual-doc...); `RequestEntity.customStatusEn` nullable, không cần migrate.
- Activity log `reset-eform-field`: FE cần nhãn (chưa xác minh).

### 7.3 Biến môi trường

| Biến | Giá trị / mặc định | Repo |
|---|---|---|
| `COUNT_SIDEBAR_CACHE_TTL` | V4.PL.0 120s (đề xuất mặc định 30, V4.PL.0 set 120) | backend-rfa |
| `COUNT_SIDEBAR_MAX_COUNT` | V4.PL.0 1000 (đề xuất mặc định 0 = tắt) | backend-rfa |
| `IS_DIGISIGN_JOB` | `YES` = chỉ `CreateCert`+`DigiSignService`; trống = toàn bộ job RFA | backend-rfa jobs |
| `VAULT_SECRET_PATH=phulongsit-digisign-job` | **tạo path Vault mới** cho job ký số | backend-rfa |
| `VAULT_SECRET_PATH=phulongsit`, `VAULT_TOKEN` | compose backend-core V4.PL.0 (tên `phulong` nhưng secret `phulongsit`: xác nhận SIT hay prod) | backend-core |
| `NODE_OPTIONS` | `--openssl-legacy-provider --dns-result-order=ipv4first` (117274) | backend-core, backend-rfa |
| `VITE_FX_MOBILE`, `VITE_FX_OFFICE_ADDIN` | cho `MobileAppPromotion`; chưa xác minh `vite.config.ts` Joi có chặn `VITE_FX_MOBILE` | FE |
| `VITE_BACKEND_API_*`, `VITE_REDIRECT_URL`, `VITE_NO_PREPARE_SP=YES`, `VITE_SITE_URL`, `VITE_URL_PDF_WORKER_FILE`, `VITE_IS_COMMON=YES` | phulongsit: `https://phulong.sharepoint.net.vn/...`; phulonguat: `https://eoffice-uat.phulong.com/api` (tenant `diaocphulong`) | frontend-admin, FE rfa |
| `VITE_USE_CUSTOM_PDF_VIEWER` | V4.PL.0 đã **bỏ** ở cả 2 env: xác nhận cố ý | FE |

### 7.4 Docker / pipeline / build

- backend-core: `.docker/docker-compose.phulong.yml` (host `phulong.sharepoint.net.vn`, image `backend-nodejs-core:phulong`, port 26292, mạng `eoffice_default`); pipeline `azure-pipelines.phulong.yml` (`client: phulong`, template 80, pool `eoffice56`).
- backend-rfa: `azure-pipelines.phulong.yml` + `.job.yml` (template 80), `docker-compose.phulong.yml` + `.job.yml` (2 container: `nodejs-phulong-rfa-job`, `nodejs-phulong-digisign-job`).
- frontend-admin / FE rfa: `azure-pipelines.phulongsit.yml` (template 80, tag phulongsit, script `build:phulongsit`/`buildonprem`), `azure-pipelines.phulonguat.yml`; `docker-compose.phulongsit.yml` mới (đổi tên service/tag, **container cũ sẽ mồ côi**; không có router cache `Cache-Control` như compose khác).
- `build.js`, `webpack.config.js` (core-lib): terser song song theo số CPU, chỉ ảnh hưởng tốc độ build.
- Node: V4.PL.0 và v3.0.2 đều `node:24-alpine`; `.nvmrc` v3.0.2=24, V4.PL.0=20; `engines.node >=20`. Thêm `vips`, `python3 make g++` cho `sharp` (chỉ v3.0.2 có, nhớ giữ).
- `env/phulongprod`: **không có** trong 7 repo (chưa xác minh nằm ở đâu).
- Không có quyền (permission) mới. `ManageUser` không còn bắt buộc ở `/user/update-digi-sign` (xem R5).
- `package.json`: lấy dependency v3.0.2; thêm script `phulongsit`; `@ngo/core` bản mới ≥ 2.4.21 (publish sau khi merge core V4.PL.0); `@ngo/rfa` bump 0.0.100.

---

## 8. Danh sách QUYẾT ĐỊNH CẦN CHỐT (QĐ 1-32; QĐ 33-45 và các QĐ đổi ở mục 0.7)

Đề xuất = khuyến nghị của tôi sau khi đọc code; mục nào ghi "hỏi V4.PL.0/AFT" là nghiệp vụ, không tự quyết được.

| QĐ | Chức năng | Lựa chọn | Đề xuất |
|---|---|---|---|
| 1 | Dedupe "Bỏ qua nếu trùng" (4 bản cài đặt, 3 công thức; chi tiết và ví dụ ở dòng V9) | (a) FE `v3.0.2`: tính mọi bước sau; (b) FE `V4.PL.0` / BE `v3.0.2`: chỉ tính bước sau có tích `skipWhenDuplicate`; (c) BE `V4.PL.0`: tính mọi bước sau nhưng nếu trùng với bước sau không tích thì giữ nguyên bước | **b**, áp thống nhất cho FE `workflow-step.ts`, FE `workflow-rule-service.ts:1273`, BE `workflow-start.service.ts`; QA chạy case B1-B4 plan 114517 và 3 ví dụ ở V9 |
| 2 | `startWorkflow` throw khi lỗi (#119647) + quyền trình | (a) lấy V4.PL.0; (b) giữ v3.0.2 | **a**, rà soát `request-integration.service.ts:307` và job gọi `startWorkflow` |
| 3 | Tự xuất mẫu eForm khi duyệt (116210) | (a) V4.PL.0 nguyên bản (rỗng = không xuất); (b) V4.PL.0 + fallback logic cũ khi `exportTemplates` rỗng (giữ `handleGetExportTemplates`) | **b**, tránh phá cấu hình sẵn có của khách khác |
| 4 | Khối `wfStageEdit` (`eb5d46cc`) | (a) giữ v3.0.2 + hoàn nguyên tay 3 hunk; (b) lấy V4.PL.0 | **a**; hỏi sonni/AFT động cơ (chưa xác minh) |
| 5 | Toán tử `CONTAIN` and/or | (a) v3.0.2 `or`; (b) V4.PL.0 `and` | **a** và **báo V4.PL.0** quy tắc đổi nghĩa |
| 6 | `ENABLE_ACTIVITY_REQUEST_TEXT` mặc định | (a) tắt như V4.PL.0; (b) giữ hành vi v3.0.2 (luôn nối, seed `true` cho khách khác) | **b**; cần BA chọn |
| 7 | Count sidebar | (a) v3.0.2 thuần; (b) gộp, mặc định TTL 30/max 0, V4.PL.0 set 120/1000 qua env | **b** |
| 8 | `Json.tsx` 112807 (dấu `*` bảng bắt buộc) | (a) lấy V4.PL.0 nguyên; (b) gộp: giữ `fieldRules` tính trong `validate()` như v3.0.2, memo riêng cho label; (c) bỏ 112807 | **b** (tránh N12) |
| 9 | Link email / `APP_LINK_BASE_URL` | (a) chỉ v3.0.2; (b) gộp `buildRfaEmailLink` | **b**, xác nhận FE có route `/open/rfa/{id}` trước khi bật |
| 10 | Tự duyệt khi trùng người trình (V1) | (a) giữ v3.0.2; (b) lấy V4.PL.0 cho mọi khách | **b**, báo khách khác; tạo i18n key |
| 11 | Email người duyệt `workEmail` hay `loginName` | (a) giữ `loginName`; (b) `workEmail \|\| loginName` + tra 2 chiều, tôn trọng cờ `DISABLE_SEND_MAIL_BY_LOGIN_NAME` | **b** (ở V4.PL.0 `loginName` là domain username, không phải email; Power Automate dùng làm địa chỉ gửi và callback) |
| 12 | `customStatusEn` ở điểm ghi mới của v3.0.2 (N2) | (a) vá trong PR merge; (b) task riêng; (c) bỏ tính năng | **a** (~4 dòng FE + vài điểm BE) |
| 13 | Job `UpdateUserHandleRequest` | (a) luôn chạy như v3.0.2; (b) cần `ENABLE_JOB_UPDATE_USER_HANDLE` như V4.PL.0 | **b**, set `true` cho V4.PL.0 |
| 14 | Thông báo khi Từ chối | (a) giữ cả hai; (b) chỉ v3.0.2 | **a**; seed template `TASK_REJECT_PREVIOUS_APPROVERS` |
| 15 | Job `skip-task-overdue.ts` (V6): V4.PL.0 dùng `hạn mới <= now`; `v3.0.2` dùng `hạn mới < now + 7 giờ` kèm 3 sửa đổi khác (hoursSkip = 0, lỗi trả lại/từ chối, log) | (a) `v3.0.2`; (b) V4.PL.0 | **a**, vì V4.PL.0 chỉ là bản đầu của 110363, `v3.0.2` có đủ thay đổi đó và các commit sau của cùng tác giả; hỏi nghiệp vụ V4.PL.0 về `+7 giờ` |
| 16 | Export Excel báo cáo | (a) server async v3.0.2; (b) client V4.PL.0 | **a**; kiểm BE xuất đúng `customStatusEn` |
| 17 | Chữ ký nội bộ `active` (112014) | (a) lấy `active:true` + script migrate; (b) giữ `$or` cũ cho INTERNAL | **a** nếu kiểm được DB V4.PL.0, chưa thì **b** tạm |
| 18 | `missingDepartments.length` (N11) | (a) giữ `=== 0`; (b) lấy `.length` V4.PL.0 | **a** cho tới khi tác giả commit `6967757` xác nhận |
| 19 | Fallback chữ ký khi `userIds` rỗng (V4.PL.0 trả chữ ký người hiện tại) | (a) như V4.PL.0; (b) trả mảng rỗng | **b** |
| 20 | `/user/update-digi-sign` | (a) V4.PL.0 nguyên; (b) giữ `@Permissions(ManageUser)`; (c) V4.PL.0 + lọc chủ sở hữu `dataDelete`/`digiUserData` | **c**; chưa làm được thì **b** |
| 21 | Ký số 119082 guard `firstDownloadStarted` | (a) bỏ guard / chờ 1 tick; (b) giữ V4.PL.0 | **a**, test VNPAY/CMC/nội bộ |
| 22 | Version package sau gộp | (a) v3.0.2 nguyên; (b) bump (core-lib ≥ 0.7.82, `@ngo/core` ≥ 2.4.21, `@ngo/rfa` 0.0.100), publish, `yarn install` | **b**; admin nâng `@ngo/core` cho đồng bộ |
| 23 | `package.json` backend-rfa | (a) lấy V4.PL.0 (0.6.51, `nj-request-scope`); (b) lấy v3.0.2 + script `phulongsit` | **b** bắt buộc; xóa import `nj-request-scope` còn sót |
| 24 | Dockerfile backend-core | (a) v3.0.2; (b) v3.0.2 + `ipv4first`; (c) V4.PL.0 | **b** (c thiếu `vips/g++`); xác nhận ipv4first còn cần trên máy V4.PL.0 |
| 25 | PeoplePicker recent | (a) v3.0.2 + bật `ENABLE_PEOPLEPICKER_RECENT_CACHE` cho V4.PL.0; (b) v3.0.2 mặc định tắt | **a** nếu V4.PL.0 dùng gợi ý gần đây; hỏi V4.PL.0 |
| 26 | Mang PL-only của frontend-core sang | 115118, 112608(a), 112788, 119011, `validate.ts value` | mang hết; **115118 đi cùng core + FE rfa + BE rfa**, chưa sẵn sàng thì mang core nhưng ghi "chưa kích hoạt" |
| 27 | `MobileAppPromotion` 119011 | (a) mang code, chỉ cấu hình setting khi FE rfa mount; (b) hoãn | **a**; hỏi nơi dùng `APP_LINK_BASE_URL` |
| 28 | Cấu hình môi trường V4.PL.0 (`phulong.sharepoint.net.vn`) | (a) lấy toàn bộ V4.PL.0; (b) giữ v3.0.2 (`phulongsit-api.sharepoint.com.vn`) | **a**; xác nhận `phulong` là SIT hay prod, `phulongprod`, `VITE_USE_CUSTOM_PDF_VIEWER` bỏ cố ý, Vault path `phulongsit-digisign-job` |
| 29 | Banner lỗi lưu quy trình khi ẩn tab Thiết lập chung | (a) chuyển ra ngoài tab; (b) chấp nhận | **a** |
| 30 | Khóa API viết cứng trong `azure-pipelines.claude.yml` | (a) gỡ, dùng variable group, thu hồi khóa; (b) giữ | **a** (ngoài phạm vi merge nhưng nên làm) |
| 31 | Merge BE cùng đợt với FE (`e176af1`, `d5bbea7`, `931ebe7`) | (a) cùng đợt; (b) FE trước, BE sau | **a** (FE hiện cờ BE chưa dùng nếu tách) |
| 32 | File bot (README, CLAUDE.md, `.plans/*`) | (a) lấy v3.0.2, chạy lại docs-sync bot; (b) gộp tay | **a**, riêng CLAUDE.md frontend-core gộp 1 câu của V4.PL.0; `.plans/*` giữ cả hai |

---

## 9. Thứ tự merge đề xuất

1. **Chốt QĐ** (mục 8), nhất là 1, 3, 4, 17, 20, 22, 28.
2. backend-core-entity: không làm gì.
3. backend-core-lib: giải 3 conflict (V8), bump + publish.
4. backend-core: Dockerfile (V15), package.json trỏ core-lib mới, `yarn install`.
5. frontend-core: giải 6 conflict (V14), bump + publish `@ngo/core`.
6. backend-rfa: lấy dependency v3.0.2, giải 22 file (V1-V7, V9), vá N1-N9, `tsc`.
7. frontend-rfa: giải 19 file (V9-V13, V16), hoàn nguyên 3 hunk `wfStageEdit`, vá N2/N7/N8.
8. frontend-admin: không conflict, chỉ nâng `@ngo/core`.
9. Setting/dữ liệu (mục 7) + smoke test: tạo/trình/trả lại, tự duyệt, bỏ qua bước trùng, ký số (VNPAY/CMC/nội bộ), xuất tờ trình, lịch sử (VI/EN), export Excel, cấu hình bước, màn Từ chối.

## 10. Chưa xác minh

- Đính chính: bản đầu của báo cáo ghi BE `v3.0.2` không có hàm dedupe, điều đó **sai**; BE `v3.0.2` có `removeDuplicateSteps` (`workflow-start.service.ts:771`), xem V9.

- Biên dịch/build/test sau merge (chưa chạy).
- FE: route `/open/rfa/{id}`, màn cấu hình `exportTemplates`/`toStepUuid`/`customStatusEn`, nhãn activity log `reset-eform-field`.
- Power Automate nhận `toUserLoginName` là loginName hay email.
- Nơi dùng `APP_LINK_BASE_URL`; trạng thái publish npm của 0.7.50 và 2.4.20; phiên bản Mongo của PL.
- Động cơ xóa `wfStageEdit`; lý do `ipv4first`; `phulong` là SIT hay prod; `phulongprod` ở đâu.
- Danh sách app-setting "public" mà API trả cho FE có gồm `HIDE_WORKFLOW_GENERAL_TAB`, `ENABLE_ACTIVITY_REQUEST_TEXT`, `MOBILE_APP_PROMOTION` hay không.
- `VITE_FX_MOBILE` có bị Joi của `vite.config.ts` chặn hay không.

## 11. Đính chính sau khi soát lại từng mục theo code

Các nhận định ở mục 3-8 phía trên được soát lại bằng code thật ở hai nhánh. Chỗ nào mục 3-8 mâu thuẫn với phần này thì **lấy phần này**; số dòng, ví dụ và đề xuất từng mục nằm ở `LOG-CHI-TIET-MERGE-PL-V3.0.2.md`. Mức rủi ro sau soát có ở sheet Chi tiết trong Excel.

- **V1** (Tự động phê duyệt khi người duyệt trùng người trình (backend-rfa)): Nhận định cũ (bảng 5.2 V1 và B.2.2) về cơ bản ĐÚNG. Bổ sung/thiếu: (1) bảng 5.2 chỉ nói 'xóa tay khối inline ở workflow-start'; thực tế v3.0.2 còn khối thứ 2 trong approveWorkflow (355-377, 377, 443), khối này git tự xóa sạch khi merge (đã xác minh v3.0.2 không sửa vùng đó) nên chỉ cần soát lại sau merge. (2) Báo cáo chưa nêu NGUYÊN NHÂN GỐC của Bug 111285: v3.0.2 truyền createdBy.workEmail rồi tra theo loginName; chỉ chạy được ở khách có loginName = email. (3) Chưa nêu khác biệt tham số 4 `autoApprove=true` ở v3.0.2 (kích hoạt nhánh AUTO_APPROVE_DUPLICATED_TASK). (4) Lo ngại 'nhánh returnToRequester của v3.0.2 nằm trước khối tạo task bước kế': ĐÃ KIỂM, nextStepAutoApprove chỉ gán trong `if (nextStepTasks)` (V4.PL.0 dòng 635) nên nhánh returnToRequester (v3.0.2 dòng 485-487) không tạo task thì không tự duyệt; không có rủi ro đó. (5) Chưa nêu: i18n key chưa có seed trong repo; sendEmailAfterStartWorkflow của V4.PL.0 không truyền disableSendMail.
- **V2** (Count sidebar: cache, giới hạn đếm, invalidate): Nhận định cũ ĐÚNG về cache/env/invalidate/maxCount. Thiếu/sai: (1) bảng 5.2 mô tả v3.0.2 chỉ 'cứng 30s, in-flight'; thực tế còn viết lại dal (dedupe, concurrency 4, `$count`) - phụ lục B có nêu đủ. (2) Báo cáo chưa nói rõ: workflow-task.dal.ts của v3.0.2 không có `maxCount` (chỉ request.dal.ts có, và không ai truyền). (3) Comment trong code V4.PL.0 ghi bug #112894 còn commit/plan ghi 112909 (nhầm số, không ảnh hưởng chạy). (4) Báo cáo chưa nhấn mạnh sendMailToApproves của v3.0.2 có early return mới nên invalidate phải đặt đầu hàm (V5).
- **V3** (Link trong email: APP_LINK_BASE_URL / activeTab=Exchange / bỏ dấu / thừa): Nhận định cũ ĐÚNG ở ý chính (V4.PL.0 buildRfaEmailLink + APP_LINK_BASE_URL; v3.0.2 activeTab). Chỉnh: (1) bảng 5.2 ghi v3.0.2 'link cũ' - thực tế v3.0.2 có 2 cải tiến riêng (activeTab=Exchange và bỏ '/' thừa Bug 118389), cần giữ cả hai (phụ lục B QĐ2 có nêu). (2) Báo cáo ghi 'activeTab=Exchange' ở cột V4.PL.0 của bảng 5.2 (`buildRfaEmailLink`, `APP_LINK_BASE_URL`, `activeTab=Exchange`): activeTab KHÔNG có ở V4.PL.0, chỉ ở v3.0.2. (3) Phát hiện thêm: gộp thô tạo URL sai vì dấu nối '&' không hợp với `/open/rfa/{id}` (phải '?').
- **V4** (updateStepJump: trạng thái song ngữ (statusEn) x nhánh request_to_update): Nhận định cũ ĐÚNG ở ý chính (R2, Cao) nhưng cần SỬA 3 chỗ: (1) Báo cáo (bảng 'ẩn', dòng customStatusEn A5) nói workflow-keep-decision.service.ts:263 'cả V4.PL.0 lẫn v3.0.2 đều không sửa' và 'thiếu sót của chính V4.PL.0' - SAI về dữ kiện: v3.0.2 CÓ sửa file này kể từ merge-base (4cdc851, 9ca9a65, 9e1feb1, 1bb6a61; dòng 263 do 4cdc851 Bug 111280), V4.PL.0 KHÔNG sửa file (git diff 4acff83 origin/V4.PL.0 rỗng) và file V4.PL.0 không ghi customStatus. Kết luận vá vẫn đúng, nhưng nguyên nhân lệch là do v3.0.2 thêm ghi customStatus mà không có EN. (2) Bảng V4 nói v3.0.2 'nhánh request_to_update (Bug 115890)': còn thiếu nhánh returnToRequester (STEP_JUMP_RETURN_REQUESTER, Bug 115859) cũng chưa có statusEn. (3) Chưa nêu jumpStepOnRequestToChange (request-to-change.service.ts:629) cũng ghi customStatus không có EN.
- **V5** (sendMailToApproves / getRejectPreviousApprovers: workEmail || loginName): Nhận định cũ phần lớn ĐÚNG nhưng cần chỉnh: (1) Bảng 5.2 V5 ghi v3.0.2 'loginName' chung chung; thực tế v3.0.2 đã dùng `workEmail || loginName` (kèm cờ) ở hầu hết hàm; chỉ `sendMailToApproves` (217, 239) còn thuần loginName. Phần 'workEmail' của V4.PL.0 ở các hàm khác là CÓ SẴN từ base, không phải thay đổi của V4.PL.0 (diff của 8dd4d61 trong sendemail chỉ 2 dòng 186, 207). (2) `getRejectPreviousApprovers` KHÔNG có ở v3.0.2 nên không phải 'khác biệt' mà là tính năng V4.PL.0 thêm; vấn đề thật là nó phớt lờ cờ DISABLE_SEND_MAIL_BY_LOGIN_NAME (N9 đúng). (3) Nhận định 'tra user 2 chiều' đúng, nhưng thiếu nêu nó chính là phần sửa Bug 111285 (liên quan V1) và nằm ở 6 chỗ.
- **V6** (Job tự bỏ qua bước khi quá hạn SLA (skip-task-overdue.ts, mainFunction)): Nhận định cũ ĐÚNG. Chỉnh nhỏ: bản tương đương của 26adee2 ở v3.0.2 là 76894aa (git cherry), nên 8cf04a5 là commit đổi lại điều kiện `<= now` thành `< now+7h`, tức +7h là của bản gốc, V4.PL.0 bỏ, v3.0.2 khôi phục 4 ngày sau. Không có thiếu sót khác.
- **V7** (Quyền trình startWorkflow (controller) và hành vi khi lỗi): Nhận định cũ ĐÚNG (V4.PL.0 superset, throw; v3.0.2 Bug 111056 return). Chỉnh: (1) V4.PL.0 còn bỏ fallback chuỗi id (`|| request.createdBy`) mà v3.0.2 có; báo cáo chưa nêu, rủi ro nhỏ nhưng thật nếu findById trả id chuỗi. (2) N3 (caller ECM) đúng; cần nêu thêm hệ quả cụ thể: callWebhooks về ECM không chạy khi startWorkflow throw. (3) Hành vi rollback dùng xóa cứng (91ec2dc: wflTaskService.delete / wfService.delete), báo cáo chưa nêu.
- **V8** (digi-sign-account.service.ts: validSigns, import NJRS_REQUEST/lodash, createDigisignInternalAccout, getUsersAndAccounts): Dòng V8 của báo cáo chỉ nêu `validSigns`, `compact`, import `nj-request-scope`: đúng về import nhưng THIẾU: (1) cùng commit 6967757 còn đổi điều kiện `.length` (N11, dòng 260), viết lại pipeline getUsersAndAccounts và thêm `active: true` khi tạo account (dòng 623); (2) commit thứ hai là cf466ee (116794) đọc lại user từ DB để tránh cache 30 phút; (3) lỗi build là do gói nj-request-scope đã bị GỠ khỏi package.json của origin/v3.0.2, không chỉ khác đường dẫn import. Mức 'Thấp nếu làm đúng' đúng nhưng chỉ khi xử lý thêm N10/N11.
- **V9** (Dedupe 'Bỏ qua nếu trùng người duyệt' - hàm removeDuplicateSteps (FE + BE, 2 nhánh)): Có. (1) Số bản cài đặt: thực tế 6 (không phải 4), 4 công thức (không phải 3): báo cáo bỏ sót workflow-rule-service.ts:847 của origin/V4.PL.0 (seen chỉ bước tích, mutate) và hàm nội bộ RFADetail.tsx:2824 của origin/v3.0.2 (flatMap + guard length>0, clone). (2) Báo cáo mô tả 'FE v3.0.2 giữ bước rỗng, mutate' chỉ đúng cho workflow-rule-service.ts:1273; hàm trong RFADetail origin/v3.0.2 không mutate và có guard. (3) Báo cáo nói ngay trong v3.0.2 FE và BE đã khác nhau: đúng. (4) Ví dụ 1-3 trong báo cáo: đã tính lại, đúng. (5) Thiếu thông tin quan trọng: BE origin/v3.0.2 không đổi so với merge-base nên merge BE sạch sẽ lấy bản origin/V4.PL.0; workflow-rule-service.ts merge sạch ra flatMap (không conflict) -> dễ quên.
- **V10** (Khối wfStageEdit / canEditStage / isDraftRound trong RFADetail (eb5d46cc)): Có một phần. (1) Báo cáo nói '3 hunk' phải hoàn nguyên tay: thực tế commit eb5d46cc có 4 vùng thực chất (H1 useMemo, H2 setWfStageEdit(true), H3 điều kiện + H4 khối else-if, H5 isDraftRound) cộng 1 vùng import không quan trọng; báo cáo gộp H3+H4 và đánh số dòng theo file đã merge (~4492, ~4480, ~350, ~4575). Số dòng chính xác trên origin/v3.0.2: 394-402, 4464-4466, 4474, 4497-4534, 4554. (2) useMemo canEditStage ở dòng 394 là code chết ở cả base lẫn origin/v3.0.2 (không dùng ở đâu), nên hoàn nguyên H1 chỉ để giữ cho khớp. (3) 'commit eb5d46cc của V4.PL.0' đúng.
- **V11** (Toán tử CONTAIN (and/or) cho field nhiều giá trị trong điều kiện quy tắc (condition-func.ts)): Có. (1) Báo cáo (D.3) nói commit 112629 của V4.PL.0 'chỉ refactor biểu thức sang extractIds': sai chi tiết. extractIds xuất hiện từ 74bc76b4/4e3e400b (Bug 110362, có ở cả hai nhánh); 112629 (0dca219d) thêm flattenFormFields. Kết luận cuối (V4.PL.0 không có quyết định nghiệp vụ nào về and; chỉ do chưa nhận 110942) vẫn đúng: origin/V4.PL.0 không có 1f74a81d. (2) CONTAIN đổi ở 3 nơi chứ không chỉ PEOPLE nhiều. (3) Dòng cụ thể thêm ở trên.
- **V12** (Export Excel báo cáo Arising / Loại yêu cầu / FaControl: client vs server): Có, thiếu. Báo cáo ghi rủi ro 'Thấp' và nói 'BE V4.PL.0 đã thêm customStatusEn vào report service'. Thực tế các chỗ BE origin/V4.PL.0 thêm customStatusEn (fa-control-sheet.service.ts:293, request-status-report.service.ts:215, rfa-control-sheet.service.ts:270, rfc-control-sheet.service.ts:354) là truy vấn lưới danh sách; còn nhánh xuất Excel của origin/v3.0.2 (report.service.ts:4077,4258) không dùng customStatus tự do/EN. Do đó rủi ro nên là TB và phải có việc BE. Báo cáo cũng ghi ĐÚNG là origin/v3.0.2 gọi BE async.
- **V13** (Thông báo email khi Từ chối: FE cấu hình (WorkflowTemplateDetail) + BE gửi mail): Gần đúng. Báo cáo ghi PL 'thêm cho người đã duyệt', thực tế thêm cho cả người đã VÀ đang duyệt ở mọi bước, và phải bật kèm cờ cha allowNotifyPeopleOrGroupRejected. Báo cáo ghi v3.0.2 'thông báo riêng' - đúng, cụ thể là theo bước được chọn. Báo cáo ghi rủi ro 'Thấp' trong bảng tóm tắt nhưng bảng 5.2 dòng 15 ghi Cao nếu gộp tay sai (đúng cho phần FE).
- **V14-Json.tsx** (Json.tsx (frontend-core): hoist fieldRules, dấu * bắt buộc, chặn ngày khi paste): Báo cáo 'Json gộp (QĐ 8)' đúng hướng. Cần đính chính: (1) mục T12 gộp 112608/112788/112807 vào Json.tsx nhưng Json.tsx chỉ thuộc 112807 (111837 đã có ở origin/v3.0.2); 112608 nằm ở FormGenerator.tsx và NativeCell.tsx, 112788 ở ResizableColumn.tsx; (2) 'validate nhận biến value' KHÔNG thuộc 112608/112788/112807 mà thuộc task 115118 (merge 2d2642c, PLAN-115118.md). Phụ lục A ghi hoist ở 'dòng 409' là đúng.
- **V14-NativeCell.tsx** (NativeCell.tsx: cell ATTACHMENT gọi onCellChange ngay): Không (báo cáo/Phụ lục A đúng: chỉ khác format).
- **V14-PeoplePicker.tsx** (PeoplePicker.tsx: danh sách recent theo type (User/Group), cờ ENABLE_PEOPLEPICKER_RECENT_CACHE): Báo cáo 'PeoplePicker lấy v3.0.2' đúng. Bổ sung: khác biệt ở type=Group (origin/v3.0.2 làm phẳng group, origin/V4.PL.0 không); origin/V4.PL.0 không có enum ENABLE_PEOPLEPICKER_RECENT_CACHE.
- **V14-prepare-settings.ts** (prepare-settings.ts: enum AppSettingCode thêm MOBILE_APP_PROMOTION, APP_LINK_BASE_URL): Không. Báo cáo 'gộp 2 key' đúng. Lưu ý thêm: origin/v3.0.2 còn có ENABLE_PEOPLEPICKER_RECENT_CACHE (dòng 33) mà origin/V4.PL.0 không có.
- **V15** (Dockerfile backend-core (và Dockerfile-job): node 24, vips/g++ cho sharp, --dns-result-order=ipv4first): Báo cáo V15 đúng ('nền origin/v3.0.2 + thêm ipv4first'). Bổ sung: Dockerfile-job của origin/V4.PL.0 vẫn node 20; .nvmrc khác (20 so với 24); origin/V4.PL.0 dùng `--frozen-lockfile`, origin/v3.0.2 `--immutable`.
- **V16** (Modal vị trí ký số UpdatePositionDigitalSignModal - guard firstDownloadStarted (bug 119082)): Có. Báo cáo ghi Cao và 'có thể chặn ký mọi lần mở'. Đọc code cho thấy ở luồng bình thường guard không chặn (React 17 flush đồng bộ, download() được gọi trong cùng tick của loadData); rủi ro thật là các đường (a)-(d) ở trên, nên TB chứ không phải 'mọi lần'. Báo cáo nói v3.0.2 'khác (VNPAY, UpdatePositionDocumentSign local)': đúng, nhưng thiếu việc import component local so với @ngo/core là khác biệt chính khi ghép. Ghi nhận mức Cao vẫn hợp lý vì chưa chạy thật.
- **N1** (Tự xuất mẫu eForm khi duyệt (handleAutoAddFile) - nguồn danh sách mẫu xuất): Báo cáo ghi 'workflow.service.ts:1406, workflow-approve.service.ts:742,778' là lẫn hai nhánh: dòng 1406 và 707/725 là của origin/V4.PL.0; dòng 742 và 778 là của origin/v3.0.2 (không có handleAutoAddFile hai tham số). Nhận định 'rỗng = không xuất' ĐÚNG, nhưng thiếu 3 điểm: (a) PL xuất cả khổ ngang còn v3.0.2 chỉ dọc; (b) điều kiện exportConfigs bị bỏ (checkExportConfigs thành dead code); (c) với rỗng PL chỉ log 'error' chứ không return - kết quả vẫn là không xuất.
- **N2** (customStatusEn thiếu ở các điểm ghi/hiển thị customStatus mới của origin/v3.0.2 (BE + FE)): Có, thiếu và lệch dòng. (1) Báo cáo chỉ nêu BE keep-decision:263 'nhánh requestToChange, returnToRequester'; thực tế điểm BE thiếu là 6 (liệt kê ở trường v3), gồm workflow.service.ts:304-312 và 4 nhánh returnToRequester ở approve/reject/return/skip mà báo cáo không kể tên. (2) FE: báo cáo ghi RFAList.tsx:2051 -> thực tế 2050; ExportExcelButton.tsx:329 -> thực tế 312 (dòng 335 là cột documentBorrowStatus, đã có từ aac41abc, PL cũng đã sửa); ITTicketReport.tsx:240,309 đúng; TabHandoverInformation.tsx:121 đúng.
- **N3** (startWorkflow ném lỗi + rollback workflow/task mồ côi (#119647) và ảnh hưởng luồng tích hợp ECM): Báo cáo đúng ý chính (startWorkflow nay throw; caller ECM trước chưa gặp throw). Cần sửa: số dòng 307 là của origin/v3.0.2, bên origin/V4.PL.0 là dòng 296; và 'throw' chỉ xảy ra khi lỗi trước khi đổi status phiếu (sau đó vẫn nuốt). Thiếu: xóa CỨNG (không phải xóa mềm) workflow/task, và thay đổi ở controller (throw 403, isSystemAdmin) và workflow.service.ts:1087.
- **N4** (Job UpdateUserHandleRequest cần AppSetting ENABLE_JOB_UPDATE_USER_HANDLE): Báo cáo đúng (v3.0.2 chạy luôn). Làm rõ thêm: ở origin/v3.0.2 dòng kiểm tra bị comment chứ không phải chưa có; và origin/V4.PL.0 còn đổi cách ghi sang nativeUpdate (báo cáo không nhắc). Thay đổi này đến từ bug AFT 110034 (không phải task Phú Long).
- **N5** (Count sidebar: giới hạn COUNT_SIDEBAR_MAX_COUNT=1000 và cache TTL 120s): Báo cáo đúng về mặc định 1000. Thiếu: (1) TTL mặc định 120s và cơ chế invalidate; (2) origin/v3.0.2 không phải 'không có cache' mà có cache cứng 30s cùng tối ưu riêng (in-flight, concurrency) nên là xung đột logic hai bên chứ không chỉ thêm biến môi trường; (3) mặc định chỉ là 1000 khi không đặt COUNT_SIDEBAR_MAX_COUNT; giá trị 0 hoặc âm tắt giới hạn (maxCount>0 mới thêm $limit) - cần kiểm tra parseInt('0') có nhận 0 không: `|| '1000'` với chuỗi '0' vẫn là chuỗi '0' (truthy) nên 0 được giữ.
- **N6** (nj-request-scope còn import sót sau khi origin/v3.0.2 gỡ dependency): Báo cáo đúng hướng nhưng mơ hồ ('vài file'): thực tế là 78 file ở origin/V4.PL.0 và 25 trong số đó bị Phú Long sửa nội dung (đây là nơi dễ sót). Origin/V4.PL.0 không thêm file mới có import này. Commit gỡ là 9ca9a65 mang message của task khác (112410), dễ tìm nhầm.
- **N7** (workflow-rule-service.ts giữ acc.flatMap (v3.0.2) trong khi misc/workflow-step.ts (V4.PL.0) đổi): Đúng về kết luận. Bổ sung: origin/V4.PL.0 cũng sửa workflow-rule-service.ts (d10182408) nhưng net trùng merge-base nên git không đánh dấu; báo cáo ghi 'misc/workflow-step.ts đã đổi' nhưng thực tế cả hai file đã được thetv sửa cùng một commit.
- **N8** (removeDuplicateSteps khai báo trùng trong RFADetail): Gần đúng. 'lỗi/ghi đè' nên ghi rõ là lỗi biên dịch TS2440 (hunk nằm trong conflict #7 mục b của bảng 5.2 nên git buộc phải giải tay).
- **N9** (Gửi mail Từ chối cho người duyệt trước (getRejectPreviousApprovers) bỏ qua cờ DISABLE_SEND_MAIL_BY_LOGIN_NAME): Báo cáo viết 'workEmail bỏ qua cờ' - chưa chính xác: thực ra phần FALLBACK sang loginName (khi thiếu workEmail) mới bỏ qua cờ. Đúng là hàm getRejectPreviousApprovers (dòng 1114 bên origin/V4.PL.0) nhưng cờ không tồn tại ở origin/V4.PL.0, nên đây là vấn đề ngầm sau merge, không phải do PL phớt lờ.
- **N10** (validSigns chỉ lấy account active:true, active nullable -> chữ ký INTERNAL cũ mất): Nhận định cũ ĐÚNG về cơ chế (đã kiểm lại bằng code). Chỉnh: (1) mức độ: account tạo qua UI hoặc bởi job origin/V4.PL.0 đều có active:true nên chỉ ảnh hưởng account INTERNAL tạo trước bản này (số lượng chưa biết); (2) giá trị null cũng bị loại; (3) với account bị admin tắt thì hành vi mới đúng hơn (ẩn), có thể là chủ đích; (4) 'script set active:true' trong báo cáo chưa tồn tại trong repo, chỉ là đề xuất.
- **N11** (missingDepartments.length === 0 -> .length (createDigisignInternalAccout)): Nhận định cũ ('nghi đảo điều kiện') ĐÚNG hướng và nay có bằng chứng chắc hơn: blame dòng 260 = 6967757; phân tích luồng cho thấy `.length` chặn đúng ca cần tạo account kiêm nhiệm. Vẫn ghi 'rất có khả năng lỗi, chưa chạy thử' vì không có mô tả của tác giả. Số dòng `:260` trong báo cáo đúng cho origin/V4.PL.0 (origin/v3.0.2 là 291).
- **N12** (Json.tsx hoist fieldRules bằng useMemo([fieldConfig.rules]) -> formData cũ): Nhận định cũ ĐÚNG, nay xác nhận bằng code: formData khởi tạo `{}` nên stale ngay từ lần tính đầu (không chỉ 'dùng formData cũ'). Giới hạn: chỉ tác động khi rule dùng requiredByExpression/customValidator phụ thuộc formData; chưa chạy giao diện để thấy lỗi.
- **N13** (/user/update-digi-sign gỡ @Permissions; updateDigiSignatures không kiểm chủ sở hữu): Nhận định cũ ĐÚNG, xác nhận bằng code. Chỉnh nhỏ: `user.service.ts:1742+` trong báo cáo là số dòng của origin/v3.0.2; ở origin/V4.PL.0 là dòng 1600+. Bổ sung: ngoài sửa/xóa account còn có recycle file theo URL client gửi (dòng 1654, 1829-1830) và đổi `password` account người khác. Lỗ hổng cho admin đã có từ trước, nay mở rộng cho người có allowManageSignature.
- **T1** (Chữ ký nội bộ / ký số: 112014, 116794, upload ảnh chữ ký): Báo cáo T1 đúng về phạm vi (core-lib, backend-core) và tiền điều kiện `users.allowManageSignature=true`. Đính chính: 'script set active:true cho INTERNAL cũ (QĐ 2)' chưa tồn tại trong repo, chỉ là đề xuất; 112014 còn có thay đổi `.length` (N11) mà dòng T1 không nhắc; commit ảnh chữ ký không có số task.
- **T2** (Trạng thái tùy chỉnh song ngữ customStatusEn (116217, 116469)): Có. Báo cáo ghi 'cần vá thêm 4+ chỗ v3.0.2 mới (QĐ 12)': thực tế BE 6 + FE 5 điểm (xem N2). Dòng bảng T2 ghi repo backend-rfa, frontend-rfa: đúng; thiếu việc không đụng core/admin (không có commit 116217/116469 ở frontend-core, backend-core*, frontend-admin).
- **T3** (Phần BE của tính năng chọn mẫu tự xuất theo bước (exportTemplates)): Không về nội dung (báo cáo đúng 'đổi hành vi mặc định, xem R1'). Bổ sung: cần setting gồm cả cờ autoAddFileExportEformWhenApproval lẫn exportTemplates; tính năng thuộc BE+FE đúng như báo cáo.
- **T4** (Watermark lấy theo bước cấu hình, chữ ký nhiều người, khổ ngang A4, bước Bảo lưu (xuất tờ trình) - phần BE): Báo cáo đúng về nội dung nhưng thiếu: số task 116209 (watermark người duyệt), 116833 (thời gian duyệt) và tên cờ chỉ là isWatermarkApproverStep; 'bảo lưu' và 'landscape A4' là các commit riêng (tháng 8-9) không phải 116209/116833; chữ ký nhiều người không có số task. Báo cáo xếp T4 chung 'BE + FE rfa' - phần BE đủ 4 nhóm như trên.
- **T5** (In lịch sử phê duyệt ẩn bước (hideStepWhenPrintApprovalHistory) - phần BE): Không. Báo cáo ghi '(không số)' và 'cờ trên bước' đều đúng; bổ sung thêm ba vị trí áp dụng cụ thể (request.service.ts hai nơi, integration.service.ts một nơi) và rằng nó ảnh hưởng cả luồng đẩy DMS.
- **T6** (eForm giá trị mặc định theo bước (defaultValueInstep) và reset field theo toStepUuid (115118) - phần FE + core): Có. (1) Báo cáo mô tả 'reset field theo toStepUuid' thuộc 'core+BE+FE': đúng, nhưng FE cuối cùng không còn getServerTime/setServerNow (bản đầu e1d6c4f7 có, bị bỏ ở 8f77bf43); đọc plan sẽ hiểu sai. (2) Thiếu: v3.0.2 đã thêm các nhánh nhảy bước không đi qua điểm reset của PL (phát hiện mới).
- **T7** (Thông báo người đã/đang duyệt khi Từ chối (alertApprovedInAllStepsRejected) - phần BE): Không về nội dung. Bổ sung: điều kiện cần cả allowNotifyPeopleOrGroupRejected; template KHÔNG có seed trong repo (do DB); và lỗi dùng loginName fallback ở N9.
- **T8** (Ẩn người duyệt/bước không có task trong sơ đồ quy trình (115777)): Không (báo cáo ghi 'Rủi ro –'; đúng, tăng thêm số dòng và hành vi Approved).
- **T9** (Ẩn tab 'Thiết lập chung' của quy trình (111625, AppSetting HIDE_WORKFLOW_GENERAL_TAB)): Không về nội dung. Thiếu: dấu hiệu rủi ro validation của v3.0.2 khi tab General bị ẩn (chưa xác minh runtime).
- **T10** (Link email theo APP_LINK_BASE_URL (/open/rfa/{id})): Báo cáo 'HTTPS; FE phải có route đó' đúng. Thiếu: (1) viết lại khối dựng link làm mất activeTabSuffix/bỏ '/' cuối/linkEcm của origin/v3.0.2; (2) mặc định không đặt biến thì không đổi gì; (3) áp dụng cả job nhắc việc/quá hạn, không chỉ email.service.ts. Không thấy route '/open' ở FE trong 2 nhánh (chưa xác minh phía gateway).
- **T11** (MobileAppPromotion (task 119011): popup/banner mở app mobile): Báo cáo T11 đúng. Chỉnh nhỏ: VITE_FX_OFFICE_ADDIN/VITE_FX_MOBILE được đọc qua coreConfig ở frontend-rfa (config.ts), không do core tự đọc; frontend-admin không mount component. Tác giả: longh.
- **T12** (Bảng eForm: race attachment (112608), minWidth cột (112788), dấu * bắt buộc (112807), paste ngày (111837), `value` cho validate): Báo cáo T12 gom '112608, 112788, 112807 ... validate nhận biến value' và gán cho Json.tsx. ĐÍNH CHÍNH: (1) `value` trong validate.ts thuộc task 115118 (merge 2d2642c), không thuộc 3 bug nêu; (2) 112608 là FormGenerator.tsx (NativeCell phần ATTACHMENT trùng origin/v3.0.2), 112788 là ResizableColumn.tsx; chỉ 112807 sửa Json.tsx; (3) bug 111837 giống hệt origin/v3.0.2 nên net = 0; (4) 'Json.tsx cần gộp tay (QĐ 8)' đúng.
- **T13** (Đồng bộ DMS khi ký số; tìm user theo workEmail (tự duyệt); skipWhenDuplicate; heartbeat RabbitMQ - phần BE): Báo cáo đúng về DMS, workEmail, skipWhenDuplicate nhưng sai ở mục 'heartbeat RabbitMQ job': origin/v3.0.2 đã có cấu hình heartbeat y hệt (jobs app.module.ts:89), không có gì cần mang sang. Thiếu: skipWhenDuplicate gồm 2 commit (111257 rồi 931ebe7 sửa ngược lại một phần) chứ không phải 'tối ưu'; số task 111285 thực chất là lỗi tìm user theo loginName (6 chỗ), không chỉ 'tự duyệt'. Bug 114741 phải kèm 5749c45 (thêm user) mới hết lỗi.
- **T14** (Loại yêu cầu: giữ giá trị cũ khi form không gửi onlySharedWith / disableWith... (111665, 111667)): Không. Ghi nhận: đây là fix AFT mà origin/v3.0.2 chưa nhận, không phải khác biệt của Phú Long.
- **T15** (Export Excel danh sách yêu cầu: thêm cột ngày giờ eForm (115392) + export user (112754)): Không về nội dung. Báo cáo ghi '112754 (FE) frontend-admin, 115392 FE rfa': đúng. Bổ sung: 4 cột eForm hard-code tên field (from_date...), chỉ đúng cho eForm có tên field này.
- **T16** (Hạ tầng Phú Long: pipeline, Docker, compose, env, job ký số, task 117274): Báo cáo T16 đúng nhìn chung. Đính chính: (1) job ký số riêng đã có sẵn ở origin/v3.0.2 (ecosystem.job.config.js IS_DIGISIGN_JOB), chỉ compose digisign job là mới ở PL; (2) pipeline phulonguat của frontend-admin KHÔNG đổi giữa hai nhánh (chỉ env phulonguat đổi); (3) frontend-rfa env bỏ VITE_USE_CUSTOM_PDF_VIEWER - báo cáo chưa nêu; (4) backend-core claude.yml khóa ở dòng 56 (origin/V4.PL.0) chứ không phải 52; frontend-admin origin/V4.PL.0 không có file claude.yml (chỉ origin/v3.0.2); (5) 117274 chỉ đổi Dockerfile (không thấy đổi env/compose trong commit đó).
- **P1** (WorkflowService.handleGetExportTemplates bị origin/V4.PL.0 xóa): Báo cáo đúng ('v3.0.2 không có caller khác'). Thiếu: checkExportConfigs/flattenEformData còn lại thành dead code ở origin/V4.PL.0.
- **P2** (origin/V4.PL.0 xóa 19 script package.json (commit f05c607) và đổi phiên bản @ngo/backend): Báo cáo ghi '~20 script' - số chính xác là 19 script khách khác bị xóa (phulongsit được giữ). Đúng khi nói commit f05c607. Thiếu: cùng commit nâng @ngo/backend 0.6.51 và origin/v3.0.2 đã thêm 4 script mới, không chỉ giữ cũ.
- **P3** (Logic tự duyệt inline (autoApproveWhenApproverIsRequester) bị thay bằng autoApproveTasksOfRequester (commit f48eaf0)): Báo cáo đúng là logic cũ bị xóa ở f48eaf0. Thiếu: (1) trình lại (restartWorkflow) là hành vi mới; (2) bước nhiều người duyệt nay vẫn tự duyệt task của requester; (3) mô tả đổi từ AppSetting sang i18n (cần cấu hình song ngữ); (4) logic inline nằm ở CẢ startWorkflow và approveWorkflow chứ không chỉ start.
- **P4** (Biến VITE_USE_CUSTOM_PDF_VIEWER bị bỏ khỏi env phulongsit/phulonguat production): Có bổ sung: báo cáo yêu cầu 'xác nhận cố ý bỏ ở cả 2 môi trường' nhưng chưa nêu commit và tác dụng. Commit 71ad621c (2026-07-08, MinhHieu). Tác dụng nằm ở 2 nơi (FilePreview.tsx:547 chỉ khi on-premise; core attachment-sp-service.ts:297 không phụ thuộc on-premise).
- **P5** (AppSetting ENABLE_ACTIVITY_REQUEST_TEXT (commit 3125cc53): hậu tố 'tờ trình' ở nhãn lịch sử hoạt động): Có bổ sung. Báo cáo bảng 5.2 mục 9 mô tả đúng bản chất merge nhưng chưa nêu: (1) hành vi mặc định (setting rỗng) bỏ hậu tố 'tờ trình'; (2) fallback của PL thiếu ACTIVITY_DEFAULT_LABEL (báo cáo đã nhắc); (3) isEn so sánh chính xác i18n.language === 'en' (không nhận 'en-US').
