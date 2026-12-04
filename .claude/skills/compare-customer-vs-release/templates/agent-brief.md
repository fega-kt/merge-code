# Brief mẫu cho agent đọc sâu (điền các chỗ {{...}} rồi gửi)

Nhiệm vụ: ĐỌC code và so sánh CHỨC NĂNG giữa bản khách hàng ({{CUSTOMER_LABEL}}) và bản chuẩn mới ({{RELEASE_LABEL}}) để chỉ ra logic nào được THÊM, BỎ hay THAY ĐỔI, cho nhóm "{{NHÓM CHỨC NĂNG}}". Chỉ ĐỌC, không sửa, commit hay xoá gì trong các bản clone.

## Bối cảnh

- Hệ thống: {{MÔ TẢ NGẮN, vd NestJS + MikroORM/MongoDB, React}}.
- Bản khách hàng: {{ĐƯỜNG DẪN CÁC REPO}}, branch {{BRANCH}}.
- Bản chuẩn mới: {{ĐƯỜNG DẪN CÁC REPO}}, branch {{BRANCH}}.
- Hai bên KHÔNG có lịch sử git chung. Mốc khách tách khỏi bản chung: {{FORK_DATE}}; từ đó nhánh khách có khoảng {{N}} commit ở phần này.
- Đây là báo cáo THEO CHỨC NĂNG NGHIỆP VỤ (người dùng thấy gì, hệ thống xử lý ra sao), không phải theo file.

## Đã có báo cáo riêng (KHÔNG làm lại, chỉ nhắc ngắn khi cần)

{{DANH SÁCH PHẦN ĐÃ CÓ, kèm đường dẫn báo cáo để agent đọc tránh lặp}}

## Phạm vi của bạn

{{DANH SÁCH CHỨC NĂNG, thư mục và file ở cả hai bên}}

## Cách làm

- So cặp file bằng: `git diff --no-index -w --ignore-cr-at-eol --ignore-blank-lines <fileKhách> <fileMới>` để bỏ nhiễu format và CRLF.
- Diff thô và danh sách có sẵn: `{{OUT}}\diffs`, `{{OUT}}\slices\<repo>.csv`, `{{OUT}}\files.csv`. Các file này có nhiễu khoảng trắng và ghép file có thể sai, nên tự xác nhận cặp file trước khi kết luận.
- Đọc LOGIC THẬT (điều kiện, trạng thái trước và sau, dữ liệu ghi, quyền, mail, cờ cấu hình), không chỉ tên hàm. Kèm trích đoạn code ngắn cho khác biệt quan trọng.
- Phân loại mỗi chức năng: **THÊM ở bản mới**, **BỎ ở bản mới**, **ĐỔI logic**, **KHÔNG ĐỔI** (gom một dòng).
- Gắn nhãn nguồn: **[{{TÊN KHÁCH}}]** nếu có trong commit của nhánh khách từ {{FORK_DATE}} (nêu hash và mã task, dùng `git -C <repo> log --since={{FORK_DATE}} --format="%h %ad %s" --date=short -- <path>` rồi `git show <hash>`), **[{{TÊN BẢN MỚI}}]** nếu bản mới làm thêm hoặc viết lại, **[?]** nếu không xác định được (nói rõ vì sao).
- Không bịa. Chỗ không chắc ghi "chưa chắc" và nói vì sao. Chưa chạy code, kết luận hành vi là suy ra từ đọc mã.
- KHÔNG dán secret, mật khẩu, khoá vào báo cáo; chỉ nêu vị trí file:dòng.

## Đầu ra

Ghi MỘT file markdown tiếng Việt tại `{{ĐƯỜNG DẪN FILE}}`. Cấu trúc:

1. `## {{TÊN NHÓM}}`
2. `### Tóm tắt` (5-10 gạch đầu dòng: thêm, bỏ, đổi quan trọng nhất, có nhãn)
3. `### Bảng chức năng` (cột: Chức năng | Trạng thái | Bản khách làm gì | Bản mới làm gì | Nhãn | Hệ quả khi merge)
4. `### Chi tiết các chức năng đổi logic` (mỗi chức năng một đoạn, có trích code ngắn)
5. `### Chỉ có ở bản khách (có thể mất khi merge)`
6. `### Chỉ có ở bản mới`
7. `### Chưa chắc / chưa đọc`

Tin nhắn cuối của bạn: chỉ gồm đường dẫn file đã ghi và 5 dòng headline. Không dán lại nội dung báo cáo.
