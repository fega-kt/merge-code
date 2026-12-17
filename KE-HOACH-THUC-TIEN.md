# Kế hoạch thực tiễn: gộp các branch khách hàng về một nền

> Viết theo đúng 8 dòng của `plan.text`. Nhân lực: 1 người + AI. Mốc đã biết: 11/12/2026 (hôm nay 07/12).
> Kế hoạch để duyệt, chưa chạy gì trên repo. Số liệu cũ lấy từ các `BAO-CAO-*` và `PLAN-*` có sẵn, chưa đo lại.
> **Đã chốt:** nền là branch `v3.0.1` (các repo v4). Doji (`deploy/doji`, v35) là khách đầu tiên. Đích là một bản chạy chung, khách chỉ khác ở cấu hình.
> Lưu ý: nhiều số liệu cũ (`FEATURES-V35-VS-V4.md`, `doji/PLAN-DOJI-UPGRADE.md`) đo với `v2.0.16`. Chỉ các báo cáo `BAO-CAO-*-V3-V4` đo với `v3.0.1`. Số `v2.0.16` phải đo lại trước khi dùng.

## 0. Nguyên tắc

1. **Nền sạch trước, khách sau.** Mọi diff của khách đều đo so với nền đã đóng băng. Nền đổi thì diff đổi, không bao giờ xong.
2. **Không xóa gì khi chưa biết ai đang dùng.** Ví dụ đã gặp: app xe của Fecon, merge xong phải revert task xóa.
3. **Khác biệt giữa khách là cấu hình, không phải branch.** Logic riêng khách mà đang nằm thẳng trong file dùng chung thì phải có công tắc.
4. **Có bằng chứng thì tự quyết, không có thì hỏi.** Bằng chứng = config prod, SRS, dữ liệu dùng thật.
5. **AI gợi ý, người quyết.** AI không push vào branch khách, không chạy migrate lên DB thật, không đụng secret.
6. **Làm một lát dọc trước rồi mới nhân ra.** Một khách, một luồng, đi hết quy trình.

## 1. Tổng quan 7 giai đoạn

| GĐ | Việc (theo `plan.text`) | Đầu ra | Ước lượng | Phụ thuộc |
|---|---|---|---|---|
| 1 | v4 mới nhất, SRS mới nhất | Nền có tag, SRS đóng băng | 0.5 ngày | Người cấp SRS |
| 2 | Phân tích vênh SRS ↔ code, sửa bug, bỏ code thừa, tối ưu | Nền sạch, build xanh | 2–3 ngày | GĐ1 |
| 3 | Ốp AI-delivery vào nền (BA → dev → test) | AI-delivery chạy được trên nền, test đọc từ SRS | 2–3 ngày, song song GĐ2 và GĐ4 | GĐ1, quyền vào AI-delivery |
| 4 | Chuẩn bị version từng khách, ra SRS chuẩn | SRS chuẩn, sổ lệch `LEDGER`, ma trận cờ | 2–3 ngày | GĐ1, config prod |
| 5 | Merge, test bằng AI-delivery | Nền gồm mọi khách, test xanh | Doji 5–6 tuần (mục 2A), mỗi khách v4 sau đó 1–2 tuần | GĐ2, 3, 4 |
| 6 | Kiểm config và migrate | Script migrate và seed đã thử trên bản sao DB | khoảng 1 tuần mỗi khách | GĐ5 |
| 7 | Chuyển khách và dọn dẹp | Từng khách chạy trên nền mới | theo khách | GĐ6 |

**Thực tế về hạn 11/12:** còn 5 ngày làm việc nên chỉ chắc chắn xong GĐ1, GĐ2 (một phần), GĐ3 (chạy thử), GĐ4 (bản đồ lệch và ma trận cờ). Merge toàn bộ trước 11/12 không khả thi. Nên chốt mốc này với sếp là "kế hoạch cụ thể và một lát dọc chạy được".

