# Review fe-core (D:/temp7/v4/frontend-core) - CHỈ ĐỌC

Phương pháp: đọc `git diff` 13 file + `src/utils/preview-support.ts` (mới); đối chiếu Doji gốc (D:/temp7/ngo-frontend/01.libs/01.core) và v3.0.1; chạy tsc bằng tsconfig tạm ở scratchpad (types từ frontend-rfa/node_modules, không ghi vào repo). Mọi lỗi tsc còn lại ở các file đã sửa đều có sẵn (strict/AppName/antd/scss module, không nằm ở dòng mới): Preview.tsx 251/316/331/370/625/755, Input.tsx 89, PeoplePicker.tsx 500/956/2045, OrgChartRender 909-971, Group.tsx 19, TinyMCE 66-67, principal-service 54-55. Dòng 316 (nhánh try mới) cùng dạng lỗi với dòng 331 có sẵn. Không có lỗi mới do merge.

Tổng: BLOCKER 0, MAJOR 1, MINOR 3, NIT 2.

## Phát hiện

### MAJOR
1. `src/utils/preview-support.ts:3-14` + `Preview.tsx` (`blockUnsupportedPreview`, ~dòng 704-712): `PREVIEWABLE_GROUPS` không có `video`. Khi bật `PREVIEW_UNSUPPORTED_WARNING_ENABLED`, file video (mp4...) bị chặn và cảnh báo "không hỗ trợ preview", trong khi v3.0.1 có `isVideoFile` và effect cảnh báo có sẵn (Preview.tsx ~421-437) coi `video` là hỗ trợ. Doji gốc có cùng danh sách (không video) nên là sao chép nguyên văn, nhưng với nền v3.0.1 là regress khi cờ bật. Cờ tắt thì không ảnh hưởng. Sửa: thêm `"video"` vào `PREVIEWABLE_GROUPS`.

### MINOR
2. `comment/Input.tsx` (~dòng 86-108): `setLoading?.(true)` rồi `await atmRef.sync()` / `onSave`; nếu throw thì `setLoading(false)` và `setSending(false)` không chạy, loading kẹt (sending kẹt là sẵn có). Sửa: bọc try/finally cho `setLoading?.(false)`.
3. `Preview.tsx` (FilePreview, ~dòng 313-330): nhánh try/catch khi cờ bật chỉ `message.warning`, trong khi đường `cancelled`/onLoad khác nhau; ngoài ra cờ bật thì `txt` được xem là hỗ trợ ở `isPreviewSupportedExtension` nhưng effect cảnh báo có sẵn của v3.0.1 (không có `txt`, ~421-437) vẫn bắn warn cho `txt` => hai danh sách "hỗ trợ" lệch nhau. Sửa: dùng một nguồn danh sách (hoặc bỏ `txt`/thêm `video` cho khớp).
4. Cờ `LOGO_APP_CUSTOM_HTML_ENABLED` được khai báo trong frontend-core nhưng không có chỗ dùng trong frontend-core (dùng ở frontend-rfa/01.libs/01.rfa/.../ClientLogo.tsx). Không lỗi; chỉ lưu ý bản copy `frontend-rfa/01.libs/01.core/.../prepare-settings.ts` đã có và cần đồng bộ hai bản core nếu đây là nguồn.

### NIT
5. `TinyMCE.tsx:329-333`: `Array.isArray(toolbar) && toolbar?.length` dư `?.`; kết quả kiểu `number | boolean`, vẫn đúng. Hành vi mặc định (không truyền `toolbar` mảng) giống v3.0.1 (mobile -> false). Có truyền mảng thì mobile giờ hiện toolbar: đây là thay đổi hành vi có chủ đích của Doji, không gắn cờ, có thể ảnh hưởng khách khác truyền `toolbar` mảng trên mobile.
6. `tinymce.module.scss:+6`: media query `max-width: 768px` áp dụng cho mọi khách (không cờ); chỉ ảnh hưởng `.tox-toolbar--scrolling` mobile. Chấp nhận được, cần kiểm thử giao diện.

## Từng file
- `PeoplePicker.tsx`: `sortByJobLevel` đọc đúng cờ; deps của callback đã có `sortByJobLevel`; body request chỉ thêm khóa khi bật nên cờ tắt giống hệt v3.0.1 (cache key giữ nguyên). BE đã có `sortByJobLevel` (backend-core principal.controller/validations, principal.service/dal). Đã đọc, ổn.
- `PeoplePickerOrgChartRender.tsx`: `limitByPnl` đúng enum; nhánh cờ tắt = `{deleted, parentCode:""}` như v3.0.1; deps `currentUser.isSystemAdmin`, `limitByPnl` đủ. `pnl?.code || ""` khớp Doji gốc (`currentUser.pnl?.code || ''`). Thứ tự nhánh: notShowChildDep > effectiveDepartmentCodes > limitByPnl, hợp lý. Ổn. Lưu ý: nhánh Doji gốc (`departmentCode`/`showAllOrgchart`) không được port, theo thiết kế cờ.
- `related-item/Group.tsx`: `usePreparedData` import từ `@core/contexts` hợp lệ (tsc ok); cờ tắt => `canRemoveItem` nguyên bản. Hook gọi trước `useMemo`, đúng thứ tự. BE `related-item.service.ts` trả `autoCreate` (dòng 24, 174), FE `RelatedItemData.autoCreate?` khớp. Ổn.
- `principal-service.ts`, `related-item-service.ts`: chỉ thêm trường tùy chọn, không đổi chữ ký; không ảnh hưởng nơi gọi khác. Ổn.
- `prepare-settings.ts`: 5 mã mới (SORT_JOB_LEVEL, LIMIT_BY_PNL, LOCK_AUTO_CREATE, LOGO_APP_CUSTOM_HTML, PREVIEW_UNSUPPORTED_WARNING) không trùng khóa/giá trị nào khác trong enum (grep chỉ 1 lần mỗi mã); tên khớp nơi dùng. Ổn.
- `Preview.tsx`: cờ đọc ở FilePreview (`previewUnsupportedWarningEnabled`) có trong deps; cờ tắt chạy `getPreviewUrl` không try/catch như v3.0.1, `hasError` luôn false nên `if (hasError) return null` vô hại. `message`, `useMemo`, `t` đã import/khai báo. i18n key `COMMON-message-preview-unsupported` có default value + interpolation; chưa thấy file locale chứa key (chỉ trong code Doji gốc, cũng không có locale) => dùng default, ổn. Xem MAJOR 1, MINOR 3.
- `preview-support.ts`: xem MAJOR 1; `fileTypeIconMap` có đủ các key photo/vector/pdf/docx/dotx/txt/pptx/xlsx/xltx/csv (tsc ok).
- `Comment.tsx`/`context.tsx`: `setLoading` được truyền qua provider và đưa vào deps `useMemo`, đúng. Ổn. `Input.tsx`: xem MINOR 2; deps `handleSend` đủ.
- `PageContainer.tsx`: `toolbarRightShrinkable` tùy chọn, `clsx` đã import, mặc định không đổi class. Ổn.
- `TinyMCE.tsx`, `tinymce.module.scss`: xem NIT 5-6.
