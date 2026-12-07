# Xử lý 3 case lệch khi merge, và cách kiểm tra sau merge

> Bổ sung cho `PLAN-SCHEDULE.md`. Ví dụ lấy từ `FEATURES-V35-VS-V4.md` (đọc code, chưa chạy thật).
> Quy ước: "cũ" = code khách (v35/Doji, branch khách), "mới" = bản chuẩn v4 theo SRS.

---

## PHẦN 1. CẦN LÀM GÌ

### 1.0. Việc chuẩn bị chung (làm một lần, trước khi xử lý từng điểm)

1. **Lập sổ `LEDGER.md` (hoặc Excel)**: mỗi điểm lệch một dòng. Cột:
   `ID | vùng | case (1/2/3) | SRS ref | bằng chứng cũ (file:dòng) | bằng chứng mới (file:dòng) | nhãn A-F | cờ | migrate? | test ID | người quyết | trạng thái`.
   Nguồn đổ vào: bảng mục 21 của `FEATURES-V35-VS-V4.md` (611 mục: Mới 286 / Bỏ 109 / Cập nhật 216) và `report/deep/`, `report/inventory/`.
2. **Chốt cơ chế cờ theo khách** (điều kiện bắt buộc trước khi xử lý case 1 và 2):
   - BE: một service đọc `AppSetting` (tên theo quy ước enum `AppSettingCode`: IN HOA, tiền tố theo miền, hậu tố `_ENABLED`, không chứa tên khách), mặc định **tắt**, seed giá trị theo khách.
   - FE: cờ lấy từ cấu hình chạy (runtime), không bake lúc build, để một bản build dùng cho nhiều khách.
   - Mỗi cờ ghi trong ma trận **khách × cờ**, kèm nhãn "tạm" hoặc "lâu dài".
3. **Chốt người quyết** cho từng vùng (BE RFA, BE Core, FE RFA, FE Core, Admin) để điểm loại F không bị treo.
4. **Đóng băng baseline**: tag v4, build xanh gốc, ghi lại. Mọi so sánh sau này dùng tag này.

### 1.1. Case 1: Cũ có, mới không có

Mục tiêu: v4 giữ nguyên, tính năng cũ được đưa lên (nếu còn cần), không ảnh hưởng khách khác.

Các bước cho mỗi điểm:

| Bước | Việc | Đầu ra |
|---|---|---|
| 1 | Tra SRS: có yêu cầu không? | có → v4 thiếu = bug (D). Không → tùy biến khách (C) hoặc bỏ (E) |
| 2 | Hỏi người quyết: khách còn dùng không? Khách khác có dùng không? | quyết định C hoặc E, ghi lý do |
| 3 | Đọc diff thật ở cũ, tìm chỗ tương ứng ở v4 (v4 đã đổi cấu trúc nên không port theo tên file) | vị trí port |
| 4 | Nếu nhiều khách cùng có: so logic các bản, viết **một** implementation, chỗ khác nhau thành tham số | 1 đoạn code + 1 cờ |
| 5 | Viết trên nền v4, bọc cờ (bật cho khách sở hữu, tắt cho khách khác) | 1 commit/điểm |
| 6 | Viết test: cờ bật chạy đúng, cờ tắt không đổi gì | test ID vào sổ |
| 7 | Cập nhật sổ, ghi cờ vào ma trận | |

Ví dụ thật từ repo:
- Nút **Phê duyệt lại** và **Ký số nhúng trên Mobile** có ở Doji, mất ở v4 (fe-rfa-a R05, R06) → case 1, loại C nếu Doji còn cần.
- 4 option loại yêu cầu `ignoreApprover`, `wfActionToDisableUpload`, `disableCommentWFActions`, `disableShareWFActions`: v4 vẫn đọc nhưng không còn `Form.Item` → hai lựa chọn: port lại UI, hoặc sửa dữ liệu trong DB (cần ghi vào danh sách migrate).
- Route `recall-workflow` v4 không còn.
- App xe của Fecon: v4 xóa nhưng Fecon còn dùng → **không merge phần xóa**, giữ lại sau cờ.

