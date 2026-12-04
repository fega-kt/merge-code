# Plan: Khó khăn khi gộp code các branch khách hàng v4 (dựa trên code thật)

> Trạng thái: **bản nháp v3, đo trên 7 repo v4 có sẵn ở `d:\project`.** Chỉ chạy lệnh git đọc (`rev-list`, `merge-base`, `merge-tree`, `diff`, `show`), không sửa branch/working tree, không `fetch`.
> Liên quan: [PLAN-MERGE.md](PLAN-MERGE.md), [PLAN.md](PLAN.md), [PLAN-AUTOTEST.md](PLAN-AUTOTEST.md).

## 0. Giới hạn của số liệu (đọc trước)
- **Ref lấy từ lần `git fetch` gần nhất của từng clone**, không tải mới: backend-rfa 12-03, backend-core-entity và frontend-core 12-02, backend-core và backend-core-lib 11-30, frontend-rfa 11-26, **frontend-admin 09-29 (cũ nhất)**. `frontend-admin` và `frontend-rfa` có file đang sửa dở (1 và 2 file), tôi không đụng tới.
- **Việc gán branch ↔ khách là suy từ tên branch, cần người nắm xác nhận.** Tên không thống nhất nên rất có thể gán sai hoặc thiếu.
- "Conflict" = số file git báo conflict khi merge hai branch bằng `git merge-tree` (chưa giải, chưa đoán ngữ nghĩa).
- Mốc so sánh: `origin/v2.0.13` (branch mới nhất ở hầu hết repo; riêng `frontend-admin` dùng `v2.0.9`). Lý do chọn mốc này ở mục 1.1.
- Đã đo thêm repo `ngo-backend` (v3) ở phụ lục A, vì cùng một đội và cùng stack.

## 1. Khó khăn, xếp theo mức nguy hiểm
Mức: 🔴 cao, 🟠 trung bình, 🟡 thấp.

### 1.1 🔴 Không có một trunk chung: nhánh là version (`v2.0.x`), và không đơn điệu
- **Bằng chứng:**
  - `main` ở nhiều repo đã bỏ từ lâu: backend-core và backend-core-lib `main` dừng ở 2025-08-19, frontend-core `main` dừng ở 2024-10-18. Công việc thật diễn ra trên `v2.0.x`.
  - Tên version không phản ánh thứ tự: ở backend-core, **`v2.0.14` (tip 11-13) thuộc lịch sử của `v2.0.13` (tip 11-27)**, tức v2.0.14 là branch **cũ hơn**. `v2.0.13.1` và `v2.0.13` rẽ nhánh nhau (21 commit riêng / 38 commit riêng, 2 file conflict). `v2.0.11` và `v2.0.12` chứa commit riêng cả hai chiều: ở backend-rfa v2.0.12 còn 46 commit mà v2.0.13 chưa có, v2.0.11 còn 55.
- **Vì sao khó:** phải chọn "branch đích" và "branch xuất phát" trong khi chưa biết khách nào đang chạy version nào. Chọn sai mốc thì hoặc mất commit hoặc kéo nhầm code chưa muốn.
- **Xử lý:** lập bảng "khách × repo → đang deploy từ branch/commit nào" từ pipeline hoặc môi trường thật, không đoán từ tên branch. Chỉ sau đó mới chọn branch đích.

### 1.2 🔴 Các repo phụ thuộc nhau qua **npm package có version**, và version lệch nhiều giữa các khách
- **Bằng chứng** (đọc `package.json` của từng branch):
  - backend-rfa dùng `@ngo/backend` (build từ backend-core) và `@ngo/backend-entity` (build từ backend-core-entity): v2.0.13 → `0.7.73` / `0.2.24`; v2.0.11 → `0.7.69` / `0.2.14`; `V4.PL.0` → `0.6.51` / `0.1.63`; sun (`v2.0.2.3-anbm-sunecm`) → `0.6.63` / `0.1.83`; `ecm-sun-uat` → `0.5.52` / `0.1.58`; afo (`users/thaihk/afo_rfa`) → `0.5.59-1` / `0.1.63`; `loilh-v2.0.11-berfa-aft` → `0.7.16` / `0.2.14`.
  - frontend-rfa dùng `@ngo/core` (build từ frontend-core): v2.0.13 → `2.3.89`; `V4.PL.0` → `2.3.78`; `quangdm/sun` → `2.3.85`; v2.0.11/v2.0.12 và afo → `2.3.71`; kdi và `userAFT` → `2.3.5`; `ecm-sun-uat` → `2.1.40`.
  - Số version cũng **không đơn điệu theo tên branch**: v2.0.14 dùng `@ngo/backend` 0.7.56, thấp hơn v2.0.13 (0.7.73); v2.0.12 dùng 0.7.49, thấp hơn v2.0.11 (0.7.69).
