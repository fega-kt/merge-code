# Kế hoạch đồng bộ các branch khách hàng về một version

> Hạn: 11/12/2026. Bắt đầu: 07/12 (T2). Nhân lực: 1 người + AI.
> Đây là kế hoạch để duyệt, **chưa chạy gì trên repo**. Số liệu lấy từ các tài liệu phân tích đã có trong repo, chưa đo lại.

## 1. Bài toán

Mỗi khách đang chạy một branch riêng. Cần đưa về **một codebase**, trong đó khách nào khác khách nào chỉ ở **cấu hình**. Không khách nào được mất tính năng hay bị đổi hành vi ngầm.

**Ràng buộc**
- 1 người cộng AI.
- Hạn 11/12, còn 5 ngày làm việc.
- Hầu như chưa có test tự động.
- AI-delivery là hệ thống của sếp, nằm ngoài repo này.
- Doji khác kiến trúc (v35, hai repo `ngo-backend`/`ngo-frontend`). Các khách v4 dùng chung 7 repo.

**Đích đến chốt cho 11/12:** nền sạch và đóng băng, bản đồ lệch có số liệu của từng khách, ma trận cờ, kết quả chạy thử một lát dọc, và kế hoạch merge cụ thể. Merge xong cho mọi khách trong 5 ngày không thực tế (xem mục 5).

## 2. Nguyên tắc

1. **Đo trước, quyết sau.** Có số liệu rồi mới chọn cách làm.
2. **Có bằng chứng thì không cần hỏi.** Dùng config prod và dữ liệu dùng thật để quyết giữ hay bỏ.
3. **Không xóa gì trước khi biết ai đang dùng.**
4. **Đóng băng nền sớm.** Nền cứ đổi thì diff của khách đổi theo, không bao giờ xong.
5. **Làm một lát dọc trước.** Một khách, một luồng, đi hết quy trình, rồi mới nhân ra.
6. **Khác biệt giữa các khách là cấu hình, không phải branch.**
7. **AI gợi ý, người quyết.** AI không push vào branch khách, không chạy migrate lên DB thật, không đụng secret.

## 3. Các bước

### Bước 1. Chốt nền và kiểm kê khách (T2)
- Lập bảng khách × repo × branch.
- **Nền đã chốt: branch `v3.0.1`** (không dùng `v2.0.16` nữa). Kiểm tra branch này có ở đủ các repo cần thiết không, gắn tag mốc.
- Mọi so sánh khách với nền làm lại theo `v3.0.1`. Các số liệu phân tích cũ đo với `v2.0.16` không còn dùng được.
- Gắn tag, build xanh gốc.
- Lấy đầu vào: config prod từng khách, SRS mới nhất, người quyết từng vùng.
- **Đầu ra:** bảng khách × branch, nền đã có tag.

### Bước 2. Đo độ lệch của từng khách so với nền (T2–T3)
- Chạy các script đã có trong repo: quét ticket (`ado_diff.py`), dry-run merge (`merge_dryrun.py`), kiểm kê tính năng (`diff_v35_v4.py`). Kiểm kê gồm route, quyền, entity, enum, AppSetting, job, màn hình FE.
- Doji dùng kho phân tích đã có: `FEATURES-V35-VS-V4.md` (611 mục: Mới 286, Bỏ 109, Cập nhật 216), `report/deep/`, `report/inventory/`.
- **Đầu ra:** mỗi khách có số điểm lệch, số file conflict, vùng lệch nhiều nhất.

### Bước 3. Cắt phạm vi bằng bằng chứng (T3)
- Tính năng khách không bật trong config prod, hoặc không có dữ liệu dùng trong 6–12 tháng, thì xếp loại **bỏ**, ghi bằng chứng.
- Phân tầng rủi ro cho phần còn lại:

| Tầng | Gồm | Cách làm |
|---|---|---|
| 1 | Workflow engine, logic người duyệt, quyền, entity cần migrate | Làm tay, test kỹ |
| 2 | Thay đổi giao diện thuần (520 trong 611 mục của Doji là FE) | Để AI làm hàng loạt, người duyệt |

- Lập sổ lệch: mỗi điểm một dòng gồm ID, khách, repo, tình huống, bằng chứng (file:dòng), nhãn, người quyết, trạng thái.
- **Đầu ra:** sổ lệch đã lọc.