**Cảnh báo:** merge "việc xóa" là cách phổ biến nhất làm khách khác mất tính năng. Mọi điểm "Bỏ" (109 mục) phải được người quyết duyệt trước khi chấp nhận xóa.

### 1.2. Case 2: Cũ không có, mới có

Mục tiêu: khách cũ nhận tính năng mới, nhưng hành vi hiện tại của họ không đổi ngầm.

| Bước | Việc | Đầu ra |
|---|---|---|
| 1 | Tính năng mới có làm đổi **luồng cũ** của khách không? (thêm bước duyệt, đổi quyền, đổi field bắt buộc, đổi cách tính) | có / không |
| 2 | Không đổi luồng cũ → nhận nguyên (A) | ghi sổ, đưa vào test |
| 3 | Có đổi → bọc cờ, mặc định **tắt** với khách cũ (B) | cờ vào ma trận |
| 4 | Tính năng mới cần **dữ liệu**: migration (entity/cột mới), seed (AppSetting), quyền mới | danh sách migrate, seed |
| 5 | Quyền mới: cấp cho các Role của khách (mục 12.2 danh sách quyền mới) | script seed quyền theo role |
| 6 | Viết test: khách cũ chạy luồng cũ ra **kết quả giống trước** | test ID |

Ví dụ thật:
- **Button Policy BE (28 policy)**: logic hiển thị/cho phép nút chuyển sang BE. Nếu quy tắc mới khác cách Doji đang chạy thì đổi hành vi nút → cần so và có thể phải bọc cờ.
- `POST /requests/update-position-sign` + cột `RFAAttachmentEntity.pos`: cần **migrate** thêm cột.
- Cổng quyền `ManageDataRoom`: quyền mới, **phải cấp cho role** của khách, nếu quên thì người dùng mất truy cập.
- Cột "Nhóm yêu cầu" ở 3 báo cáo: tính năng thêm, ít rủi ro (A).

### 1.3. Case 3: Cả hai có nhưng conflict

Mục tiêu: chọn đúng logic, không chọn bừa.

1. **Phân loại conflict**
   - *Văn bản* (cùng dòng bị sửa): đọc ý định hai bên, giải tay.
   - *Logic* (hai hướng khác nhau cho cùng việc): phải ra quyết định.
   - *Ngữ nghĩa* (git merge sạch nhưng hành vi đổi): chỉ tìm được bằng test và golden-diff, không thấy ở diff.
2. **Cây quyết định cho conflict logic**
   ```
   SRS quy định rõ?            -> theo SRS
   Không rõ, một bên là bug fix -> chọn bên fix, ghi lý do
   Hai bên đều hợp lệ vì khách khác thật -> giữ cả hai, đặt sau cờ
   Vẫn không rõ                -> loại F: dừng, hỏi người quyết (không đoán)
   ```
3. **Viết ra hai logic** vào sổ (một dòng mỗi bên) trước khi quyết, để người duyệt thấy khác biệt.
4. **Test cả hai nhánh** nếu giữ cả hai (cờ bật và cờ tắt).

Ví dụ thật:
- **Logic tính người duyệt (approver)** (mục 19): v35 và v4 khác kiến trúc, mục 19.3 có điểm nghi lỗi ở v4. Đây là vùng rủi ro cao nhất, cần test từng kiểu chọn người duyệt trước khi chốt.
- **AppSetting bị bỏ hoặc thay thế** (mục 11): hai bên cùng đọc một khái niệm nhưng bằng cơ chế khác → phải map giá trị cũ sang cơ chế mới, nếu không khách mất cấu hình.
- Điểm loại F đã biết: approver, WorkShift, role import.

### 1.4. Thứ tự thực hiện (để không phải làm lại)

