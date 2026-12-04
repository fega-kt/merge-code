# Plan: Gộp các branch khách hàng về một branch duy nhất

> Trạng thái: **bản nháp v2 để duyệt, chưa làm gì trên repo.** Bản này đã bổ sung các rủi ro ngầm (mục 10) sau khi rà soát.
> Liên quan: [PLAN.md](PLAN.md) (tool quét lệch), [PLAN-AUTOTEST.md](PLAN-AUTOTEST.md) (kiểm thử tự động sau merge).

## 1. Mục tiêu
Các khách hàng (kdi, sun, fecon, afo, phú long) đang chạy cùng một code nhưng khác branch. Cần gộp về **một branch chung** ở tất cả các repo của v4, sao cho:
- Không mất code của khách nào.
- **Không đổi hành vi của khách nào ngoài ý muốn.** Hành vi riêng của từng khách vẫn còn, nhưng chuyển sang **cấu hình** thay vì khác branch.
- Gộp xong thì từ đó chỉ phát triển trên một branch.

Phạm vi repo: backend-core, backend-core-entity, backend-core-lib, backend-rfa, frontend-core, frontend-rfa, frontend-admin (và các repo khác tool quét ra có lệch).

## 2. Nguyên tắc an toàn
- **Không đụng branch của khách.** Mọi thao tác trên branch tạm, đặt tên theo tiền tố `merge/…`. Kể cả việc format code cũng làm trên branch tạm, không commit lên branch khách.
- Mỗi repo gộp riêng, có mốc quay lui (tag) trước khi bắt đầu.
- Không force-push. Không xoá branch của khách cho tới khi đã chạy ổn trên branch chung một thời gian.
- Mọi conflict xử lý bằng người quyết định, tool chỉ gợi ý.
- **Code riêng khách không được tự bật cho khách khác.** Merge sạch (không conflict) vẫn có thể đổi hành vi; xem mục 7.
- Không gộp vào branch chung những thứ không được chia sẻ giữa các khách (xem mục 10, bảo mật).

## 3. Tạo branch đích từ đâu
Phạm vi đã chốt: **gộp toàn bộ code của các branch được chọn vào một bản duy nhất.** Branch đích là branch mới (không sửa trực tiếp branch nào có sẵn), tên đề xuất `unified/v4`.

Có hai cách chọn điểm xuất phát:

| Cách | Mô tả | Ưu | Nhược |
|---|---|---|---|
| **A. Từ điểm gốc chung** | Cắt `unified/v4` tại commit gốc chung của mọi branch (tool đã tự tìm), gộp lần lượt từng branch vào | Mọi branch đối xử như nhau, không branch nào thành "chuẩn" | Nhiều lần merge hơn, các lần đầu gộp một lượng lớn commit |
| **B. Từ branch đầy đủ nhất** | Cắt `unified/v4` từ branch **thiếu ít nhất** trong ma trận (tool chỉ ra được), rồi gộp các branch còn lại vào | Ít lần merge nhất, ít commit phải mang nhất | Branch xuất phát thành "chuẩn" mặc định của mọi khách (đặc thù của nó chạy cho tất cả nếu không bọc cờ); thứ tự merge ảnh hưởng conflict |

**Không chốt trước bằng suy luận, chốt bằng số liệu dryrun.** Lập luận "tập conflict giống nhau ở hai cách" chỉ đúng cho từng cặp riêng lẻ. Khi merge liên tiếp, thứ tự quyết định conflict nào xuất hiện. Vì vậy:
- Ở GĐ0, dryrun chạy **cả cách A và cách B** cho mỗi repo, so sánh số conflict và khối lượng review.
- Mặc định nghiêng về B nếu số liệu ngang nhau (ít lần merge hơn). Branch xuất phát chọn theo **tổng số ticket thiếu so với các branch khác nhỏ nhất** (tool sẽ bổ sung dòng gợi ý "branch xuất phát đề xuất").
- Nếu chọn B, đặc thù của branch xuất phát phải được liệt kê và bọc cờ ngay như đặc thù của mọi branch khác (mục 7), không coi nó là mặc định.
- Repo nào mọi branch đều lệch nhau đáng kể (không có branch đầy đủ rõ ràng) thì dùng cách A cho repo đó.