- **Vì sao khó:** mỗi khách đang chạy rfa trên một bản core khác nhau. Gộp rfa lên bản core mới nghĩa là **đổi cả hành vi lõi của khách**, dù code rfa của khách không đổi. Merge rfa mà chưa chốt version core sẽ không build, hoặc build được nhưng chạy khác.
- **Xử lý:** xác định gói `@ngo/*` nào publish từ branch nào (chưa kiểm tra trong lần đo này); gộp core/entity/core-lib trước, publish, rồi mới nâng version ở rfa. Test từng khách trên bản core mới.

### 1.3 🔴 Logic riêng khách nằm trong file dùng chung và không có công tắc
- **Bằng chứng:**
  - `V4.PL.0` ở backend-rfa: 120 commit, thay đổi 45 file trong `libs/` và `jobs/` (+1500/−236 dòng). Các commit mô tả hành vi nghiệp vụ riêng: "Tự động phê duyệt nếu trùng với người trình", "Lấy thời gian phê duyệt theo bước cấu hình", "Lỗi bỏ qua bước khi không tích check trùng người duyệt".
  - Các file conflict của nhánh này nằm đúng ở lõi luồng duyệt: `workflow-approve|reject|return|start|loader|sendemail.service.ts`, `workflow.service.ts`, `request.dal.ts`, `workflow-task.dal.ts`, `request-type.service.ts`.
  - Trong `v2.0.13` của backend-rfa, tên khách **hầu như không xuất hiện trong code** (`kdi`, `phulong`, `sun`, `afo`: 0 file; `ecm`: 7 file; `fecon`: 1 file), và có 26 biến `process.env.*`. Tức hành vi riêng khách hiện được tách bằng **branch**, không phải bằng cờ trong code.
- **Vì sao khó:** gộp vào một branch mà không có cờ thì mọi khách đều nhận "tự phê duyệt nếu trùng người trình" của phulong. Phần không conflict của các branch này (v.d. `V4.PL.0` đổi 69 file nhưng chỉ 19 conflict) sẽ vào im lặng.
- **Xử lý:** phân loại từng commit riêng thành Chung / Riêng khách / Bỏ, có người chịu trách nhiệm; Riêng khách thì thêm cờ (cần chốt cơ chế trước, xem 1.8).
- **Chưa kiểm chứng:** tôi chưa đọc nội dung các commit để biết cái nào là hành vi riêng thật, mới đọc tiêu đề.

### 1.4 🟠 Conflict văn bản: **vừa phải**, nhưng lệch hẳn về vài cụm
- **Bằng chứng:** phần lớn branch khách conflict 1–10 file; ba trường hợp nặng nhất đều 19 file (`V4.PL.0` ở backend-rfa và frontend-rfa; sun `v2.0.2.3-anbm-sunecm` ở backend-core). Cặp khách–khách nặng nhất là phulong ↔ afo ở rfa (18 file backend, 16 file frontend).
- **Phân loại conflict:** trong 19 file `V4.PL.0`↔`v2.0.13` ở backend-rfa có 3 file tài liệu (`CLAUDE.md`, 2 `README.md`), 2 file `package.json`/`yarn.lock`, còn 14 file code. Ở frontend-rfa: 4 file lock/package, 15 file code.
- **Nhận xét:** lượng conflict code (khoảng 2–16 file mỗi cặp) đủ để giải bằng tay. Khó khăn thật nằm ở 1.2 và 1.3, không phải ở chỗ git báo conflict.

### 1.5 🟠 Nhiễu từ commit và file tài liệu tự sinh
- **Bằng chứng:** có các commit `[DOCS-SYNC] Cập nhật README cho PR #…` và branch `docs-sync/pr-*`: 19/120 commit của `V4.PL.0` backend-rfa, 21/120 của `V4.PL.0` frontend-rfa, 12/53 của afo frontend-rfa. Chúng làm tăng số ahead và tạo conflict ở `README.md`, `CLAUDE.md`, `.plans/*`.
- **Xử lý:** loại các commit DOCS-SYNC khi đếm; với `README.md`/`CLAUDE.md` giải bằng cách sinh lại sau khi gộp thay vì giải tay.

