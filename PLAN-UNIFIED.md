# Phương án đồng bộ các branch khách hàng về một version (theo thứ tự của `plan.text`)

> Hạn 11/12/2026. Hôm nay 07/12. Nhân lực: 1 người + AI.
> Phương án để duyệt, **chưa chạy gì trên repo**. Số liệu lấy từ file có sẵn (`PLAN-*.md`, `FEATURES-V35-VS-V4.md`, `report/`), chưa đo lại.
> Bản này đã viết lại để bám đúng 7 bước trong `plan.text`. Chi tiết các lệch so với bản trước nằm ở mục 9.

## 1. Bài toán

- Mỗi khách một branch (Doji v35 ở `ngo-backend`/`ngo-frontend`; các khách v4 như kdi, sun, fecon, afo, phulong ở 7 repo v4). Cần đưa về **một version**, khách khác nhau chỉ ở cấu hình.
- Rủi ro lớn nhất: khách bị đổi hành vi ngầm, và khách mất tính năng vì merge cả việc xóa (ví dụ app xe Fecon).

## 2. Tư tưởng của `plan.text`

Làm **nền sạch trước, khách sau**:
1. Chốt nền (v4 mới nhất) và SRS mới nhất.
2. Làm nền khớp SRS (sửa bug, bỏ code thừa, tối ưu).
3. Dựng AI-delivery và test từ SRS **trên nền**.
4. Lấy diff của các khách so với nền, kết quả là **SRS chuẩn** (SRS có thêm phần khách).
5. Đưa phần lệch vào nền, **làm bằng AI-delivery, test bằng AI-delivery**.
6. Kiểm config và migrate.

Nghĩa là nền là điểm tựa: khách được "nâng cấp vào nền", không phải merge branch khách vào nhau.

## 3. Các giai đoạn

### GĐ1. v4 mới nhất
- Fetch lại ref cả 7 repo v4. Chọn bản mới nhất làm nền (bản đang biết: `v2.0.16`, cần kiểm lại trên ADO). Tag mốc, build xanh gốc.
- Đầu ra: bảng repo × (branch/tag, ngày), nền đã đóng băng.

### GĐ2. SRS mới nhất
- Lấy SRS bản mới nhất, kiểm xem khớp phiên bản nền không. Đây là chuẩn cho mọi bước sau.
- Đầu ra: SRS đóng băng, danh sách mục SRS (ID yêu cầu) để truy vết.

### GĐ3. Phân tích vênh SRS ↔ code (trên nền)
| Việc | Cách làm | Kiểm |
|---|---|---|
| Phân tích vênh | AI đọc SRS và code, đối chiếu từng yêu cầu: có, thiếu, khác. Người duyệt | Bảng yêu cầu × trạng thái |
| Sửa bug | Bug đã biết ở `FEATURES-V35-VS-V4.md` mục 14 (route thiếu `@Permissions`, lộ `twoFactorSecret`, hard-code `192.168.1.25:8001`...). Mỗi bug có test tái hiện trước khi sửa | Test đỏ → xanh |
| Bỏ code thừa | Công cụ tìm code chết (knip, ts-prune, depcheck). Chỉ xóa khi test xanh. Cẩn thận **code chết với nền nhưng khách còn dùng** | Build và test xanh sau mỗi lần xóa |
| Tối ưu hiệu năng | Đo trước (profile, truy vấn chậm), sửa điểm nóng, đo lại | Số đo trước và sau |
- Đầu ra: nền sạch, khớp SRS, build xanh.

### GĐ4. Ốp AI-delivery vào bản mới nhất (song song GĐ5)
AI-delivery là hệ thống AI của sếp, tự chạy BA → dev → test. Chi tiết làm sau, hiện chỉ ghi đầu mục:
- Onboard nền mới nhất vào AI-delivery
- Đầu vào BA là SRS mới nhất
- Nâng cấp bước test: đọc từ SRS, không đọc từ story/task
- Cổng duyệt của người
- Chạy thử một vòng full BA → dev → test
- Bộ kiểm tự động khi nâng cấp

### GĐ5. Chuẩn bị version của từng khách
Với **mỗi khách**:
1. Lấy branch, **config prod**, SRS khách và tính năng khách.
2. Diff khách với nền. Đầu ra là **SRS chuẩn**: SRS nền cộng phần khách đã duyệt.
3. Phân loại từng điểm vào sổ `LEDGER.md` (ID, khách, repo, case, bằng chứng file:dòng, nhãn, người quyết, trạng thái).

Xử lý 3 case:

| Case | Cách xử lý |
|---|---|
| **Cũ (khách) có, mới (nền) không** | Lấy cả hai. Kiểm tra khách khác có không và có conflict không. Nếu nhiều khách cũ cùng có thì **gộp một implementation**, một cờ. Đưa vào nền, bật cho khách sở hữu, tắt cho khách khác. Không chấp nhận phần xóa nếu còn khách dùng |
| **Cũ không, mới có** | Lấy cả hai. Ghi log, test với config của khách, **thông báo PM**. Đổi luồng cũ của khách thì bọc cờ, mặc định tắt |
| **Cả hai có, conflict** | Xác định logic được cập nhật. Đưa **phương án cấu hình được**. Theo SRS nếu SRS rõ. Chưa rõ thì dừng và hỏi (loại F) |

- Chốt cơ chế cấu hình (BE đọc `AppSetting` (tên theo quy ước enum `AppSettingCode`: IN HOA, tiền tố theo miền, hậu tố `_ENABLED`, không chứa tên khách), FE đọc cờ lúc chạy, mặc định tắt) và **ma trận khách × cờ**.
- Đầu ra: SRS chuẩn, sổ, ma trận cờ, log gửi PM, danh sách điểm F gửi người quyết.

### GĐ6. Merge, test AI bằng AI-delivery
- Mỗi điểm trong sổ chạy qua AI-delivery (của sếp): BA (từ SRS chuẩn) → dev (port, bọc cờ) → test (từ SRS). Người duyệt diff ở cổng giữa dev và gộp.
- Thứ tự repo: `backend-core-entity` → `backend-core-lib` → `backend-core` → `backend-rfa` → `frontend-core` → `frontend-admin`, `frontend-rfa`. Sau mỗi repo nền, publish snapshot cho repo sau.
- Thứ tự khách: khách ít lệch trước. Mỗi khách xong thì chạy lại test cho **tất cả khách đã gộp**.
- Một điểm một commit trên branch tạm (`merge/*`). Merge commit, cấm squash. Không đụng branch khách.
- Test e2e sau merge.

Kiểm tra sau merge (từ rẻ đến đắt, đỏ thì dừng):

| Lớp | Kiểm gì | Đạt |
|---|---|---|
| 0 | Sổ đã đóng | Không còn F hoặc để trống |
| 1 | Kiểm kê tự động so với bản cũ từng khách | Không mất thành phần nào, trừ điểm E đã duyệt |
| 2 | `git diff` branch khách với bản chung | Mọi diff có trong sổ hoặc là code khách khác bọc cờ tắt |
| 3 | `nx build`, `tsc --noEmit`, lint | Xanh |
| 4 | Test từ SRS + smoke theo hồ sơ cấu hình từng khách | Smoke 100% |
| 5 | Test cờ: cờ bật = hành vi cũ của khách, cờ tắt = hành vi nền | Đạt cả hai |
| 6 | Golden-diff API trên bản sao DB | Chênh lệch đều có trong sổ |
| 7 | Điểm rủi ro đã biết (approver, quyền, lộ dữ liệu) | Đạt |
| 8 | UAT trên SIT, go/no-go | Đạt điều kiện chốt trước |

### GĐ7. Kiểm config và migrate data
- Trên bản sao DB thật từng khách: nhóm A (migrate bắt buộc), nhóm B (seed cấu hình, quyền cho role), nhóm C (kiểm kê dữ liệu cũ rồi mới migrate).
- Chạy migrate hai lần, thử đường lùi, chạy lại smoke và golden-diff sau migrate.
- Sửa code cho nhanh nếu giúp migrate đơn giản hơn, không giữ hai bộ setting giống nhau. Gộp API: giữ cũ, xóa sau.
- Chuyển từng khách, khách rủi ro thấp trước, có kế hoạch lùi.

## 4. Vai trò người và AI

| Việc | AI | Người |
|---|---|---|
| Đối chiếu SRS ↔ code, diff khách, kiểm kê | Chạy và tổng hợp | Duyệt |
| Phân loại điểm lệch | Gợi ý nhãn và bằng chứng | Quyết nhãn (C/E/F) |
| Port, giải conflict, viết cờ | Viết nháp qua AI-delivery | Review diff |
| Sinh test từ SRS | Sinh, chạy | Duyệt test, đọc kết quả |
| Quyết khi hai logic khác nhau | Không | Người quyết |

Agent không push, không chạy migrate lên DB thật, không đụng secret.

## 5. Lịch tới hạn 11/12

Hai luồng song song: A (nền và khách) và B (AI-delivery và test).