## 4. Chuẩn bị (dùng tool đã có)
1. Quét ma trận lệch cho từng repo. **Base có thể để trống**: tool tự tìm điểm gốc chung của các branch (commit tổ tiên chung muộn nhất mà mọi branch đều chứa) và ghi rõ trong tab File xung đột là Base lấy từ commit nào. Nếu biết branch gốc chung thì nhập vào để chính xác hơn. Nếu không tìm được điểm gốc chung (lịch sử các branch không liên quan nhau) thì tab sẽ ghi lý do và không tính xung đột.
2. Từ ma trận xếp **thứ tự gộp theo độ lệch**: khách lệch ít nhất gộp trước, lệch nhiều nhất gộp sau. Gộp càng sớm càng ít conflict chồng.
3. Lấy từ Excel:
   - Ticket mà mọi khách đều có: không cần quan tâm.
   - Ticket chỉ một số khách có: danh sách cần mang qua.
   - File xung đột (nội dung khác nhau): các điểm phải quyết định tay.
   - Dòng "không ticket": commit không gắn ticket, rà riêng.
4. **Phân loại ticket lệch trước khi gộp** (không để mặc định im lặng). Mỗi ticket lệch có một **chủ quyết định** (người nắm khách đó):
   - **Chung:** hành vi dùng được cho mọi khách, gộp thẳng.
   - **Riêng khách:** hành vi chỉ đúng với một khách. Vẫn gộp, nhưng **bọc cờ mặc định tắt với khách khác, bật cho khách sở hữu ngay trong đợt 1** (xem mục 7).
   - **Bỏ:** đã lỗi thời hoặc có bản thay thế. Chỉ loại khi team xác nhận.
   - Ticket chưa ai phân loại được xếp "Chưa rõ" và coi như Riêng khách của branch chứa nó, cho tới khi có người quyết.
5. Tag mốc quay lui tại đầu mỗi branch khách: `pre-merge/<khách>/<ngày>`.
6. **Merge thử để đo số conflict thật (làm trước khi cam kết lịch).** Với từng repo, làm trên bản sao cục bộ hoặc branch tạm `dryrun/*`, **không push**: lần lượt merge các branch vào branch xuất phát theo thứ tự ở bước 2, ghi lại số file conflict của từng lần, rồi huỷ. Kết quả là bảng "repo × branch nguồn → số file conflict" thay cho ước lượng theo file trùng. Chạy cả cách A và B (mục 3). Đây là tầng T0 trong [PLAN-AUTOTEST.md](PLAN-AUTOTEST.md).
   - **Chạy trên UI:** sau khi chọn repo và branch, mục **Merge thử** ở dưới nhập thư mục chứa các bản clone rồi bấm "Chạy merge thử" (có xuất CSV, Markdown).
   - **Hoặc chạy bằng script:** `python merge_dryrun.py --root <thư mục chứa các bản clone>` (repo và branch lấy từ lần quét gần nhất). Script chạy trong worktree tạm, không tạo branch, không push, rồi xuất `report/merge-dryrun.md` và `.csv`. Hai con số: conflict **độc lập** (merge riêng từng branch vào branch xuất phát) và **tích luỹ** (merge lần lượt).
   - **Giới hạn cần ghi trong báo cáo:** số tích luỹ chỉ là ước lượng, vì khi không giải conflict thì các lần merge sau không thấy kết quả giải của lần trước, nên số thật có thể khác. Dryrun cũng chỉ đếm conflict văn bản, **không thấy xung đột ngữ nghĩa** (xem mục 10).