1. Điểm có **migrate/entity** trước (case 2 bước 4), vì các phần khác dựa vào schema.
2. Backend theo thứ tự repo: entity → lib → core → rfa. Sau mỗi repo nền, publish bản snapshot cho repo sau.
3. Frontend: core → admin / rfa.
4. Trong mỗi repo: case 3 (quyết định) → case 1 (port) → case 2 (nhận mới).

---

## PHẦN 2. SAU KHI MERGE: KIỂM TRA THẾ NÀO

Nguyên tắc: từ **rẻ đến đắt**, lớp trước đỏ thì dừng. Mỗi lớp có tiêu chí đạt/không đạt rõ ràng.

### Lớp 0. Sổ đã đóng

- Không còn dòng nào ở trạng thái F hoặc để trống.
- Mỗi dòng nhãn B/C có cờ trong ma trận và có test ID.
- **Cách kiểm:** script đếm dòng theo trạng thái. Tiêu chí: 0 dòng chưa quyết.

### Lớp 1. Kiểm kê tự động: "merged có đủ không?"

Chạy lại bước kiểm kê của `diff_v35_v4.py` trên bản **đã merge** so với bản cũ của khách, so từng loại thành phần: **route BE, `@Permissions`, entity/cột, enum, AppSetting, job, route FE, component**.

Tiêu chí:
- Mọi thành phần có ở bản cũ của khách phải có ở bản merge, **trừ** các dòng loại E đã duyệt.
- Mọi thành phần mới ở v4 phải có ở bản merge.
- Phần chênh còn lại phải khớp ID trong sổ.

Đây là cách bắt "mất tính năng vì merge cả việc xóa" mà không cần chạy app.

### Lớp 2. Diff giải thích được

```
git diff --stat <branch khách>..<branch merge>
```
Mọi khác biệt phải thuộc một trong ba loại: (a) tính năng mới v4 đã nhận (A), (b) code khách khác đã bọc cờ tắt, (c) quyết định có trong sổ. Dòng nào không giải thích được là rủi ro: điều tra trước khi đi tiếp. Dùng `git show --remerge-diff` để xem lại các commit merge đã giải conflict.

### Lớp 3. Tĩnh: build, kiểu, lint

Theo `PLAN-AUTOTEST.md` T1-T2, theo thứ tự repo `entity → lib → core → rfa → frontend`:
- `nx build` từng repo.
- `tsc --noEmit`.
- Lint nếu repo có cấu hình.
- So danh sách env var, route, quyền giữa hai bản.

Tiêu chí: xanh cả ba. Đỏ thì dừng.

### Lớp 4. Test đặc tả sinh từ SRS (cái bạn nêu ở plan.text mục 4)

Cách làm:
1. Mỗi yêu cầu SRS → một hoặc vài **test case** (Given/When/Then). AI sinh nháp từ SRS, người duyệt.
2. Mỗi test case gắn **ID yêu cầu**, để truy vết yêu cầu → test → kết quả.
3. Chạy **mỗi test cho từng hồ sơ khách** (cấu hình cờ + dữ liệu của khách đó). Kết quả là bảng **yêu cầu × khách**.
4. Công cụ: API test (Jest + supertest hoặc script HTTP) cho BE, Playwright cho FE.

Bộ **smoke tối thiểu** (5-10 kịch bản, theo `PLAN-AUTOTEST.md` mục 7): đăng nhập; danh sách + lọc + tìm; tạo → trình → duyệt; upload/tải tệp; một luồng đặc thù từng khách.

Tiêu chí: 100% smoke đạt cho mọi khách đã gộp. Các test SRS không đạt phải có lý do trong sổ.

### Lớp 5. Test cờ (bắt xung đột ngữ nghĩa)

Với mỗi cờ trong ma trận:
- **Cờ bật** (khách sở hữu): hành vi đúng như bản cũ của khách.
- **Cờ tắt** (khách khác): hành vi **giống** bản v4 chuẩn, không có dấu vết của code khách kia.

