# Việc cần làm để đáp ứng yêu cầu (bản cập nhật: chỉ Doji và v2.0.16)

> **LƯU Ý:** phạm vi bên dưới (chỉ Doji và v2.0.16) đã bị thay thế. Bài toán thật là đồng bộ **tất cả khách**, mỗi khách một branch, về một version. Xem **`PLAN-UNIFIED.md`** là bản chính. File này giữ lại để tham khảo phần Doji.

> **Phạm vi hiện tại:** chỉ có hai bản: **Doji** (v35, `deploy/doji` ở `ngo-backend`/`ngo-frontend`) và **v2.0.16** (v4, 7 repo). Không gộp từng nhóm v35 với nhau hay v4 với nhau nữa. Merge thẳng hai bản vào nhau.
> Các khách v4 khác (kdi, sun, fecon, afo, phulong) và Track 1 (`PLAN-MERGE.md`) **ra khỏi phạm vi** đợt này.
> Bắt đầu từ bước 2 của yêu cầu. Hạn 11/12/2026. Hôm nay 07/12. Nhân lực: 1 người + AI.

## 1. Cái này đơn giản hơn kế hoạch cũ ở đâu

- Chỉ một cặp so sánh: Doji (khách) với v2.0.16 (version mới). Không có bước gộp nhóm.
- **Phân tích đã có sẵn:** `FEATURES-V35-VS-V4.md` (611 mục: Mới 286 / Bỏ 109 / Cập nhật 216), `report/deep/`, `report/inventory/`, `doji/PLAN-DOJI-UPGRADE.md`, `MERGE-EXECUTION-PLAN.md`, `MERGE-TEST-MIGRATE-RISK.md`. Đây là Track 2 đã làm gần đủ phần phân tích, chưa chạy phần thực thi.
- "Version mới" = v2.0.16, "khách" = Doji, nên "có ở khách không có ở mới" = tùy biến Doji mất ở v4, "có ở mới không có ở khách" = tính năng v4 thêm.

**Lưu ý về chữ "merge":** v4 đã đổi kiến trúc (tách API core/rfa, `@ngo/core` private, 7 repo thay vì 2). `git merge` thẳng sẽ ra rất nhiều conflict và dễ giữ nhầm bản cũ. Nên "merge" ở đây là **gộp theo chức năng**: lấy v2.0.16 làm nền, đưa từng điểm của Doji lên, mỗi điểm một commit. Kết quả vẫn là một version chứa cả hai.

## 2. Yêu cầu → việc phải làm

| # | Yêu cầu | Việc phải làm | Đã có | Còn thiếu |
|---|---|---|---|---|
| R2 | Chọn version mới nhất | Xác nhận hai bản: Doji = `deploy/doji`, v4 = tag `v2.0.16`. Kiểm tra trên ADO có bản nào mới hơn không. Build xanh gốc cả hai | Phân tích dựa trên hai bản này | Chưa chạy build gốc. Cần fetch lại ref (số cũ đo 09-29) |
| R3 | Gộp Doji và v2.0.16 | v4 làm nền. Port từng điểm lệch của Doji theo 3 case. Mỗi điểm một commit trên branch `doji/v4-port` | 611 mục đã kiểm kê | Sổ `LEDGER.md`. Cơ chế cờ. Người quyết điểm loại F |
| R4 | Phân tích vênh Doji với v2.0.16 | Chuyển 611 mục thành sổ, phân loại A-F, kiểm tra lại mục còn "Suy luận" bằng đọc code thật | Mục 21 của `FEATURES-V35-VS-V4.md`. Khoảng một nửa dòng FE mới đọc từ diff token | Xác nhận các mục "Suy luận", các mục "Chưa" (DMS), mục 15 còn mở |
| R4.1 | Có ở Doji, không có ở v4 | Quyết định giữ hay bỏ, port lên v4 sau cờ | 109 mục "Bỏ" | Người quyết Doji còn dùng hay không. Không merge phần xóa nếu còn dùng |
| R4.2 | Có ở v4, không có ở Doji | Ghi log, test với config Doji, thông báo PM | 286 mục "Mới" | Config prod Doji. Mẫu log. PM của Doji |
| R4.3 | Conflict | Phương án để cấu hình được | 216 mục "Cập nhật". Mục 19 (approver), mục 11 (AppSetting bỏ) | Cơ chế cấu hình. Bảng phương án |
| R5 | Áp dụng AI-delivery cho bản mới, chạy full quy trình | BA → dev → test trên v2.0.16, nguồn là SRS | Không có trong repo | Quyền AI-delivery, SRS mới nhất, định nghĩa "full quy trình" |
| R6 | Nâng cấp test tự động | Pipeline build + tsc, kiểm kê tự động, smoke, test từ SRS, golden-diff | `PLAN-AUTOTEST.md` (kế hoạch) | Toàn bộ bộ test, SIT riêng, bản sao DB Doji |

## 3. Xử lý 3 case (Doji vs v2.0.16)

