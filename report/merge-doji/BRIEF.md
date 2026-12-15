# Brief chung cho agent merge Doji -> v3.0.1

Mục tiêu: đưa toàn bộ tùy biến của Doji (`deploy/doji`) lên nền v3.0.1 (7 repo trong `D:/temp7/v4`, nhánh làm việc `merge/doji` tạo từ `v3.0.1`; nếu repo chưa có nhánh thì tạo bằng `git checkout -B merge/doji refs/remotes/origin/v3.0.1` hoặc từ tag/nhánh v3.0.1 tương ứng).
Nguồn Doji: `D:/temp7/ngo-backend`, `D:/temp7/ngo-frontend` (branch `deploy/doji`). Commit Doji tự thêm = `git log --no-merges v3/main..deploy/doji` (BE 142 commit, FE 170 commit; merge-base v35). Đọc diff thật (`git show`), không dựa mô tả.

Phạm vi: CHỈ core + rfa (+ admin/settings phía FE). Bỏ qua: am, dms, tvtl, dataroom, intranet, xe/car/driver, phòng họp/meeting room, SharePoint-only.

Quy tắc:
1. Tùy biến Doji KHÔNG xung đột với v3.0.1 (v3.0.1 không có hoặc không đụng vào chỗ đó): port lên v3.0.1.
2. Chỗ xung đột (cùng chức năng, khác logic): theo `d:/project_ai/merge-code/BANG-101-DIEM-CONFLICT-DOJI.xlsx` (đọc bằng openpyxl; cột: STT, Vùng, ID, Tính năng, Doji, v3, Chiến lược, Cách làm, Câu hỏi PM, Rủi ro, Xác nhận, Ghi chú; Ghi chú "v4"/"v3" = lấy v3.0.1 nguyên trạng, KHÔNG port; "bỏ" = bỏ qua; "giữ cả 2"/"thêm cờ"/"gốp" = làm theo cột Cách làm, dùng AppSetting flag mặc định tắt). v3.0.1 luôn thắng khi chưa có chỉ định ngược.
3. Dòng "check với pm" (STT 22, 36, 57, 74, 76): KHÔNG làm, ghi vào báo cáo.
4. Đã port xong, đừng làm lại: STT 9 (sortByJobLevel), 47 (PEOPLEPICKER_LIMIT_BY_PNL_ENABLED), 50 (RELATED_ITEM_LOCK_AUTO_CREATE_ENABLED), 66 (LOGO_APP_CUSTOM_HTML_ENABLED). Xem `git log` nhánh `merge/doji` để biết.
5. Không push, không sửa file Excel, không sửa repo Doji. Commit local trên `merge/doji`, 1 commit/nhóm thay đổi nhỏ, message tiếng Anh, thêm dòng cuối: `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`.
6. Tùy biến mới mà v3.0.1 không có: nếu nhỏ và an toàn thì port nguyên; nếu đụng hành vi chung của v3.0.1 thì thêm AppSetting flag (thêm vào enum `AppSettingCode` ở frontend-core `src/contexts/prepare/prepare-settings.ts` nếu là FE), mặc định tắt. Không bịa URL, secret, id.
7. Không có node_modules; không cần build. Cố gắng giữ code đúng kiểu/import. Chỉ sửa trong repo được giao; nếu cần sửa repo khác thì KHÔNG sửa, ghi vào mục "Cần repo khác" của báo cáo (agent khác đang sửa song song).
8. Không động vào thay đổi hiện có của người khác (working tree phải sạch trước khi bắt đầu; nếu không, dừng và báo).
9. Việc cuối: ghi báo cáo `d:/project_ai/merge-code/report/merge-doji/<tên-agent>.md` với bảng mỗi commit/nhóm Doji: SHA Doji, mô tả ngắn, quyết định (Đã port + SHA mới / Bỏ vì v3.0.1 thắng (STT n) / Ngoài phạm vi / Chờ PM / Cần quyết định + lý do), và mục "Cần repo khác". Trả lời cuối: tóm tắt 10 dòng.
