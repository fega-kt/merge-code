# Phương pháp luận merge code (tổng hợp từ repo)

> Tổng hợp từ: `note.txt`, `PLAN.md`, `PLAN-DIFFICULTIES.md`, `PLAN-MERGE.md`, `PLAN-AUTOTEST.md`, `doji/PLAN-DOJI-UPGRADE.md`, `MERGE-TEST-MIGRATE-RISK.md`, `MERGE-EXECUTION-PLAN.md`, `FEATURES-V35-VS-V4.md`, skill `compare-customer-vs-release`, thư mục `report/deep/`.
> Đây là tài liệu tóm tắt cách tiếp cận. Chi tiết từng bước nằm ở các file nguồn. Chưa có thao tác nào chạy trên repo thật.

## 1. Hai bài toán merge trong repo

| | Track 1: Gộp các branch khách trong v4 | Track 2: Nâng Doji (v35) lên v4 `v2.0.16` |
|---|---|---|
| Bài toán | kdi, sun, fecon, afo, phulong chạy cùng code v4 nhưng khác branch. Gộp về 1 branch `unified/v4` | Doji ở repo cũ `ngo-backend`/`ngo-frontend` (`deploy/doji`), khác cấu trúc với 7 repo v4 |
| Chiến lược | Merge thật (không cherry-pick), mỗi repo × mỗi branch nguồn là 1 PR | **Lấy v4 làm nền, port tùy biến Doji lên** (không merge v4 vào `deploy/doji`) |
| Vì sao | Giữ lịch sử merge để tool quét ticket không báo lệch lại | v4 đổi kiến trúc (tách API core/rfa, `@ngo/core` private, build FE, entity) nên merge thẳng sẽ ra rất nhiều conflict và dễ giữ nhầm bản cũ |
| Tài liệu chính | `PLAN-MERGE.md`, `PLAN-DIFFICULTIES.md` | `MERGE-EXECUTION-PLAN.md`, `doji/PLAN-DOJI-UPGRADE.md`, `MERGE-TEST-MIGRATE-RISK.md` |

Cả hai track dùng chung một khung: **đo trước, phân loại từng điểm lệch, mỗi điểm một quyết định có chủ, bọc cờ thay vì chọn một bên, kiểm bằng nhiều lớp, có đường lùi.**

## 2. Vấn đề cốt lõi (từ `note.txt` và `PLAN-DIFFICULTIES.md`)

1. Nhiều branch phát triển song song nên conflict nhiều.
2. Cùng chức năng nhưng hai branch làm hai hướng: phải so logic rồi chốt một hướng, hoặc giữ cả hai bằng cấu hình.
3. Tính năng của branch A có thể ảnh hưởng chức năng ở branch B dù git merge sạch (**xung đột ngữ nghĩa**).
4. Logic riêng của khách nằm thẳng trong file dùng chung (`workflow-*.service`, `request.dal`...), **không có công tắc**, vì hiện tách khách bằng branch chứ không bằng cờ.
5. Tính năng khách này đã bỏ nhưng khách khác vẫn dùng (ví dụ app xe của Fecon). Merge cả "việc xóa" sẽ làm khách kia mất tính năng. Đã từng phải revert một task xóa xe ở branch Fecon.
6. Không có trunk chung: nhánh là version (`v2.0.x`), không đơn điệu. Repo phụ thuộc nhau qua npm package có version và version lệch nhau.
7. Phạm vi test rộng, lượng code đổi lớn: cần AI hỗ trợ review và test.

Rủi ro lớn nhất: **hành vi của khách bị đổi ngầm** do code riêng khách khác không conflict nhưng tự bật sau merge.

## 3. Nguyên tắc

1. **Đo trước khi làm.** Quét lệch và merge thử (dry-run) để có số liệu, không chọn chiến lược bằng suy luận.
2. **Không đụng branch khách.** Làm trên branch tạm (`merge/*`, `dryrun/*`, `doji/v4-port`), có tag mốc quay lui, không force-push.
3. **Phân loại từng điểm lệch, mỗi điểm có một chủ quyết định.** Chưa rõ thì dừng hỏi, không đoán.
4. **Hai logic khác nhau thì không chọn một bên.** Giữ cả hai, bật tắt bằng cấu hình theo khách. Code riêng khách mặc định **tắt** với khách khác, **bật** cho khách sở hữu.
5. **Gộp trước, dọn sau.** Đợt 1 chỉ gộp và bọc cờ để hành vi không đổi. Đợt 2 mới gom cờ và dọn code thừa, có chủ và có hạn.
6. **AI hỗ trợ, người quyết.** Tool và AI gợi ý, quét, review. Người giải conflict và duyệt phân loại.
7. **Không tin quét ticket một mình.** Quét chỉ chứng minh commit có mặt, không chứng minh hành vi còn nguyên.
8. **Không chạm thứ không được chia sẻ giữa khách** (cấu hình, URL, khóa, logic theo hợp đồng) vào branch chung.

