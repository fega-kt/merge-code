# Brief giai đoạn 1: kiểm từng commit Doji (CHỈ ĐỌC, không sửa code)

Mục tiêu: user muốn merge TOÀN BỘ tùy biến của Doji (`deploy/doji`) lên v3.0.1; chỗ xung đột mới theo Excel. Giai đoạn 1 = kiểm từng commit, lập sổ. Giai đoạn 2 (port) làm sau bởi agent khác, KHÔNG làm ở đây.

Nguồn Doji: `D:/temp7/ngo-backend` (BE), `D:/temp7/ngo-frontend` (FE), nhánh `deploy/doji`. Nền: 7 repo `D:/temp7/v4/*` (backend-core, backend-core-lib, backend-core-entity, backend-rfa, frontend-core, frontend-rfa, frontend-admin). Working tree v4 hiện có vài sửa chưa commit của chúng ta (STT 9, 47, 50, 66, idsRelatedItems, preview, setLoading, formatDate, home option2): coi các việc đó là "đã port". Dùng `git -C <repo> show refs/remotes/origin/v3.0.1:<path>` hoặc đọc working tree để xem nền v3.0.1. KHÔNG sửa file v4, KHÔNG sửa repo Doji, KHÔNG commit.

Phạm vi: core + rfa + admin/settings. Ngoài phạm vi: am, dms, tvtl, dataroom, intranet, xe/car/driver, phòng họp/meeting room, SharePoint-only, client khách khác, build/env/deploy.

Excel xung đột: `d:/project_ai/merge-code/BANG-101-DIEM-CONFLICT-DOJI.xlsx` (openpyxl; cột A STT, B Vùng, C ID, D Tính năng, E Doji, F v3, G Chiến lược, H Cách làm, K Xác nhận, L Ghi chú). Ghi chú "v4"/"v3" = lấy v3.0.1 cho phần XUNG ĐỘT đó. "bỏ" = bỏ. "check với pm" = chờ PM. Chú ý: Excel chỉ nói về phần xung đột; nếu commit Doji thêm thứ KHÔNG xung đột trong cùng chức năng thì vẫn phải port.

Việc của bạn: với MỖI commit trong file danh sách được giao (đã ghi sẵn file thay đổi), làm thật (`git show <sha>` đọc diff, rồi tìm code tương ứng ở v3.0.1, grep tên hàm/field/route/key; thư mục v3.0.1 đã đổi tên nhiều, so theo chức năng). Gán đúng 1 trạng thái:
- `CO-SAN`: v3.0.1 đã có tương đương. Phải ghi file:dòng ở v3.0.1 chứng minh.
- `DA-PORT`: đã port trong working tree hiện tại (ghi file).
- `XUNG-DOT`: cùng chức năng, khác logic. Ghi STT Excel + quyết định Excel (v3 / bỏ / theo cờ / gốp / chờ PM). Nếu Excel không có dòng khớp, ghi "KHÔNG CÓ DÒNG EXCEL".
- `NGOAI-PHAM-VI`: ghi lý do (xe, phòng họp, AM, DMS, TVTL, SharePoint, env/build, test, tài liệu...).
- `CAN-PORT`: Doji thêm/sửa thứ v3.0.1 chưa có và không xung đột. Ghi: file Doji, file đích v3.0.1 (repo + đường dẫn), mô tả thay đổi cần làm cụ thể (đủ để agent port làm không cần đọc lại), có cần cờ AppSetting không và vì sao, phụ thuộc commit khác.
- `NHIEU-COMMIT`: commit bị commit sau ghi đè/revert: ghi sha commit sau và xét ở commit cuối.
Chọn CO-SAN chỉ khi đã grep thấy tương đương thật; không đoán. Nếu không chắc, dùng CAN-PORT hoặc ghi "KHONG-CHAC" kèm lý do.

Kết quả: ghi file `d:/project_ai/merge-code/report/merge-doji/ledger/<tên-chunk>-result.md`, bảng markdown: `| SHA | Ticket/tiêu đề | Trạng thái | Chứng cứ / STT / việc cần làm |`, mỗi commit đúng 1 dòng, không bỏ commit nào (số dòng = số commit trong file danh sách). Cuối file có mục "Danh sách CAN-PORT gom theo repo đích" (repo đích, file, việc). Trả lời cuối ≤ 10 dòng: số commit theo từng trạng thái.