| Ngày | Luồng A | Luồng B |
|---|---|---|
| **T2 07/12** | GĐ1: chốt nền, fetch ref, build xanh gốc. GĐ2: chốt SRS | Xác định quy trình AI-delivery. Lấy quyền truy cập |
| **T3 08/12** | GĐ3: phân tích vênh SRS ↔ code. Sửa bug | GĐ4: dựng pipeline build + tsc, kiểm kê tự động |
| **T4 09/12** | GĐ3: bỏ code thừa, tối ưu điểm nóng. GĐ5: lấy branch và config prod từng khách | GĐ4: sinh test từ SRS. Chạy thử AI-delivery một tính năng mẫu |
| **T5 10/12** | GĐ5: diff từng khách, phân loại, nháp SRS chuẩn, ma trận cờ. Gửi điểm F và log case 2 | GĐ4: smoke, hoàn thiện bộ test. Chạy lại test trên nền |
| **T6 11/12** | GĐ5: chốt sổ, SRS chuẩn, báo cáo. Go/no-go cho GĐ6 | Hồi quy nền |

**Thực tế:** trong hạn 11/12 chỉ kịp GĐ1-4 và phần lớn GĐ5 (SRS chuẩn dạng nháp). **GĐ6 (merge) và GĐ7 (migrate) rơi sau hạn.** Nguyên nhân: `plan.text` đặt nền sạch và AI-delivery trước khách, mà phần này chiếm gần hết 5 ngày.
Ước lượng thô sau hạn (chỉnh lại sau khi có số liệu dry-run): GĐ6 1-2 tuần cho khách v4, 3-5 tuần cho Doji (611 mục, phần lớn FE); GĐ7 khoảng 1 tuần mỗi khách.

## 6. Rủi ro

1. Chưa có số liệu dry-run, chưa biết repo nào conflict nhiều.
2. AI-delivery là hệ thống của sếp, nằm ngoài repo này. Chưa biết cách onboard repo, giới hạn (nhiều repo, quy mô code, thời gian chạy) và có cho sửa bước test không. Đây là điều kiện chặn GĐ4 và GĐ6.
3. Các repo hầu như chưa có test, bộ test là dựng mới.
4. Điểm F phụ thuộc người ngoài. Gửi sớm.
5. Cần SIT riêng và bản sao DB cho golden-diff và migrate.
6. Doji khác kiến trúc (v35 ↔ v4), không merge thẳng được, phải port.

## 7. Cần người chốt trước khi bắt đầu

1. Danh sách khách và branch tương ứng (suy từ tên branch, cần xác nhận).
2. Chủ quyết định theo vùng và theo khách.
3. SRS mới nhất, SRS khách, config prod từng khách.
4. Quyền vào AI-delivery (hệ thống của sếp), người quản nó, và cách onboard một nền mới.
5. Cơ chế cấu hình theo khách. Registry/credential gói `@ngo/*`.
6. SIT riêng và bản sao DB.
7. Quyền tạo branch/tag/pipeline. Cài đặt merge repo (cho phép merge commit, cấm squash).
8. PM của từng khách.

## 8. Câu hỏi xác nhận

1. Doji là khách duy nhất ở v35, hay còn khách khác?
2. Cách làm "nâng khách vào nền" (một commit một điểm) có đúng ý bạn, hay muốn merge thật branch khách?
3. Mục tiêu là một bản chạy chung cho mọi khách với cấu hình riêng, đúng không?
4. Về AI-delivery (cần hỏi sếp hoặc người quản):
   - Truy cập bằng cách nào, ai cấp quyền?
   - Muốn nó làm việc trên repo nào thì cấu hình ra sao, có chạy được 7 repo cùng lúc không?
   - Nó ghi code vào đâu (branch riêng, PR)? Có cổng duyệt của người ở giữa không?
   - Bước test hiện đọc từ story/task ở đâu, mình có được sửa thành đọc từ SRS không, hay phải nhờ người xây nó?
   - SRS cần định dạng gì để BA đọc được?

## 9. Bản trước lệch `plan.text` ở đâu

| # | `plan.text` nói | Bản trước làm |
|---|---|---|
| 1 | GĐ3: nền phải khớp SRS (sửa bug, bỏ code thừa, tối ưu) **trước khi** làm khách | Không có bước này. "Bỏ code thừa, tối ưu" bị đẩy xuống đợt 2 |
| 2 | GĐ4: ốp AI-delivery (BA → dev → test) vào nền, test đọc từ SRS | Chỉ nhắc AI như người hỗ trợ, không có AI-delivery |
| 3 | GĐ5: diff khách ra **SRS chuẩn** | Coi SRS là đầu vào, diff chỉ ra sổ lệch |
| 4 | GĐ6: merge **bằng** AI-delivery, test **bằng** AI-delivery | Merge bằng git cộng AI gợi ý, test theo bộ riêng |
| 5 | Nền là điểm tựa, khách "nâng cấp vào nền" | Đề xuất cách A (git merge branch khách vào nhau) cho khách v4 |
| 6 | Thứ tự: nền → AI-delivery → khách → merge → config/migrate | Thứ tự: đo → phân loại → cờ → merge, không có AI-delivery ở giữa |