### Bước 4. Làm nền sạch rồi đóng băng (T3–T4)
- **Sửa bug** đã biết trong nền (route thiếu `@Permissions`, `users/find-one` lộ `twoFactorSecret`, hard-code `192.168.1.25:8001` ở chatbot...). Mỗi bug có test tái hiện trước khi sửa.
- **Code thừa:** chỉ lập danh sách ứng viên, **chưa xóa**. Đối chiếu với bước 2–3 xem khách nào còn dùng rồi mới xóa. Đây là chỗ app xe của Fecon từng bị mất.
- **Tối ưu hiệu năng:** chưa làm (trừ điểm nóng có số đo rõ ràng), vì nó làm nền cứ đổi theo. Để sau merge.
- **Đầu ra:** nền khớp SRS, đóng băng, build xanh.

### Bước 5. Chốt cơ chế cấu hình và ma trận khách × cờ (T4)
- BE đọc cờ từ `AppSetting`, FE đọc cấu hình lúc chạy, mặc định tắt.
- **Gom cờ thành hồ sơ theo khách** cộng một số ít công tắc thật, không để mỗi điểm lệch một cờ. Mỗi cờ có người sở hữu và ngày hết hạn.
- **Đầu ra:** ma trận khách × cờ, sao cho với mỗi khách hành vi giống hệt hiện tại.

### Bước 6. Xử lý từng điểm lệch (T4 trở đi)

| Tình huống | Cách xử lý |
|---|---|
| **Khách có, nền không** | Lấy cả hai. Xem khách khác có không và có conflict không. Nhiều khách cùng có thì gộp thành **một** implementation, một cờ. Bật cho khách sở hữu, tắt cho khách khác. **Không chấp nhận phần xóa nếu còn khách dùng** |
| **Khách không, nền có** | Lấy cả hai. Ghi log, test với config của khách, **báo PM**. Nếu đổi luồng cũ của khách thì bọc cờ, mặc định tắt |
| **Cả hai có, conflict** | Làm cho cấu hình được. SRS rõ thì theo SRS. Chưa rõ thì dừng và hỏi người quyết, không đoán |

**Cách đưa vào nền:** mỗi điểm một commit, bọc cờ, trên branch tạm. Với Doji bắt buộc làm kiểu này vì khác kiến trúc. Với khách v4 quyết sau khi có số liệu dry-run: `git merge` thật hay cũng làm từng điểm.

**Thứ tự repo:** `backend-core-entity` → `backend-core-lib` → `backend-core` → `backend-rfa` → `frontend-core` → `frontend-admin`, `frontend-rfa`. Sau mỗi repo nền, publish bản snapshot cho repo sau.

**Thứ tự khách:** khách ít lệch trước.

### Bước 7. Chạy lát dọc thử (T4–T5)
- Chọn **một khách ít rủi ro và một luồng** (tạo phiếu → trình → duyệt). Đi hết chuỗi: SRS → AI-delivery → port → test.
- **Mục đích:** biết sớm AI-delivery có chạy được trên codebase này không và cách làm có ổn không. Nếu không, đổi hướng ở T5 chứ không phải sau hạn.

**AI-delivery (đầu mục, chi tiết làm sau):**
- Onboard nền mới nhất vào AI-delivery.
- Đầu vào của bước BA là SRS mới nhất.
- Nâng cấp bước test: đọc từ SRS, không đọc từ story hay task.
- Cổng duyệt của người.
- Chạy thử một vòng full BA → dev → test.
- Bộ kiểm tự động khi nâng cấp.

### Bước 8. Ghi lại hành vi thật của từng khách (T3–T5, song song)
- Trên SIT với bản sao DB, ghi request và response của từng khách ở branch cũ. Đây là chuẩn so sánh độc lập với SRS.
- **Lý do:** SRS có thể không khớp những gì khách đang chạy. Test sinh từ SRS chỉ kiểm theo tài liệu, không kiểm theo hành vi thật.

### Bước 9. Kiểm tra sau mỗi lần gộp
Từ rẻ đến đắt, lớp trước đỏ thì dừng:

| Lớp | Kiểm gì | Đạt khi |
|---|---|---|
| 1 | Kiểm kê tự động so với bản cũ của từng khách | Không mất route, quyền, entity, AppSetting, job nào, trừ điểm đã duyệt bỏ |
| 2 | Build, `tsc --noEmit`, lint | Xanh |
| 3 | Test cờ | Cờ bật giống hành vi cũ của khách, cờ tắt giống nền |
| 4 | Test từ SRS và 5–10 smoke cho từng khách | Smoke đạt 100% |
| 5 | So với hành vi đã ghi ở bước 8 (golden-diff) | Mọi chênh lệch có trong sổ |
| 6 | Các điểm rủi ro đã biết (logic người duyệt, quyền, lộ dữ liệu) | Đạt |
| 7 | UAT trên SIT, go/no-go | Đạt điều kiện chốt trước |

