# Báo cáo agent fe-core: Doji -> v3.0.1 (frontend-core)

Repo sửa: `D:/temp7/v4/frontend-core` (nhánh `merge/doji`). Theo chỉ đạo mới của user: KHÔNG commit, thay đổi để ở working tree (uncommitted, 6 file sửa + 1 file mới). Chưa có commit mới nào trong lượt này. Nguồn: `git log --no-merges v3/main..deploy/doji` của `D:/temp7/ngo-frontend`, phần `01.libs/01.core`, `01.libs/04.home`, `02.apps`. Doji so với merge-base `9a3cf28e49`.

## Đã sửa (working tree, chưa commit)

| File | Nội dung |
|---|---|
| `src/utils/preview-support.ts` (mới) | `isPreviewSupportedExtension` (danh sách định dạng preview của Doji) |
| `src/components/attachment/modals/preview/Preview.tsx` | Cảnh báo "Định dạng file {{ext}} không hỗ trợ preview" và không render FilePreview khi định dạng ngoài danh sách. Đặt sau cờ mới, mặc định tắt |
| `src/contexts/prepare/prepare-settings.ts` | Thêm `AppSettingCode.PREVIEW_UNSUPPORTED_WARNING_ENABLED` (mặc định tắt) |
| `src/components/PageContainer.tsx` | Thêm prop tùy chọn `toolbarRightShrinkable` (thêm `min-w-0`) |
| `src/components/comment/{Comment,Input,context}.tsx` | Thêm prop tùy chọn `setLoading` (bật/tắt khi gửi trao đổi) |

Lý do cờ cho Preview: v3.0.1 có xem trước video và các loại khác; danh sách của Doji sẽ chặn nhầm nếu bật mặc định.

## Bảng theo nhóm commit Doji (core)