7. **Chuẩn bị giải conflict:**
   - Bật `git rerere` (`git config rerere.enabled true`) trên máy mọi người gộp. Git chỉ nhớ những conflict **đã được giải**, nên dryrun thuần đếm (không giải) không tạo ra bản ghi. Với các cụm conflict khó, nên giải thật trong dryrun để rerere ghi nhớ và tái dùng ở lần merge thật. Dùng chung cache rerere cho cả nhóm nếu có thể.
   - Thống nhất công cụ format code, nhưng **áp trên branch tạm, không commit lên branch khách** (nguyên tắc mục 2). Dùng `-X renormalize`, `-Xignore-space-change` khi merge để giảm nhiễu. Kiểm tra CRLF/LF và `.gitattributes` đồng nhất trước.
   - Chia người theo cụm file: dữ liệu (entity, migration) do người nắm dữ liệu giải; giao diện do người nắm giao diện giải.
8. **Chốt cơ chế cấu hình theo khách trước khi gộp** (xem mục 7a). Đây là điều kiện bắt buộc để bắt đầu GĐ2.
9. **Dựng test đặc tả hành vi cho từng khách** (smoke hoặc golden của các luồng chính) trước khi gộp, để có thứ so sánh trước và sau. Nếu độ phủ test hiện tại yếu thì mức bảo đảm chỉ là "không mất chữ", không phải "không đổi hành vi". Chi tiết ở [PLAN-AUTOTEST.md](PLAN-AUTOTEST.md).
10. **Chụp snapshot schema DB thật** (chỉ cấu trúc, không dữ liệu nhạy cảm) của từng khách, dùng cho test nâng cấp ở mục 7b.
11. **Rà bảo mật/hợp đồng:** liệt kê trong các branch khách những file chứa cấu hình, URL, thông tin xác thực, logic hoặc tài nguyên mà khách này không được chia sẻ cho khách khác (xem mục 10).

## 5. Thứ tự giữa các repo
Làm theo phụ thuộc, repo nền trước:
1. `backend-core-entity`
2. `backend-core-lib`
3. `backend-core`
4. `backend-rfa`
5. `frontend-core`
6. `frontend-admin`, `frontend-rfa`

Entity làm trước vì nó định nghĩa mô hình dữ liệu mà `core-lib` và các repo sau dùng, và là phần rủi ro nhất (xem mục 7b).

**Phụ thuộc giữa repo cần làm rõ trước khi bắt đầu:**
- Repo tham chiếu nhau bằng gì (artifact có version, submodule, tên branch)? Ghi lại cho từng cặp.
- Trong lúc gộp dở, cần cơ chế publish **bản snapshot** của repo nền đã gộp để repo phụ thuộc build và test tích hợp được, không đợi tới GĐ3 hoặc 4 mới thấy lỗi.
- Sau mỗi repo nền, cập nhật phiên bản tham chiếu ở repo phụ thuộc.
- Kiểm tra **hợp đồng API giữa frontend và backend**: mỗi khách có thể đang gọi các API/field khác nhau, gộp một bên không đồng bộ bên kia sẽ vỡ.

## 6. Quy trình gộp một repo
Cho mỗi branch nguồn, theo thứ tự ở mục 4:

```
1. Tạo branch tạm:  merge/<khách>-vào-unified/v4
2. Merge khách vào branch tạm (không fast-forward, giữ lịch sử)
3. Có conflict -> xử lý theo mục 7
4. Rà code riêng khách không xung đột: bọc cờ theo phân loại ở mục 4.4 (mục 7)
5. Build + chạy test (xem PLAN-AUTOTEST.md, tầng T0-T2) + test đặc tả hành vi của TẤT CẢ khách đã gộp, không chỉ khách vừa gộp
6. Kiểm theo diff (mục 8): diff(branch khách, branch tạm) phải giải thích được
7. Đạt -> tạo PR vào unified/v4, review, hoàn tất
8. Quét lại bằng tool để xác nhận số ticket thiếu của khách này so với unified/v4 = 0
   (bước này chỉ kiểm tra sự có mặt của commit, KHÔNG thay cho bước 5 và 6)
```

