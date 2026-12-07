# Kế hoạch rà soát Doji (`deploy/doji`) và bản mới (`v3.0.0`)

> Phạm vi: chỉ làm phần rà soát và liệt kê. **Chưa gồm việc giải conflict** (chọn cách xử lý từng điểm).
> Nhân lực: 1 người + AI. Số ngày là ước lượng thô, chưa đo.
> Liên quan: `KE-HOACH-THUC-TIEN.md` (mục 2A là kế hoạch merge Doji, file này là phần chi tiết cho bước D1).

## 1. Yêu cầu

1. Tính năng nào cập nhật lên bản mới thì rà soát và test lại, kiểm có ảnh hưởng chức năng khác không.
2. Liệt kê các tính năng bị conflict.
3. Với mỗi conflict: Doji đang xử lý thế nào, bản mới đang xử lý thế nào.
4. Với tính năng bản mới có mà Doji không có: có bật tắt được không.
5. Nếu không bật tắt được: khi đưa vào thì ảnh hưởng thế nào.
6. Ước lượng thời gian, không tính phần giải conflict.

## 2. Các bước

### B1. Chuẩn bị (1 ngày)
- Chốt hai phía so sánh: Doji = `deploy/doji`, bản mới = `v3.0.0`.
- Lấy config prod của Doji để biết tính năng nào Doji đang bật hay tắt.
- Đo lại bảng 611 mục với `v3.0.0`, vì số cũ (`FEATURES-V35-VS-V4.md`) đo với `v2.0.16`.
- Gom các mục thành khoảng 20 nhóm tính năng (luồng duyệt, phiếu RFA, ký số, đặt xe...), làm theo nhóm.
- Lọc trước các thay đổi chỉ là định dạng lại code (`prettier`), khoảng một phần ba thay đổi backend.

### B2. Liệt kê tính năng conflict (3–4 ngày)
Nguồn: nhóm "cả hai có, khác nhau" (khoảng 216 mục, cần đo lại).

Mỗi conflict một dòng trong bảng:

| Cột | Nội dung |
|---|---|
| ID | Mã mục trong sổ |
| Tính năng, nhóm | Tên và nhóm |
| Vị trí code | File:dòng ở cả hai phía |
| Doji xử lý | Mô tả logic hiện tại của Doji |
| Bản mới xử lý | Mô tả logic của `v3.0.0` |
| Khác ở đâu | Logic, quyền, dữ liệu, giao diện |
| Mức rủi ro | Cao / trung bình / thấp |
| Ghi chú | Điểm chưa rõ, câu hỏi cho PM Doji |

- Làm nhóm luồng duyệt trước (70 điểm rủi ro cao), rồi phiếu RFA, rồi cài đặt nghiệp vụ.
- Điểm nào không kết luận được từ code thì gắn "chưa rõ", gom lại gửi PM Doji một đợt.

### B3. Tính năng bản mới có, Doji không có (3–4 ngày)
Nguồn: nhóm "mới" (khoảng 286 mục, cần đo lại). Mỗi mục trả lời:

- **Bật tắt được không?** Tìm `AppSetting`, cờ cấu hình, hoặc quyền điều khiển tính năng.
- **Nếu bật tắt được:** mặc định đang bật hay tắt, Doji nên đặt giá trị nào.
- **Nếu không bật tắt được:** đưa vào thì ảnh hưởng gì. Phân loại theo kiểu ảnh hưởng:
  - đổi giao diện
  - đổi luồng nghiệp vụ hoặc thêm bước
  - thêm quyền mới (role Doji phải được cấp)
  - thêm cột hoặc entity (phải migrate)
  - thêm job hoặc tích hợp mới
  - đổi route hoặc API (khách và FE cũ có gọi không)
- Mục không bật tắt được và ảnh hưởng luồng cũ của Doji đưa vào danh sách "báo PM Doji, cần bọc cờ".

### B4. Rà ảnh hưởng chéo (2–3 ngày)
- Với mỗi tính năng được cập nhật (cả conflict và mới), tìm chỗ khác gọi nó: hàm, route, entity, màn hình dùng chung.
- Ghi vào bảng: **tính năng đổi → chức năng bị ảnh hưởng → cách test lại**.
- Chú ý nhóm nặng: luồng duyệt, phiếu RFA, cài đặt nghiệp vụ, entity dùng chung.
- Chú ý trường hợp tính năng A và B không conflict về code nhưng ảnh hưởng nhau lúc chạy.

### B5. Danh sách test lại (1–2 ngày)
- Mỗi dòng ở B4 thành ít nhất một ca test, sinh từ SRS.
- Test chức năng bị ảnh hưởng với config của Doji.
- Tính năng bật tắt được: test cả hai trạng thái.
- Đầu ra: danh sách ca test sẵn để chạy (qua AI-delivery) khi bắt đầu merge.

## 3. Ước lượng (không gồm giải conflict)

| Việc | Thời gian |
|---|---|
| B1 chuẩn bị | 1 ngày |
| B2 liệt kê conflict | 3–4 ngày |
| B3 tính năng mới: bật tắt được không, ảnh hưởng gì | 3–4 ngày |
| B4 rà ảnh hưởng chéo | 2–3 ngày |
| B5 lập danh sách test | 1–2 ngày |
| **Tổng** | **khoảng 2–2.5 tuần** |

- B2 và B3 làm song song được, rút còn khoảng 2 tuần.
- Lệch mạnh nếu số mục sau khi đo lại nhiều hơn 611.
- Thời gian giải conflict, bọc cờ, port code và chạy test **chưa tính**, nằm ở D2–D4 của `KE-HOACH-THUC-TIEN.md`.

## 4. Đầu ra

- Bảng conflict (B2).
- Bảng tính năng mới × bật tắt × ảnh hưởng (B3).
- Bảng ảnh hưởng chéo (B4).
- Danh sách ca test (B5).
- Danh sách câu hỏi gửi PM Doji.

## 5. Lưu ý

- Phân loại do AI làm từ code, **chưa chạy thật**. Mỗi bảng cần người duyệt, nhất là cột "bật tắt được không" và "ảnh hưởng".
- Số trong file này lấy từ báo cáo có sẵn (611 mục: 286 mới / 109 bỏ / 216 cập nhật), đo với `v2.0.16`, phải đo lại.
- Nhóm 109 mục "Doji có, bản mới không" không nằm trong yêu cầu này nên chưa có bước riêng. Nên làm cùng B2 vì khi gom nhóm sẽ gặp.