| SHA Doji | Mô tả | Quyết định |
|---|---|---|
| d855d69025, 2051794b39, 284c3ebca1, e67a9d3fca | Preview: báo file không hỗ trợ (Bug 118214, 117564) | Đã sửa `Preview.tsx`, `preview-support.ts`, `prepare-settings.ts` (cờ, tắt). Phần try/catch lỗi tải preview không port vì v3.0.1 tự xử lý lỗi/`PreviewUnavailable` |
| 5dc30f40be | PageContainer toolbarRightShrinkable (phiếu giao việc đã giao, AM) | Đã sửa `PageContainer.tsx` (prop tùy chọn, không đổi hành vi) |
| a6aa15016a | Loading khi đăng trao đổi (Ticket 91985) | Đã sửa `comment/*` (prop `setLoading` tùy chọn). Phần `requiredContent`: Bỏ vì v3.0.1 thắng (STT 49) |
| e347ff29a3, 4bf9b1313e, fd7e415e17, a67fc95851, 2fe8d0ecaa, bd41f1ad1b, e9ea0df173, 61222d4c7b, 680f3c1196 | Number/Calculator/Footer/format-utils/number-field precision (Task 112114...) | Bỏ vì v3.0.1 thắng (STT 42, 43, ghi chú v4). Ghi nhận: Doji thêm `precision` ở `number-field.ts` và `formatDecimalNumber`; v4 không lấy |
| e2cb2d671e, 38db22f1d0 | Thông báo AM (risk/issue, plan from assignment) | Ngoài phạm vi (AM) |
| 3202c7831e, 7397c7f7b5, e0a99d2e2a, e6f479a712, 6c0a700c10, 52b51a4806, b4ccd4368d, 371b12c6af, 4d7ce9dccd, 47a8a1376c, eb4d1f47bc, 5449cb39f0, 722a1644c4, a483b5a8aa | Trang chủ D-Office (ContentOption2, 00.Content) | Ngoài phạm vi (trang chủ nằm ở `frontend-admin/01.libs/04.home`, có link phòng họp) |
| 980199077e, 9bf9e04da9, 7aaac005ea, 85b66487d2, 835f1fb32e, 7dc2296758, d326efdf70, fc183781ce, 5cb6bdc999 (phần package.json) | env `dojisit`, script build, version CLI | Bỏ vì v3.0.1 thắng (STT 56, v4); shell nằm ở `frontend-rfa/02.apps`, xem "Cần repo khác" |
| 670a2fddc4 | `user.ts`: thêm `disableSendEmail`, `syncStatus` | Chờ quyết định: STT 40 (ghi chú v3, không port); BE v4 chưa có field. Không thêm |
| b8cb802f5e, a6410368ff | NotificationLimitsModal: checkbox tắt email (#90732) | Bỏ vì v3.0.1 thắng (STT 40, v3) |
| 43d365a01e, 39dc4fd426 | RelatedItem: ẩn xóa item autoCreate; hiển thị trạng thái RFA (Bug 92430) | `autoCreate`/khóa xóa: đã port trước đó (STT 50, commit 5139345). Trạng thái RFA `RFAStatusRender`/icons: Bỏ vì v3.0.1 đã có hiển thị trạng thái (`renderStatusRFA` trong `Item.tsx`); bản Doji còn chứa trạng thái xe/phòng họp (ngoài phạm vi) |
| 883b0c46ac, dedc45757c, 1cbc84..., ff57944cf9, f30d9ce5cb, cca9742e52 | Setting enum (nút tạo..., TMS, đồng hồ, task 85834, modal xác nhận phê duyệt lại) | Phần enum đã có trong v3.0.1 (đã grep từng khóa), trừ: `EXTEND_DEADLINE_URGEN` (AM), `TMS_ICON_CLOCK_NOT_LATE` (trang chủ), `RFA_SHOW_RECALL_BUTTON` (STT 57 chờ PM). Không thêm |
| 5cb6bdc999, c730e04311 | Notification RFA: `HAS_RECALL_TASK`, thu hồi phê duyệt lại | Chờ PM (STT 57). `REMOVE_APPROVE` đã có trong v3.0.1 |
| 8d5eb21901 | TinyMCE mobile toolbar + scss | Bỏ vì v3.0.1 thắng (STT 53, ghi chú v4) |
| 05f0a95967, d0fffbf1fe, 19134fa843 | PeoplePicker chọn cả user trong group, hover/click Avatar | Đã có trong v3.0.1 (`canSelectAllUsersInGroup`, `DEFAULT_ACTION_TRIGGER_POPOVER_PEOPLE_PICKER`), STT 46/48 bỏ |
| bfa23567fb, 5990a43d79, f74e8c2710, 376fa4c11e, 9d79c5aa9b | department-service / DepartmentPicker (cập nhật phòng ban cha, `alwaysExpandRoot`, `excludeCode`) | Đã có trong v3.0.1 (đã đối chiếu các hàm và prop) |
| (net diff) | `Choice.tsx` onSearch/onClick thay `onDropdownVisibleChange`; `servicebase.ts`, `digi-sign-*`, `group-service.ts` | Bỏ vì v3.0.1 thắng (STT 38, 41, 54, 55) |
| Đã port từ trước | STT 9, 47, 50, 66 | Không làm lại |

## Chờ PM (không làm)
STT 57 (thu hồi sang "Phê duyệt lại": `RFA_SHOW_RECALL_BUTTON`, `HAS_RECALL_TASK`, modal xác nhận), 74, 76. STT 22, 36 thuộc BE.

## Cần repo khác
- `frontend-rfa`: nơi dùng `Comment` truyền `setLoading` (RFANewComment) nếu muốn hiện loading khi đăng trao đổi; nơi cần bật cờ `PREVIEW_UNSUPPORTED_WARNING_ENABLED` (chỉ cấu hình AppSetting, không cần code). Build/env `dojisit` (`02.apps/01.main/env`, `package.json`) theo STT 56 do agent frontend-rfa xử lý.
- `frontend-admin`: trang chủ D-Office (`01.libs/04.home`, ContentOption2 và 00.Content responsive); các tùy biến Doji ở đó phần lớn gắn phòng họp (ngoài phạm vi), phần responsive/ui khác cần agent frontend-admin xét.
- BE (nếu PM duyệt STT 40): field `disableSendEmail` ở backend-core, hiện không cần vì chọn v3.

## Ghi chú
Không build/type-check (không có node_modules). Các file sửa giữ style quote đôi của v4.