**Cỡ PR: mỗi repo và mỗi branch nguồn là một PR.**
- Không chia theo ticket (phải cherry-pick, mất lịch sử merge nên git coi như chưa gộp và lần sau lại báo lệch, conflict còn bị lặp lại ở nhiều PR).
- Không gom cả repo vào một PR (không review nổi, lỗi không biết do branch nào, không hoàn tác từng phần).
- **Dùng merge thật, không cherry-pick.**
- **Cấu hình repo cho phép "Create a merge commit" và cấm squash/rebase merge cho các PR này.** Nếu để squash, lịch sử merge mất và tool lại báo lệch.
- Mô tả PR ghi rõ branch nguồn và danh sách ticket được đưa vào (lấy từ Excel của tool).
- **Cách review:** không review cả diff nghìn file. Reviewer tập trung vào (1) các điểm conflict đã giải, xem bằng `git show --remerge-diff <merge-commit>` (hoặc `--cc`); (2) danh sách code riêng khách và cờ bọc tương ứng; (3) kết quả test đặc tả.
- Ngoại lệ tách PR riêng: (1) phần bọc cấu hình cho ticket riêng khách (mục 7); (2) thay đổi migration phức tạp, tách và gộp trước phần còn lại.

## 7. Xử lý conflict và code riêng khách
Có hai nguồn đổi hành vi cần xử lý, không chỉ một:
- **Conflict văn bản:** git báo, người giải.
- **Code riêng khách không conflict:** git gộp êm, nhưng sau merge nó chạy cho mọi khách. Phải chủ động tìm và bọc cờ (mục 4.4, bước 4 của mục 6).

| Loại | Cách xử lý |
|---|---|
| Cả hai sửa cùng chỗ, ý nghĩa giống nhau (cherry-pick, làm dở) | Lấy bản đầy đủ hơn, kiểm tra ticket cảnh báo ◐ trong Excel |
| Hai khách khác logic nghiệp vụ | **Không chọn một bên.** Giữ cả hai nhánh logic, bật tắt bằng cấu hình theo khách. Hỏi chủ ticket nếu chưa rõ |
| Thay đổi riêng của một khách, không conflict | Bọc cờ, mặc định **tắt** với khách khác, **bật** với khách sở hữu |
| File sinh tự động, lock file | Sinh lại sau khi gộp |
| Migration, entity | Xem mục 7b |
| Ngôn ngữ, văn bản riêng khách | Đưa ra file cấu hình hoặc resource theo khách |
| Cấu hình, URL, khoá riêng khách | Không gộp vào branch chung, để ngoài repo (xem mục 10) |

Ghi lại mọi quyết định conflict và mọi cờ vào file `MERGE-LOG.md` (ai quyết, vì sao) để lần sau không phải hỏi lại.

### 7a. Cơ chế cấu hình theo khách (chốt trước GĐ2)
Câu hỏi 4 ở mục 12 phải có đáp án trước khi gộp, vì mọi cách xử lý ở trên dựa vào nó. Cần chốt:
- Cơ chế dùng chung cho backend và frontend (profile theo môi trường, bảng setting, feature flag service...). Phụ thuộc cách triển khai: nếu mỗi khách chạy một instance riêng thì profile hoặc biến môi trường là đủ.
- Frontend: cờ lúc build hay lúc chạy.
- **Ma trận cấu hình khách × cờ** là một sản phẩm bàn giao: với mỗi khách, giá trị mọi cờ sao cho hành vi **giống hệt hiện tại**. Duyệt ma trận này với từng khách.
- Quy ước đặt tên cờ, và ghi rõ cờ nào tạm (sẽ gỡ ở đợt 2).

### 7b. Migration, entity và DB đã chạy thật
DB production của mỗi khách đã áp migration theo thứ tự và nội dung riêng, nên "gộp theo thời gian" có thể không áp dụng được lên DB đã tồn tại.
- Phát hiện sớm: cùng tên bảng/cột khác kiểu hoặc ràng buộc, migration trùng ý nghĩa nhưng khác tên, thứ tự áp dụng khác nhau giữa các khách.
- Migration của `unified/v4` phải **nâng cấp được từ snapshot schema thật của từng khách** (mục 4.10), không chỉ chạy trên DB trống.
- Migration phải idempotent, có kịch bản lùi. Nếu một migration không thể lùi, ghi rõ để quyết định lúc chuyển khách (mục 9).
- Entity và migration là một workstream riêng, người nắm dữ liệu sở hữu, review riêng.

