# Review fe-rfa (D:/temp7/v4/frontend-rfa) - chỉ đọc

Tổng: 1 BLOCKER, 0 MAJOR, 2 MINOR, 2 NIT.

## BLOCKER
1. `02.apps/01.main/env/dojisit/.env.development` thiếu 4 khóa Joi `required` trong `02.apps/01.main/vite.config.ts:96-99`:
   `VITE_BACKEND_API_DMS`, `VITE_BACKEND_API_AM`, `VITE_BACKEND_API_TVTL`, `VITE_BACKEND_API_TVTLTT`.
   File hiện có đủ: BACKEND_API_RFA, BACKEND_API_CORE, LOGO_URL, LOGO_LOADING_URL, URL_PDF_WORKER_FILE (các khóa required còn lại) và không có khóa lạ ngoài schema.
   Hậu quả: `yarn dojisit` ném lỗi Joi ngay khi load vite.config (`validateResult.error`), không chạy được.
   Sửa: thêm 4 khóa (như `env/feconsit/.env.development` dùng placeholder URL backend dms/am/tvtl/tvtltt; RFA/core scope không dùng thật nhưng Joi vẫn bắt buộc).

## MINOR
2. `env/dojisit/` chỉ có `.env.development`, thiếu `.env.production` (vite.config.ts:41-47 chọn theo mode). Build prod cho dojisit sẽ lỗi `loaded.error`. Chỉ cần thêm nếu có build dojisit.
3. `VITE_URL_PDF_WORKER_FILE` là placeholder (đã có TODO trong file) và `VITE_TENANT/GRAPH_APP_ID/LOGO_*` đang trỏ 1work.sharepoint.com; cần xác nhận với Doji trước khi dùng thật.

## NIT
4. `02.apps/01.main/package.json:49` `serve:dojisit` dùng `--mount-path=eofficev3` khác các script khác (eofficev4); khớp backend-core/backend-rfa script `dojisit` (eofficev3), nên đúng ý. Ghi chú để người sau không "sửa nhầm".
5. `01.libs/01.rfa/src/pages/02.todo/01.RFATodoList.tsx` (không bị sửa) Doji cũng có `format: colConfig.format`; bản v4 hiện truyền `format: colValues.x.format` ở nhiều cột. Không thuộc diff, chỉ lưu ý nếu cần parity định dạng ngày ở Todo.

## Đã đọc, ổn
- `ClientLogo.tsx`: import `defaultLogo2` tồn tại (`@ngo/core/src/components/sidebar/icons`, icons.tsx:386, có cả ở frontend-core nguồn). `AppSettingCode.LOGO_APP_CUSTOM_HTML_ENABLED` đã khai báo (prepare-settings.ts:1369, cả frontend-core), `getSettingAsBoolean` tồn tại. XSS: `DOMPurify.sanitize` được dùng (DOMPurify đã import sẵn dòng 12, giống Doji gốc), an toàn. Cờ tắt (mặc định): `customLogoEnabled` falsy -> khối logo không render, `!customLogoEnabled && quickLink...` giữ nguyên hành vi v3.0.1. Cờ bật: thay quick link bằng logo, khớp Doji (Doji luôn hiện logo; bản port đặt sau cờ, đúng thiết kế). `{...props}` đặt sau `customLogoEnabled` cho phép override từ ngoài, chấp nhận được.
- `RFANewComment.tsx`: `Comment` (core Comment.tsx:24) có prop `setLoading?: Dispatch<SetStateAction<boolean>>`, truyền qua context tới Input.tsx (setLoading(true/false) quanh onSave). `setLoading` là setter của `useState` cùng file (dòng 37), ổn định nên không cần thêm vào deps `useMemo` (và setter không cần deps). Khớp commit Doji a6aa15016a. Lưu ý hành vi: khi `loading` true thì thay Comment bằng Skeleton (dòng 334), nghĩa là Input bị unmount trong lúc gửi; hành vi y Doji nên giữ.
- `01.RFAList.tsx:716` `colConfig?.formatDate ?? colConfig?.format`: `PrimitiveColumnConfig.format?: string` có thật (listing-config.ts:56), tsc không lỗi; ưu tiên `formatDate` nên cấu hình v3.0.1 không đổi; chỉ thêm fallback cho `format` của Doji.
- `07.search/01.SearchList.tsx`: thêm `formatDate` vào `ColumnValue` (dòng 86), `getColumnValues` (337), render cột phụ (856, `dayjs` đã import, tsc sạch). Cột không có `formatDate/format` -> nhánh không chạy, hành vi cũ. Lưu ý nhỏ: nhánh mới đứng trước kiểm tra object nên giá trị `{value}` kèm format sẽ qua dayjs; chấp nhận được (Doji gốc dòng 635 làm tương tự trên `get(record,c)`). Không tác động xuất Excel (getDataRowExcel không đổi; Doji gốc cũng không).
- `package.json:15` script `dojisit` đúng cú pháp, khớp pattern `feconsit`.

## tsc
- `npx tsc --noEmit -p 02.apps/01.main/tsconfig.json` crash nội bộ của TypeScript 5.3.2 ("Debug Failure" trong getConstructorDefinedThisAssignmentTypes) do allowJs quét toàn dự án, không phải lỗi mã.
- Cách thay thế: tsconfig tạm ngoài repo (extends root, allowJs=false, alias @rfa/@core, chỉ 4 file đã sửa + phụ thuộc): 883 lỗi toàn chương trình (nhiễu do cấu hình/alias không đầy đủ, ví dụ `socketIO` trên CtxData, implicit any), KHÔNG có lỗi nào tại dòng đã sửa (RFANewComment: 0; ClientLogo: 0; RFAList: 174, 1781-1797, 2557 đều ở code không sửa; SearchList: 238, 1011, 1016, 1403 đều ở code không sửa). Kết luận: không phát hiện lỗi kiểu do thay đổi, mức tin cậy trung bình (tsc không chạy được với cấu hình gốc).
