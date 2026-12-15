# Báo cáo agent be-core (backend-core, backend-core-lib, backend-core-entity)

Nhánh: `merge/doji` (cả 3 repo, working tree sạch lúc bắt đầu). Theo chỉ đạo mới của user: KHÔNG commit. Lượt này không sửa file nào (không có gì cần port thêm), working tree 3 repo vẫn sạch; các commit đã có sẵn (STT 9, 47, 50) giữ nguyên.

Phạm vi quét: commit `git log --no-merges v3/main..deploy/doji` chạm `libs/00.core`, `00.core-service`, `00.core-shared`, `apps/api`, `jobs` (46 commit). Đã đọc diff thật và đối chiếu code v3.0.1 trong `D:/temp7/v4`.

Kết luận: toàn bộ tùy biến core của Doji hoặc đã có sẵn trong v3.0.1, hoặc v3.0.1 thắng theo bảng 101 điểm, hoặc ngoài phạm vi. Không còn mục nào cần port mới.

## Bảng theo nhóm commit

| SHA Doji | Mô tả | Quyết định |
|---|---|---|
| 6ffa3be428, 39fa57aee6, 0c69b364c8 | Sort user theo jobLevel (principal.dal/service) | Đã port trước đó (STT 9, sortByJobLevel). `$convert` jobLevel đã có trong v3.0.1 (principal.dal.ts:478) |
| 2adba43b36 | Thêm `departmentInfo` vào projection principal (kiêm nhiệm) | Đã có sẵn trong v3.0.1 (principal.dal.ts:74) |
| 569fc834cb | RelatedItem `autoCreate` (Bug 92430) | Đã port trước đó (STT 50); phần RFA không thuộc repo này |
| d8168d5c80, 655778515a, 8cc3126e63, 32124cd436 | Department: search-department-info, update-key-fields (newParentCode), check-have-users, soft-delete, get-all-higher-code, getAllUserInDepartmentsRecursion, cập nhật departmentInfo kiêm nhiệm, export org, quyền `ManageDepartmentInformation` | Đã có sẵn đủ trong v3.0.1 (controller + service + const). Không làm lại. Riêng `get-all-sub-department` v3.0.1 đã có (có thêm `allowDeleted`) |
| 008ccc0923 | Import phòng ban lưu `level` | Đã có sẵn (department.service.ts:155, 499) |
| 7605a64f93, f27b024a39, 180c076ca1, ce5f5dcac7 | Import/export excel user: giữ/ghi `allowManageSignature` | Bỏ: v3.0.1 không còn `allowManageSignature` trong user.service; Doji không dùng ký số (quyết định dev); STT 11 và 16 ghi v4/tạm bỏ |
| b0ac6d9a2a, 7cd3dce5b7 | Thêm nhanh user ở màn cơ cấu tổ chức: field `syncStatus`, validation `syncStatus`, `manualCreated: true`, đổi tên `sNonAD` | Bỏ: FE màn Cơ cấu tổ chức/Người dùng lấy v4 (STT 89-93), nên `syncStatus` không có nơi dùng. `sNonAD` là typo của Doji, v3.0.1 giữ `isNonAD` |
| f8b47ee9bb | `disableSendEmail` (entity + validation) cho tùy chỉnh thời gian nhận thông báo | Bỏ vì v3.0.1 thắng (STT 40 ghi "v3": NotificationLimitsModal giữ nguyên v3.0.1). Xem mục câu hỏi bên dưới |
| e77e374830 | Thêm `public` cho field UserEntity (và typo `sNonAD`) | Bỏ (thuần style, kèm typo) |
| 9b9bd633fc | Bỏ `@Permissions(ManageUser)` ở `removeSignature` | Bỏ vì v3.0.1 thắng (STT 12 ghi v4); ký số Doji không dùng |
| fb7dfe5c33 | `POST /users/clear-cache-by-login-name` cho phân quyền phòng họp | Ngoài phạm vi (phòng họp) |
| a0491baab4, 870182bf4d, 40ae6675c5 | Endpoint `postcheck-delay` (delay 30s, debug) | Bỏ: endpoint debug, không cần |
| ec0c3fb973, af6f3960d7, 6e4e7f8508 | Activity log `log-add-in` | Bỏ (STT 4 ghi "bỏ qua") |
| eae6c85134, c43c9ced32, 1eb7a81006, 8a72974d7d, 166f066cfb | auth.guard: `TENANT` env cho luồng add-in (OBO), log loginNameQuery (có lỗi `console.logs`), sửa quote | Bỏ: v3.0.1 viết lại AuthGuard, không còn khối add-in/OBO này; STT 2 ghi v4. Không port `console.logs` (lỗi) |
| 4aa7b0d710, 2190d858b2, 335b4625f5, bd8ec408d7 | Job nhắc việc: không gửi email thứ 7/CN, đổi giờ chạy (rfa-jobs, am-jobs) | Ngoài phạm vi core (rfa-jobs thuộc backend-rfa; am-jobs ngoài phạm vi). `core-jobs` v3.0.1 chỉ có `notification-limits`, Doji không sửa |
| 830fcd2939, 3a79145369, 6a3022efe0, 7b3eb2f4cd, f91b1591b0, 43f8092f74 | Cảnh báo phiếu giao việc đến/quá hạn (am-jobs, assignment entity AM) | Ngoài phạm vi (AM) |
| 3 dòng STT 22, 36, 57, 74, 76 | Field entity lõi (STT 22) và các dòng "check với pm" | Chờ PM, không làm. STT 22 (BE core): bảng ghi "check với pm" |

## Dòng bảng 101 điểm vùng BE Core (STT 1-23)

- Ghi chú "v4"/"v3" -> lấy v3.0.1 nguyên trạng: STT 1, 2, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15, 17, 18, 20, 21, 23.
- STT 3 (kiến trúc): lấy v3.0.1 tách core/rfa; ghi chú "app cần 1 URL riêng ở FE để gửi mail" là việc FE/cấu hình, không phải code BE core.
- STT 4: bỏ qua. STT 16 (tách UserService): tạm bỏ.
- STT 9: đã port. STT 19 (subscriber xóa cache toàn cục, ghi chú "thêm redis"): chưa làm, xem dưới.
- STT 22: chờ PM.

## Cần quyết định

- STT 19 (Ghi chú "thêm redis"): ghi chú mơ hồ. Cách làm trong bảng là subscriber gọi `MasterDataCacheService.resetAll()` (xóa mọi khóa Redis bằng `keys('*')`). Đây là hành vi toàn cục nguy hiểm, không có trong v3.0.1. Em không tự làm; nếu muốn, cần PM/dev xác nhận ý "thêm redis" là thêm cờ AppSetting (mặc định tắt) hay chỉ cần cấu hình Redis.
- `disableSendEmail`: nếu Doji muốn giữ tùy chọn "tắt nhận email thông báo", cần đổi quyết định STT 40 (đang là v3), khi đó mới thêm field entity + validation (backend-core-entity user.entity.ts, backend-core user.validation.ts) và checkbox FE.

## Cần repo khác

- backend-rfa: job nhắc việc không gửi thứ 7/CN (`notificationNeedToHandleMail.ts`, `overdue-mail.ts`, giờ chạy job rfa: commit 2190d858b2, 335b4625f5, 4aa7b0d710). Thuộc agent be-rfa.
- frontend-core/frontend-admin: nếu giữ quick-add user thì cần `syncStatus` ở BE core; hiện bỏ theo STT 89-93.

## File đã sửa lượt này

Không có.