Mỗi lần gộp thêm một khách thì chạy lại cho **tất cả khách đã gộp**. Lớp 1 và 3 rẻ nhưng bắt đúng rủi ro lớn nhất (khách bị đổi hành vi ngầm, hoặc mất tính năng vì merge cả việc xóa).

### Bước 10. Migrate dữ liệu và cấu hình
- Trên bản sao DB từng khách, làm ba nhóm:
  - **Migrate bắt buộc:** cột và entity mới.
  - **Seed:** cấu hình và quyền mới cấp cho role.
  - **Kiểm kê:** dữ liệu cũ cần chuyển trước khi migrate.
- Chạy migrate hai lần, thử đường lùi, chạy lại bước 9.
- Nếu sửa code giúp migrate nhanh hơn thì sửa, không giữ hai bộ setting giống nhau.
- Gộp API: giữ API cũ, xóa sau.

### Bước 11. Chuyển từng khách và dọn dẹp
- Khách ít rủi ro trước. Có kế hoạch lùi cho từng khách. Giữ branch cũ chỉ đọc 1–2 release.
- Sau đó dọn: gom cờ tạm, xóa code thừa đã được đối chiếu, tối ưu hiệu năng.

## 4. Vai trò người và AI

| Việc | AI | Người |
|---|---|---|
| Quét lệch, kiểm kê, dry-run | Chạy và tổng hợp | Duyệt số liệu |
| Phân loại điểm lệch | Gợi ý nhãn, tìm bằng chứng | Quyết nhãn, nhất là điểm bỏ và điểm chưa rõ |
| Port, giải conflict, viết cờ | Viết nháp | Review diff |
| Sinh test | Sinh từ SRS, chạy | Duyệt test, đọc kết quả |
| Quyết khi hai logic khác nhau | Không | Người quyết |

## 5. Lịch

| Ngày | Việc |
|---|---|
| **T2 07/12** | Bước 1. Bắt đầu bước 2 |
| **T3 08/12** | Bước 2, bước 3. Bắt đầu bước 4 và bước 8 |
| **T4 09/12** | Bước 4 (đóng băng nền), bước 5. Bắt đầu bước 6 và bước 7 |
| **T5 10/12** | Bước 6 cho khách ưu tiên, bước 7 (lát dọc), bước 8 |
| **T6 11/12** | Bước 9 cho phần đã làm, báo cáo, kế hoạch merge cho các khách còn lại |

**Đến 11/12 có:** nền sạch và đóng băng, bản đồ lệch có số liệu từng khách, ma trận cờ, kết quả lát dọc, kế hoạch merge cụ thể.

**Sau 11/12:** merge các khách còn lại và migrate. Ước lượng thô, cần chỉnh sau khi có số liệu bước 2:

| Việc | Ước lượng thô |
|---|---|
| Merge các khách v4 | 1–2 tuần |
| Merge Doji (611 mục, phần lớn FE) | 3–5 tuần nếu một người |
| Migrate và chuyển | khoảng 1 tuần mỗi khách |

## 6. Rủi ro

1. Chưa có số liệu dry-run, chưa biết repo nào conflict nhiều.
2. AI-delivery nằm ngoài repo, chưa biết cách onboard, giới hạn và quyền truy cập.
3. Các repo hầu như chưa có test, bộ test là dựng mới.
4. Điểm chưa rõ phụ thuộc người quyết bên ngoài, cần gửi sớm.
5. Golden-diff và migrate cần SIT riêng và bản sao DB.
6. Doji khác kiến trúc, không merge thẳng được.
7. Số liệu phân tích Doji dựa trên đọc code, khoảng một nửa dòng FE chỉ đọc từ diff token, chưa chạy thật.

## 7. Cần có ngay

| Cần | Cho việc | Ai cấp |
|---|---|---|
| Danh sách khách và branch tương ứng | Bước 1 | Người nắm danh sách khách |
| Config prod từng khách | Bước 3, 5 | DevOps hoặc PM |
| SRS mới nhất | Bước 4, 7 | BA |
| Quyền vào AI-delivery | Bước 7 | Người quản AI-delivery |
| SIT riêng và bản sao DB | Bước 8, 10 | DevOps |
| Người quyết các điểm chưa rõ | Bước 6 | Chủ sản phẩm |
| Quyền tạo branch, tag, pipeline | Bước 6, 9 | Admin ADO |
| PM của từng khách | Bước 6 | Quản lý dự án |

## 8. Câu hỏi còn mở

1. Doji có phải khách duy nhất ở v35 không? (Quyết định bước 6 làm theo cách nào.)
2. Khách v4: `git merge` thật hay cũng làm từng điểm? (Quyết sau khi có số liệu bước 2.)
3. Mục tiêu có phải một bản chạy chung cho mọi khách với cấu hình riêng không?