## 4. Quy trình chung

### Bước A. Quét lệch (công cụ trong repo)
- `ado_diff.py`, `lib/` (ado_api, scan, tickets, report, xlsx_report): quét 7 repo × các branch khách qua Azure DevOps API, ra **ma trận ticket × branch**, ticket chỉ một số khách có, file xung đột (3-way với base tự tìm), dòng "không ticket". Xuất Excel/CSV/MD.
- `diff_v35_v4.py` + skill `compare-customer-vs-release`: so sánh khi hai bên khác repo hoặc cấu trúc (monorepo vs nhiều repo), ra báo cáo thêm/bỏ/đổi theo chức năng và danh sách cần port.
- `report/deep/` (82 báo cáo đọc sâu + phản biện chéo bằng code thật) và `FEATURES-V35-VS-V4.md` là kho bằng chứng. Mỗi điểm lệch có ID để theo dõi.

### Bước B. Merge thử đo conflict thật
- `merge_dryrun.py`: chạy trong worktree tạm, không tạo branch, không push. Ra bảng repo × branch nguồn → số file conflict, hai số: độc lập và tích lũy.
- Track 1 chạy cả cách A (cắt từ điểm gốc chung, merge lần lượt) và cách B (cắt từ branch đầy đủ nhất). Chọn theo số liệu, ngang nhau thì nghiêng B.
- Giới hạn cần ghi rõ: chỉ đếm conflict văn bản, số tích lũy là ước lượng, không thấy xung đột ngữ nghĩa.

### Bước C. Phân loại từng điểm lệch
Track 1: **Chung / Riêng khách / Bỏ / Chưa rõ** (chưa rõ coi như Riêng khách của branch chứa nó).

Track 2 (mỗi điểm đúng một loại):

| Loại | Điều kiện | Hành động |
|---|---|---|
| A. Dùng v4 | Hành vi v4 chấp nhận được | Ghi sổ, đưa vào checklist test |
| B. Cấu hình | v4 có cờ/AppSetting làm được hành vi Doji | Thêm seed/env, không sửa code |
| C. Port | Tùy biến Doji (`[DOJI]`) mất ở v4 mà vẫn cần | Viết lại trên nền v4, 1 commit/điểm |
| D. Sửa lỗi v4 | Bug nằm trong v4 | Sửa tối thiểu + test, báo upstream |
| E. Bỏ | Doji không còn dùng | Ghi lý do |
| F. Chờ quyết định | Hai bên khác logic, chưa rõ muốn bên nào | **Dừng, hỏi** |

Loại C: đọc diff thật ở v35 trước, tìm chỗ tương ứng ở v4, rồi mới port.

### Bước D. Chốt cơ chế cấu hình theo khách (điều kiện bắt buộc trước khi gộp)
- Chọn cơ chế dùng chung BE/FE (profile môi trường, bảng setting, feature flag). FE: cờ lúc build hay lúc chạy.
- **Ma trận khách × cờ** là sản phẩm bàn giao: với mỗi khách, giá trị mọi cờ sao cho hành vi giống hệt hiện tại.
- Quy ước tên cờ, đánh dấu cờ tạm sẽ gỡ ở đợt 2.

### Bước E. Thực thi
- Thứ tự repo theo phụ thuộc: `backend-core-entity` → `backend-core-lib` → `backend-core` → `backend-rfa` → `frontend-core` → `frontend-admin`, `frontend-rfa`. Sau mỗi repo nền, publish bản snapshot cho repo sau.
- Track 1, mỗi repo × branch nguồn: tạo branch tạm → merge no-ff → giải conflict → bọc cờ code riêng khách → build + test đặc tả **cho tất cả khách đã gộp** → kiểm `diff(branch khách, branch tạm)` giải thích được → PR (merge commit, cấm squash/rebase) → quét lại.
- Track 2, theo giai đoạn có cổng kiểm: GĐ0 chuẩn bị (đóng băng nền, sổ `LEDGER.md`, build xanh gốc) → GĐ1 nền tảng build/env → GĐ2 dữ liệu và entity → GĐ3 core BE → GĐ4 RFA workflow → GĐ5 nghiệp vụ mở rộng và jobs (song song GĐ6) → GĐ6 FE → GĐ7 hồi quy, UAT, cutover thử. Mỗi điểm lệch là một vòng: đọc → phân loại → viết → kiểm cục bộ → 1 commit → cập nhật sổ.
- Chia việc cho subagent theo repo/vùng, **mỗi agent một worktree riêng**, người review diff trước khi gộp. Agent không được push, không chạy migrate lên DB thật, không đụng secret.
- Công cụ giải conflict: `git rerere`, `-X renormalize`, thống nhất CRLF/LF, review bằng `git show --remerge-diff`.