### 1.6 🟠 `package.json` và `yarn.lock` lệch
- **Bằng chứng:** `package.json` hoặc `yarn.lock` có mặt trong danh sách conflict của `V4.PL.0` (cả backend-rfa và frontend-rfa), của backend-core-lib `v2.0.12`, backend-core `v2.0.2.3-anbm-sunecm`.
- **Xử lý:** người chịu trách nhiệm chọn version cho từng thư viện, rồi sinh lại `yarn.lock`, build và test.

### 1.7 🟠 Branch khách ghép lẫn hạ tầng triển khai của riêng khách
- **Bằng chứng:** `V4.PL.0` ở backend-rfa thêm `azure-pipelines.phulong.yml`, `azure-pipelines.phulong.job.yml`, `docker-compose.phulong*.yml`; afo thêm `azure-pipelines.afotech.yml`; frontend-rfa có script riêng từng khách ngay trong `package.json` (`afotechsit`, `feconsit`, `kdisit`, `geleximcosit`...).
- **Vì sao khó:** gộp thì mọi khách có pipeline của nhau (có thể là mong muốn), nhưng cũng kéo theo tên server, đường dẫn, secret path riêng. Chưa đọc nội dung các file này.
- **Xử lý:** rà nội dung `.azure-pipelines`, `.docker` trước khi cho vào branch chung (xem rủi ro bảo mật ở PLAN-MERGE mục 10).

### 1.8 🟠 Cơ chế cấu hình theo khách chưa thống nhất
- **Bằng chứng:** backend: 26 biến env trong backend-rfa; script chạy theo môi trường qua CLI `fanxipan`; frontend: script serve/build riêng từng khách trong `package.json`. Chưa thấy cơ chế cờ theo khách ở tầng nghiệp vụ.
- **Xử lý:** chốt một cơ chế trước khi bọc cờ (PLAN-MERGE mục 7a). Cần xem thêm backend-core có app-setting như ngo-backend không (chưa kiểm tra).

### 1.9 🟠 Thiếu branch hoặc không rõ khách ở repo nào
- **Bằng chứng (tìm theo tên branch):** kdi chỉ có branch ở backend-core, frontend-admin, frontend-rfa; fecon chỉ ở backend-core và backend-core-entity; sun/afo không có branch riêng ở entity/core-lib/frontend-core. Có thêm branch của khách khác (`thadico`, `V4.PL.0` còn được dùng như nhánh nền cho nhiều repo).
- **Vì sao khó:** nếu khách dùng thẳng `v2.0.x` thì "gộp" ở repo đó có thể không có gì cần làm; nếu có branch tên khác thì ta đang bỏ sót commit.
- **Xử lý:** hỏi người nắm từng khách (câu hỏi 12.5 trong PLAN-MERGE), đối chiếu với pipeline deploy.

### 1.10 🟠 Branch khách đã cũ hoặc đã bỏ
- **Bằng chứng:** `ecm-sun-uat` tip 2026-04, `users/thaihk/afo` tip 06-12, `userFecon/tienpt` đến 11-26 nhưng entity chỉ đổi 15 file. `V4.PL.0` ở backend-core-entity: **0 commit riêng** (chỉ là điểm tách). Khách nào còn sống: `V4.PL.0` (tip 11-07 đến 11-27 tuỳ repo), `loilh/*/…-sun` (11-18).
- **Xử lý:** xác nhận branch nào còn là "nguồn thật". Branch chết nhưng có commit riêng thì hỏi xem còn cần không.

### 1.11 🟡 Chưa đo được
- **DB và entity:** backend-core-entity là Mongo/MikroORM (cùng stack ngo-backend), conflict nhỏ (`userFecon/tienpt` 2 file, `thadico` 2 file, v2.0.11/12 mỗi bản 1 file). Tôi **chưa kiểm** có thư mục migration/seed nào trong v4. PLAN-MERGE mục 7b viết theo kiểu migration SQL nên cần sửa lại sau khi kiểm.
- **Test:** chưa đo độ phủ.
- **Hợp đồng API frontend ↔ backend:** chưa so sánh endpoint/field giữa các branch.
- **Rò rỉ thông tin khách:** chưa đọc nội dung pipeline/config.