### Hai đợt: gộp và cờ trước, dọn sau
1. **Đợt 1 (gộp):** gộp toàn bộ code, giải conflict, **bọc cờ cho mọi code riêng khách để hành vi từng khách không đổi**. Không refactor rộng ở đợt này.
2. **Đợt 2 (dọn):** sau khi `unified/v4` chạy ổn trên SIT cho từng khách, gom các cờ lẻ thành cơ chế thống nhất và dọn code thừa. **Có chủ và hạn cụ thể** (mục 11), nếu không cờ tạm sẽ thành nợ vĩnh viễn.

Lý do tách đợt: gộp và refactor cùng lúc làm khó review và khó biết lỗi do merge hay do refactor. Đợt 1 giữ phép so sánh "trước/sau" còn có ý nghĩa.

## 8. Kiểm tra sau khi gộp
Quét ticket chỉ chứng minh commit đã có mặt, **không chứng minh hành vi còn nguyên** (sau merge thật, git coi mọi commit đã vào, nên quét lại gần như chắc chắn ra 0). Cần các lớp kiểm khác:

1. **Quét ticket:** mọi branch khách so với `unified/v4` không thiếu ticket nào thuộc nhóm "Chung". Dòng "không ticket" được rà riêng.
2. **Kiểm theo diff:** với từng khách, `git diff <branch-khách> unified/v4` phải giải thích được toàn bộ. Mỗi khác biệt thuộc một trong: (a) code của khách khác đã bọc cờ và tắt cho khách này; (b) thay đổi có chủ đích được ghi trong `MERGE-LOG.md`. Khác biệt không giải thích được thì coi là lỗi.
3. **Test đặc tả hành vi** (mục 4.9) chạy cho từng khách trên `unified/v4` với cấu hình của khách đó, kết quả phải bằng trước khi gộp.
4. **Build tất cả repo** theo đúng thứ tự phụ thuộc, test tích hợp cross-repo trên bản snapshot (mục 5).
5. **Test nâng cấp DB** từ snapshot schema của từng khách (mục 7b).
6. Chạy test sẵn có và smoke theo từng khách (theo [PLAN-AUTOTEST.md](PLAN-AUTOTEST.md)).
7. Chạy thử trên SIT với cấu hình từng khách trước khi cho khách dùng.

## 9. Triển khai và chuyển đổi
1. Triển khai `unified/v4` lên SIT, kiểm thử với cấu hình từng khách.
2. Chuyển từng khách sang `unified/v4` lần lượt, không đồng loạt. Khách ít rủi ro làm trước.
3. **Kế hoạch lùi cho từng khách:** nếu chạy `unified/v4` mà có sự cố thì quay về branch cũ thế nào, nhất là khi DB đã migrate. Nếu có migration một chiều thì phải chốt trước: sao lưu, hoặc chấp nhận không lùi và tăng mức kiểm thử.
4. Giữ branch cũ của khách ở chế độ chỉ đọc một thời gian (đề xuất 1–2 release) rồi mới lưu trữ.
5. **Hotfix trong và sau quá trình gộp** (thay cho đóng băng cứng):
   - Trong lúc gộp: khách vẫn sửa nóng trên branch cũ, đồng thời **merge-forward định kỳ** (đề xuất hàng tuần hoặc theo từng hotfix) branch khách vào `unified/v4`. `git rerere` làm các lần sau rẻ.
   - Chỉ đóng băng ngắn quanh thời điểm chuyển từng khách.
   - Sau khi khách đã chuyển: sửa trên `unified/v4`, **không sửa hai nơi**. Backport về branch cũ chỉ khi thật cần và ghi lại.

