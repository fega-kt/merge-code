# Plan: Tool check lệch commit trên ADO (7 repo × 5 khách)

> Trạng thái: **chưa viết code**. Chờ chốt các câu hỏi ở mục 9.

## 1. Mục tiêu
Gộp các branch khách hàng của v4 (kdi, sun, fecon, afo, phulong) về 1 branch duy nhất. Trước khi gộp, cần tool chỉ ra các branch đang vênh nhau những gì, ở từng repo và giữa các repo.

## 2. Phạm vi
- **Repo (7 dự kiến):** fe rfa, be rfa, fe core, be core, fe admin, be core entity, be corelib. Tên thật trên ADO dạng `backend-core`, `backend-core-entity`, `backend-core-lib`, `frontend-*`... Chọn trên UI, không hard-code.
- **Branch khách (5):** kdi, sun, fecon, afo, phulong. Tên branch có thể khác nhau giữa các repo, nên tool đọc từ file config.
- **Nguồn:** ADO `https://ado.sharepoint.vn/Projects/`. Có vẻ là Azure DevOps Server on-prem, dùng REST API với PAT.

## 2b. Đã chốt
- **Collection:** `Projects`. **Project:** `2024-FAN-EofficeV4`.
- **API base:** `https://ado.sharepoint.vn/Projects/2024-FAN-EofficeV4/_apis/git/repositories`.
- **Auth:** PAT (quyền Code: Read), truyền qua biến môi trường `ADO_PAT` hoặc nhập trên giao diện, không lưu file.
- **Tên repo thật** dạng `backend-core`, `backend-core-entity`, `backend-core-lib`, `backend-dms`... Tool lấy danh sách repo từ API nên không hard-code tên.

### Chọn repo và nhập branch (giao diện)
Tool là web UI chạy local (`python ado_diff.py serve`, mở `http://localhost:8765`):
1. Nhập PAT, bấm Kết nối. Tool tải toàn bộ repo trong project.
2. Ô lọc repo + tick chọn nhiều repo (có nút chọn nhanh nhóm `backend-*`, `frontend-*`).
3. Ô nhập danh sách branch (mỗi dòng 1 branch, hoặc cách nhau bởi dấu phẩy), kèm ô nhập nhánh base.
4. Tool kiểm tra branch nào không tồn tại ở repo nào và báo ngay (ví dụ `sun` không có trong `backend-dms`), ô đó để trống trong ma trận thay vì lỗi.
5. Bấm Chạy, xem ma trận trên trang, xuất CSV/MD.

Cấu hình đã chọn được lưu vào `config.json` để chạy lại bằng CLI không cần UI:
`python ado_diff.py run --config config.json [--deep]`.

## 3. Cách lấy dữ liệu
Hai tầng, vì REST nhanh nhưng không nhận ra commit "cùng nội dung khác hash" (cherry-pick hoặc rebase):

| Tầng | Cách | Cho ra |
|---|---|---|
| **L1: Quét nhanh (REST)** | `_apis/git/repositories/{repo}/stats/branches`, `diffs/commits` | Ahead/behind so với base, danh sách commit lệch, file lệch |
| **L2: Phân tích sâu (git local)** | `git clone --mirror` 7 repo vào thư mục cache, rồi `git cherry`, `patch-id`, `merge-tree` | Commit thật sự lệch hay chỉ khác hash, file giao nhau, dry-run xung đột |

L1 chạy mặc định. L2 chạy khi thêm `--deep`.

## 4. Ma trận chéo (output chính)
Với mỗi repo, một ma trận 5×5. Ô [A][B] là số commit A có mà B chưa có, tính theo patch-id nên bỏ qua commit đã cherry-pick. Ô được tô màu theo mức lệch.

```
be-core        kdi   sun   fecon   afo   phulong
kdi             -     12     30     8      21
sun             5     -      28     6      19
...
```

