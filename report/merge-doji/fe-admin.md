# fe-admin: merge Doji -> v3.0.1 (D:/temp7/v4/frontend-admin)

Nhánh `merge/doji` tạo từ `v3.0.1`. Theo chỉ đạo mới: KHÔNG commit, thay đổi nằm ở working tree (chưa commit). Cột "Kết quả" ghi "đã sửa file X".

Ghi chú cấu trúc: Doji để Cài đặt/Admin trong `ngo-frontend/01.libs/01.rfa/src/pages/06.setting/*`; v3.0.1 đã chuyển sang `frontend-admin/01.libs/07.admin/src/pages/public/06.setting/*` (viết lại gần như toàn bộ). Phần lớn dòng Excel vùng FE Settings/Admin (STT 89-101) có Ghi chú "v4" nên lấy v3.0.1 nguyên trạng, không port.

## Bảng commit / nhóm Doji

| SHA Doji | Mô tả | Quyết định / Kết quả |
|---|---|---|
| 9d79c5aa9b, f74e8c2710, d7123ad5a4, 7ef75c32f1, 5990a43d79, bfa23567fb, eb04091ca0 | Org-chart (RFA): cập nhật phòng ban cha, DepartmentInfoModal mới, fix tải cây, lấy sai user | Bỏ vì v3.0.1 thắng (STT 89, 90, "v4"). v3.0.1 có `07.admin/.../01.org-chart/02.DepartmentInfoModal.tsx` riêng |
| 15f6c58d0e | Fix import excel phòng ban (OrgChartImportExcel) | Bỏ vì v3.0.1 thắng (STT 91, "v4"; dùng `03.ImportExcelDepartmentModal`) |
| 670a2fddc4, c1e8368e43, 8d913746c7, bfb9dccc23 (Ticket 92488) | Thêm nhanh người dùng ở màn Cơ cấu tổ chức | Không cần port: v3.0.1 đã có (`DepartmentInfoModal.tsx` dòng ~1027 gọi `userDetailRef.show(undefined, curDepartment)`). Phần user draft/`syncStatus` thuộc STT 93 "v4" -> bỏ |
| 8b0267e827, a374eabd0c, d71f3b6e85 (Ticket 91366) | Import/export excel user, cột Job level, Allow Manage Signature | Bỏ vì v3.0.1 thắng (STT 93 "v4"). v3.0.1 có `07.ImportExcelUserModal.tsx` đã có jobLevel. Chưa kiểm cột export `allowManageSignature` ở UserList v3.0.1 (rủi ro nhỏ, xem mục Cần quyết định) |
| (GroupDetail, 05f0a95967) | Group detail; chọn toàn bộ user trong group thay vì chọn group (PeoplePicker) | GroupDetail: bỏ (STT 92 "v4"). PeoplePicker + enum `prepare-settings.ts`: Cần repo khác (frontend-core) |
| CreateSignatureAccountModal (CMC) | Modal tạo tài khoản ký số | Bỏ vì v3.0.1 thắng (STT 93, 58 "v4": Doji không dùng ký số) |
| 97b7fcb391 | Bug 101552: danh sách tham chiếu dữ liệu (20.reference-data) | Ngoài repo này: thuộc frontend-rfa, Cần repo khác |
| (Mẫu văn bản, E-Form, Workflow settings, Ca làm việc, Mẫu email, Handover, Loại yêu cầu, Sidebar) | STT 94-101 | Bỏ vì v3.0.1 thắng ("v4"), và phần lớn nằm ở frontend-rfa/BE (migration dữ liệu) |
| 6c0a700c10, e6f479a712, 52b51a4806, b4ccd4368d, 4d7ce9dccd, 371b12c6af, e0a99d2e2a (Task 103336, Bug 104014) | Trang chủ D-Office Option2: thẻ 2 cột, badge số lượng (gọi `CAT[].URL`, `FIELDCOUNT`), link phòng họp/xe | Đã port sau cờ: đã sửa `04.home/.../03.HomeContentOption2/ContentOption2.tsx` (bọc: cờ tắt = bản v3.0.1 cũ), thêm `ContentOption2Grid.tsx` (bản Doji), thêm `AppSettingCodeAdmin.HOME_OPTION2_GRID_ENABLED` vào `04.home/src/commons/misc/const.ts`. Phần "link phòng họp/xe" chỉ là dữ liệu cấu hình AppSetting HOME (CAT), không có code riêng; ngoài phạm vi |
| 7397c7f7b5, 3202c7831e (Bug 110805, 111386) | Home Option2: overflow khi thêm phân hệ, đổi sang `onClick` trực tiếp thay `getElementById` | Đã port trong `ContentOption2Grid.tsx` (nằm sau cờ). Bản legacy giữ nguyên v3.0.1 |
| 47a8a1376c, eb4d1f47bc, 5449cb39f0, 722a1644c4, a483b5a8aa | Home: update home, fix responsive | Phần ContentOption2 gộp trong mục trên; các thay đổi còn lại bị v3.0.1 ghi đè (không có diff khác trong `01.libs/04.home` ngoài ContentOption2 giữa v3/main và deploy/doji). Không port thêm |
| 883b0c46ac, cca9742e52, dedc45757c, 1cbc134faa, ff57944cf9, 19134fa843, f30d9ce5cb | `prepare-settings.ts` (core): setting mới | Ngoài repo (frontend-core) |
| 775f9d690d, 92173887cd, 5cb6bdc999, 892a446c50, 7b4e2bed95 | RFA (hạn xử lý, API quy trình, recall, chuyển bước) | Ngoài repo (frontend-rfa) |

Header/Sidebar/AssignmentDetail/... trong diff `v3/main..deploy/doji` thuộc tvtl/assignment/dms/am: ngoài phạm vi.

## Dòng Excel vùng FE Settings/Admin (STT 89-101)
Tất cả "đã chốt", Ghi chú "v4": v3.0.1 nguyên trạng, không có thay đổi FE ở frontend-admin. Dòng "check với pm" (22, 36, 57, 74, 76): không làm.

## Cần quyết định
- Home Option2: đã port sau cờ `HOME_OPTION2_GRID_ENABLED` (mặc định tắt). Doji cần seed AppSetting này = true. Lưu ý bản Grid gọi axios POST tới `CAT[].URL` kèm header `fx-authorization` (đúng như Doji).
- Cột export `allowManageSignature`/`Job level` ở `05.users/01.UserList.tsx` v3.0.1: chưa xác minh; Excel STT 93 chốt lấy v3.0.1.

## Cần repo khác
- frontend-core: nếu muốn cờ ở enum `AppSettingCode` thay vì `AppSettingCodeAdmin` (hiện cờ home đặt ở `AppSettingCodeAdmin` trong frontend-admin). PeoplePicker "chọn toàn bộ user trong group" (05f0a95967) và các setting thêm vào `prepare-settings.ts` của Doji.
- frontend-rfa: Bug 101552 (reference-data list), route redirect `/rfa/setting/org-chart` (STT 89 đã chốt v4 nên không bắt buộc).
- DB/seed: AppSetting `HOME_OPTION2_GRID_ENABLED`.

## Trạng thái working tree (chưa commit)
- M `01.libs/04.home/src/commons/misc/const.ts`
- M `01.libs/04.home/src/pages/protected/03.HomeContentOption2/ContentOption2.tsx`
- ?? `01.libs/04.home/src/pages/protected/03.HomeContentOption2/ContentOption2Grid.tsx`
