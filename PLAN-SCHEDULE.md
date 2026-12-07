# Kế hoạch merge code và nâng cấp khách hàng (hạn 11/12/2026)

> **Cập nhật:** bản chính hiện là **`PLAN-UNIFIED.md`** (đồng bộ tất cả khách, mỗi khách một branch, về một version). Các mục bên dưới viết trước, đọc kèm file đó.

> Nguồn: `plan.text`, `PLAN-METHODOLOGY.md`. Nhân lực: 1 người + AI (người quyết, AI quét/review/viết/test).
> Hôm nay 07/12 (T2). Còn 5 ngày làm việc: T2 07/12 → T6 11/12.

## 1. Phương pháp luận (tóm tắt)

- **Đo trước, quyết sau:** quét lệch + dry-run merge để lấy số liệu.
- **SRS là chuẩn:** code và các khách đều so với SRS, không so khách với khách.
- **Không đụng branch khách:** làm trên branch tạm, có tag mốc để lùi, không force-push.
- **Mỗi điểm lệch một loại, một người quyết:** A dùng v4 / B cấu hình / C port / D sửa lỗi v4 / E bỏ / F chờ quyết định (dừng, hỏi).
- **Gộp trước, dọn sau:** đợt 1 chỉ gộp và bọc cờ để hành vi không đổi; dọn cờ ở đợt 2.
- **AI gợi ý, người quyết:** AI không push, không chạy migrate lên DB thật, không đụng secret.

Quy tắc xử lý 3 case lệch giữa khách và bản chuẩn, và cách kiểm tra sau merge: xem **mục 5** ở cuối file.

## 2. Kế hoạch theo ngày

| Ngày | Việc (đối chiếu `plan.text`) | Cổng kiểm cuối ngày |
|---|---|---|
| **T2 07/12** | 1. Chốt v4 mới nhất, đóng băng baseline, build xanh gốc. 2. Chốt SRS mới nhất. Bắt đầu mục 3 (so SRS với code). Fetch lại ref, chạy dry-run lấy số liệu conflict (số cũ đo 09-29). | v4 + SRS đã đóng băng. Có danh sách điểm vênh SRS–code |
| **T3 08/12** | 3. Phân loại vênh SRS–code: fix bug, bỏ code thừa, tối ưu hiệu năng. Bắt đầu mục 5 (diff giữa khách), gửi sớm danh sách điểm loại F cho người quyết. | Bug đã sửa. Danh sách F đã gửi |
| **T4 09/12** | 4. Ốp AI delivery vào bản mới: BA → dev → test. Test full đọc từ SRS (không đọc từ story, task). 5. Hoàn tất diff khách → SRS chuẩn, chốt cơ chế cấu hình, lập ma trận khách × cờ. | AI delivery chạy được 1 vòng trên 1 tính năng mẫu. Ma trận cờ đã duyệt |
| **T5 10/12** | 6. Merge bằng AI delivery, theo thứ tự repo: entity → lib → core → rfa → frontend. Test AI từ AI delivery. | Build xanh các khách đã gộp. Diff giải thích được |
| **T6 11/12** | 7. Kiểm config và migrate trên bản sao DB. Hồi quy, báo cáo, go/no-go. | Hạn chót |

## 3. Rủi ro (1 người + AI)

1. Mục 1–3 là điều kiện cho phần sau. Trễ một ngày là trễ cả chuỗi.
2. Điểm loại F phụ thuộc người ngoài (BA, phía khách). Gửi từ T3, chốt trước T4.
3. Test từ SRS là việc dựng mới (`PLAN-AUTOTEST.md`: hiện hầu như chưa có test), không chỉ nâng cấp.
4. Migrate/config cần staging + bản sao DB từng khách. Chưa có thì chỉ kiểm kê được, chưa chạy thật.
5. 1 người không đủ review diff của nhiều khách trong 5 ngày.

## 4. Phạm vi đề xuất để kịp hạn

- **Bắt buộc giao 11/12:** nền (v4 + SRS đã khớp code, bug đã sửa), AI delivery chạy trên bản mới, báo cáo diff khách → SRS chuẩn kèm ma trận cờ, merge thử 1–2 khách ưu tiên (rủi ro thấp trước).
- **Chuyển đợt 2:** các khách còn lại, dọn cờ tạm, tối ưu hiệu năng sâu.
- Chọn khách ưu tiên (cần người chốt): ______

## 5. Xử lý 3 case lệch và kiểm tra sau merge

> Bản đầy đủ kèm ví dụ: `PLAN-MERGE-3CASES.md`. "Cũ" = code khách, "mới" = bản chuẩn v4 theo SRS.

### 5.1. Bảng tóm tắt

| Tình huống | Xử lý |
|---|---|
| Cũ có, mới không | Lấy cả hai. Nhiều khách cũ cùng có thì gộp một, bật tắt bằng cờ |
| Cũ không, mới có | Lấy cả hai |
| Cả hai có, conflict | Xác định logic được cập nhật. Chưa rõ thì dừng và hỏi (loại F) |

Kiểm nhiều lớp: quét ticket → diff giải thích được → build/type-check/lint → test sinh từ SRS → golden-diff API → test migrate trên bản sao DB.

### 5.2. Việc chuẩn bị chung (trước khi xử lý từng điểm)

1. Lập sổ `LEDGER.md`, mỗi điểm lệch một dòng: ID, case, SRS ref, bằng chứng cũ và mới (file:dòng), nhãn A-F, cờ, có migrate không, test ID, người quyết, trạng thái. Nguồn: mục 21 của `FEATURES-V35-VS-V4.md` (611 mục).
2. Chốt cơ chế cờ theo khách (BE đọc AppSetting (tên theo quy ước enum `AppSettingCode`: IN HOA, tiền tố theo miền, hậu tố `_ENABLED`, không chứa tên khách), FE đọc cấu hình lúc chạy). Mặc định tắt. Lập ma trận khách × cờ.
3. Chốt người quyết cho từng vùng (BE RFA, BE Core, FE RFA, FE Core, Admin).
4. Đóng băng baseline: tag v4, build xanh gốc.

