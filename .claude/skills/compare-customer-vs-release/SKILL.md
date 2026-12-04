---
name: compare-customer-vs-release
description: So sánh code của một nhánh khách hàng (vd deploy/doji, v35) với bản chuẩn mới (vd v4, v2.0.16) khi hai bên khác repo hoặc khác cấu trúc (monorepo và nhiều repo tách), rồi viết báo cáo logic thêm, bỏ, đổi, danh sách cần port và đánh giá rủi ro merge. Dùng khi người dùng nhờ diff, so sánh branch khách với bản mới, kiểm tra lệch logic trước khi merge, hoặc làm báo cáo thay đổi theo chức năng. Compare a customer branch against a new release across different repo layouts and write a logic-change and merge-risk report.
---

# So sánh bản khách hàng với bản chuẩn mới

Dùng khi cần biết trước khi merge: bản khách hàng (customer) có gì mà bản chuẩn mới (release) không có, bản mới thêm hoặc đổi logic gì, và rủi ro khi chuyển khách sang bản mới.

Quy trình này rút ra từ lần so sánh Doji `deploy/doji` (v35, monorepo `ngo-backend` và `ngo-frontend`) với v4 `v2.0.16` (7 repo tách). Chỉ ĐỌC code, không sửa, commit hay xoá gì trong các bản clone.

## Nguyên tắc bắt buộc

1. **Hai bên không có lịch sử git chung** (khác repo hoặc khác project) nên không dùng `git diff` giữa hai branch. So theo nội dung file ở đúng commit đang checkout.
2. **Luôn bỏ nhiễu format**: dùng `git diff --no-index -w --ignore-cr-at-eol --ignore-blank-lines <fileA> <fileB>`. Diff thô bị prettier và CRLF làm số dòng lệch phồng lên rất nhiều.
3. **Không tin số liệu ghép file của script** (`files.csv`). Ghép theo đường dẫn khác hoặc theo tên có thể sai (lần trước 28/30 file ở một repo bị xếp nhầm "chỉ có ở một bên"). Agent phải tự xác nhận cặp file trước khi kết luận.
4. **Phân biệt ai thay đổi**: gắn nhãn mọi khác biệt bằng lịch sử git của nhánh khách hàng kể từ mốc tách.
   - **[CUSTOMER]** (ghi tên khách, vd [DOJI]): có trong commit của nhánh khách từ mốc tách. Nêu hash và mã task.
   - **[RELEASE]** (vd [V4]): bản mới làm thêm hoặc viết lại.
   - **[?]**: không xác định được, nói rõ vì sao.
   - Lệnh: `git -C <repo> log --since=<mốc tách> --format="%h %ad %s" --date=short -- <path>` rồi `git show <hash>`.
5. **Đọc logic thật, không chỉ liệt kê tên hàm**: điều kiện, trạng thái trước và sau, dữ liệu ghi, quyền, mail, cờ cấu hình. Kèm trích đoạn code ngắn ở mỗi khác biệt quan trọng.
6. **Không bịa**: chỗ không chắc ghi "chưa chắc" và nói vì sao. Mọi kết luận về hành vi là suy ra từ đọc mã, chưa chạy thử; báo cáo phải nói rõ điều này.
7. **Không dán secret, mật khẩu, khoá vào báo cáo**, chỉ nêu vị trí (file:dòng).
8. **Mức độ rủi ro là đánh giá của AI**, báo cáo phải ghi rõ và cần dev xác nhận.

## Quy trình

### Bước 0. Chuẩn bị cấu hình

Sao chép `config.example.json` ra ngoài thư mục skill và sửa: đường dẫn gốc và danh sách repo mỗi phía, ngày tách (`fork_date`), các module trong phạm vi (`scope_modules`, bỏ trống nếu muốn gán hết), thư mục ghi kết quả (`out`). Hỏi người dùng nếu chưa biết ngày tách hoặc phạm vi.

### Bước 1. Kiểm tra branch và commit, báo cho người dùng

```
python .claude/skills/compare-customer-vs-release/scripts/diff_versions.py check --config <cfg>
```