## 2. Chi tiết từng giai đoạn

### GĐ1. Chốt nền và SRS (T2 07/12)
- Fetch lại các repo, xác nhận branch nền (hiện `v3.0.1`) có ở đủ 7 repo v4. Gắn tag mốc, build xanh gốc.
- Lấy SRS mới nhất, kiểm khớp phiên bản nền. Đóng băng, đánh ID từng yêu cầu để truy vết.
- Xin ngay (đây là chỗ hay nghẽn): config prod từng khách, quyền AI-delivery, SIT và bản sao DB, người quyết cho từng khách.
- **Xong khi:** bảng khách × repo × branch, nền có tag, SRS có ID.

### GĐ2. Làm nền khớp SRS
Thứ tự: **bug → phân tích vênh → code thừa → hiệu năng**. Đặt bug trước vì khách đã gặp.

| Việc | Cách làm | An toàn |
|---|---|---|
| Phân tích vênh SRS ↔ code | AI đối chiếu từng ID yêu cầu: có / thiếu / khác. Người duyệt. Lệch thì sửa code hoặc sửa SRS, chọn một, ghi lý do | Bảng yêu cầu × trạng thái |
| Sửa bug | Bug đã biết ở `FEATURES-V35-VS-V4.md` mục 14 (route thiếu `@Permissions`, lộ `twoFactorSecret`, hard-code IP...). Mỗi bug có test tái hiện đỏ trước, xanh sau | Test hồi quy |
| Bỏ code thừa | Chạy công cụ tìm code chết (knip, ts-prune, depcheck). **Chỉ đánh dấu, chưa xóa.** Xóa sau khi GĐ4 xác nhận khách nào cũng không dùng | Đối chiếu với GĐ4 |
| Tối ưu hiệu năng | Đo trước (truy vấn chậm, API chậm), sửa điểm nóng, đo lại | Số đo trước và sau |

**Xong khi:** build, lint, `tsc` xanh. Bảng vênh đã đóng.

### GĐ3. Ốp AI-delivery (song song GĐ2)
Chi tiết kỹ thuật phụ thuộc hệ thống của sếp, ở đây chỉ đầu mục:
1. Onboard nền mới nhất vào AI-delivery.
2. Đầu vào của BA là SRS mới nhất.
3. Nâng cấp bước test: đọc từ SRS chứ không đọc từ story hay task.
4. Cổng duyệt của người giữa dev và gộp.
5. Chạy thử một vòng BA → dev → test với **một yêu cầu nhỏ có thật**. Nếu không chạy được thì phát hiện ngay ở T4, không phải sau hạn.
6. Bộ kiểm tự động mỗi lần nâng cấp.

Rủi ro: chưa biết AI-delivery có quyền truy cập và giới hạn gì. Cần hỏi sớm.

### GĐ4. Chuẩn bị version từng khách
Với **mỗi khách** làm cùng một quy trình:
1. Lấy branch, config prod, SRS khách, danh sách tính năng khách.
2. Diff với nền: chạy `ado_diff.py`, `merge_dryrun.py`, `diff_v35_v4.py` đã có trong repo (route, quyền, entity, enum, AppSetting, job, màn hình FE).
3. Ghi từng điểm lệch vào `LEDGER.md`: ID, khách, repo, case, bằng chứng (file:dòng), nhãn, người quyết, trạng thái.
4. Gộp kết quả mọi khách thành **SRS chuẩn** = SRS nền + phần khách đã duyệt.

**Ba case (đúng `plan.text`):**

| Case | Hành động |
|---|---|
| **Khách có, nền không** | Lấy cả hai. Nhiều khách cùng có thì **gộp thành một implementation, một cờ**. Bật cho khách sở hữu, tắt cho khách khác. Không nhận phần xóa nếu còn khách dùng |
| **Nền có, khách không** | Lấy cả hai. Test với config của khách. Báo PM. Nếu đổi luồng cũ của khách thì bọc cờ, mặc định tắt |
| **Cả hai có, conflict** | Xác định logic được cập nhật. Theo SRS nếu SRS rõ. Cho cấu hình được nếu cả hai logic đều hợp lệ. Chưa rõ thì dừng, gửi người quyết |

