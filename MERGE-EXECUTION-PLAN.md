# Kế hoạch thực thi merge: Doji v35 → nền v4 `v2.0.16` (cách làm, thao tác, flow)

> Dành cho: người quyết định merge (PM/tech lead Doji) và dev sẽ review.
> Tài liệu này là **cách thực thi code merge**. Phân tích vênh: [FEATURES-V35-VS-V4.md](FEATURES-V35-VS-V4.md). Kế hoạch tổng thể (test/migrate/cutover): [PLAN-DOJI-UPGRADE.md](PLAN-DOJI-UPGRADE.md), [MERGE-TEST-MIGRATE-RISK.md](MERGE-TEST-MIGRATE-RISK.md). Chưa có thao tác nào được chạy; đây là kế hoạch.

---

## 1. Chiến lược chọn

**Lấy v4 làm nền, port lại tùy biến Doji** (không merge v4 vào nhánh Doji).

| | Port Doji lên nền v4 (chọn) | Merge v4 vào `deploy/doji` |
|---|---|---|
| Xung đột | Ít: chỉ chạm các điểm Doji tùy biến | Rất nhiều: v4 đổi kiến trúc (tách API core/rfa, `@ngo/core` private, build FE, entity) |
| Lịch sử git | Nhánh mới, không đụng v35 | Trộn lịch sử hai dòng khác repo/cấu trúc |
| Rủi ro mất tính năng v4 | Thấp | Cao (dễ giữ nhầm bản cũ khi giải xung đột) |
| Rollback | Bỏ nhánh | Phải revert merge |

Hệ quả: **mỗi điểm vênh phải được phân loại** (mục 3) rồi mới đụng code.

## 2. Chuẩn bị (làm 1 lần, không sửa code)

| Bước | Việc | Kết quả |
|---|---|---|
| 2.1 | Đóng băng nền: v4 = tag `v2.0.16` (7 repo `backend-rfa`, `backend-core`, `backend-core-entity`, `backend-core-lib`, `frontend-rfa`, `frontend-admin`, `frontend-core`); v35 = `deploy/doji` tại commit hiện tại, ghi SHA | `merge-work/BASELINE.md` |
| 2.2 | Tạo nhánh `doji/v4-port` từ tag `v2.0.16` ở từng repo v4. **Không đụng** `deploy/doji` | Nhánh port, v35 nguyên vẹn |
| 2.3 | Tạo sổ theo dõi `merge-work/LEDGER.md`: mỗi dòng = 1 điểm vênh (ID lấy từ mục 1–20 của FEATURES), cột: phân loại, trạng thái, commit, test, ghi chú | Nguồn sự thật tiến độ |
| 2.4 | Dựng build/test cơ sở trên nền v4 sạch: cài dependency, build BE/FE, chạy test sẵn có. Ghi lại kết quả "xanh gốc" | Biết lỗi nào là của v4 chứ không phải do port |
| 2.5 | Với gói nội bộ (`@ngo/backend`, `@ngo/backend-entity`, `@ngo/core`): chốt đúng một phiên bản dùng chung (mục 20.1.12, 20.1.18) | Hết lệch phiên bản |

Cần từ bạn trước khi sang bước 3: **registry/credential cho gói nội bộ** và **cách build FE cho Doji** (v4 không có env `dojisit/dojiprod/dojiuat`).

## 3. Phân loại từng điểm vênh (quy tắc quyết định)

Mỗi điểm thuộc đúng một loại:

| Loại | Điều kiện | Hành động |
|---|---|---|
| **A. Dùng v4** | Hành vi v4 chấp nhận được, không có yêu cầu Doji | Không sửa code; ghi vào LEDGER, đưa vào checklist test |
| **B. Cấu hình** | v4 có cờ/AppSetting làm được hành vi Doji | Không sửa code; thêm seed/env cho Doji |
| **C. Port** | Tùy biến Doji (`[DOJI]`) mất ở v4 và vẫn cần | Viết lại trên nền v4, 1 commit/điểm, giữ phạm vi nhỏ nhất |
| **D. Sửa lỗi v4** | Bug nằm trong v4 (mục 14, 19.3, các mục "nghi lỗi") | Sửa tối thiểu + test; ưu tiên báo upstream |
| **E. Bỏ** | Doji không còn dùng | Ghi lý do, không làm |
| **F. Chờ quyết định** | Hai bên khác logic, chưa rõ Doji muốn bên nào (ví dụ tính approver, ca làm việc, mục 19) | **Dừng, hỏi bạn**, không đoán |

Với loại C, trước khi viết: đọc diff thật của file ở v35 (không dựa vào mô tả trong báo cáo), tìm chỗ tương ứng ở v4, rồi mới port.

## 4. Thứ tự thực hiện (theo giai đoạn, mỗi giai đoạn có cổng kiểm)