In bảng repo, branch, commit mới nhất, số commit từ mốc tách. **Trình bảng này cho người dùng** và nói rõ đang so branch nào với branch nào. Nếu bản clone chưa có, hỏi trước khi clone (cần PAT, dùng header xác thực `http.extraHeader`, không ghi PAT vào URL hay remote).

### Bước 2. Diff nội dung và cắt theo repo

```
python .../diff_versions.py diff  --config <cfg> [--only <chuỗi>]
python .../diff_versions.py slice --config <cfg>
```

Sinh `summary.md`, `files.csv`, `diffs/` và `slices/<repo>.csv`. Đọc nhanh `summary.md` và các trạng thái; nếu số `only-*` quá lớn thì kiểm tra cấu hình `container_dirs` và `scope_modules` trước khi tiếp tục.

### Bước 3. Giao agent đọc sâu, chạy song song

Chia theo **nhóm chức năng**, không theo file. Gợi ý nhóm (điều chỉnh theo ứng dụng): luồng xử lý nghiệp vụ chính, tính người duyệt hoặc người xử lý, ký số, phiếu và dữ liệu lõi, thiết lập và cấu hình, việc cần xử lý, báo cáo, thông báo, nghiệp vụ mở rộng, jobs nền và email, lõi backend, lõi frontend.

- Mỗi agent dùng `templates/agent-brief.md` (điền các chỗ `{{...}}`), ghi **một file markdown riêng** vào thư mục tạm, và trả về chỉ đường dẫn kèm 5 dòng headline.
- Gửi tất cả agent trong **một lần gọi** để chạy song song.
- Nếu agent dừng vì hết hạn mức, nhắn tiếp cho agent đó bằng `SendMessage` để chạy tiếp, không tạo agent mới.
- Với phần đã có báo cáo trước, dặn agent không làm lại và chỉ nhắc ngắn.

### Bước 4. Đối chiếu và gộp

1. Đọc headline của từng agent, **tìm mâu thuẫn** giữa các agent (số liệu, hành vi, ai thay đổi) và kiểm lại bằng code hoặc git trước khi gộp. Ghi các điều chỉnh vào mục "Đính chính".
2. Kiểm tra các file con không lộ secret (quét nhanh theo mẫu khoá, mật khẩu, GUID).
3. Gộp theo `templates/report.md`: phần tổng quan do mình viết (kết luận, bảng THÊM, BỎ, ĐỔI, KHÔNG ĐỔI, nghi vấn, bảo mật, câu hỏi cho khách) rồi nối các file agent làm phần chi tiết.
4. Ghi vào thư mục báo cáo của dự án, trả cho người dùng đường dẫn đầy đủ.

### Bước 5. Đánh giá rủi ro

Viết file riêng theo mục "Đánh giá rủi ro" trong `templates/report.md`: mỗi rủi ro có mức (Cao, Trung bình, Thấp), cột "Chắc chắn?" (Chắc, Suy luận, Nghi vấn), tác động, khuyến nghị; thêm rủi ro của chính báo cáo và danh sách việc nên làm trước khi merge.

## Bẫy đã gặp

- Số commit trong `check` đếm cả repo, không giới hạn theo đường dẫn ứng dụng. Muốn số commit của riêng một ứng dụng thì chạy `git rev-list --count --since=... HEAD -- <path>`.
- Nhóm file "chỉ có ở customer" thường là module khách có mà bản mới không có (không phải lệch logic); loại khỏi phạm vi bằng `scope_modules` và nói rõ trong báo cáo.
- Cùng một chức năng có thể nằm ở hai repo của bản mới và hai bản đã lệch nhau; yêu cầu agent so cả hai.
- Cờ cấu hình (app setting) vẫn được khai báo nhưng không còn code đọc: liệt kê riêng, vì bật cờ không có tác dụng.
- Cấu hình chuyển từ hằng số cứng sang app setting nhưng không seed: chức năng hỏng im lặng, đưa vào checklist cấu hình.
- File config JSON ghi bằng PowerShell 5.1 có BOM; script đã chấp nhận, nhưng nên ghi bằng công cụ Write.
- Nhánh khách hàng vẫn đang được phát triển nên báo cáo lệch dần; ghi rõ commit và ngày của từng repo ở đầu báo cáo.