**Các tình huống khó phải soi riêng** (lấy từ `note.txt`):
- Cùng chức năng nhưng hai branch làm hai hướng: so logic rồi chốt một hướng.
- Tính năng A của branch này ảnh hưởng tính năng B của branch kia dù code không conflict.
- Logic riêng khách nằm thẳng trong file dùng chung (`workflow-*.service`, `request.dal`...) và hiện tách khách bằng branch, không có công tắc. Phải xác định phần nào áp dụng chung, phần nào cần cờ.
- Tính năng bị bỏ ở bản nền nhưng khách vẫn dùng (app xe Fecon).
- Gộp API: giữ API cũ, xóa sau.

**Cơ chế cấu hình:** BE đọc `AppSetting`, FE đọc cờ lúc chạy (`getSettingAsBoolean`), mặc định tắt. Tên khóa theo quy ước enum `AppSettingCode` hiện có: IN HOA, gạch dưới, tiền tố theo miền, hậu tố `_ENABLED`, không chứa tên khách. Đầu ra là **ma trận khách × cờ** để PM duyệt.

**Xong khi:** `LEDGER.md` không còn điểm "chưa rõ" (hoặc đã gửi người quyết có hạn trả lời), ma trận cờ được duyệt, SRS chuẩn đã chốt.

### GĐ5. Merge, test bằng AI-delivery
- Mỗi điểm trong sổ chạy qua AI-delivery: BA (từ SRS chuẩn) → dev (port, bọc cờ) → test (từ SRS). Người duyệt diff ở cổng giữa.
- **Thứ tự repo:** `backend-core-entity` → `backend-core-lib` → `backend-core` → `backend-rfa` → `frontend-core` → `frontend-admin`, `frontend-rfa`. Sau mỗi repo, publish snapshot cho repo sau.
- **Thứ tự khách:** Doji đầu tiên (mục 2A bên dưới), rồi các khách v4 theo thứ tự ít lệch trước. Doji lệch nhiều nhất nên làm trước để ra cơ chế cờ và quy trình, các khách sau dùng lại.
- Một điểm một commit trên branch tạm `merge/*`. Merge commit, không squash. Không đụng branch khách.
- Mỗi khách gộp xong thì chạy lại test cho **tất cả khách đã gộp**.

**Kiểm tra sau mỗi lần gộp** (rẻ đến đắt, đỏ thì dừng):

| Lớp | Kiểm gì | Đạt khi |
|---|---|---|
| 1 | Kiểm kê tự động so với bản cũ của khách | Không mất route, quyền, entity, AppSetting, job nào trừ điểm đã duyệt bỏ |
| 2 | Build, `tsc --noEmit`, lint | Xanh |
| 3 | Test cờ | Cờ bật = hành vi cũ của khách, cờ tắt = nền |
| 4 | Test sinh từ SRS và 5–10 smoke cho từng khách | Smoke đạt 100% |
| 5 | E2E trên SIT | Các luồng chính xanh |
| 6 | UAT với PM khách | Đồng ý go/no-go |

Lớp 1 và 3 rẻ nhưng bắt đúng rủi ro lớn nhất: khách bị đổi hành vi ngầm hoặc mất tính năng vì merge cả việc xóa.

### GĐ6. Config và migrate dữ liệu
Trên **bản sao DB** của từng khách, tuyệt đối không chạy lên DB thật:
- Migrate bắt buộc: cột và entity mới.
- Seed: cấu hình và quyền mới cấp cho role.
- Kiểm kê dữ liệu cũ cần chuyển trước khi migrate.
- Nếu sửa code giúp migrate gọn hơn thì sửa, không giữ hai bộ setting giống nhau.
- Chạy migrate hai lần (phải chạy lại được), thử đường lùi, chạy lại lớp kiểm 1–4.

