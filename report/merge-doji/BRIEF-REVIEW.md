# Brief rà soát code merge (CHỈ ĐỌC, KHÔNG SỬA)

Bối cảnh: đã port tùy biến Doji (`D:/temp7/ngo-backend`, `D:/temp7/ngo-frontend`, nhánh deploy/doji) lên nền v3.0.1 ở `D:/temp7/v4/*`. Mọi thay đổi nằm ở working tree chưa commit (xem `git status`/`git diff` trong repo được giao). Tài liệu: `d:/project_ai/merge-code/BAO-CAO-MERGE-DOJI-V3.0.1.md`, `report/merge-doji/*.md`, `report/merge-doji/ledger/*.md`. Excel quyết định xung đột: `d:/project_ai/merge-code/BANG-101-DIEM-CONFLICT-DOJI.xlsx` (openpyxl; STT, ..., K Xác nhận, L Ghi chú; "v4"/"v3" = lấy v3.0.1).

Việc của bạn: rà soát diff của repo được giao, tìm lỗi thật:
1. Lỗi cú pháp/kiểu TypeScript: import thiếu/thừa, tên biến/hàm sai, thiếu tham số, kiểu không khớp chữ ký hàm (đối chiếu định nghĩa thật), mảng deps hook thiếu. Nếu repo đã có node_modules, chạy `npx tsc --noEmit -p <tsconfig>` và CHỈ báo lỗi nằm ở file đã sửa (dùng `git diff --name-only`); lỗi có sẵn ở file không sửa thì bỏ qua. Không chạy lệnh ghi file (build ra dist, yarn install, git checkout/stash/reset/commit).
2. Lỗi logic: so với commit Doji gốc (đọc `git show`), có sai khác hành vi không; cờ AppSetting mặc định tắt có thật sự giữ nguyên hành vi v3.0.1 không (đọc kỹ nhánh cờ tắt).
3. Rủi ro: quên nhánh null, đổi chữ ký ảnh hưởng nơi gọi khác (grep mọi nơi gọi), đổi entity/index, bảo mật (endpoint thiếu quyền), regress cho khách khác.
4. Tính nhất quán: tên cờ/enum khớp ở FE-BE, đã khai báo AppSettingCode chưa, i18n key có tồn tại không.
Phân loại mỗi phát hiện: BLOCKER (không compile/crash/sai chức năng), MAJOR, MINOR, NIT; kèm file:dòng, mô tả, cách sửa đề xuất. Chỉ báo điều đã kiểm chứng bằng đọc code/tsc; không đoán. Nếu không có lỗi ở một file, ghi "đã đọc, ổn".
Kết quả: ghi `d:/project_ai/merge-code/report/merge-doji/review-<tên>.md` rồi trả lời cuối ≤10 dòng (số phát hiện theo mức + 3 điều quan trọng nhất).