### Bước F. Kiểm tra (nhiều lớp, từ rẻ đến sâu)
1. Quét ticket (sự có mặt của commit).
2. Kiểm theo diff: mọi khác biệt phải là code khách khác đã bọc cờ tắt, hoặc quyết định có ghi trong `MERGE-LOG.md`.
3. Tĩnh: build + type-check + lint + so danh sách route/entity/env/quyền.
4. Test đặc tả hành vi từng khách (smoke/golden). Hiện hầu như chưa có test nên phải dựng trước khi gộp (`PLAN-AUTOTEST.md`, tầng T0–T3).
5. Golden-diff API: cùng bộ request chạy trên bản cũ và bản mới (staging, DB bản sao), sai khác phải thuộc loại A/B đã ghi nhận.
6. Test migrate + seed trên bản sao DB thật của từng khách (nhóm A migrate bắt buộc, nhóm B seed cấu hình, nhóm C kiểm kê rồi mới migrate).
7. UAT và chạy thử cutover trên SIT với cấu hình từng khách. Điều kiện go/no-go chốt trước khi lên production.

### Bước G. Triển khai và đường lùi
- Chuyển từng khách một, khách ít rủi ro trước. Có kế hoạch lùi cho từng khách, nhất là khi DB đã migrate (backup, migration idempotent, script đảo ngược cho nhóm A).
- Giữ branch cũ ở chế độ chỉ đọc 1–2 release. Hotfix: merge-forward định kỳ trong lúc gộp, sau khi chuyển thì chỉ sửa một nơi.
- Rollback code: bỏ branch port (v35 không bị ảnh hưởng). Rollback từng điểm: `git revert` một commit.

## 5. Điều kiện dừng và hỏi lại
- Gặp điểm loại F.
- Port cần đổi hợp đồng API/entity dùng chung với module ngoài phạm vi (AM/TMS/DMS...).
- Test nền v4 đỏ mà không rõ nguyên nhân.
- Hai báo cáo mâu thuẫn nhau về một điểm.
- Một repo vượt ngưỡng conflict/khối lượng review sau dry-run: đổi chiến lược cho repo đó (chia theo module, hoặc lõi chung + lớp riêng từng khách).

## 6. Việc cần người chốt trước khi bắt đầu
1. Xác nhận chiến lược Track 2 "v4 làm nền + port Doji".
2. Chủ quyết định phân loại cho từng khách (cần tên người).
3. Cơ chế cấu hình theo khách (có sẵn hay làm mới, mỗi khách một instance hay dùng chung).
4. Registry/credential cho gói nội bộ `@ngo/*`, cách build FE cho Doji.
5. Danh sách điểm loại F có thể chốt trước (approver, WorkShift, role import) và người quyết phía Doji.
6. Staging + bản sao DB của từng khách, snapshot schema thật.
7. Quyền tạo branch/tag, đổi cài đặt merge repo (cho phép merge commit, cấm squash).
8. Rà bảo mật/hợp đồng về chia sẻ mã nguồn giữa các khách.
9. Chủ và hạn của đợt 2 (dọn cờ tạm).

## 7. Điểm cần lưu ý khi đọc các plan cũ
- Hai track dùng chung công cụ nhưng khác chiến lược; đừng áp quy trình của track này cho track kia (ví dụ "merge thật, không cherry-pick" là của Track 1, còn Track 2 là port từng điểm thành từng commit).
- Số liệu ở `PLAN-DIFFICULTIES.md` đo trên ref fetch cũ (frontend-admin cũ nhất, 09-29), cần fetch lại trước khi dùng để quyết định.
- Gán branch ↔ khách trong Track 1 suy từ tên branch, cần người nắm xác nhận.
- Toàn bộ phân tích Track 2 dựa trên đọc code và lịch sử git, chưa chạy build hay staging DB thật.