### GĐ7. Chuyển khách và dọn dẹp
- Khách ít rủi ro chuyển trước, có kế hoạch lùi cho từng khách. Branch cũ giữ chỉ đọc 1–2 release.
- Sau cùng: gom cờ tạm, xóa code thừa đã đối chiếu (từ GĐ2), xóa API cũ đã thay.

## 2A. Kế hoạch merge Doji lên `v3.0.1` (khách đầu tiên)

**Hướng làm:** không `git merge`. Doji (`ngo-backend`, `ngo-frontend`, nhánh `deploy/doji`) khác cấu trúc với 7 repo v4. Cách làm là **lấy `v3.0.1` làm gốc, đưa phần riêng của Doji vào**, bọc cờ khi cần. Không làm ngược lại (kéo v4 vào code Doji), vì như vậy mất nền sạch.

**Quy mô đã biết** (cần đo lại bằng dry-run ở T2–T3):
- Backend RFA: 1.678 hàm Doji, 311 hàm đổi nội dung, 607 hàm chỉ có ở v3.0.1, 6 hàm bị bỏ, 13 hàm bị bớt hành vi (`BAO-CAO-DIFF-RFA-V3-V4.md`).
- Toàn bộ kiểm kê: 611 mục = 286 mới / 109 bỏ / 216 cập nhật (`FEATURES-V35-VS-V4.md`, số này đo với `v2.0.16`, phải đo lại).
- Nhóm nặng nhất: luồng duyệt (70 điểm rủi ro cao), phiếu RFA, cài đặt nghiệp vụ.
- Phạm vi: chỉ app RFA và các lõi liên quan. Chưa gồm AM/TMS, DMS, TVTL, Intranet, Dataroom.

| Bước | Việc | Thời gian | Đầu ra |
|---|---|---|---|
| D0 | Tạo branch `doji/v3.0.1` từ tag nền ở 7 repo. Lấy config prod Doji, bản sao DB, SRS Doji. Chốt PM Doji và người quyết | 1 ngày | Branch, config, người quyết |
| D1 | Phân loại 611 mục vào `LEDGER` theo 3 case. Làm theo thứ tự rủi ro: luồng duyệt → phiếu RFA → cài đặt → còn lại. Soi trước 13 hàm bớt hành vi, 6 hàm bị bỏ, route `recall-workflow` mất | 3–4 ngày | Sổ đủ, điểm "chưa rõ" gửi PM Doji |
| D2 | **Backend**, đúng thứ tự `entity → lib → core → rfa`. Mỗi điểm một commit, qua AI-delivery | 1.5 tuần | Backend Doji chạy trên nền `v3.0.1` |
| D3 | **Frontend** (`core` → `admin`, `rfa`). Phần lớn 611 mục nằm ở đây, chạy song song D2 khi API đã ổn | 1.5–2 tuần | FE Doji chạy trên nền |
| D4 | Test: ghi request/response của Doji ở branch cũ làm chuẩn, test từ SRS, test cờ, E2E trên SIT | 1 tuần (một phần chạy cùng D2, D3) | Báo cáo test, mọi lệch có trong sổ |
| D5 | Migrate và seed trên bản sao DB Doji (nhóm bắt buộc, nhóm seed, nhóm kiểm kê). Chạy hai lần, thử đường lùi | 3–4 ngày | Script migrate đã thử |
| D6 | UAT với người dùng Doji, chạy thử cutover, kế hoạch lùi | 1 tuần | Go/no-go |

