# Khung báo cáo tổng hợp và đánh giá rủi ro

## A. Báo cáo chức năng (một file, ví dụ `features.md`)

```
# So sánh chức năng {{APP}}: {{CUSTOMER_LABEL}} với {{RELEASE_LABEL}}

## Đọc báo cáo này thế nào
- Ai viết, đối chiếu commit nào, chưa chạy thử, chưa có dev xác nhận.
- Nhãn [KHÁCH] / [BẢN MỚI] / [?]; trạng thái THÊM / BỎ / ĐỔI / KHÔNG ĐỔI.
- Bảng branch và commit từng repo (lấy từ lệnh `check`), ngày chạy.

## Kết luận chung            (5-8 gạch đầu dòng; câu trả lời trực tiếp cho "khách sửa gì, bản mới đổi gì")
## Bảng tổng hợp chức năng
### THÊM ở bản mới           (nhóm | chức năng)
### BỎ ở bản mới             (mục | ghi chú | nhãn)  -> chính là danh sách có thể mất khi merge
### ĐỔI logic                (chức năng | bản khách | bản mới)
### KHÔNG ĐỔI logic
## Lỗi và nghi vấn của bản mới cần dev xác nhận
## Lỗi bảo mật cần xử lý
## Câu hỏi cần hỏi người nắm khách hàng
## Đính chính                (các mâu thuẫn giữa agent đã đối chiếu và sửa)

# Chi tiết theo nhóm chức năng
(nối nguyên các file của agent, mỗi file ngăn bằng ---)
```

Quy tắc khi gộp:
- Phần tổng quan do người gộp viết, không chép lại tóm tắt của agent; mỗi dòng trong "BỎ ở bản mới" phải truy được về một file agent.
- Khi hai agent nói khác nhau về cùng một điều, kiểm lại bằng code hoặc git rồi ghi vào "Đính chính".
- Không đưa secret vào file.

## B. Bảng "cần port" (nằm trong báo cáo hoặc file riêng)

| # | Mục | Mô tả | Nguồn (hash, task) |
|---|---|---|---|

Chỉ liệt kê mục có bằng chứng là commit của nhánh khách từ mốc tách; mục chưa xác nhận là của khách để vào nhóm "chưa xác nhận, cần hỏi khách".

## C. Đánh giá rủi ro (file riêng, ví dụ `risk-assessment.md`)

Mở đầu: nói rõ mức độ là đánh giá của AI, chưa chạy thử. Định nghĩa mức:
- **Cao**: có thể mất hoặc hỏng dữ liệu, chặn vận hành, lộ bảo mật, hoặc chắc chắn xảy ra khi merge.
- **Trung bình**: sai hành vi nhìn thấy được nhưng có đường vòng, hoặc chưa chắc xảy ra.
- **Thấp**: chênh lệch nhỏ, không ảnh hưởng nghiệp vụ chính.

Bảng rủi ro: `# | Rủi ro | Mức | Chắc chắn? (Chắc / Suy luận / Nghi vấn) | Tác động | Khuyến nghị`

Nhóm rủi ro luôn kiểm tra:
1. Dữ liệu không tương thích (đổi tên collection hoặc field, đổi kiểu quan hệ, thiếu script migrate).
2. Trộn frontend và backend khác thế hệ (route, payload, validation).
3. Mất tính năng riêng của khách.
4. Cấu hình thiếu thì hỏng im lặng (app setting chưa seed, biến môi trường, lịch làm việc, exchange hàng đợi).
5. Bảo mật (log mật khẩu, endpoint thiếu phân quyền, public, tắt TLS, khoá hard-code, rò rỉ qua cache).
6. Phân quyền và menu đổi.
7. Xác thực và phiên đổi.
8. Lỗi logic nghi vấn của bản mới.
9. Hành vi dữ liệu và hiển thị đổi (sort, sinh mã, ghi đè tệp, đếm).
10. Job nền và thông báo.
11. Build và phụ thuộc (phiên bản package, import đổi).
12. Triển khai (entry point, cổng, container).

Cuối file thêm:
- **Rủi ro của chính báo cáo** (chưa chạy thử, nhánh khách còn đang phát triển, ghép file sai, file lớn chưa đọc, phần chưa đối chiếu được).
- **Việc nên làm trước khi merge** (chốt chiến lược, kiểm kê dữ liệu, xác nhận danh sách port với khách, sửa bảo mật, checklist cấu hình, xác nhận nghi vấn, test hồi quy trên staging, triển khai đồng bộ).