## 10. Rủi ro
- **Hành vi khách bị đổi ngầm** do code riêng khách của khách khác không conflict và tự bật: giảm bằng phân loại có chủ (mục 4.4), bọc cờ mặc định tắt (mục 7), kiểm theo diff và test đặc tả (mục 8). **Đây là rủi ro lớn nhất.**
- **Xung đột ngữ nghĩa mà git không thấy:** hai thay đổi không đụng cùng dòng nhưng cùng tác động một luồng nghiệp vụ (ví dụ hai khách cùng thêm một bước xử lý khác nhau). Chỉ test hành vi và review của chủ nghiệp vụ mới bắt được.
- **Tính năng riêng khách bị mất** khi chọn bản chung: giảm bằng phân loại ticket ở mục 4 và duyệt với từng khách.
- **Migration lệch** làm hỏng dữ liệu: test nâng cấp từ schema thật từng khách (mục 7b), có kịch bản lùi.
- **Ticket sửa ở khách khi đang gộp** làm lệch lại: merge-forward định kỳ (mục 9.5) và quét lại trước khi chốt.
- **Tool báo lệch theo ticket** bỏ sót commit không gắn ticket và không thấy xung đột ngữ nghĩa: xem dòng "không ticket", dùng kiểm theo diff.
- **Gộp xong mà build vỡ** do lệch phiên bản giữa các repo: tuân thủ thứ tự ở mục 5, dùng bản snapshot cho repo nền.
- **Conflict nhiều hơn dự kiến:** đo trước bằng merge thử (mục 4.6), dùng `git rerere`, chia người theo cụm file, và áp **mốc go/no-go** (mục 11, GĐ0). Nếu một repo vẫn quá nặng thì chia nhỏ theo thư mục hoặc module, hoặc chuyển sang mô hình "core chung + lớp riêng từng khách" cho repo đó.
- **Rò rỉ giữa các khách (bảo mật, hợp đồng):** branch khách có thể chứa cấu hình, URL, khoá, logic nghiệp vụ hoặc tài nguyên mà khách khác không được thấy. Gộp vào một branch chung làm cả team và mọi khách có quyền truy cập đều thấy. Giảm bằng bước rà ở mục 4.11, giữ phần riêng ngoài repo chung (secret manager, repo cấu hình riêng), và hỏi pháp chế/hợp đồng nếu có điều khoản bảo mật mã nguồn từng khách.
- **Cờ tạm thành nợ vĩnh viễn:** đợt 2 không có chủ, không có hạn. Giảm bằng đặt chủ và hạn (mục 11).
- **Merge thành PR bị squash** làm mất lịch sử merge: cấu hình repo (mục 6).
- **Nhiễu do format, CRLF/LF:** xử lý ở mục 4.7.
- **Test hiện tại yếu:** không phát hiện đổi hành vi. Dựng test đặc tả trước khi gộp (mục 4.9).

## 11. Các giai đoạn
| GĐ | Việc | Kết quả |
|---|---|---|
| 0 | Quét lệch toàn bộ repo, **merge thử cả cách A và B đo số conflict thật**, phân loại ticket Chung/Riêng/Bỏ có chủ, chốt cơ chế cấu hình theo khách, dựng test đặc tả, chụp snapshot schema, rà bảo mật | Bảng conflict theo repo × branch, danh sách quyết định được duyệt, ma trận cờ khách × cờ, **ước lượng người và thời gian**, và **quyết định go/no-go** |
| 1 | Chốt branch đích và cách A/B theo số liệu, tag mốc quay lui, chọn thứ tự khách, cấu hình quyền repo (merge commit) | Sẵn sàng gộp |
| 2 | Gộp repo nền: `core-entity` trước, rồi `core-lib` (kèm bản snapshot) | Nền ổn định, build đạt, migration nâng cấp được từ schema từng khách |
| 3 | Gộp `backend-core`, `backend-rfa` | Backend chung, test đặc tả đạt |
| 4 | Gộp `frontend-core` trước, rồi `frontend-admin`, `frontend-rfa` | Frontend chung, hợp đồng API khớp |
| 5 | Kiểm thử trên SIT theo từng khách (mục 8) | Báo cáo Đạt/Hỏng |
| 6 | Chuyển khách sang branch chung theo kế hoạch lùi, lưu trữ branch cũ | Hoàn tất đợt 1 |
| 7 | **Đợt 2:** gom cờ lẻ thành cơ chế thống nhất, dọn code thừa. Có chủ và hạn cụ thể (đề xuất ghi vào kế hoạch ngay sau GĐ6) | Hết cờ tạm |