Ngoài ra có:
- **Ma trận file xung đột:** file bị sửa ở 2 khách trở lên và nội dung khác nhau (vùng sẽ conflict khi merge).
- **Bảng phân loại commit:**
  - *Chung cả 5*
  - *Có ở một số khách*
  - *Chỉ 1 khách* (nghi custom riêng)
  - Kèm hash, tác giả, ngày, subject, work item liên kết (`AB#123`).
- **Dashboard tổng:** hàng là repo, cột là khách, ô là tổng độ lệch, để thấy repo nào khó gộp nhất.

## 5. Check lệch giữa các repo
Các repo phụ thuộc nhau theo phiên bản:
- **be-corelib, be-core-entity** được be-core và be-rfa tham chiếu (NuGet hoặc project reference).
- **fe-core** được fe-rfa và fe-admin dùng (npm package hoặc submodule).

Tool đọc file phụ thuộc (`*.csproj`, `Directory.Packages.props`, `package.json`, `.gitmodules`) trên từng branch khách. Kết quả là bảng "khách X dùng corelib / core-entity / fe-core phiên bản nào", cảnh báo khi các khách dùng phiên bản khác nhau. Parser cụ thể phụ thuộc stack thật (câu hỏi 4).

## 6. Output
- `report/index.html`: dashboard, lọc theo repo, khách, loại commit.
- `report/<repo>.csv` và `matrix.md`: để paste vào ticket hoặc wiki.
- `report/merge-order.md`: gợi ý thứ tự merge, từ branch ít lệch đến nhiều lệch, kèm file có nguy cơ conflict.
- **Chỉ đọc.** Tool không push, không tạo branch, không đổi gì trên ADO.

## 7. Cấu trúc tool
```
merge-code/
  PLAN.md
  config.json        # repo đã chọn, danh sách branch, base branch (UI ghi ra)
  ado_diff.py        # CLI + web UI local (Python, stdlib + git)
  lib/               # ado_api, gitlocal, matrix, deps, report
  web/               # giao diện chọn repo, nhập branch, xem ma trận
  report/
```
Chạy UI: `python ado_diff.py serve`. Chạy CLI: `python ado_diff.py run --config config.json [--deep]`.
PAT lấy từ biến môi trường `ADO_PAT` hoặc nhập trên UI, không lưu trong file.

## 8. Các bước làm
1. Khung CLI, auth PAT, gọi thử API (list repo, list branch) để xác nhận kết nối, rồi dựng UI chọn repo và nhập branch.
2. L1: lấy ahead/behind, commit và file lệch cho 7 repo × 5 branch.
3. Dựng ma trận chéo, xuất CSV và MD.
4. L2: mirror clone, tính patch-id, `merge-tree` phát hiện conflict.
5. Parser phụ thuộc giữa các repo.
6. Báo cáo HTML và gợi ý thứ tự merge.
7. Chạy thật trên dữ liệu thật và chỉnh theo kết quả.

## 9. Cần chốt trước khi làm
1. ~~Tên project và collection~~ (đã chốt ở 2b).
2. ~~Auth~~ (PAT). Còn cần xác nhận máy này truy cập được `ado.sharepoint.vn` (VPN?).
3. **Tên branch thật** của 5 khách (ví dụ `v4-kdi` hay `kdi`?) và **nhánh base chung** (ví dụ `v4`, `main`, `develop`). Nhập trên UI nên có thể để lúc chạy.
4. **Stack:** be là .NET, fe là Angular hay React? Dùng NuGet nội bộ, npm hay submodule để chia sẻ corelib và core?
5. **Có chạy `--deep` không:** clone mirror 7 repo tốn dung lượng và thời gian. Nếu repo quá lớn thì làm L1 trước.

## 10. Rủi ro cần để ý
- Migration DB và file config lệch giữa các khách, dễ bị bỏ sót vì không báo xung đột.
- Commit bị rebase hoặc cherry-pick nên khác hash (L2 xử lý bằng patch-id).
- Secret hoặc cấu hình riêng của khách lỡ commit vào repo.
- Merge 1 repo xong nhưng phiên bản corelib / core-entity giữa các khách chưa đồng nhất thì build vẫn vỡ.