## 2. Điều chỉnh cho các plan khác (phát hiện từ code thật)
- **PLAN.md mục 5, 9.4** viết theo stack .NET (`*.csproj`, NuGet, `Directory.Packages.props`). Thực tế **backend và frontend đều là Node/TypeScript** (NestJS + Nx cho backend, Lerna/Yarn cho frontend), phụ thuộc nhau qua npm package `@ngo/backend`, `@ngo/backend-entity`, `@ngo/core`. Parser phụ thuộc cần đọc `package.json` chứ không phải csproj.
- **PLAN-MERGE mục 3 (A/B), mục 6:** không có "branch khách vs trunk" rõ ràng mà là nhiều branch version; cần thêm bước chọn trunk (mục 1.1).
- **PLAN-MERGE mục 4.1:** nên loại commit `[DOCS-SYNC]` khỏi số liệu ma trận.
- **PLAN-MERGE mục 5 (thứ tự repo):** đúng hướng (entity → core-lib → core → rfa → frontend) nhưng thiếu bước "publish npm package và nâng version" giữa các repo.

## 3. Việc cần làm tiếp
1. Người nắm khách xác nhận branch nào thuộc khách nào ở từng repo (đặc biệt các branch `loilh-*`, `users/*`), và repo nào khách dùng thẳng branch `v2.0.x`.
2. Lấy bảng "khách × repo → branch/commit đang deploy" từ pipeline hoặc môi trường (1.1), đồng thời `git fetch` lại các clone, nhất là frontend-admin.
3. Xác định gói `@ngo/*` publish từ branch nào, và nâng/đồng nhất version (1.2).
4. Đọc nội dung các commit riêng của `V4.PL.0`, sun, afo ở rfa/core để phân loại Chung/Riêng/Bỏ (1.3).
5. Chốt cơ chế cấu hình theo khách (1.8).
6. Kiểm entity/migration, test, API contract (1.11).

## 4. Khó khăn lý thuyết (rủi ro chung của việc gộp branch)
Phần này là các khó khăn đã biết (T18–T21 lấy từ `note.txt` của bạn) của việc gộp nhiều branch dài hạn. Cột cuối cho biết đã thấy dấu hiệu trong code v4 chưa.