| GĐ | Nội dung | Nguồn trong FEATURES | Cổng qua GĐ |
|---|---|---|---|
| 0 | Chuẩn bị mục 2 | — | Build nền v4 xanh, LEDGER đã nạp |
| 1 | **Nền tảng**: build/env/Docker/pm2/Vault, script build FE Doji, phiên bản gói nội bộ, biến môi trường bắt buộc | 13.1, 20.1.10–20.1.14, 20.1.18, 20.5 | BE/FE khởi động được với env Doji ở máy dev |
| 2 | **Dữ liệu & entity**: field/entity Doji, index, seed (`EmailTemplate`, `RFANotifAction`, AppSetting + `dataType`), script migrate | 13.3, 4 (PLAN), 20.1.15 | Migrate chạy trên bản sao DB Doji không lỗi, đếm bản ghi khớp |
| 3 | **Core BE**: auth/login, quyền (`@Permissions`), role, cache `resetAll`, WorkShift | 13.2, 12, 20.1.5–20.1.9, 20.4 | Test API core xanh, quyền đúng ma trận role Doji |
| 4 | **RFA BE — workflow**: hàm lõi, `keepDecision`, approver, button policy, notification AMQP | 2, 13.4, 19, 20.1.1–20.1.3 | Chạy trọn luồng tạo→trình→duyệt→thu hồi→ký trên staging |
| 5 | **Nghiệp vụ mở rộng & jobs**: xe, phòng họp, bàn giao, nghỉ phép, VPP, liên thông, ký số; jobs | 3, 5, 10, 13.5 | Từng job chạy được 1 vòng; ký số end-to-end |
| 6 | **FE Core + RFA + Admin**: màn hình, cờ AppSetting FE, service đổi chữ ký, định dạng số, quyền admin | 9, 16, 17, 20.6, 20.7 | `tsc` + build sạch; kiểm tay màn trọng yếu |
| 7 | Hồi quy toàn bộ + UAT + cutover thử | PLAN-DOJI-UPGRADE mục 3–4 | Bộ test và UAT pass |

GĐ 1→2→3→4 làm **tuần tự** (phụ thuộc nhau). GĐ 5 và 6 chạy **song song** được sau GĐ 4.

## 5. Flow cho một điểm vênh (vòng lặp thao tác)

1. **Đọc**: dòng trong LEDGER + đoạn tương ứng trong FEATURES/gap, mở file thật ở v35 và v4.
2. **Phân loại** theo mục 3. Loại F → dừng, ghi câu hỏi vào `merge-work/QUESTIONS.md`.
3. **Viết thay đổi** (loại B/C/D) trên nhánh `doji/v4-port`, phạm vi nhỏ nhất, giữ phong cách code v4.
4. **Kiểm cục bộ**: build + type-check + lint của repo đó, chạy test liên quan. Thêm test mới cho hành vi đã port/sửa (mục 6).
5. **Commit**: một commit cho một điểm vênh. Mẫu: `port(doji): <tính năng> [LEDGER <ID>]`; nội dung nêu rõ v35 làm gì, v4 làm gì, vì sao chọn cách này.
6. **Cập nhật LEDGER**: trạng thái, SHA commit, kết quả test.
7. **Cuối giai đoạn**: chạy cổng của giai đoạn (mục 4); chỉ qua GĐ sau khi cổng xanh.

Không làm trong vòng lặp: tự đổi hành vi ngoài LEDGER, sửa hàng loạt format, nâng thư viện không cần thiết.

## 6. Kiểm thử và bằng chứng

- **Tĩnh**: build + type-check + lint từng repo sau mỗi commit; so danh sách route/entity/env giữa nhánh port và v35 để chắc không rơi mất mục `[DOJI]` loại C.
- **Unit/integration**: viết test cho các hàm đã sửa/port, ưu tiên: tính approver (mục 19.3), `WorkShift.getDueDate/getRemindDate`, `getPermissions` + import role, `keepDecision`, `DigiSignAccountService`.
- **Golden-diff API**: cùng một bộ request chạy trên v35 và nhánh port (staging, DB bản sao), so response; sai khác phải thuộc loại A/B đã ghi nhận.
- **Hồi quy nghiệp vụ**: kịch bản từng loại phiếu Doji, từng loại phê duyệt, ký số, job.
- Kết quả đưa vào LEDGER; không đánh dấu "xong" khi chưa có bằng chứng (log build/test hoặc diff response).

## 7. Cách chia việc (subagent) và giữ an toàn

- Mỗi giai đoạn chia theo repo/vùng cho nhiều agent chạy song song (như đợt quét gap), **mỗi agent một worktree riêng** để không đè file nhau; tôi review diff trước khi gộp vào `doji/v4-port`.
- Agent không được: đổi `deploy/doji`, push lên remote, chạy migrate lên DB thật, đụng secret/env thật.
- Mọi thay đổi trên DB/hạ tầng thật do người có quyền chạy theo runbook cutover (PLAN-DOJI-UPGRADE mục 4.4).

## 8. Rollback

- Code: nhánh `doji/v4-port` độc lập; hủy = bỏ nhánh, v35 không bị ảnh hưởng.
- Dữ liệu: backup trước migrate; migrate viết dạng có thể chạy lại (idempotent) và có script đảo ngược cho nhóm A (PLAN-DOJI-UPGRADE 4.1).
- Từng điểm: mỗi điểm một commit nên `git revert` lẻ được.

## 9. Điều kiện dừng và hỏi lại

Dừng và hỏi bạn khi: gặp loại F; port cần đổi hợp đồng API/entity dùng chung với module ngoài phạm vi (AM/TMS/DMS…); test nền v4 đỏ mà không rõ nguyên nhân; hai báo cáo mâu thuẫn nhau về một điểm.

## 10. Việc cần bạn chốt trước khi bắt đầu

1. Có dùng chiến lược "v4 làm nền + port Doji" (mục 1) không?
2. Vị trí làm việc: tạo nhánh trong `D:\temp7\v4\*` hay clone mới ra thư mục riêng? (Tôi đề nghị clone riêng để không đụng bản đối chiếu.)
3. Registry/credential cho `@ngo/*` và cách build FE Doji.
4. Danh sách điểm **loại F** có thể chốt trước (approver: DM/HOD kiêm nhiệm, `rule`; WorkShift; role import) — ai là người quyết định phía Doji.
5. Môi trường staging + bản sao DB Doji để chạy golden-diff có sẵn chưa.
