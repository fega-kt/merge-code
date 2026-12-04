# Plan: Kiểm tra tự động sau khi gộp branch khách hàng

> Trạng thái: **bản nháp để duyệt, chưa viết code.** Đã sửa theo hiện trạng thật của các repo (xem mục 2).
> Liên quan: [PLAN.md](PLAN.md) (tool quét lệch), [PLAN-MERGE.md](PLAN-MERGE.md) (kế hoạch gộp).

## 1. Mục tiêu
Sau khi gộp các branch khách (kdi, sun, fecon, afo, phú long...) vào `unified/v4`, biết nhanh và có bằng chứng rằng:
1. Code vẫn **build được** ở mọi repo.
2. Các luồng chính vẫn **chạy đúng cho từng khách**.
3. Ticket nào chưa được bảo vệ bởi bất kỳ kiểm tra nào (để team biết chỗ cần soi tay).

Không đặt mục tiêu "mỗi ticket có một test tự động", vì hiện không có hạ tầng test (mục 2).

## 2. Hiện trạng đã khảo sát (đọc trực tiếp từ các bản clone)
| Hạng mục | Thực tế |
|---|---|
| Backend (`core`, `core-entity`, `core-lib`, `rfa`) | **NestJS 10 + Nx, TypeScript.** Không phải .NET, nên không dùng xUnit/NUnit |
| Frontend (`core`, `rfa`, `admin`) | **React 17 + Vite**, `rfa` và `admin` quản lý bằng lerna |
| Test có sẵn | **Không có**: 0 file `*.spec.*`/`*.test.*`, không có cấu hình Jest/Vitest/Cypress/Playwright, `package.json` không có script `test` (chỉ có `build`) |
| Pipeline | Mọi repo có thư mục `.azure-pipelines`. Pipeline hiện **build Docker image, push registry và deploy lên SIT theo từng khách** (tham số `client`, `deploy_sit`). **Không có bước test** |
| Môi trường SIT | Có, theo từng khách, deploy bằng `docker compose` lên các máy SIT |

Hệ quả: các tầng "chạy test sẵn có" và "test theo ticket" của bản plan trước không có gì để chạy, nên bỏ khỏi lộ trình chính. Ngược lại, **đã có sẵn đường ống build và deploy SIT theo khách**, đó là nền tảng tốt để làm smoke test.

## 3. Nguyên tắc an toàn
- **Không push vào branch của khách.** Mọi thứ chạy trên branch tạm hoặc `unified/v4`.
- **Không deploy đè SIT đang được dùng.** Pipeline có sẵn deploy thẳng vào SIT của khách (docker compose `up --pull=always`), nên phải dùng project compose riêng hoặc SIT riêng cho kiểm thử, hoặc xin duyệt trước khi chạy (xem mục 9).
- Không chạy kịch bản có ghi dữ liệu lên môi trường thật của khách. Chỉ chạy trên SIT.
- PAT và mật khẩu không lưu vào file. Dùng biến pipeline, nhóm biến `Deployment` có sẵn.

## 4. Các tầng kiểm tra
Làm từ rẻ đến đắt. Tầng trước đỏ thì dừng, không chạy tầng sau.

| Tầng | Kiểm tra gì | Phát hiện được | Chi phí |
|---|---|---|---|
| **T0. Merge thử** | Merge các branch vào branch xuất phát, đếm conflict thật | Conflict, file phải giải tay | Thấp. **Đã có**: `merge_dryrun.py` / khung Merge thử trên UI |
| **T1. Build** | `nx build` từng repo (script `build` có sẵn) sau merge | Lỗi biên dịch, thiếu symbol, lệch phiên bản entity/lib/core | Thấp |
| **T2. Kiểm tra kiểu và lint** | `tsc --noEmit` cho từng repo; lint nếu đã có cấu hình | Sai kiểu, sai interface dùng chung giữa các repo | Thấp |
| **T3. Smoke test theo khách** | Deploy `unified/v4` lên SIT theo cấu hình từng khách, chạy vài kịch bản chính | Lỗi tích hợp be + fe, lỗi riêng từng khách | Trung bình đến cao |

Không còn tầng "test theo ticket". Thay bằng nhãn **Chưa có kiểm tra** (mục 6).

## 5. Luồng chạy
```
Quét lệch (tool) -> danh sách ticket lệch
        |
        v
[T0] Merge thử (script) --conflict nhiều--> xếp người, đổi thứ tự gộp
        |
        v
[T1] nx build từng repo theo thứ tự phụ thuộc (entity -> lib -> core -> rfa -> fe)
        |  đỏ -> dừng, báo repo và lỗi
        v
[T2] tsc --noEmit (+ lint nếu có)
        |  đỏ -> dừng
        v
[T3] Deploy SIT riêng, chạy smoke cho từng khách
        |
        v
Báo cáo: repo x tầng, khách x kịch bản, ticket "Chưa có kiểm tra"
```
Thứ tự repo theo phụ thuộc: `backend-core-entity`, `backend-core-lib`, `backend-core`, `backend-rfa`, `frontend-core`, rồi `frontend-admin` và `frontend-rfa`.

## 6. Ticket không có kiểm tra (thay cho "test theo ticket")
Vì không có test gắn ticket, kết quả theo ticket được suy ra như sau:
- Ticket **chạm file nằm trong luồng smoke** (map theo file hoặc module) thì ghi "Có smoke bao phủ" kèm tên kịch bản.
- Ticket còn lại ghi **"Chưa có kiểm tra"**, kèm đường dẫn file đã sửa, để team duyệt tay.
- Ticket nhóm **"Riêng khách"** (theo [PLAN-MERGE.md](PLAN-MERGE.md)) luôn nằm trong danh sách duyệt tay của khách đó, dù có smoke hay không.