**Mốc go/no-go sau GĐ0:** nếu một repo có số conflict hoặc khối lượng review vượt ngưỡng đã thoả thuận (ngưỡng đặt sau khi có số liệu dryrun, ví dụ theo người-ngày), đổi chiến lược cho repo đó thay vì cố gộp: chia theo module, hoặc giữ mô hình lõi chung cộng lớp riêng từng khách.

## 12. Câu hỏi cần chốt
1. **Branch đích:** dùng tên `unified/v4`? Chọn cách A hay B sẽ quyết theo số liệu dryrun (mục 3), không cần chốt trước.
2. **Base chung:** không bắt buộc, vì tool tự tìm điểm gốc chung khi để trống. Chỉ cần chốt nếu muốn dùng một branch cụ thể làm mốc.
3. **Phân loại ticket:** ai là **chủ quyết định** ticket Chung/Riêng/Bỏ cho từng khách? (cần có tên người, không để mặc định)
4. **Cơ chế cấu hình theo khách:** đã có cơ chế hoặc feature flag chưa, hay phải làm mới? **Phải chốt trước GĐ2** (mục 7a). Mỗi khách đang deploy instance riêng hay dùng chung?
5. **Phạm vi:** gộp tất cả branch được chọn khi quét (đã chốt). Với mỗi repo cần chốt danh sách branch cụ thể, nhất là nếu có cả branch khách lẫn branch phiên bản (v2.0.x, v35-1.1.x), vì branch quá cũ sẽ làm tăng xung đột.
6. **Hotfix:** chấp nhận mô hình merge-forward định kỳ thay cho đóng băng cứng không? Chu kỳ bao lâu? Sau khi chuyển khách, quy tắc hotfix là gì?
7. **Quyền:** có quyền tạo branch `merge/*`, tag, và đổi cài đặt merge của repo (cho phép merge commit, cấm squash cho PR gộp) không?
8. **Test hiện có:** độ phủ test hiện tại của từng khách đến đâu? Ai dựng test đặc tả và trong bao lâu?
9. **DB:** có lấy được snapshot schema thật của từng khách để test nâng cấp không? Có migration nào một chiều không thể lùi?
10. **Bảo mật/hợp đồng:** có điều khoản hạn chế chia sẻ mã nguồn hoặc cấu hình giữa các khách không? Ai rà?
11. **Phụ thuộc giữa repo:** tham chiếu nhau bằng artifact có version, submodule hay tên branch? Có hạ tầng publish snapshot không?
12. **Đợt 2:** ai sở hữu, hạn khi nào?

## 13. Tiêu chí hoàn thành
- Mọi ticket nhóm "Chung" có mặt ở branch đích ở tất cả repo (và danh sách phân loại đã được chủ từng khách duyệt).
- Quét lại bằng tool cho thấy không còn khách nào thiếu ticket nhóm "Chung".
- **Với mỗi khách, kiểm theo diff không còn khác biệt nào chưa giải thích được** (mục 8).
- **Test đặc tả hành vi của từng khách trên `unified/v4` bằng kết quả trước khi gộp.**
- Mỗi khách chạy được trên branch chung với cấu hình riêng, đã kiểm thử trên SIT.
- Test nâng cấp DB từ schema từng khách đạt.
- Mọi quyết định conflict và cờ được ghi lại trong `MERGE-LOG.md`.
- Không có thông tin riêng/nhạy cảm của khách nào lọt vào branch chung.
- Không có thay đổi nào làm mất branch hoặc lịch sử của khách trước khi hết giai đoạn giữ lại.
- Đợt 2 có chủ, có hạn, và được lên lịch.