**Cách xử lý từng case ở Doji:**
- **Doji có, `v3.0.1` không (109 mục):** hỏi "khách khác có dùng không". Có thì gộp một implementation. Chỉ Doji dùng thì bọc cờ AppSetting `<MIỀN>_<TÍNH_NĂNG>_ENABLED` (không chứa tên khách), mặc định tắt. Chỉ chấp nhận bỏ khi PM Doji xác nhận bằng văn bản.
- **`v3.0.1` có, Doji không (286 mục):** nhận. Chạy test với config Doji. Báo PM, tính năng nào đổi luồng cũ của Doji thì mặc định tắt.
- **Cả hai có, khác nhau (216 mục):** theo SRS nếu SRS rõ. Không rõ thì dừng và hỏi. Hai logic cùng hợp lệ thì thành cấu hình.

**Rủi ro riêng của Doji:**
- Khoảng một nửa số dòng FE chỉ được phân tích từ diff, chưa chạy thật, nên D3 có thể phình ra.
- Một phần ba thay đổi backend chỉ là định dạng lại code (`prettier`). Phải lọc bỏ trước khi đọc, không thì tốn thời gian.
- Hạ tầng: asset đổi đường dẫn (`assetsDir:'rfa'`), cổng dev đổi 26017 → 26117. Rule Caddy/IIS/SharePoint của Doji phải sửa theo.
- Doji hiện hầu như không có test tự động, nên chuẩn so sánh phải ghi từ hành vi thật.

---

## 3. Lịch tuần này (đến 11/12)

| Ngày | Việc | Có gì cuối ngày |
|---|---|---|
| T2 07/12 | GĐ1. Bắt đầu D0, D1 của Doji (mục 2A) | Nền có tag, SRS có ID, danh sách xin cấp đã gửi |
| T3 08/12 | D1: phân loại 611 mục của Doji, dry-run backend. GĐ2 bắt đầu bằng bug đã biết. GĐ3 xin quyền và onboard | Số liệu lệch Doji đo lại với `v3.0.1` |
| T4 09/12 | D1 xong, ma trận cờ Doji. Chạy dry-run sơ bộ các khách v4. GĐ3 chạy thử vòng BA → dev → test | Ma trận cờ bản nháp. **Kiểm ở đây AI-delivery có dùng được không** |
| T5 10/12 | Lát dọc Doji: một luồng (tạo phiếu → trình → duyệt) đi hết GĐ4 → GĐ5 | Một luồng gộp và test xanh |
| T6 11/12 | Tổng hợp, báo cáo, kế hoạch merge chi tiết cho khách còn lại | Báo cáo gửi sếp, ước lượng đã chỉnh theo số liệu |

## 3A. Hạn có hợp lý không

**11/12 không hợp lý nếu hiểu là "Doji lên `v3.0.1` xong".** Chỉ Doji đã cần khoảng 5–6 tuần theo bảng ở mục 2A, trong khi còn 5 ngày. 11/12 hợp lý như **mốc M1** (xem dưới).

Đề xuất chia mốc:

| Mốc | Ngày đề xuất | Làm được gì | Điều kiện |
|---|---|---|---|
| **M1** | **11/12/2026** | Nền `v3.0.1` có tag. SRS có ID. Sổ lệch của Doji (D0, D1) đã phân loại. Ma trận cờ bản nháp. Một lát dọc (tạo phiếu → trình → duyệt) của Doji chạy qua AI-delivery và test xanh. Báo cáo ước lượng đã chỉnh bằng số đo thật | Config prod Doji và quyền AI-delivery có trước T3 |
| **M2** | **08/01/2027** | Doji chạy trên nền `v3.0.1` ở SIT: backend và frontend xong (D2, D3), test từ SRS và test cờ xanh | M1 đạt. Không có thêm điểm "chưa rõ" lớn. Có tính nghỉ lễ 01/01 |
| **M3** | **22/01/2027** | Migrate đã thử trên bản sao DB, UAT Doji xong, có kế hoạch cutover và lùi, go/no-go | PM Doji và người dùng có mặt UAT. SIT và bản sao DB sẵn sàng |
| **M4** | **tháng 2/2027** | Các khách v4 còn lại gộp vào nền, mỗi khách khoảng 1–2 tuần (tính lại sau M2, vì cờ và quy trình đã có) | Sau Doji mới ước lượng chắc được |