| Case | Ý nghĩa ở đây | Cách xử lý | Đầu ra |
|---|---|---|---|
| Có ở Doji, không có ở v4 | Tùy biến Doji mất ở v4 | Tra SRS. Còn cần thì port lên v4, bọc cờ bật cho Doji (loại C), hoặc sửa bug v4 nếu SRS yêu cầu (D). Không còn dùng thì bỏ, ghi lý do (E) | Commit port, cờ, dòng sổ |
| Có ở v4, không có ở Doji | Tính năng v4 thêm | Ghi log, test với config Doji, **thông báo PM**. Nếu đổi luồng cũ của Doji thì bọc cờ, mặc định tắt (B) | Log, kết quả test, thông báo PM |
| Cả hai có, conflict | Hai bên làm hai hướng | Đưa phương án **cấu hình được**. Chưa rõ thì loại F, dừng và hỏi | Bảng phương án, cờ |

Ví dụ thật trong repo:
- Case 1: nút "Phê duyệt lại" và ký số nhúng Mobile (fe-rfa-a R05, R06). 4 option loại yêu cầu `ignoreApprover`, `wfActionToDisableUpload`, `disableCommentWFActions`, `disableShareWFActions` (v4 đọc nhưng không còn UI).
- Case 2: Button Policy BE (28 policy). Cột `RFAAttachmentEntity.pos` (cần migrate). Quyền `ManageDataRoom` (cần cấp cho role Doji, mục 12.2).
- Case 3: logic tính người duyệt (mục 19, điểm nghi lỗi 19.3). AppSetting bị bỏ hoặc thay thế (mục 11).

Mẫu log case 2 (để thông báo PM):
`ID | tính năng mới | hành vi nào đổi với Doji | cờ mặc định | kết quả test với config Doji | cần PM xác nhận`.

## 4. Thứ tự thực hiện (theo `MERGE-EXECUTION-PLAN.md`)

| GĐ | Việc |
|---|---|
| 0 | Đóng băng nền, lập `LEDGER.md`, build xanh gốc |
| 1 | Nền tảng build và env |
| 2 | Dữ liệu và entity (migrate) |
| 3 | Core BE |
| 4 | RFA workflow |
| 5-6 | Nghiệp vụ mở rộng, jobs, và FE (song song) |
| 7 | Hồi quy, UAT, thử cutover |

Trong 5 ngày chỉ kịp GĐ 0 đến 3 chắc chắn, GĐ 4 một phần.

## 5. Đầu vào còn thiếu

| Cần | Cho việc | Ai cấp |
|---|---|---|
| Config prod Doji | R4.2, R6 | DevOps hoặc PM |
| SRS mới nhất | R4, R5, R6 | BA |
| Truy cập AI-delivery và mô tả quy trình | R5 | Người quản AI-delivery |
| Người quyết điểm loại F (approver, WorkShift, role import) và người quyết phía Doji | R4.3 | Chủ sản phẩm |
| Registry/credential gói `@ngo/*`, cách build FE cho Doji | R3 | DevOps |
| SIT riêng và bản sao DB Doji | R6 | DevOps |
| Quyền tạo branch/tag, pipeline kiểm tra | R3, R6 | Admin ADO |
| PM của Doji | R4.2 | Quản lý dự án |

## 6. Lịch (T2 07/12 → T6 11/12)

| Ngày | Luồng A: version và vênh | Luồng B: AI-delivery và test |
|---|---|---|
| **T2 07/12** | R2: chốt Doji và v2.0.16, fetch ref, build xanh gốc. Lập `LEDGER.md` từ 611 mục | Xác định quy trình AI-delivery. Lấy SRS mới nhất và config prod Doji |
| **T3 08/12** | R4: phân loại case, kiểm lại mục "Suy luận" bằng đọc code. Gửi danh sách loại F cho người quyết | R6: pipeline build + tsc. Script kiểm kê tự động |
| **T4 09/12** | Chốt cơ chế cấu hình. R3: port nhóm migrate/entity và BE core. Gửi log case 2 cho PM | R5: chạy AI-delivery với một tính năng mẫu từ SRS |
| **T5 10/12** | R3: port BE RFA workflow và nghiệp vụ. Lập bảng phương án cấu hình case 3 | R6: smoke cho Doji. Test sinh từ SRS. Dùng AI-delivery để port |
| **T6 11/12** | Kiểm tra sau merge (kiểm kê, diff, build, test cờ). Kiểm config và migrate nếu có bản sao DB | Hồi quy, báo cáo, go/no-go |

## 7. Cái đạt được trong 5 ngày (trung thực)

- **Đạt chắc:** chốt hai bản, sổ `LEDGER.md` phân loại 611 mục, danh sách loại F gửi người quyết, log case 2 gửi PM, bảng phương án cấu hình, pipeline build + tsc, kiểm kê tự động.
- **Đạt nếu đầu vào có sớm:** port migrate/entity và BE core, AI-delivery chạy một vòng, smoke cho Doji.
- **Khó đạt trong hạn:** port đủ 611 mục (đặc biệt FE: khoảng 520 mục), test từ SRS đầy đủ, golden-diff, test migrate. Chuyển đợt 2 nếu thiếu SIT hoặc bản sao DB.