### 5.3. Case 1: Cũ có, mới không

Mục tiêu: v4 giữ nguyên, tính năng cũ được đưa lên nếu còn cần, khách khác không bị ảnh hưởng.

1. Tra SRS. Có yêu cầu mà v4 thiếu → bug của v4 (nhãn D). SRS không nhắc → tùy biến khách (C) hoặc bỏ (E).
2. Hỏi người quyết: khách còn dùng không, khách khác có dùng không. Ghi lý do.
3. Đọc diff thật ở bản cũ, tìm chỗ tương ứng ở v4 (v4 đổi cấu trúc nên không port theo tên file).
4. Nếu nhiều khách cùng có: so logic các bản, viết **một** implementation, chỗ khác nhau thành tham số.
5. Viết trên nền v4, bọc cờ (bật cho khách sở hữu, tắt cho khách khác). Một commit cho một điểm.
6. Test: cờ bật chạy đúng, cờ tắt không đổi gì.
7. **Không merge phần xóa** nếu còn khách dùng (ví dụ app xe của Fecon).

### 5.4. Case 2: Cũ không có, mới có

Mục tiêu: khách cũ nhận tính năng mới nhưng hành vi hiện tại không đổi ngầm.

1. Kiểm tra tính năng mới có đổi luồng cũ không (thêm bước duyệt, đổi quyền, đổi field bắt buộc, đổi cách tính).
2. Không đổi → nhận nguyên (A).
3. Có đổi → bọc cờ, mặc định tắt với khách cũ (B).
4. Nếu cần dữ liệu: lập danh sách migrate (cột/entity mới), seed (AppSetting), quyền mới cấp cho role của khách.
5. Test: khách cũ chạy luồng cũ ra kết quả giống trước.

### 5.5. Case 3: Cả hai có, conflict

1. Phân loại: conflict văn bản (cùng dòng bị sửa), conflict logic (hai hướng khác nhau), conflict ngữ nghĩa (git sạch nhưng hành vi đổi, chỉ bắt được bằng test).
2. Quyết định theo thứ tự:
   - SRS quy định rõ → theo SRS.
   - SRS không rõ, một bên là bug fix → chọn bên đó, ghi lý do.
   - Hai bên đều hợp lệ vì khách khác thật → giữ cả hai sau cờ.
   - Vẫn không rõ → loại F, dừng và hỏi người quyết, không đoán.
3. Ghi hai logic vào sổ (mỗi bên một dòng) trước khi quyết.
4. Giữ cả hai thì test cả cờ bật và cờ tắt.

### 5.6. Thứ tự thực hiện

1. Điểm có migrate/entity trước.
2. Backend: entity → lib → core → rfa. Frontend: core → admin/rfa.
3. Trong mỗi repo: case 3 → case 1 → case 2.

### 5.7. Kiểm tra sau merge (từ rẻ đến đắt, đỏ thì dừng)

| Lớp | Kiểm gì | Tiêu chí đạt |
|---|---|---|
| 0. Sổ | Không còn điểm F hoặc để trống | 0 dòng chưa quyết |
| 1. Kiểm kê tự động | So route, quyền, entity, enum, AppSetting, job, route FE của bản merge với bản cũ khách | Không mất thành phần nào, trừ điểm E đã duyệt |
| 2. Diff | `git diff --stat <branch khách>..<branch merge>`, dùng `git show --remerge-diff` | Mọi diff có trong sổ hoặc là code khách khác đã bọc cờ tắt |
| 3. Tĩnh | `nx build`, `tsc --noEmit`, lint, theo thứ tự repo | Xanh |
| 4. Test từ SRS | Mỗi yêu cầu → test case (AI sinh nháp, người duyệt), chạy cho từng khách, kèm 5-10 smoke | Smoke 100%, bảng yêu cầu × khách |
| 5. Test cờ | Cờ bật = hành vi cũ của khách. Cờ tắt = hành vi v4 chuẩn | Đạt cả hai |
| 6. Golden-diff API | Cùng bản sao DB, cùng request, chạy bản cũ và bản merge, chuẩn hoá rồi so | Mọi chênh lệch có trong sổ |
| 7. Migrate | Trên bản sao DB: backup, migrate hai lần, seed, chạy lại smoke, thử đường lùi | Không lỗi, không mất dữ liệu |
| 8. Điểm rủi ro đã biết | Logic approver, route thiếu `@Permissions`, lộ `twoFactorSecret`, hard-code `192.168.1.25:8001` | Đạt |
| 9. UAT | Người nghiệp vụ chạy trên SIT với cấu hình từng khách | Đạt điều kiện go/no-go đã chốt trước |

Lớp 1 và 5 rẻ mà bắt đúng rủi ro lớn nhất (khách bị đổi hành vi ngầm hoặc mất tính năng vì merge cả việc xóa).

### 5.8. Giới hạn

- Số liệu trong `FEATURES-V35-VS-V4.md` là từ đọc code, chưa chạy thật.
- Các repo hầu như chưa có test, nên lớp 4-6 là dựng mới.
- Lớp 6-7 cần SIT riêng và bản sao DB từng khách. Chưa có thì chỉ làm được lớp 0-5.
- Với 5 ngày và 1 người: làm lớp 0-3 cho mọi khách đã gộp, lớp 4-7 cho 1-2 khách ưu tiên.