Đây là ước lượng thô của một người cộng AI. Dễ lệch nhất là D3 (frontend) và thời gian chờ người quyết. **Chỉnh lại các mốc M2–M4 vào T4 (09/12)** khi đã có số dry-run thật. Nếu sếp bắt buộc Doji xong sớm hơn M2, phương án là thêm người cho frontend hoặc cắt phạm vi, chứ nhanh hơn một mình thì khó.

---

## 4. Phân vai người và AI

| Việc | AI | Người |
|---|---|---|
| Diff, kiểm kê, dry-run | Chạy, tổng hợp | Duyệt số liệu |
| Phân loại điểm lệch | Gợi ý nhãn, tìm bằng chứng | Quyết nhãn, nhất là điểm bỏ và điểm chưa rõ |
| Port, giải conflict, viết cờ | Viết nháp | Review diff |
| Sinh và chạy test | Sinh từ SRS, chạy | Duyệt test, đọc kết quả |
| Hai logic khác nhau, chọn cái nào | Nêu khác biệt | Quyết |

## 5. Rủi ro và cách giảm

| Rủi ro | Giảm bằng |
|---|---|
| Chưa có số liệu dry-run, chưa biết repo nào conflict nhiều | Chạy dry-run ở T2–T3, chỉnh ước lượng sau đó |
| AI-delivery nằm ngoài repo, chưa rõ quyền và giới hạn | Xin quyền ngay T2, chạy thử T4 |
| Hầu như chưa có test tự động | Test dựng mới từ SRS; ưu tiên test cờ và kiểm kê |
| SRS không khớp hành vi khách đang chạy | Ở GĐ4 so SRS với config prod; nếu cần, ghi request/response thật trên SIT làm chuẩn so sánh |
| Điểm chưa rõ phụ thuộc người ngoài | Gửi danh sách câu hỏi sớm, gom thành một đợt |
| Lượng code đổi lớn, khó review | AI review trước, người chỉ đọc điểm AI đánh dấu và điểm rủi ro cao |
| Doji khác kiến trúc | Làm đầu tiên, port từng điểm lên nền `v3.0.1` chứ không `git merge` |
| Số liệu Doji dựa trên đọc code, chưa chạy thật | Đo lại bằng dry-run trước khi cam kết ước lượng |

## 6. Cần có ngay

| Cần | Cho GĐ | Ai cấp |
|---|---|---|
| Danh sách khách và branch tương ứng | 1 | Người nắm danh sách khách |
| Xác nhận nền (`v3.0.1` hay bản khác) | 1 | Chủ sản phẩm |
| SRS mới nhất | 1, 3 | BA |
| Config prod từng khách | 4 | DevOps hoặc PM |
| Quyền vào AI-delivery | 3 | Người quản AI-delivery |
| SIT và bản sao DB | 5, 6 | DevOps |
| Quyền tạo branch, tag, pipeline | 1, 5 | Admin ADO |
| Người quyết điểm chưa rõ, PM từng khách | 4, 5 | Quản lý dự án |

## 7. Đã chốt và còn mở

**Đã chốt:**
1. Nền: `v3.0.1`.
2. Doji là khách đầu tiên.
3. Một bản chạy chung, khách chỉ khác ở cấu hình.

**Còn mở:**
1. Mốc 11/12 có được sếp chấp nhận là M1 không (xem mục 3A).
2. Khách v4 còn lại: `git merge` thật hay port từng điểm. Quyết sau khi có số dry-run.
3. Doji có chạy AM/TMS, DMS, TVTL, Intranet, Dataroom cần nâng cấp cùng đợt không. Hiện kế hoạch chỉ gồm RFA.