| # | Khó khăn | Vì sao khó (lý thuyết) | Hướng xử lý | Dấu hiệu trong v4 |
|---|---|---|---|---|
| T1 | **Xung đột ngữ nghĩa** | Git chỉ so văn bản theo dòng. Hai thay đổi không đụng cùng dòng nhưng cùng tác động một luồng (một bên đổi chữ ký hàm, bên kia thêm chỗ gọi hàm cũ) thì merge sạch nhưng chạy sai, và build cũng có thể qua. | Test hành vi, review của chủ nghiệp vụ, so `git diff <branch khách> <branch gộp>` | Có khả năng cao ở luồng duyệt rfa (mục 1.3), chưa chứng minh được |
| T2 | **Code riêng khách merge êm rồi chạy cho mọi khách** | Merge không phân biệt "chung" hay "riêng". Mọi commit không conflict đều thành hành vi chung. | Phân loại Chung / Riêng khách / Bỏ, bọc cờ mặc định tắt | Có (mục 1.3) |
| T3 | **Kết quả phụ thuộc thứ tự merge** | Merge A rồi B cho conflict khác B rồi A, vì lần sau nhìn vào kết quả giải của lần trước. Không có thứ tự tối ưu hiển nhiên, dry-run không giải conflict nên chỉ ước lượng. | Thử cả hai cách xuất phát, giải thật các cụm khó rồi dùng `git rerere` | Chưa đo thứ tự, chỉ đo từng cặp |
| T4 | **Cùng ý nghĩa, khác hash** | Cherry-pick hoặc làm dở ở nhánh này, hoàn thiện ở nhánh kia: git coi là hai thay đổi khác nhau, dễ giữ nhầm bản thiếu hoặc nhân đôi logic. | So theo `patch-id`, lấy bản đầy đủ hơn | Chưa kiểm |
| T5 | **Mất lịch sử merge** | Squash, rebase, cherry-pick làm git không biết commit đã vào, nên lần sau báo lệch lại và conflict lặp lại. | Dùng merge commit thật, cấm squash cho PR gộp | Chưa kiểm cấu hình repo ADO |
| T6 | **Đổi tên hoặc di chuyển file** | Một bên đổi tên file, bên kia sửa nội dung: git có thể không nhận ra và tạo ra file trùng hoặc mất thay đổi. | Rà thủ công các file bị đổi tên, kiểm tra rename detection | Chưa kiểm |
| T7 | **Lệch định dạng, kết thúc dòng** | Khác CRLF/LF hoặc format làm diff đầy nhiễu, che mất thay đổi thật. | `.gitattributes` đồng nhất, `-X renormalize`, format trên branch tạm | Chưa đo |
| T8 | **Phụ thuộc giữa các repo** | Gộp một repo xong mà repo phụ thuộc chưa đồng bộ thì build vỡ hoặc chạy sai ở runtime. | Gộp theo thứ tự phụ thuộc, publish bản trung gian | Có, nặng (mục 1.2) |
| T9 | **Hợp đồng API frontend ↔ backend** | Mỗi khách có thể gọi field/endpoint khác nhau. Lệch chỉ vỡ ở runtime, không vỡ ở lúc build. | Liệt kê API khác nhau theo khách, test tích hợp | Chưa so sánh |
| T10 | **Dữ liệu đã chạy thật** | Mỗi khách có dữ liệu theo lịch sử riêng. Mongo không ép schema nên lệch entity không báo lỗi, chỉ lộ khi đọc dữ liệu cũ. | Test với dữ liệu thật của từng khách, rà seed, có kịch bản lùi | Chưa kiểm (mục 1.11) |
| T11 | **Test không đủ để chứng minh "không đổi hành vi"** | Quét ticket chỉ cho biết commit đã có mặt. Sau merge thật, quét lại gần như chắc chắn ra 0 dù hành vi đã đổi. | Test đặc tả cho từng khách trước khi gộp, kiểm theo diff | Chưa đo độ phủ |
| T12 | **Review quá lớn** | Diff hàng trăm file thì reviewer duyệt qua loa, lỗi lọt qua. | Chỉ review điểm conflict đã giải (`git show --remerge-diff`), danh sách code riêng khách và kết quả test | Branch lớn nhất đổi 96 file nên vẫn xem được |
| T13 | **Nhánh vẫn đang bị sửa trong lúc gộp** | Khách vẫn hotfix, gộp xong lại lệch. | Merge-forward định kỳ, đóng băng ngắn quanh lúc chuyển | Có: nhiều branch tip đến tháng 11 |
| T14 | **Không rõ ai quyết định** | Phân loại Chung/Riêng và conflict nghiệp vụ cần người nắm khách, không tool nào thay được. | Mỗi khách một chủ có tên, ghi quyết định vào `MERGE-LOG.md` | Chưa xác định |
| T15 | **Rò rỉ thông tin giữa các khách** | Branch khách có thể chứa cấu hình, URL, khoá hoặc logic không được chia sẻ. Gộp chung thì mọi người có quyền đều thấy, và lịch sử git còn mãi. | Rà trước khi gộp, giữ phần riêng ngoài repo chung | Chưa đọc nội dung pipeline (mục 1.7) |
| T16 | **Chuyển khách và lùi khi sự cố** | Nếu dữ liệu đã đổi một chiều thì không quay về branch cũ được. | Kế hoạch lùi riêng từng khách, sao lưu, chuyển lần lượt | Chưa lập |
| T17 | **Cờ tạm thành nợ vĩnh viễn** | Bọc cờ để giữ hành vi thì sau đó phải dọn, nhưng không ai có hạn hay chủ nên cờ ở lại mãi. | Gán chủ và hạn cho đợt dọn | Chưa lập |
| T18 | **Cùng chức năng, hai branch xử lý hai hướng khác nhau** (note.txt #1) | Không chọn một bên được vì mỗi khách đang dựa vào hướng của mình. Phải giữ cả hai nhánh logic trong cùng code và chọn bằng cấu hình. Từ đó code phình ra, và mỗi nhánh logic đều phải được test. | Giữ cả hai, bật tắt bằng config theo khách; hỏi chủ nghiệp vụ ý nghĩa từng bên; ghi vào `MERGE-LOG.md` | Gợi ý: phulong ↔ afo conflict 18 file ở backend-rfa và 16 file ở frontend-rfa, chưa đọc nội dung nên chưa biết bao nhiêu file là "cùng chức năng khác hướng" |
| T19 | **Tính năng của branch A ảnh hưởng tính năng của branch B dù code không đụng nhau** (note.txt #2) | Sau merge hai tính năng chạy chung một luồng. Tính năng a1 đổi dữ liệu, trạng thái hoặc thứ tự xử lý mà b1 đang dựa vào, nên b1 chạy sai dù code b1 không đổi. Lỗi chỉ lộ khi cả hai cùng bật. Nếu bọc cờ thì còn thêm tổ hợp cờ cần test. | Vẽ luồng nghiệp vụ dùng chung (v.d. duyệt rfa), liệt kê tính năng riêng khách chạm vào luồng đó, test theo tổ hợp tính năng thực tế của từng khách | Chưa kiểm; luồng rfa là chỗ nhiều khách cùng sửa (mục 1.3) |
| T20 | **Tính năng chỉ có ở một bên: gộp rồi có cần setting không, hay sau này khách nào cũng có?** (note.txt #3) | Đây là quyết định sản phẩm và hợp đồng, không phải kỹ thuật. Mặc định "tắt" thì an toàn nhưng tạo cờ lâu dài; mặc định "bật cho mọi khách" thì đổi hành vi khách đang chạy. Có thể tính năng đã bán riêng cho một khách. Không có người chốt thì cờ ở lại vô thời hạn. | Với mỗi tính năng riêng, chốt một trong ba: chung (bỏ cờ), riêng khách (giữ cờ), bỏ. Có chủ và hạn quyết định | Chưa xác định chủ, xem T14 và T17 |
| T21 | **Logic loại trừ nhau** (note.txt #4) | Hai logic không thể cùng chạy (v.d. "tự phê duyệt nếu trùng người trình" và "không bỏ bước khi trùng"). Merge sạch nhưng một bên thắng ngầm, hoặc chạy cả hai và ra kết quả lạ. Cờ phải loại trừ nhau, nếu bật cả hai là cấu hình sai. | Đánh dấu các cặp cờ loại trừ, kiểm tra cấu hình khi khởi động hoặc trong test | Ví dụ minh hoạ lấy từ tiêu đề commit `V4.PL.0`, chưa xác nhận là có logic đối lập ở khách khác |

Ba khó khăn lý thuyết nguy hiểm nhất ở bối cảnh này, vì chúng không báo lỗi: T1, T2, T11.

## Phụ lục A: ngo-backend (v3, repo cùng đội)
Đo ngày 2026-12-03 trên `d:\temp7\ngo-backend`, mốc `origin/v3/main`. Chỉ để tham khảo, ngo-backend khác project (`FX_NGO-Devs-v2`).
- Có `deploy/fecon` (ahead 7, behind 1595, conflict 3), `deploy/phulong` (32 / 285, conflict 2), `deploy/ecm-sun` (579 / 577, 326 file đổi, conflict 7), `users/thanhtq/afortech` (1006 / 54, 315 file đổi, conflict 6). Không có branch kdi. amvn và vingroup nặng hơn nhiều (69 và 542 file conflict).
- sun và afo đổi ~320 file nhưng chỉ 6–7 conflict: khoảng 98% thay đổi riêng khách merge êm, cùng bản chất với mục 1.3.
- Repo có 65 biến env, 130 file nhắc app-setting, tên khách hardcode ở 17 file (`shb`) và 20 file (`amvn`), thư mục `clients/` riêng từng khách và khoảng 40 file pipeline riêng.
- Remote có 1004 branch, 648 branch không có commit trong 1 năm.
- Mongo, 194 file `*.entity.ts`, có `seeds/` theo module, không thấy thư mục migration.

## Phụ lục B: cách tái lập số liệu
Trong từng clone (đổi `<ref>`/`<branch>`):
```
git rev-list --count origin/<ref>..origin/<branch>        # ahead
git rev-list --count origin/<branch>..origin/<ref>        # behind
git merge-tree --write-tree --name-only --no-messages origin/<ref> origin/<branch>   # từ dòng 2 đến dòng trống = file conflict
git diff --name-only $(git merge-base origin/<ref> origin/<branch>) origin/<branch>  # file branch đổi
git show origin/<branch>:package.json | grep '"@ngo/'    # version package phụ thuộc
```