Đây là test quan trọng nhất cho rủi ro lớn nhất ("hành vi khách bị đổi ngầm").

### Lớp 6. Golden-diff API

1. Dựng hai môi trường trên **cùng bản sao DB** của khách X: (a) branch cũ của khách, (b) bản merge với cấu hình của khách X.
2. Chạy cùng một bộ request (smoke + request lấy từ SRS) vào cả hai.
3. Chuẩn hóa response (bỏ id sinh tự động, timestamp), so từng cặp.
4. Mọi chênh lệch phải thuộc loại A hoặc B đã ghi trong sổ. Chênh lệch không giải thích được = lỗi, hoặc điểm lệch còn sót.

Quy tắc an toàn: chỉ chạy trên SIT/DB sao chép, dùng project compose riêng, không đè SIT đang dùng.

### Lớp 7. Migrate và cấu hình

Trên **bản sao DB thật** của từng khách:
1. Backup, chạy migration. Kiểm: chạy hai lần không lỗi (idempotent), số bản ghi không đổi, cột mới không null ngoài ý muốn.
2. Chạy seed: AppSetting, quyền mới theo role.
3. Chạy lại smoke và golden-diff **sau** migrate.
4. Thử đường lùi: restore backup hoặc script đảo ngược (nhóm A).
5. Kiểm kê nhóm C (dữ liệu cũ cần chuyển, ví dụ 4 option loại yêu cầu mất UI) trước khi migrate.

### Lớp 8. Các điểm rủi ro đã biết, phải test riêng

Từ mục 14 và 19.3 của `FEATURES-V35-VS-V4.md` (đọc code, chưa chạy):
- Logic tính người duyệt: từng kiểu chọn người duyệt, kể cả điểm nghi lỗi ở 19.3.
- Quyền thiếu `@Permissions` ở v4 (recycle-bin, notifications sync, guide-manuals, sidebar-configs, excel-template upsert): kiểm tra user không có quyền gọi vào có bị chặn không.
- `users/find-one`/`findAll` lộ `twoFactorSecret`, `identification`, `tin`: kiểm response.
- Cron và job không đổi (ví dụ `auto-cancel-overdue`): chạy thử không bị trùng.
- Hard-code `192.168.1.25:8001` (chatbot): đổi sang cấu hình theo môi trường.

### Lớp 9. UAT và điều kiện go/no-go

- Người nghiệp vụ chạy thử trên SIT với cấu hình từng khách.
- Chốt trước điều kiện lên production: build xanh, smoke 100%, golden-diff không còn chênh lệch lạ, migrate thử đạt, đường lùi đã thử.
- Chuyển từng khách một, khách rủi ro thấp trước.

### Báo cáo cuối

| Bảng | Nội dung |
|---|---|
| Repo × lớp | đạt / hỏng / bỏ qua, link lần chạy |
| Khách × kịch bản | đạt / hỏng, ảnh chụp nếu hỏng |
| Yêu cầu SRS × khách | truy vết yêu cầu → test → kết quả |
| Cờ × khách | giá trị cờ và kết quả test bật/tắt |
| Chưa có kiểm tra | điểm không được test nào bao phủ, file đã sửa, khách liên quan, để duyệt tay |

---

## Hạn chế cần nói rõ

- Số liệu trong `FEATURES-V35-VS-V4.md` dựa trên đọc code, chưa chạy build hay staging thật. Khoảng một nửa dòng FE đọc từ diff token chứ không đọc code.
- Hiện hầu như chưa có test trong các repo (`PLAN-AUTOTEST.md` mục 2), nên lớp 4-6 là **dựng mới**, không phải nâng cấp.
- Lớp 6-7 cần SIT riêng và bản sao DB của từng khách. Chưa có thì chỉ làm được lớp 0-5.
- Với 5 ngày và 1 người, ưu tiên lớp 0-3 cho tất cả khách đã gộp, lớp 4-7 cho 1-2 khách ưu tiên.