Đây là gợi ý để ưu tiên, không phải kết luận đúng hay sai của ticket.

## 7. Smoke test (T3)
Bộ nhỏ, 5 đến 10 kịch bản, chọn cùng team nghiệp vụ. Đề xuất ban đầu:
- Đăng nhập, mở trang chủ.
- Mở danh sách văn bản, lọc, tìm kiếm.
- Tạo văn bản, trình duyệt, duyệt.
- Upload và tải tệp (có giới hạn dung lượng đang được chỉnh trong repo).
- Một luồng đặc thù cho từng khách (cấu hình riêng).

Công cụ:
- **Frontend:** Playwright (nhẹ, chạy tốt với Vite), chạy theo hồ sơ từng khách (URL, tài khoản test).
- **Backend:** vài lệnh gọi API chính (Jest + supertest hoặc script HTTP đơn giản) vào SIT.
- Chạy **lại bộ này cho từng khách** sau mỗi lần gộp một branch lớn, vì chỗ khác giữa các khách mới là rủi ro.

## 8. Chạy bằng pipeline có sẵn
- Thêm bước `build` + `tsc --noEmit` làm **pipeline kiểm tra riêng** (không push image, không deploy), kích hoạt cho nhánh `merge/*` và `unified/*`. Pipeline hiện tại chỉ build image và deploy nên không dùng lại nguyên si được.
- Giai đoạn smoke tái dùng bước build image và deploy hiện có, nhưng đổi tên project compose và đích SIT để không đè môi trường đang dùng.
- Tool này chỉ gọi pipeline và đọc kết quả qua API (`_apis/build/builds`), không tự chạy build trên máy cá nhân.

## 9. Quyền cần có (PAT)
| Việc | Quyền |
|---|---|
| Đọc repo, commit, PR (đã dùng) | Code: Read |
| Tạo và xoá branch tạm | Code: Write (khoanh theo tiền tố `merge/`, `dryrun/` nếu ADO cho phép) |
| Tạo pipeline kiểm tra và chạy pipeline | Build: Read & execute |
| Đọc work item | Work Items: Read |

Nếu không được Code: Write thì merge thử cục bộ và không đẩy lên server (script merge thử đã làm vậy).

## 10. Output
- Bảng **repo × tầng** (T0 đến T3): đạt, hỏng, bỏ qua, link tới lần chạy.
- Bảng **khách × kịch bản smoke**: đạt hoặc hỏng, kèm ảnh chụp khi hỏng.
- Sheet **Chưa có kiểm tra**: ticket, file đã sửa, khách liên quan.
- Có thể gắn thêm vào Excel hiện có của tool quét thành một sheet.

## 11. Các giai đoạn làm
| GĐ | Việc | Kết quả |
|---|---|---|
| **0. Khảo sát** | Đã xong phần repo (mục 2). Còn: xem SIT từng khách, tài khoản test, ai chốt danh sách kịch bản smoke | Biết T3 làm được đến đâu |
| **1. T0 + T1** | Merge thử (có sẵn) và pipeline build `nx build` cho các branch tạm | Biết branch nào gộp được, repo nào vỡ build |
| **2. T2** | Thêm `tsc --noEmit` (và lint) vào pipeline kiểm tra | Bắt lỗi kiểu sau merge |
| **3. T3** | Viết bộ smoke Playwright + API, chạy trên SIT riêng cho từng khách | Báo cáo khách × kịch bản |
| **4. Báo cáo** | Gắn nhãn "Chưa có kiểm tra" cho ticket, xuất sheet | Danh sách ticket cần duyệt tay |

Có thể dừng sau GĐ 1 hoặc 2, vẫn có giá trị rõ ràng và gần như không tốn công viết test.

## 12. Câu hỏi cần chốt
1. **SIT riêng cho kiểm thử:** có máy hoặc project compose riêng để deploy `unified/v4` mà không đè SIT đang dùng của từng khách không?
2. **Danh sách kịch bản smoke:** ai chốt 5 đến 10 luồng chính, và tài khoản test cho từng khách ở đâu?
3. **Quyền:** có được cấp quyền tạo pipeline kiểm tra và branch tạm `merge/*` không?
4. **Lint, type-check:** các repo đã có cấu hình lint chưa, hay chỉ có `tsc` mặc định?
5. **Ưu tiên:** dừng ở GĐ 1 và 2 (build, kiểu), hay làm cả smoke test GĐ 3?

## 13. Rủi ro
- **Deploy đè SIT đang dùng:** chặn bằng project compose riêng hoặc xin duyệt (mục 3).
- **Smoke test không ổn định (flaky):** chạy lại một lần khi hỏng, ghi nhận kịch bản hay chập chờn.
- **Cấu hình và dữ liệu riêng từng khách** làm kết quả đạt ở khách này nhưng hỏng ở khách khác: chạy theo hồ sơ từng khách.
- **Độ phủ rất thấp:** "đạt" chỉ có nghĩa là các luồng smoke chạy được, không có nghĩa mọi ticket đúng. Vì vậy phải hiện rõ nhãn "Chưa có kiểm tra".
- **Pipeline chạy lâu** khi build 7 repo: giới hạn song song, chỉ chạy repo có thay đổi.

## 14. Tiêu chí hoàn thành
- Một lần chạy cho `unified/v4` cho ra bảng repo × tầng (T0 đến T2) không còn đỏ.
- Smoke test chạy qua cho từng khách trên SIT riêng.
- Danh sách ticket "Chưa có kiểm tra" được xuất và giao cho team duyệt tay.
- Mọi branch tạm được dọn, không có thay đổi nào lên branch của khách, không đè SIT đang dùng.
