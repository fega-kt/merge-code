# fe4-result (FE Doji ngo-frontend, 34 commit)

Nền v3.0.1 = `D:/temp7/v4/frontend-core` (src/...), `D:/temp7/v4/frontend-rfa`, `D:/temp7/v4/frontend-admin` (home). Dòng Excel liên quan: STT 42 (NumberField/CalculatorField, NEN, "v4" = lấy v3.0.1) và STT 43 (Bảng JSON Footer, NEN, "v4"). Không có dòng Excel cho RFAList/SearchList date format và Home Option2 onClick.

| SHA | Ticket/tiêu đề | Trạng thái | Chứng cứ / STT / việc cần làm |
|---|---|---|---|
| 3202c7831e | bug 111386 (Home Option2: onClick thay getElementById) | CAN-PORT | Phần Grid (flag HOME_OPTION2_GRID_ENABLED) đã có onClick ở working tree `frontend-admin/01.libs/04.home/.../ContentOption2Grid.tsx:98-102`. Nhưng nhánh Legacy (cờ tắt) `ContentOption2.tsx:22-24,72` vẫn dùng getElementById/.onclick (lỗi race, click vào padding không chạy). Việc: sửa Legacy giống Doji (xóa handleClick+useEffect, bỏ `id={item?.NAVIGATE}`, thêm `onClick={() => window.open(item.NAVIGATE,'_self')}` lên div card). Không cần cờ (sửa lỗi). Không phụ thuộc. |
| 680f3c1196 | Lỗi giao diện form số thập phân (Calculator: `.replace(/,/g,'.')`, + reformat quote) | NHIEU-COMMIT | Bị fd7e415e17 ghi đè (thay bằng formatDecimalNumber). Xét ở fd7e415e17 (XUNG-DOT STT 42). |
| 61222d4c7b | Task 112114: cấu hình `precision` cho Number | CO-SAN | v3.0.1 đã có `precision`: `frontend-core/src/components/form-generator/field-config/number-field.ts:9`, `fields/Number.tsx:109,111-113`, `fields/json/layouts/Footer.tsx:34`. Khác cách format (v3 theo `language`): thuộc STT 42/43 (lấy v3). |
| e9ea0df173 | format footer bằng precision | NHIEU-COMMIT | Bị bd41f1ad1b rồi fd7e415e17 ghi đè Footer.tsx. Xét ở fd7e415e17 (STT 43). |
| 5e25f10b58 | add file PLAN (.plans/PLAN-112114.md) | NGOAI-PHAM-VI | Tài liệu kế hoạch. |
| bd41f1ad1b | Task 112114: formatNumber toFixed trong Number/Footer/NativeFooter | NHIEU-COMMIT | Number.tsx bị 2fe8d0ecaa, a67fc95851, fd7e415e17, 4bf9b1313e, e347ff29a3 sửa tiếp: xét ở e347ff29a3. Footer/NativeFooter xét ở fd7e415e17. |
| 2fe8d0ecaa | fix chặn nhập số lần đầu (`input !== ''`) | NHIEU-COMMIT | Number.tsx xét ở e347ff29a3 (XUNG-DOT STT 42). |
| 980199077e | update domain api Doji SIT (env.production) | NGOAI-PHAM-VI | Env/build/deploy. |
| a67fc95851 | bug 113901 (formatNumber n null) | NHIEU-COMMIT | Hàm formatNumber này bị thay/xóa ở fd7e415e17 rồi 4bf9b1313e; xét ở e347ff29a3. |
| 8996e03b5c | Task 113900: trường Thời gian ở RFAList + SearchList (cột `format` dayjs) | CAN-PORT | v3.0.1 đã có tính năng nhưng KHÁC TÊN KHÓA cấu hình cột: v3 dùng `formatDate`, Doji dùng `format`. RFAList: v3 `frontend-rfa/01.libs/01.rfa/src/pages/01.rfa/02.rfa-listing/01.RFAList.tsx:137,716,1769-1775`; SearchList: working tree đã có `formatDate` ở `07.search/01.SearchList.tsx:86,337,856` (DA-PORT). Việc: để cột cấu hình Doji (key `format`) còn chạy, ở `colValues` của cả 2 file đọc `formatDate: colConfig?.formatDate ?? colConfig?.format` (hoặc migrate config cột Doji đổi key `format` -> `formatDate`; chọn 1, ưu tiên alias không cần migrate). Không cần cờ AppSetting. Không có dòng Excel. Hỏi PM/dev: config Doji hiện dùng key `format`? |
| fd7e415e17 | Doji RFA - format số tiền (`formatDecimalNumber`: `.` nghìn `,` thập phân cố định) trong Calculator, Number, Footer, NativeFooter, format-utils | XUNG-DOT | STT 42 (NumberField/CalculatorField) và STT 43 (Bảng JSON Footer): Excel chốt "NEN", ghi chú "v4" = lấy v3.0.1, gỡ `formatDecimalNumber`. v3.0.1: `Calculator.tsx:33` numeral theo locale, `Footer.tsx:31-49`, `NativeFooter.tsx` numeral. Không port. (Lưu ý: hiển thị số tiền Doji sẽ theo locale vi/en của v3, đúng với câu hỏi Excel STT 42.) |
| f47225975a | add review code (azure-pipelines.claude.yml) | NGOAI-PHAM-VI | CI/build. |
| 4bf9b1313e | Doji RFA - Ấn Enter bị mất số (revert phần Number của fd7e415e17) | NHIEU-COMMIT | Xét ở e347ff29a3. |
| e347ff29a3 | Sửa theo comment (Number.tsx readonly) - trạng thái cuối của Number.tsx Doji | XUNG-DOT | STT 42: Excel chốt lấy v3.0.1 `Number.tsx` (numeral theo locale, parser `numeral(v).value()`, nhánh precision theo language: `Number.tsx:32,59,80,104-113`). KHÔNG-CHAC (mức thấp): 2 lỗi Doji sửa (chặn nhập số lần đầu, Enter mất số) sinh từ bản viết lại formatNumber/toFixed của Doji, v3 dùng code numeral gốc nên khả năng không mắc; nên test nhanh nhập số có numeralFormat ở v3. |
| 5dc30f40be | Phiếu giao việc đã giao (AM) | NGOAI-PHAM-VI | AM. Phần core duy nhất `PageContainer.toolbarRightShrinkable` đã có trong working tree `frontend-core/src/components/PageContainer.tsx:20,36,74-79` (chỉ AM dùng). |
| 5e16ae4367 | Sửa theo comment (AM assigned list) | NGOAI-PHAM-VI | AM. |
| 166e2c979a | Sửa theo comment (AM list view) | NGOAI-PHAM-VI | AM. |
| ab904c6790 | view phiếu giao việc do tôi quản lý (AM) | NGOAI-PHAM-VI | AM. |
| 48a27d02bd | Sửa theo comment (AM) | NGOAI-PHAM-VI | AM. |
| 53fd328540 | Task 116965 hoàn thành phiếu cho người giao việc (AM) | NGOAI-PHAM-VI | AM. |
| 66757c3df8 | Task 116764 đếm lượt báo cáo hoàn thành (AM) | NGOAI-PHAM-VI | AM. |
| 2281efdb6e | Task 116764 (AM ReportCompleteDraft4) | NGOAI-PHAM-VI | AM. |
| fe33b1d08b | Task 116764 (AM) | NGOAI-PHAM-VI | AM. |
| 2a0f9a05e4 | Task 116966 tự động hoàn thành khi gửi báo cáo (AM) | NGOAI-PHAM-VI | AM. |
| 18888ee66d | [#117108] (AM setting modal) | NGOAI-PHAM-VI | AM. |
| 38db22f1d0 | [#116766] AM plan từ phiếu giao việc; core: `NotifActionAM.AM_PLAN_CREATED_FROM_ASSIGNMENT`, icon | NGOAI-PHAM-VI | AM. Phần core chỉ là enum/icon thông báo AM (v3.0.1 `frontend-core/src/components/notification/entity/notification-am.ts` chưa có giá trị này). Nếu sau này đưa AM vào thì port kèm. |
| 0fd586265b | Task 117054 cảnh báo phiếu đến/quá hạn (AM) | NGOAI-PHAM-VI | AM. |
| 943b9fff51 | fix UI modal (AM) | NGOAI-PHAM-VI | AM. |
| af31a34e64 | [#117108] chờ BE tự duyệt (AM) | NGOAI-PHAM-VI | AM. |
| e2cb2d671e | [#117153] email + thông báo Rủi ro (AM); core: enum `AM_RISK_ISSUE_CREATED/UPDATED` + icon | NGOAI-PHAM-VI | AM. Phần core chỉ là enum/icon AM (notification-am.ts, notification-icon.tsx); port cùng AM nếu có. |
| caf5b02ca2 | Task 117160 email khi sửa phiếu (AM) | NGOAI-PHAM-VI | AM. |
| 5dc1aee45d | fix icon required (AM) | NGOAI-PHAM-VI | AM. |
| 06b2a0c2f0 | [#117326] (AM activity log) | NGOAI-PHAM-VI | AM. |
| ccc81a4707 | Bug 117328 (AM ReportCompleteApproval4) | NGOAI-PHAM-VI | AM. |

## Danh sách CAN-PORT gom theo repo đích

- `D:/temp7/v4/frontend-admin` (home): `01.libs/04.home/src/pages/protected/03.HomeContentOption2/ContentOption2.tsx` nhánh `HomeContentOption2Legacy`: bỏ `handleClick`+`useEffect`+`id={item?.NAVIGATE}`, thêm `onClick={() => window.open(item.NAVIGATE,'_self')}` trên div card (3202c7831e). Không cờ.
- `D:/temp7/v4/frontend-rfa`: `01.libs/01.rfa/src/pages/01.rfa/02.rfa-listing/01.RFAList.tsx` (dòng ~716) và `01.libs/01.rfa/src/pages/07.search/01.SearchList.tsx` (dòng ~337): `formatDate: colConfig?.formatDate ?? colConfig?.format` để tương thích config cột Doji (8996e03b5c). Không cờ.
